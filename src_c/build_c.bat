@echo off
title Build & Run GTFS Engine in C
echo Compiling gtfs_engine.c...

where gcc >nul 2>nul
if %errorlevel% equ 0 (
    gcc -std=c99 -O2 gtfs_engine.c -o gtfs_engine.exe -lm
    echo Build successful with GCC!
    gtfs_engine.exe
    goto end
)

where cl >nul 2>nul
if %errorlevel% equ 0 (
    cl gtfs_engine.c
    echo Build successful with MSVC!
    gtfs_engine.exe
    goto end
)

echo Neither GCC nor CL was found in your PATH.
echo To run this C program:
echo   1. Install MinGW-w64 or Visual Studio C++ Build Tools
echo   2. Run: gcc -std=c99 gtfs_engine.c -o gtfs_engine.exe -lm
echo   3. Run: gtfs_engine.exe

:end
pause
