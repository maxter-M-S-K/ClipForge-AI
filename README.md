# ClipForge AI

Desktop application for creating short-form video clips from longer videos.

## Current status

This repository currently contains the foundational MVP:
- PySide6 desktop interface
- Project creation and JSON persistence
- Supported-platform URL recognition
- Two-worker background job queue
- Initial automated tests

Not yet implemented: downloading, subtitle extraction, TinyASR, Qwen/llama.cpp analysis, clip review UI, FFmpeg rendering, face tracking, installer and updater. The UI must not represent these engines as operational until their integrations are implemented and tested.

## Requirements
- Windows 10/11
- Python 3.11+

## Setup (PowerShell)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest -v
python -m clipforge.app
```

## Build
Run `build_windows.bat`. The current PyInstaller output is an application bundle, not yet a full installer.

## Project structure
See `src/clipforge` for application code and `tests` for automated tests.

## Legal and platform note
Only process media you are authorized to access and use. Platform availability, captions, and download permissions vary. The application must not bypass DRM, paywalls, or access controls.
