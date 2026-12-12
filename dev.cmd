@echo off
setlocal
cd /d "%~dp0" || exit /b 1
if not defined PORT set "PORT=8000"

if not exist ".venv\Scripts\python.exe" (
    echo Missing .venv. See the Windows setup in README.md. 1>&2
    exit /b 1
)

rem Use the copy of Cairo in .venv so there's no need to edit the system PATH.
if exist ".venv\cairo\Library\bin\cairo.dll" (
    set "CAIROCFFI_DLL_DIRECTORIES=%CD%\.venv\cairo\Library\bin"
    set "PATH=%CD%\.venv\cairo\Library\bin;%PATH%"
)

".venv\Scripts\python.exe" -X utf8 -m uvicorn server.main:app --host 127.0.0.1 --port "%PORT%"
