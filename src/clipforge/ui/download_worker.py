from threading import Event

from PySide6.QtCore import QThread, Signal

from clipforge.adapters.yt_dlp_downloader import (
    DownloadCancelled,
    YtDlpDownloader,
)


class DownloadWorker(QThread):
    progress = Signal(str, dict)
    completed = Signal(str, str)
    failed = Signal(str, str)
    cancelled = Signal(str)

    def __init__(self, project_id: str, url: str, output_directory: str, quality: str):
        super().__init__()
        self.project_id = project_id
        self.url = url
        self.output_directory = output_directory
        self.quality = quality
        self.cancel_event = Event()

    def cancel(self):
        self.cancel_event.set()

    def run(self):
        try:
            downloader = YtDlpDownloader()
            path = downloader.download(
                self.url,
                self.output_directory,
                quality=self.quality,
                progress_callback=lambda data: self.progress.emit(self.project_id, data),
                cancel_event=self.cancel_event,
            )
            self.completed.emit(self.project_id, str(path))
        except DownloadCancelled:
            self.cancelled.emit(self.project_id)
        except Exception as exc:
            self.failed.emit(self.project_id, str(exc))
