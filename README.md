# ClipForge AI

Desktop application for creating short-form video clips from longer videos.

## Current implementation

- PySide6 desktop interface
- Project creation and JSON persistence
- Supported-platform URL recognition
- Background video downloads using yt-dlp
- Up to two simultaneous downloads in the UI; additional requests wait in a queue
- Download progress, cooperative cancellation, and per-project source storage
- Initial automated tests
- Windows installer definition (Inno Setup) and automated Windows installer workflow

## Not yet implemented

- Caption discovery and subtitle extraction
- TinyASR timestamped transcription
- Qwen GGUF analysis through llama.cpp
- Clip review/timeline editor
- FFmpeg clip rendering, reframing, subtitles and face tracking
- In-app updater and code signing

The application must not represent unimplemented engines as operational.

## For ordinary Windows users

The intended distribution is **ClipForgeAI_Setup.exe**. The installer creates a Start-menu shortcut and, by default, a desktop shortcut. It installs the application separately from the user's projects; uninstalling the application does not intentionally remove project folders or settings.

Download the installer from the repository's **Actions** workflow artifact (manual builds) or from **Releases** (tagged versions). Do not download the source-code ZIP if you only want to use the program.

The installer is not yet code-signed. Windows SmartScreen may therefore show an unknown-publisher warning until a trusted code-signing certificate is configured.

## For developers building the installer

The build machine needs Python 3.11, Inno Setup 6, and a portable Deno executable at tools/deno.exe. Run build_windows.bat. Python, PyInstaller and Inno Setup are build-time requirements only; they are not intended as end-user setup steps.

The packaged app includes Deno. FFmpeg is supplied by the imageio-ffmpeg Python package and collected into the application bundle. The installer is currently built for 64-bit Windows.

## Download workflow

1. Create a project with a supported video URL.
2. Select the project in the project list.
3. Choose a quality preset and click **Download source**.
4. The source file is stored in that project's source folder.

The UI allows two simultaneous downloads. Additional downloads are queued. Cancellation is cooperative; a running network request may take a short time to stop.

## Legal and platform note

Only process media you are authorized to access and use. Platform availability and download permissions vary. The application does not bypass DRM, paywalls, authentication, or access controls.
