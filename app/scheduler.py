import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import config
from app.price_checker import check_all_alerts

logger = logging.getLogger(__name__)

_scheduler = None


def start_scheduler():
    global _scheduler
    if _scheduler is not None:
        return _scheduler

    _scheduler = BackgroundScheduler()
    _scheduler.add_job(
        check_all_alerts,
        "interval",
        hours=config.CHECK_INTERVAL_HOURS,
        id="check_all_alerts",
    )
    _scheduler.start()
    logger.info("Scheduler started: checking prices every %s hour(s)", config.CHECK_INTERVAL_HOURS)
    return _scheduler
