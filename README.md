# ClipForge AI

Desktop application for creating short-form video clips from longer videos.

## Implemented
- PySide6 desktop interface
- Project creation and JSON persistence
- Supported-platform URL recognition
- Background video downloads using yt-dlp
- Up to two simultaneous downloads in the UI; additional requests wait in a queue
- Download progress, cooperative cancellation, and per-project source storage
- Initial automated tests

## Not yet implemented
- Caption discovery and subtitle extraction
- TinyASR timestamped transcription
- Qwen GGUF analysis through llama.cpp
- Clip review/timeline editor
- FFmpeg clip rendering, reframing, subtitles and face tracking
- Installer and updater

The application must not represent unimplemented engines as operational.

## Requirements
- Windows 10/11
- Python 3.11+ (newer versions may work if all dependencies provide compatible wheels)

## Setup (PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m pytest -v
python -m clipforge.app
```

## Download workflow
1. Create a project with a supported video URL.
2. Select the project in the project list.
3. Choose a quality preset and click **Download source**.
4. The source file is stored in that project's `source` folder.

The UI allows two simultaneous downloads. Additional downloads are queued. Cancellation is cooperative; a running network request may take a short time to stop.

## Build
Run `build_windows.bat`. The current PyInstaller output is an application bundle, not yet a full installer. FFmpeg must be available to yt-dlp for merging separate audio/video streams; install FFmpeg and add it to PATH if needed. For YouTube JavaScript challenges, install Deno and make sure `deno --version` works in the same Windows account; the Python downloader explicitly enables the Deno runtime.

## Legal and platform note
Only process media you are authorized to access and use. Platform availability and download permissions vary. The application does not bypass DRM, paywalls, authentication, or access controls.
