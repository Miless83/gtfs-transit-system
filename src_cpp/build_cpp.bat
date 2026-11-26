@echo off
title Build & Run Transit Router in C++
echo Compiling TransitRouter.cpp (C++17)...

where g++ >nul 2>nul
if %errorlevel% equ 0 (
    g++ -std=c++17 -O2 TransitRouter.cpp -o TransitRouter.exe
    echo Build successful with G++!
    TransitRouter.exe
    goto end
)

where cl >nul 2>nul
if %errorlevel% equ 0 (
    cl /std:c++17 /EHsc TransitRouter.cpp
    echo Build successful with MSVC!
    TransitRouter.exe
    goto end
)

echo Neither G++ nor CL was found in your PATH.
echo To run this C++ program:
echo   1. Install MinGW-w64 or Visual Studio C++
echo   2. Run: g++ -std=c++17 TransitRouter.cpp -o TransitRouter.exe
echo   3. Run: TransitRouter.exe

:end
pause
