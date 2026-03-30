"""In-memory job storage for background processing."""

import time
import uuid
from typing import Optional


class Clip:
    """A generated clip for one segment."""

    def __init__(self, clip_id: str, segment_id: int, text: str, start: float, end: float):
        self.clip_id = clip_id
        self.segment_id = segment_id
        self.text = text
        self.start = start
        self.end = end
        self.image_path: Optional[str] = None
        self.video_path: Optional[str] = None

    def to_dict(self, base_url: str = "") -> dict:
        result = {
            "clip_id": self.clip_id,
            "segment_id": self.segment_id,
            "text": self.text,
            "start": self.start,
            "end": self.end,
            "image_url": None,
            "video_url": None,
        }
        if self.image_path:
            result["image_url"] = f"{base_url}{self.image_path}" if base_url else self.image_path
        if self.video_path:
            result["video_url"] = f"{base_url}{self.video_path}" if base_url else self.video_path
        return result


class SegmentData:
    """Transcription segment with keywords."""

    def __init__(self, id: int, start: float, end: float, text: str):
        self.id = id
        self.start = start
        self.end = end
        self.text = text
        self.keywords: list[str] = []
        self.emoji: str = ""
        self.enabled: bool = True

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "start": self.start,
            "end": self.end,
            "text": self.text,
            "keywords": self.keywords,
            "emoji": self.emoji,
            "enabled": self.enabled,
        }


class Job:
    """Represents a processing job."""

    def __init__(self, filename: str):
        self.job_id: str = str(uuid.uuid4())
        self.filename: str = filename
        self.status: str = "uploaded"
        self.current_step: str = "waiting"
        self.progress: float = 0.0
        self.error: Optional[str] = None
        self.created_at: float = time.time()

        # Video metadata
        self.metadata: Optional[dict] = None

        # Transcription results
        self.segments: list[SegmentData] = []
        self.detected_language: str = "ko"

        # Generation results
        self.clips: list[Clip] = []

    def update_status(self, status: str, step: str, progress: float):
        self.status = status
        self.current_step = step
        self.progress = progress

    def fail(self, error: str):
        self.status = "failed"
        self.error = error

    def to_status_dict(self) -> dict:
        return {
            "job_id": self.job_id,
            "filename": self.filename,
            "status": self.status,
            "progress": self.progress,
            "current_step": self.current_step,
            "error": self.error,
            "created_at": self.created_at,
            "metadata": self.metadata,
        }


# ── In-memory store ──

_jobs: dict[str, Job] = {}


def create_job(filename: str) -> Job:
    job = Job(filename)
    _jobs[job.job_id] = job
    return job


def get_job(job_id: str) -> Optional[Job]:
    return _jobs.get(job_id)


def delete_job(job_id: str) -> bool:
    if job_id in _jobs:
        del _jobs[job_id]
        return True
    return False


def list_jobs() -> list[Job]:
    return list(_jobs.values())
