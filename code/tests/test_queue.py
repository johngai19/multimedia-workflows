from multimedia_workflows.queue import JobState, Queue


def test_idempotent_submit():
    queue = Queue()
    first = queue.submit("job-1", {"prompt": "a teahouse at dusk"})
    second = queue.submit("job-1", {"prompt": "different"})
    assert first is second
    assert first.payload["prompt"] == "a teahouse at dusk"


def test_retry_then_fail():
    queue = Queue()
    job = queue.submit("job-2", {}, max_attempts=2)
    taken = queue.next_job()
    assert taken is job
    queue.finish(job, ok=False)
    assert job.state == JobState.QUEUED
    queue.next_job()
    queue.finish(job, ok=False)
    assert job.state == JobState.FAILED
