from abc import ABC, abstractmethod
from pathlib import Path
from clipforge.core.models import TranscriptSegment, ClipSuggestion


class VideoDownloader(ABC):
    @abstractmethod
    def download(self, url: str, output_directory: Path, quality: str = "best") -> Path:
        raise NotImplementedError


class SpeechRecognizer(ABC):
    @abstractmethod
    def transcribe(self, video_path: Path) -> list[TranscriptSegment]:
        raise NotImplementedError


class ClipAnalyzer(ABC):
    @abstractmethod
    def analyze(self, transcript: list[TranscriptSegment]) -> list[ClipSuggestion]:
        raise NotImplementedError


class VideoRenderer(ABC):
    @abstractmethod
    def render(self, video_path: Path, clip: ClipSuggestion, output_path: Path, settings: dict) -> Path:
        raise NotImplementedError
