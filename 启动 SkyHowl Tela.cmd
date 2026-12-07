@echo off
cd /d "%~dp0"
title SkyHowl Tela Studio
if not defined SKYHOWL_TELA_EXE if exist "%~dp0..\Tela-v0.4.27\bin\tela.exe" set "SKYHOWL_TELA_EXE=%~dp0..\Tela-v0.4.27\bin\tela.exe"
if not defined SKYHOWL_TELA_EXE if exist "%~dp0..\Tela-v0.4.11\bin\tela.exe" set "SKYHOWL_TELA_EXE=%~dp0..\Tela-v0.4.11\bin\tela.exe"
if not defined SKYHOWL_TELA_EXE if exist "D:\AI_soft\Tela-v0.4.27\bin\tela.exe" set "SKYHOWL_TELA_EXE=D:\AI_soft\Tela-v0.4.27\bin\tela.exe"
if not defined SKYHOWL_TELA_EXE if exist "D:\AI_soft\Tela-v0.4.11\bin\tela.exe" set "SKYHOWL_TELA_EXE=D:\AI_soft\Tela-v0.4.11\bin\tela.exe"
if not defined TELA_MODELS if exist "D:\ComfyUI-aki-v3.2\ComfyUI\models" set "TELA_MODELS=D:\ComfyUI-aki-v3.2\ComfyUI\models"
if exist "D:\ComfyUI-aki-v3.2\ffmpeg\bin\ffmpeg.exe" set "PATH=D:\ComfyUI-aki-v3.2\ffmpeg\bin;%PATH%"
powershell -NoProfile -Command "$ErrorActionPreference='Stop'; $ProgressPreference='SilentlyContinue'; $url='http://127.0.0.1:18774/'; try { $s=Invoke-RestMethod ($url+'api/status') -TimeoutSec 2; if($s.version -ne '0.1.6'){exit 1}; if($env:SKYHOWL_LAUNCH_CHECK -eq '1'){Write-Output ('Reusing SkyHowl Tela Studio '+$s.version+' '+$url)}else{Start-Process $url}; exit 0 } catch { exit 1 }"
if not errorlevel 1 exit /b 0
set "READY_PY=D:\AI_soft\Tela-v0.4.7\bin\python_embeded\python.exe"
if exist "%~dp0..\Tela-v0.4.7\bin\python_embeded\python.exe" set "READY_PY=%~dp0..\Tela-v0.4.7\bin\python_embeded\python.exe"
if exist "%READY_PY%" (
  "%READY_PY%" -c "import fastapi,uvicorn,multipart,requests" >nul 2>nul
  if not errorlevel 1 (
    "%READY_PY%" -c "import os,sys;sys.path.insert(0,os.getcwd());from studio.app import main;main()"
    if errorlevel 1 pause
    exit /b
  )
)
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0studio\bootstrap.ps1"
if errorlevel 1 pause
