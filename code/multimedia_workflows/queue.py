"""Idempotent job queue (Chapter 18). In-memory core; the production
implementation persists the same records to SQLite. A job is identified
by an idempotency key: submitting the same key twice returns the
original record instead of creating a duplicate run.
"""
from dataclasses import dataclass, field
from enum import Enum


class JobState(Enum):
    QUEUED = "queued"
    RUNNING = "running"
    DONE = "done"
    FAILED = "failed"


@dataclass
class Job:
    key: str
    payload: dict
    state: JobState = JobState.QUEUED
    attempts: int = 0
    max_attempts: int = 3


class Queue:
    def __init__(self) -> None:
        self._jobs: dict[str, Job] = {}

    def submit(self, key: str, payload: dict, max_attempts: int = 3) -> Job:
        if key in self._jobs:
            return self._jobs[key]
        job = Job(key=key, payload=dict(payload), max_attempts=max_attempts)
        self._jobs[key] = job
        return job

    def next_job(self) -> Job | None:
        for job in self._jobs.values():
            if job.state == JobState.QUEUED:
                job.state = JobState.RUNNING
                job.attempts += 1
                return job
        return None

    def finish(self, job: Job, ok: bool) -> None:
        if ok:
            job.state = JobState.DONE
        elif job.attempts >= job.max_attempts:
            job.state = JobState.FAILED
        else:
            job.state = JobState.QUEUED
