@echo off
setlocal
chcp 65001 >nul
set "PYTHONUTF8=1"
set "PYTHONIOENCODING=utf-8"
cd /d "%~dp0"
title SkyHowl Tela Studio
if not defined SKYHOWL_TELA_EXE if exist "%~dp0bin\tela.exe" set "SKYHOWL_TELA_EXE=%~dp0bin\tela.exe"
if not defined TELA_MODELS if exist "%~dp0model" set "TELA_MODELS=%~dp0model"
if exist "%~dp0bin\ffmpeg.exe" set "PATH=%~dp0bin;%PATH%"
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $url='http://127.0.0.1:18774/'; try { $s=Invoke-RestMethod ($url+'api/status') -TimeoutSec 2; if($s.version -ne '0.2.11' -or $s.env.root_dir -ne (Get-Location).Path){exit 1}; if($env:SKYHOWL_LAUNCH_CHECK -eq '1'){Write-Output ('Reusing SkyHowl Tela Studio '+$s.version+' '+$url)}else{Start-Process $url}; exit 0 } catch { exit 1 }"
if not errorlevel 1 exit /b 0
set "READY_PY=%~dp0python_embeded\python.exe"
if exist "%READY_PY%" (
  "%READY_PY%" -c "import fastapi,uvicorn,multipart,requests,PIL" >nul 2>nul
  if not errorlevel 1 (
    "%READY_PY%" -c "import os,sys;sys.path.insert(0,os.getcwd());from studio.app import main;main()"
    if errorlevel 1 pause
    exit /b
  )
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0studio\bootstrap.ps1"
if errorlevel 1 pause
