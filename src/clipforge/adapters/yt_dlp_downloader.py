import os
import sys
from threading import Event
from pathlib import Path
from typing import Callable

import imageio_ffmpeg
from yt_dlp import YoutubeDL


def _configure_bundled_tools() -> str:
    """Make packaged Deno discoverable and return the bundled FFmpeg path."""
    if getattr(sys, "frozen", False):
        app_dir = Path(sys.executable).resolve().parent
    else:
        app_dir = Path(__file__).resolve().parents[3]

    deno_candidates = (
        app_dir / "deno.exe",
        app_dir / "_internal" / "deno.exe",
        app_dir / "tools" / "deno.exe",
    )
    for deno_path in deno_candidates:
        if deno_path.is_file():
            os.environ["PATH"] = str(deno_path.parent) + os.pathsep + os.environ.get("PATH", "")
            break

    return imageio_ffmpeg.get_ffmpeg_exe()


class DownloadCancelled(Exception):
    """Raised when the user requests cancellation of a download."""


class YtDlpDownloader:
    """Download one supported public video with yt-dlp.

    The caller supplies a progress callback and a threading.Event used for
    cooperative cancellation. This adapter does not bypass DRM, paywalls,
    authentication, or platform access controls.
    """

    def download(
        self,
        url: str,
        output_directory: str | Path,
        quality: str = "best",
        progress_callback: Callable[[dict], None] | None = None,
        cancel_event: Event | None = None,
    ) -> Path:
        output_dir = Path(output_directory)
        output_dir.mkdir(parents=True, exist_ok=True)
        cancel_event = cancel_event or Event()

        formats = {
            "best": "bestvideo+bestaudio/best",
            "1080p": "bestvideo[height<=1080]+bestaudio/best[height<=1080]",
            "720p": "bestvideo[height<=720]+bestaudio/best[height<=720]",
        }
        if quality not in formats:
            raise ValueError(f"Unsupported quality preset: {quality}")

        def report(data: dict):
            if cancel_event.is_set():
                raise DownloadCancelled("Download cancelled by user.")
            if progress_callback:
                progress_callback(data)

        def progress_hook(data: dict):
            state = data.get("status", "downloading")
            if state == "downloading":
                total = data.get("total_bytes") or data.get("total_bytes_estimate")
                downloaded = data.get("downloaded_bytes", 0)
                percent = (downloaded / total * 100) if total else None
                report({
                    "status": "downloading",
                    "percent": percent,
                    "downloaded_bytes": downloaded,
                    "total_bytes": total,
                    "speed": data.get("speed"),
                    "eta": data.get("eta"),
                    "filename": data.get("filename"),
                })
            elif state == "finished":
                report({"status": "processing", "percent": 100})

        def postprocessor_hook(data: dict):
            if cancel_event.is_set():
                raise DownloadCancelled("Download cancelled by user.")
            if progress_callback:
                progress_callback({
                    "status": "processing",
                    "percent": 100,
                    "postprocessor": data.get("postprocessor"),
                })

        ffmpeg_executable = _configure_bundled_tools()
        options = {
            "format": formats[quality],
            "ffmpeg_location": ffmpeg_executable,
            "js_runtimes": {"deno": {}},
            "outtmpl": str(output_dir / "%(title).150B [%(id)s].%(ext)s"),
            "noplaylist": True,
            "merge_output_format": "mp4",
            "progress_hooks": [progress_hook],
            "postprocessor_hooks": [postprocessor_hook],
            "quiet": True,
            "no_warnings": True,
            "continuedl": True,
            "overwrites": False,
            "windowsfilenames": True,
            "socket_timeout": 15,
        }

        if cancel_event.is_set():
            raise DownloadCancelled("Download cancelled by user.")

        with YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=True)
            if cancel_event.is_set():
                raise DownloadCancelled("Download cancelled by user.")

            filepath = info.get("filepath")
            candidate = Path(filepath) if filepath else Path(ydl.prepare_filename(info))

            if candidate.exists():
                return candidate

            # yt-dlp may change the extension after FFmpeg merges streams.
            mp4_candidate = candidate.with_suffix(".mp4")
            if mp4_candidate.exists():
                return mp4_candidate

            video_id = str(info.get("id", ""))
            matches = [item for item in output_dir.iterdir() if video_id and video_id in item.name]
            if matches:
                return max(matches, key=lambda item: item.stat().st_mtime)

            raise FileNotFoundError(
                "yt-dlp finished but the final media file could not be located."
            )
