from kancha.scheduler.scheduler import SchedulerService


def test_add_interval_job_registers_job():
    scheduler = SchedulerService()
    scheduler.add_interval_job(lambda: None, minutes=15, job_id="test-job")

    assert "test-job" in scheduler.list_job_ids()


def test_add_daily_job_registers_job():
    scheduler = SchedulerService()
    scheduler.add_daily_job(lambda: None, hour=8, minute=0, job_id="daily-job")

    assert "daily-job" in scheduler.list_job_ids()
