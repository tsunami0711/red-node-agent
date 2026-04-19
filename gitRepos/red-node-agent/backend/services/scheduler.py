import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

logger = logging.getLogger(__name__)

class Scheduler:
    def __init__(self):
        self.scheduler = BackgroundScheduler()

    def start(self):
        # 每天 22:00 执行
        self.scheduler.add_job(
            self._daily_generation,
            CronTrigger(hour=22, minute=0),
            id="daily_generation"
        )
        self.scheduler.start()
        logger.info("Scheduler started - daily generation at 22:00")

    def stop(self):
        self.scheduler.shutdown()

    async def _daily_generation(self):
        # This will trigger the generation process
        # Implementation in later tasks
        logger.info("Daily generation triggered")
