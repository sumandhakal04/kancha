from apscheduler.schedulers.background import BackgroundScheduler


class SchedulerService:
    def __init__(self):
        self._scheduler = BackgroundScheduler()

    def add_interval_job(self, func, minutes: int, job_id: str) -> None:
        self._scheduler.add_job(func, "interval", minutes=minutes, id=job_id)

    def add_daily_job(self, func, hour: int, minute: int, job_id: str) -> None:
        self._scheduler.add_job(func, "cron", hour=hour, minute=minute, id=job_id)

    def list_job_ids(self) -> list[str]:
        return [job.id for job in self._scheduler.get_jobs()]

    def start(self) -> None:
        self._scheduler.start()

    def shutdown(self) -> None:
        self._scheduler.shutdown()
