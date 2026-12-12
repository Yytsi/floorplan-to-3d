@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not defined PORT set "PORT=8000"

if not exist ".venv\Scripts\python.exe" (
    echo Missing .venv. Run python .\scripts\setup_windows.py first. 1>&2
    exit /b 1
)

rem A second launch should point to the open viewer before loading the model again.
curl.exe --noproxy "*" -fs --max-time 2 "http://127.0.0.1:%PORT%/healthz" | findstr /c:"image_size" >nul
if not errorlevel 1 (
    echo The viewer is already running at http://127.0.0.1:%PORT%/
    exit /b 0
)

if exist ".venv\cairo\" if not exist ".venv\cairo\Library\bin\cairo.dll" (
    echo Incomplete Cairo installation. See the Windows recovery steps in README.md. 1>&2
    exit /b 1
)

rem Use the copy of Cairo in .venv so there's no need to edit the system PATH.
if exist ".venv\cairo\Library\bin\cairo.dll" (
    set "CAIROCFFI_DLL_DIRECTORIES=%CD%\.venv\cairo\Library\bin"
    set "PATH=%CD%\.venv\cairo\Library\bin;%PATH%"
)

".venv\Scripts\python.exe" -X utf8 -m uvicorn server.main:app --host 127.0.0.1 --port "%PORT%"
