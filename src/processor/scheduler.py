"""
Agendador — Execução automática do pipeline
Suporta APScheduler (local/VPS) e Render Cron Jobs (cloud gratuito)
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from config import Config
import pytz


def create_scheduler() -> BackgroundScheduler:
    """Cria e configura o scheduler para execução às 06:50 (São Paulo)."""
    tz = pytz.timezone(Config.SCHEDULER_TIMEZONE)
    scheduler = BackgroundScheduler(timezone=tz)

    scheduler.add_job(
        func=_scheduled_run,
        trigger=CronTrigger(
            hour=Config.BRIEFING_HOUR,
            minute=Config.BRIEFING_MINUTE,
            timezone=tz,
        ),
        id="daily_briefing",
        name="European Morning Brief — Geração Diária",
        replace_existing=True,
        misfire_grace_time=3600,  # Tolera até 1h de atraso
    )

    # Resumo semanal — toda domingo às 07:00
    scheduler.add_job(
        func=_weekly_summary_run,
        trigger=CronTrigger(
            day_of_week="sun",
            hour=7,
            minute=0,
            timezone=tz,
        ),
        id="weekly_summary",
        name="European Morning Brief — Resumo Semanal",
        replace_existing=True,
    )

    return scheduler


def _scheduled_run():
    """Função executada pelo scheduler."""
    print("⏰ Scheduler: iniciando pipeline diário...")
    try:
        from src.processor.pipeline import run_pipeline
        result = run_pipeline()
        print(f"⏰ Scheduler: pipeline concluído — {result.get('status')}")
    except Exception as e:
        print(f"❌ Scheduler: erro no pipeline — {e}")


def _weekly_summary_run():
    """Gera o resumo semanal todo domingo."""
    print("⏰ Scheduler: gerando resumo semanal...")
    try:
        from src.processor.weekly import generate_weekly_summary
        generate_weekly_summary()
    except Exception as e:
        print(f"❌ Scheduler: erro no resumo semanal — {e}")
