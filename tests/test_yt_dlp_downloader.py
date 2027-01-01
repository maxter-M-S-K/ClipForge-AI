from threading import Event

import pytest

from clipforge.adapters.yt_dlp_downloader import (
    DownloadCancelled,
    YtDlpDownloader,
)


def test_cancelled_before_download(tmp_path):
    cancel_event = Event()
    cancel_event.set()

    with pytest.raises(DownloadCancelled):
        YtDlpDownloader().download(
            "https://www.youtube.com/watch?v=example",
            tmp_path,
            cancel_event=cancel_event,
        )


def test_unknown_quality_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        YtDlpDownloader().download(
            "https://www.youtube.com/watch?v=example",
            tmp_path,
            quality="4k",
        )
