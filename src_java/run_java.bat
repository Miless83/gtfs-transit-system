@echo off
title Build & Run Transit Intelligence in Java
echo Compiling TransitIntelligenceSystem.java...

where javac >nul 2>nul
if %errorlevel% equ 0 (
    javac TransitIntelligenceSystem.java
    echo Running TransitIntelligenceSystem...
    java TransitIntelligenceSystem
    goto end
)

echo Java Development Kit (javac/java) was not found in your PATH.
echo To run this Java program:
echo   1. Install OpenJDK 17 or Oracle JDK
echo   2. Run: javac TransitIntelligenceSystem.java
echo   3. Run: java TransitIntelligenceSystem

:end
pause
