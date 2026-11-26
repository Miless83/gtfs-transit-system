@echo off
setlocal
if "%1"=="start" goto do_start
if "%1"=="dev" goto do_start
if "%1"=="run" (
    if "%2"=="start" goto do_start
    if "%2"=="dev" goto do_start
    if "%2"=="web" goto do_web
    if "%2"=="html" goto do_web
    if "%2"=="c" goto do_c
    if "%2"=="cpp" goto do_cpp
    if "%2"=="java" goto do_java
)

echo.
echo College Transit Intelligence NPM Launcher
echo ------------------------------------------
echo   npm start       - Launch Streamlit App (http://localhost:8501)
echo   npm run web     - Open HTML Google Maps Web Portal
echo   npm run c       - Compile and Run C Engine
echo   npm run cpp     - Compile and Run C++ Router
echo   npm run java    - Compile and Run Java Backend
echo.
exit /b 0

:do_start
call "%~dp0run_app.bat"
exit /b 0

:do_web
start "" "%~dp0web_html\index.html"
exit /b 0

:do_c
call "%~dp0src_c\build_c.bat"
exit /b 0

:do_cpp
call "%~dp0src_cpp\build_cpp.bat"
exit /b 0

:do_java
call "%~dp0src_java\run_java.bat"
exit /b 0
