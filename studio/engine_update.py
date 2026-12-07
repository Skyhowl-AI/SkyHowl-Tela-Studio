"""Install official Tela releases side by side, preserving the bundled engine."""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
from zipfile import ZipFile
from studio.auto_update import download, release_info, version

REPO = 'sfumato-ai/tela'
ASSET = 'tela-windows-x86_64.zip'


def selected(root):
    try:
        tag = (root / 'tela_engine.txt').read_text('ascii').strip()
        if re.fullmatch(r'v\d+\.\d+\.\d+', tag):
            exe = root / 'engines' / tag / 'bin' / 'tela.exe'
            if exe.is_file():
                return exe
    except (OSError, UnicodeError):
        pass
    return None


def install(root, current, models, device, log, cancelled):
    release = release_info(REPO)
    tag = release['tag_name']
    if version(tag) <= version(current):
        raise ValueError('Tela 已是最新版本')
    asset = next(a for a in release['assets'] if a['name'] == ASSET)
    digest = asset.get('digest') or ''
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', digest):
        raise ValueError('官方附件缺少 SHA-256')
    engines = root / 'engines'
    engines.mkdir(exist_ok=True)
    final = engines / tag
    if final.exists():
        raise ValueError('该引擎版本目录已存在，请先检查目录')
    with tempfile.TemporaryDirectory(dir=engines, prefix='download-') as work:
        work = Path(work)
        archive = work / ASSET
        reported = -1
        def progress(size, total):
            nonlocal reported
            if cancelled():
                raise RuntimeError('已取消引擎更新')
            step = (size * 10 // total) if total else (size // (64 * 1024**2))
            if step != reported:
                reported = step
                log(f'已下载 {size // (1024**2)} MB' + (f' / {total // (1024**2)} MB' if total else ''))
        log(f'正在下载官方 Tela {tag}')
        download(f'https://api.github.com/repos/{REPO}/releases/assets/{int(asset["id"])}',
                 archive, 2 * 1024**3, progress, deadline_seconds=1800)
        checksum = hashlib.sha256()
        with archive.open('rb') as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b''):
                checksum.update(chunk)
        actual = checksum.hexdigest()
        if digest != 'sha256:' + actual:
            raise ValueError('Tela 更新包 SHA-256 不匹配')
        stage = work / 'stage'
        with ZipFile(archive) as bundle:
            entries = bundle.infolist()
            names = set()
            if sum(e.file_size for e in entries) > 4 * 1024**3:
                raise ValueError('引擎解压大小超限')
            for entry in entries:
                parts = entry.filename.rstrip('/').split('/')
                key = entry.filename.rstrip('/').casefold()
                if key in names or any(not re.fullmatch(r'[A-Za-z0-9_.+ -]+', p) or p in ('.', '..') or p.endswith(('.', ' ')) for p in parts) or stat.S_ISLNK(entry.external_attr >> 16):
                    raise ValueError('引擎包路径无效')
                names.add(key)
            bundle.extractall(stage)
        matches = list(stage.glob('bin/tela.exe')) + list(stage.glob('*/bin/tela.exe'))
        if len(matches) != 1:
            raise ValueError('无法识别官方引擎包目录')
        exe = matches[0]
        env = dict(os.environ, PATH=str(root / 'bin') + os.pathsep + os.environ.get('PATH', ''))
        def run(args):
            return subprocess.check_output([str(exe), *args], cwd=exe.parent,
                                           env=env, timeout=60, encoding='utf8')
        if f'tela {tag[1:]} ' not in run(['--version']):
            raise ValueError('引擎版本校验失败')
        args = ['doctor', '--json', '--device', str(device)]
        if models:
            args += ['--models', models]
        doctor = json.loads(run(args))
        if not doctor.get('gpu', {}).get('ok') or not all(doctor.get('media', {}).get(k) for k in ('ffmpeg', 'ffprobe')):
            raise ValueError('新引擎 GPU 或媒体自检失败')
        if cancelled():
            raise RuntimeError('已取消引擎更新')
        exe.parent.parent.rename(final)
        marker = root / 'tela_engine.txt'
        temporary = marker.with_suffix('.tmp')
        temporary.write_text(tag, encoding='ascii')
        temporary.replace(marker)
    return final / 'bin' / 'tela.exe'
