from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
import uuid


class JobStatus(str, Enum):
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


@dataclass
class TranscriptSegment:
    start: float
    end: float
    text: str
    speaker: Optional[str] = None

    def __post_init__(self):
        if self.start < 0 or self.end <= self.start:
            raise ValueError("Invalid transcript segment timing.")
        if not self.text.strip():
            raise ValueError("Transcript text cannot be empty.")


@dataclass
class ClipSuggestion:
    start: float
    end: float
    title: str
    reason: str = ""
    aspect_ratio: str = "9:16"
    selected: bool = True
    id: str = field(default_factory=lambda: str(uuid.uuid4()))

    def __post_init__(self):
        duration = self.end - self.start
        if self.start < 0 or not 30 <= duration <= 120:
            raise ValueError("Suggested clips must be 30-120 seconds.")
        if not self.title.strip():
            raise ValueError("Clip title cannot be empty.")

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class VideoProject:
    id: str
    name: str
    source_url: str
    directory: str
    created_at: str
    status: str = "created"
    transcript: list = field(default_factory=list)
    clips: list = field(default_factory=list)
    settings: dict = field(default_factory=dict)

    @classmethod
    def create(cls, name: str, source_url: str, directory: str):
        return cls(
            id=str(uuid.uuid4()),
            name=name,
            source_url=source_url,
            directory=directory,
            created_at=datetime.now(timezone.utc).isoformat(),
        )

    def to_dict(self) -> dict:
        return asdict(self)
