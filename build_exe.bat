@echo off
title BOMB DDOS v2.5 - Build
cd /d "%~dp0"
py -m pip install --upgrade pyinstaller
if errorlevel 1 (echo Python/pip installation failed.& pause & exit /b 1)
py -m PyInstaller --noconfirm --clean --onefile --windowed --name BOMB-DDOS --hidden-import messenger_client bomb_ddos_wifi.py
if errorlevel 1 (echo Build failed.& pause & exit /b 1)
echo.
echo Build complete: dist\BOMB-DDOS.exe
pause
