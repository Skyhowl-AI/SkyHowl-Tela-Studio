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
import time
from zipfile import ZipFile
from studio.auto_update import download, version

REPO = 'sfumato-ai/tela'
ASSET = 'tela-windows-x86_64.zip'


def windows_asset(release, driver):
    names = {asset["name"]: asset for asset in release["assets"]}
    match = re.match(r"^(\d+)\.", driver)
    branch = int(match.group(1)) if match else 0
    if branch >= 580 and "tela-windows-x86_64-cu134.zip" in names:
        return names["tela-windows-x86_64-cu134.zip"], "cu134"
    if "tela-windows-x86_64-cu128.zip" in names:
        return names["tela-windows-x86_64-cu128.zip"], "cu128"
    if ASSET in names:
        return names[ASSET], ""
    raise ValueError("官方版本没有适用的 Windows 引擎包")


def nvidia_driver(smi):
    if smi:
        try:
            output = subprocess.check_output(
                [smi, "--query-gpu=driver_version", "--format=csv,noheader"],
                timeout=5, encoding="utf8", stderr=subprocess.DEVNULL,
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )
            return next(iter(output.split()), "")
        except (OSError, subprocess.SubprocessError, UnicodeError):
            pass
    return ""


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


def probe_doctor(exe, models, device, *, cwd, env, timeout, log=None):
    def run(model_path, proc_env):
        args = [str(exe), "doctor", "--json", "--device", str(device)]
        if model_path:
            args += ["--models", str(model_path)]
        return subprocess.run(
            args, cwd=cwd, env=proc_env, timeout=timeout,
            capture_output=True, encoding="utf8", errors="replace",
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )

    report = run(models, env)
    if os.name != "nt" or "invalid UTF-8 byte" not in report.stderr:
        return report

    # Tela's Windows model scanner can pass legacy-code-page filenames to its JSON serializer.
    # Use an empty model root for hardware diagnostics. Renders still use the configured paths.
    if log:
        log("Tela 模型扫描遇到非 UTF-8 文件名，改用隔离目录检查 GPU 和媒体组件。")
    isolated_env = dict(env)
    with tempfile.TemporaryDirectory(dir=cwd, prefix="doctor-empty-", ignore_cleanup_errors=True) as empty:
        isolated_env["TELA_MODELS"] = empty
        isolated_env["COMFYUI_MODELS"] = "off"
        return run(empty, isolated_env)


def check_doctor(probe, log):
    try:
        report = json.loads(probe.stdout)
    except ValueError as exc:
        detail = (probe.stderr or probe.stdout).strip()[:600]
        raise ValueError(f"Tela doctor 未返回 JSON（退出码 {probe.returncode}）：{detail}") from exc
    if not isinstance(report, dict):
        raise ValueError("Tela doctor 返回的 JSON 格式不正确")
    gpu = report.get("gpu") or {}
    media = report.get("media") or {}
    models = report.get("models") or {}
    checkpoints = len(models.get("checkpoints") or [])
    log(f"Tela doctor 退出码 {probe.returncode} · ABI {report.get('abi_version', '?')} · "
        f"GPU {'正常' if gpu.get('ok') else '失败'} · "
        f"FFmpeg {'正常' if media.get('ffmpeg') else '缺失'} · "
        f"FFprobe {'正常' if media.get('ffprobe') else '缺失'} · 检查点 {checkpoints}")
    if probe.stderr.strip():
        log(f"Tela doctor：{probe.stderr.strip()[:600]}")
    if not gpu.get("ok") or not all(media.get(tool) for tool in ("ffmpeg", "ffprobe")):
        raise ValueError("新引擎 GPU 或媒体自检失败，见任务日志")
    if probe.returncode == 1 and "checkpoints" in models and not checkpoints:
        log("Tela doctor 未识别到检查点。Studio 会按自身模型配置传入文件，请先运行短片试生成。")
    elif probe.returncode:
        raise ValueError(f"Tela doctor 自检失败（退出码 {probe.returncode}），见任务日志")


def _matching_digest(path, digest):
    if not path.is_file():
        return False
    checksum = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            checksum.update(chunk)
    return digest == "sha256:" + checksum.hexdigest()


def _activate_directory(stage, final, log, cancelled):
    # Windows can keep the freshly probed executable locked briefly.
    for delay in (.25, .5, 1, 2, 4, None):
        if cancelled():
            raise RuntimeError('已取消引擎更新')
        if final.exists():
            raise ValueError('引擎目标目录已存在')
        try:
            stage.rename(final)
            return
        except PermissionError as error:
            if delay is None or getattr(error, 'winerror', None) not in (5, 32, 33):
                raise
            log(f'引擎目录暂时无法移动，{delay} 秒后重试')
            time.sleep(delay)


def install(root, current, models, device, log, cancelled, *, release, driver):
    tag = release['tag_name']
    if version(tag) <= version(current):
        raise ValueError('Tela 已是最新版本')
    asset, build = windows_asset(release, driver)
    digest = asset.get('digest') or ''
    if not re.fullmatch(r'sha256:[a-f0-9]{64}', digest):
        raise ValueError('官方附件缺少 SHA-256')
    engines = root / 'engines'
    engines.mkdir(exist_ok=True)
    final = engines / tag
    if final.exists():
        raise ValueError('该引擎版本目录已存在，请先检查目录')
    with tempfile.TemporaryDirectory(dir=engines, prefix='download-', ignore_cleanup_errors=True) as work:
        work = Path(work)
        # A verified ZIP is reusable even if extraction, doctor, or activation failed.
        cache = engines / "update-cache"
        cache.mkdir(exist_ok=True)
        archive = cache / f'{tag}-{digest[7:]}.zip'
        reported = -1
        def progress(size, total):
            nonlocal reported
            if cancelled():
                raise RuntimeError('已取消引擎更新')
            step = (size * 10 // total) if total else (size // (64 * 1024**2))
            if step != reported:
                reported = step
                log(f'已下载 {size // (1024**2)} MB' + (f' / {total // (1024**2)} MB' if total else ''))
        if _matching_digest(archive, digest):
            log(f'复用已校验的 Tela {tag} {build} 下载包')
        else:
            partial = work / "engine.zip"
            log(f'正在下载官方 Tela {tag} {build}（驱动 {driver or "未识别"}）')
            download(f'https://api.github.com/repos/{REPO}/releases/assets/{int(asset["id"])}',
                     partial, 2 * 1024**3, progress, deadline_seconds=1800,
                     digest=digest[7:], cache=cache, expected=asset.get('size'),
                     notify=log, cancelled=cancelled)
            if not _matching_digest(partial, digest):
                raise ValueError('Tela 更新包 SHA-256 不匹配')
            partial.replace(archive)
        if cancelled():
            raise RuntimeError('已取消引擎更新')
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
            return subprocess.run(
                [str(exe), *args], cwd=exe.parent, env=env, timeout=90,
                capture_output=True, encoding="utf8", errors="replace",
                creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            )

        version_probe = run(["--version"])
        if version_probe.returncode or not re.search(
            rf"\btela\s+{re.escape(tag[1:])}(?:\s|$)", version_probe.stdout
        ):
            raise ValueError(f"Tela 版本自检失败：{version_probe.stderr.strip()[:500]}")
        probe = probe_doctor(exe, models, device, cwd=exe.parent, env=env, timeout=90, log=log)
        check_doctor(probe, log)
        if cancelled():
            raise RuntimeError('已取消引擎更新')
        _activate_directory(exe.parent.parent, final, log, cancelled)
        marker = root / 'tela_engine.txt'
        temporary = marker.with_suffix('.tmp')
        temporary.write_text(tag, encoding='ascii')
        temporary.replace(marker)
        try:
            archive.unlink(missing_ok=True)
        except OSError:
            log("引擎已安装，已校验下载包暂时保留。")
    return final / 'bin' / 'tela.exe'
