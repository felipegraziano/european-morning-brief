"""
Configuração do European Morning Brief
"""

import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # Flask
    SECRET_KEY = os.environ.get("SECRET_KEY", "european-morning-brief-secret-2024")
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"

    # OpenAI
    OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.environ.get("OPENAI_MODEL", "gpt-4o")

    # Database
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "instance/briefings.db")

    # Scheduler
    SCHEDULER_TIMEZONE = "America/Sao_Paulo"
    BRIEFING_HOUR = int(os.environ.get("BRIEFING_HOUR", "6"))
    BRIEFING_MINUTE = int(os.environ.get("BRIEFING_MINUTE", "50"))

    # Email (opcional)
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", "587"))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_FROM = os.environ.get("MAIL_FROM", "")
    MAIL_RECIPIENTS = os.environ.get("MAIL_RECIPIENTS", "").split(",")
    MAIL_ENABLED = os.environ.get("MAIL_ENABLED", "false").lower() == "true"

    # RSS Feeds — Fontes Oficiais da UE
    RSS_FEEDS = {
        "European Commission": {
            "url": "https://ec.europa.eu/commission/presscorner/api/rss",
            "backup": "https://ec.europa.eu/news/rss.xml",
        },
        "European Parliament": {
            "url": "https://www.europarl.europa.eu/rss/doc/top-stories/en.xml",
            "backup": "https://www.europarl.europa.eu/news/en/press-room/rss",
        },
        "Council of the EU": {
            "url": "https://www.consilium.europa.eu/pt/feeds/press-releases/",
            "backup": "https://www.consilium.europa.eu/en/feeds/press-releases/",
        },
        "European Central Bank": {
            "url": "https://www.ecb.europa.eu/rss/press.html",
            "backup": "https://www.ecb.europa.eu/press/pr/activities/mopo/html/index.en.html",
        },
    }

    # Fontes futuras (preparadas mas não ativas)
    RSS_FEEDS_FUTURE = {
        "NATO": {"url": "https://www.nato.int/cps/en/natolive/news.htm"},
        "Eurostat": {"url": "https://ec.europa.eu/eurostat/en/news/whats-new"},
        "European Court of Justice": {"url": "https://curia.europa.eu/jcms/jcms/j_6/"},
        "European Investment Bank": {"url": "https://www.eib.org/en/press/news/index.htm"},
    }
