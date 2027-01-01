from concurrent.futures import ThreadPoolExecutor, Future
from dataclasses import dataclass, field
from threading import Lock
from typing import Callable, Any
import uuid

from clipforge.core.models import JobStatus


@dataclass
class Job:
    id: str
    name: str
    function: Callable
    args: tuple = ()
    kwargs: dict = field(default_factory=dict)
    status: JobStatus = JobStatus.QUEUED
    result: Any = None
    error: str | None = None
    future: Future | None = None


class JobQueue:
    def __init__(self, max_workers: int = 2):
        if max_workers < 1:
            raise ValueError("max_workers must be at least 1.")
        self.max_workers = max_workers
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.jobs: dict[str, Job] = {}
        self.lock = Lock()
        self.closed = False

    def submit(self, name: str, function: Callable, *args, **kwargs) -> str:
        with self.lock:
            if self.closed:
                raise RuntimeError("Job queue is closed.")
            job = Job(str(uuid.uuid4()), name, function, args, kwargs)
            self.jobs[job.id] = job
            self._start_queued_jobs()
            return job.id

    def _start_queued_jobs(self):
        running = sum(j.status == JobStatus.RUNNING for j in self.jobs.values())
        available = self.max_workers - running
        queued = [j for j in self.jobs.values() if j.status == JobStatus.QUEUED]
        for job in queued[:max(0, available)]:
            job.status = JobStatus.RUNNING
            job.future = self.executor.submit(self._execute, job.id)

    def _execute(self, job_id: str):
        with self.lock:
            job = self.jobs[job_id]
        try:
            result = job.function(*job.args, **job.kwargs)
            with self.lock:
                if job.status != JobStatus.CANCELLED:
                    job.result = result
                    job.status = JobStatus.COMPLETED
        except Exception as exc:
            with self.lock:
                job.error = str(exc)
                job.status = JobStatus.FAILED
        finally:
            with self.lock:
                self._start_queued_jobs()

    def cancel(self, job_id: str) -> bool:
        with self.lock:
            job = self.jobs.get(job_id)
            if job is None:
                return False
            if job.status == JobStatus.QUEUED:
                job.status = JobStatus.CANCELLED
                self._start_queued_jobs()
                return True
            if job.status == JobStatus.RUNNING and job.future and job.future.cancel():
                job.status = JobStatus.CANCELLED
                self._start_queued_jobs()
                return True
            return False

    def get_job(self, job_id: str) -> Job | None:
        with self.lock:
            return self.jobs.get(job_id)

    def get_all_jobs(self) -> list[Job]:
        with self.lock:
            return list(self.jobs.values())

    def shutdown(self, wait: bool = True):
        with self.lock:
            self.closed = True
        self.executor.shutdown(wait=wait, cancel_futures=True)
