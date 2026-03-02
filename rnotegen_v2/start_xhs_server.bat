@echo off
REM Starts xhs-toolkit MCP server (port 8000) as a sidecar for rnotegen_v2.
REM Run this before using --publish flag in main.py.
REM First-time setup: run 'xhs-toolkit\xhs.bat' -> menu 4 -> save cookies first.

echo Starting xhs-toolkit MCP server on port 8000...
cd /d "%~dp0xhs-toolkit"

if not exist "venv_xhstool\Scripts\activate.bat" (
    echo [ERROR] venv_xhstool not found in xhs-toolkit\venv_xhstool\
    echo Please run setup first:
    echo   cd xhs-toolkit
    echo   python -m venv venv_xhstool
    echo   venv_xhstool\Scripts\activate
    echo   pip install -r requirements.txt
    echo   pip install webdriver-manager
    pause
    exit /b 1
)

call venv_xhstool\Scripts\activate
echo venv activated.
echo.
python xhs_toolkit.py server start
pause
