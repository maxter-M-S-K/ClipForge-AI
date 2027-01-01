@echo off
setlocal EnableExtensions
cd /d "%~dp0"
echo ClipForge AI - Windows installer build

where py >nul 2>nul
if errorlevel 1 exit /b 1

if not exist .venv\Scripts\python.exe (
    py -3.11 -m venv .venv
    if errorlevel 1 exit /b 1
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
if errorlevel 1 exit /b 1
python -m pip install -e .
if errorlevel 1 exit /b 1
python -m pip install pyinstaller
if errorlevel 1 exit /b 1

where ISCC.exe >nul 2>nul
if errorlevel 1 (
    echo Inno Setup 6 is required to create the user installer.
    exit /b 1
)

if not exist tools\deno.exe (
    echo Missing tools\deno.exe. Provide the portable Deno executable before building.
    exit /b 1
)

if exist build rmdir /s /q build
if exist dist rmdir /s /q dist

python -m PyInstaller --noconfirm --clean --windowed --onedir --name ClipForgeAI --paths src --collect-all PySide6 --collect-all yt_dlp --collect-all imageio_ffmpeg --add-binary "tools\deno.exe;." src\clipforge\app.py
if errorlevel 1 exit /b 1

ISCC.exe installer\ClipForgeAI.iss
if errorlevel 1 exit /b 1

echo Installer created: dist\installer\ClipForgeAI_Setup.exe
exit /b 0
