@echo off
title Launch Transit Intelligence System
color 0B
echo =========================================================
echo   College Transit Intelligence & Bus Tracking System
echo   Universal 1-Click Deployment Launcher
echo =========================================================
echo.

:: Detect Python
set PYTHON_CMD=python
where python >nul 2>nul
if %errorlevel% neq 0 (
    if exist "C:\Users\Dell2025\AppData\Local\antigravity\python\5a1c45aafcb841ee\python.exe" (
        set PYTHON_CMD=C:\Users\Dell2025\AppData\Local\antigravity\python\5a1c45aafcb841ee\python.exe
    ) else (
        echo [ERROR] Python was not found in your system PATH!
        echo Please install Python 3.10+ from python.org and check "Add Python to PATH".
        echo.
        echo Alternatively, you can open the standalone web portal without Python:
        echo Double-click: web_html\index.html
        echo.
        pause
        exit /b 1
    )
)

cd /d "%~dp0"
set PYTHONPATH=%cd%;%PYTHONPATH%

echo [1/3] Checking dependencies...
"%PYTHON_CMD%" -m pip install -r requirements.txt --quiet --disable-pip-version-check

echo [2/3] Initializing GTFS Spatial Engine...
echo [3/3] Starting Streamlit Server...
echo.
echo =========================================================
echo   App running at: http://localhost:8501
echo   Network URL will be displayed below for mobile access
echo =========================================================
echo.

"%PYTHON_CMD%" -m streamlit run app.py --server.address=0.0.0.0 --server.port=8501
pause
