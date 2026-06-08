@echo off
chcp 65001 >nul
title Voice Pack API

echo ============================================
echo   Voice Pack API
echo ============================================
echo.
echo   Default port: 3201
echo.
echo   To change port, edit PORT in this file
echo   or set environment variable: set PORT=8080
echo.
echo ============================================
echo.

:: Port configuration (modify here to change port)
set PORT=3201

:: Check Python installation
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.8+ first.
    echo.
    pause
    exit /b 1
)

:: Check dependencies
pip show fastapi >nul 2>&1
if %errorlevel% neq 0 (
    echo [INFO] Installing dependencies...
    pip install -r requirements.txt
    if %errorlevel% neq 0 (
        echo [ERROR] Dependency installation failed.
        echo Please run manually: pip install -r requirements.txt
        pause
        exit /b 1
    )
    echo [INFO] Dependencies installed successfully.
    echo.
)

:: Start service
echo [INFO] Starting Voice Pack API...
echo   Port: %PORT%
echo.
python run.py

echo.
echo [INFO] Service stopped.
pause