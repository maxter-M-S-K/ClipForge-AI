import time
from clipforge.core.job_queue import JobQueue
from clipforge.core.models import JobStatus


def wait_for(queue, job_id, expected):
    for _ in range(150):
        job = queue.get_job(job_id)
        if job and job.status == expected:
            return job
        time.sleep(0.02)
    return queue.get_job(job_id)


def test_job_completes():
    queue = JobQueue(max_workers=2)
    try:
        job_id = queue.submit("addition", lambda: 15)
        job = wait_for(queue, job_id, JobStatus.COMPLETED)
        assert job.status == JobStatus.COMPLETED
        assert job.result == 15
    finally:
        queue.shutdown()


def test_job_failure():
    def fail():
        raise RuntimeError("Test error")
    queue = JobQueue()
    try:
        job_id = queue.submit("failure", fail)
        job = wait_for(queue, job_id, JobStatus.FAILED)
        assert job.status == JobStatus.FAILED
        assert "Test error" in job.error
    finally:
        queue.shutdown()
