"""Verified release staging and an independent, rollback-capable restart worker."""
from __future__ import annotations
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import socket
import stat
import subprocess
import sys
import tempfile
import time
from urllib.parse import urlparse
from zipfile import ZipFile
import requests
from update_studio import FILES, checked_path, installed_version, replace, version

MAX_ARCHIVE = 32 * 1024 * 1024
MAX_EXPANDED = 96 * 1024 * 1024
ACTIVE = {'downloading', 'verifying', 'restarting', 'installing', 'starting', 'rolling_back'}


def write_status(path, **value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.tmp')
    temporary.write_text(json.dumps(value, ensure_ascii=False), encoding='utf8')
    temporary.replace(path)


def release_info(repo, tag=None):
    if not re.fullmatch(r'[A-Za-z0-9-]+/[A-Za-z0-9_.-]+', repo):
        raise ValueError('GitHub 发布仓库未配置')
    if tag is not None and not re.fullmatch(r'v\d+\.\d+\.\d+', tag):
        raise ValueError('无效的正式版本号')
    endpoint = f'tags/{tag}' if tag else 'latest'
    response = requests.get(f'https://api.github.com/repos/{repo}/releases/{endpoint}', timeout=(5, 15), allow_redirects=False)
    response.raise_for_status()
    data = response.json()
    version(data['tag_name'])
    if data.get('draft') or data.get('prerelease'):
        raise ValueError('仅支持正式发布版本')
    return data


def download(url, destination, limit, progress=None, deadline_seconds=180):
    # Only GitHub release assets and its download CDN, checked at every redirect.
    for _ in range(6):
        parsed = urlparse(url)
        if parsed.scheme != 'https' or parsed.username or parsed.password or parsed.port not in (None, 443) or parsed.hostname not in {'api.github.com', 'github.com', 'release-assets.githubusercontent.com', 'objects.githubusercontent.com'}:
            raise ValueError('更新下载地址不受信任')
        with requests.get(url, headers={'Accept': 'application/octet-stream'}, stream=True, timeout=(8, 30), allow_redirects=False) as response:
            if response.status_code in (301, 302, 303, 307, 308):
                url = response.headers['Location']
                continue
            response.raise_for_status()
            total = int(response.headers.get('Content-Length') or 0)
            if total > limit:
                raise ValueError('更新文件过大')
            size = 0
            started = time.monotonic()
            with Path(destination).open('wb') as target:
                for chunk in response.iter_content(65536):
                    if time.monotonic() - started > deadline_seconds:
                        raise TimeoutError('下载超时，请重试')
                    size += len(chunk)
                    if size > limit:
                        raise ValueError('更新文件过大')
                    target.write(chunk)
                    if progress:
                        progress(size, total)
            return
    raise ValueError('下载重定向次数过多')


def stage_release(repo, current, work, progress):
    release = release_info(repo)
    tag = release['tag_name']
    if version(tag) <= version(current):
        raise ValueError('当前已是最新版本')
    number = tag.lstrip('v')
    name = f'SkyHowl-Tela-Studio-{number}.zip'
    assets = {a['name']: a for a in release.get('assets', [])}
    prefix = f'https://github.com/{repo}/releases/download/{tag}/'
    for asset_name in (name, name + '.sha256'):
        if asset_name not in assets or assets[asset_name].get('browser_download_url') != prefix + asset_name:
            raise ValueError('正式包或校验文件缺失')
    archive, checksum = work / name, work / (name + '.sha256')
    def asset_url(asset_name):
        asset_id = assets[asset_name].get('id')
        if not isinstance(asset_id, int) or asset_id <= 0:
            raise ValueError('GitHub 资产编号不正确')
        return f'https://api.github.com/repos/{repo}/releases/assets/{asset_id}'
    download(asset_url(name + '.sha256'), checksum, 4096)
    download(asset_url(name), archive, MAX_ARCHIVE, progress)
    check = checksum.read_text('utf8').strip().split()
    if len(check) != 2 or check[1].lstrip('*') != name or not re.fullmatch(r'[a-fA-F0-9]{64}', check[0]):
        raise ValueError('校验文件格式不正确')
    if hashlib.sha256(archive.read_bytes()).hexdigest() != check[0].lower():
        raise ValueError('下载校验失败，旧版未改动')
    source = unpack(archive, work / 'source', number)
    return number, source


def unpack(archive, destination, number):
    prefix = f'SkyHowl-Tela-Studio-{number}/'
    expected = {prefix + name for name in FILES}
    with ZipFile(archive) as bundle:
        entries = bundle.infolist()
        names = [entry.filename for entry in entries]
        if len(names) != len(set(names)) or not expected.issubset(names):
            raise ValueError('更新包不完整或含重复路径')
        if sum(entry.file_size for entry in entries) > MAX_EXPANDED:
            raise ValueError('更新包解压大小超限')
        for entry in entries:
            parts = entry.filename.replace('\\', '/').split('/')
            if not entry.filename.startswith(prefix) or any(part in ('.', '..') or ':' in part for part in parts) or '\\' in entry.filename or stat.S_ISLNK(entry.external_attr >> 16):
                raise ValueError('更新包含不安全路径')
        # Extract only the installed application's allowlist. Never models/config/outputs.
        for name in FILES:
            target = destination / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(bundle.read(prefix + name))
    if installed_version(destination) != version(number):
        raise ValueError('包内版本与发布版本不一致')
    return destination


def backup_files(target, backup):
    target, backup = target.resolve(), backup.resolve()
    originals = []
    for name in FILES:
        path = checked_path(target, name)
        if path.exists():
            saved = backup / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            originals.append(name)
    (backup / 'originals.json').write_text(json.dumps(originals), encoding='utf8')
    return originals


def apply_files(source, target):
    source, target = source.resolve(), target.resolve()
    for name in FILES:
        replace(checked_path(source, name), checked_path(target, name))


def restore_files(target, backup, originals):
    target, backup = target.resolve(), backup.resolve()
    for name in FILES:
        destination = checked_path(target, name)
        if name in originals:
            replace(backup / name, destination)
        elif destination.exists():
            destination.unlink()


def parent_alive(pid):
    if os.name == 'nt':
        import ctypes
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.OpenProcess.restype = ctypes.c_void_p
        kernel.CloseHandle.argtypes = [ctypes.c_void_p]
        kernel.WaitForSingleObject.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        handle = kernel.OpenProcess(0x1000, False, pid)
        if handle:
            running = kernel.WaitForSingleObject(handle, 0) == 0x102
            kernel.CloseHandle(handle)
            return running
        # Access denied means still alive; error 87 is a nonexistent process.
        return ctypes.get_last_error() != 87
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def launch(root, python, port, token, log):
    env = dict(os.environ, TELA_NO_BROWSER='1', TELA_PORT=str(port), SKYHOWL_UPDATE_BOOT=token)
    command = [python, '-c', 'import os,sys;sys.path.insert(0,os.getcwd());from studio.app import main;main()']
    return subprocess.Popen(command, cwd=root, env=env, stdin=subprocess.DEVNULL, stdout=log, stderr=log)


def healthy(port, expected, token, child, timeout=60):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if child.poll() is not None:
            return False
        try:
            # Ignore machine HTTP proxies for localhost health checks.
            with requests.Session() as session:
                session.trust_env = False
                response = session.get(f'http://127.0.0.1:{port}/api/studio-update/status', timeout=2)
                data = response.json()
            if response.status_code == 200 and data.get('version') == expected and data.get('boot') == token:
                return True
        except (requests.RequestException, ValueError):
            pass
        time.sleep(.4)
    return False


def run_worker(job):
    root, source, backup, state = (Path(job[key]) for key in ('root', 'source', 'backup', 'state'))
    common = {'target': job['version'], 'backup': str(backup), 'job': job['token']}
    write_status(job['ready'], ready=True)
    deadline = time.monotonic() + 30
    while parent_alive(job['pid']):
        if time.monotonic() > deadline:
            write_status(state, phase='error', message='旧服务未退出，未修改文件，请重新检查更新', **common)
            return
        time.sleep(.2)
    originals = []
    backup_ready = False
    child = None
    try:
        write_status(state, phase='installing', message='正在备份并安装…', **common)
        originals = backup_files(root, backup)
        backup_ready = True
        apply_files(source, root)
        write_status(state, phase='starting', message='正在重启，页面将自动恢复…', **common)
        with (backup / 'restart.log').open('ab') as log:
            child = launch(root, job['python'], job['port'], job['token'], log)
            if not healthy(job['port'], job['version'], job['token'], child):
                raise RuntimeError('新版启动检查失败')
        write_status(state, phase='complete', message='更新完成', **common)
    except Exception as error:
        if child and child.poll() is None:
            child.terminate()
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait(timeout=5)
        try:
            if backup_ready:
                write_status(state, phase='rolling_back', message='正在恢复旧版…', **common)
                restore_files(root, backup, originals)
            with (backup / 'rollback.log').open('ab') as log:
                old = launch(root, job['python'], job['port'], job['token'], log)
                restored = healthy(job['port'], job['old_version'], job['token'], old)
            message = '更新失败，已恢复旧版，可重试' if restored else '更新失败，自动启动未成功，请重新启动 Studio'
            write_status(state, phase='error', message=message, detail=str(error), **common)
        except Exception as rollback_error:
            write_status(state, phase='error', message='自动恢复失败，请从备份恢复程序文件', detail=str(rollback_error), **common)


if __name__ == '__main__':
    run_worker(json.loads(Path(sys.argv[1]).read_text('utf8')))
