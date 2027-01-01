@echo off
setlocal
echo ClipForge AI - Windows build

if not exist .venv (
    py -3 -m venv .venv
    if errorlevel 1 exit /b 1
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
python -m pip install -e .
python -m pip install pyinstaller

pyinstaller --noconfirm --clean --windowed --name ClipForgeAI --paths src --collect-all PySide6 --collect-all yt_dlp src\clipforge\app.py

if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo Build completed: dist\ClipForgeAI\ClipForgeAI.exe
pause
