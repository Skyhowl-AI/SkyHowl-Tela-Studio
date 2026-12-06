@echo off
setlocal
set "SKYHOWL_INSTALL="
set /p "SKYHOWL_INSTALL=Enter the existing Studio installation folder (without quotes): "
if not defined SKYHOWL_INSTALL exit /b 1
set "READY_PY=D:\AI_soft\Tela-v0.4.7\bin\python_embeded\python.exe"
if exist "%SKYHOWL_INSTALL%\..\Tela-v0.4.7\bin\python_embeded\python.exe" set "READY_PY=%SKYHOWL_INSTALL%\..\Tela-v0.4.7\bin\python_embeded\python.exe"
if exist "%SKYHOWL_INSTALL%\python_embeded\python.exe" set "READY_PY=%SKYHOWL_INSTALL%\python_embeded\python.exe"
where py.exe >nul 2>nul
if not errorlevel 1 (
    py -3 "%~dp0update_studio.py" "%SKYHOWL_INSTALL%"
) else if exist "%READY_PY%" (
    "%READY_PY%" "%~dp0update_studio.py" "%SKYHOWL_INSTALL%"
) else (
    python "%~dp0update_studio.py" "%SKYHOWL_INSTALL%"
)
set "UPDATE_RESULT=%errorlevel%"
pause
exit /b %UPDATE_RESULT%
