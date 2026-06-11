"""
Pipeline Principal — Orquestra coleta, processamento e armazenamento
"""

import traceback
from datetime import datetime

from src.collector.rss_collector import collect_all_news, fallback_mock_news
from src.ai.openai_processor import generate_briefing, briefing_to_html, briefing_to_markdown
from src.database.db import save_briefing, save_news_items, update_topics_stats, get_briefing_by_date
from config import Config


def run_pipeline(use_mock: bool = False, force: bool = False) -> dict:
    """
    Executa o pipeline completo:
    1. Coleta notícias dos RSS feeds
    2. Processa com OpenAI
    3. Salva no banco de dados
    4. Retorna o briefing gerado

    Args:
        use_mock: Se True, usa notícias de exemplo (para testes)
        force: Se True, regenera mesmo que já exista um briefing para hoje
    """
    today = datetime.now().strftime("%Y-%m-%d")
    date_label_pt = _format_date_pt(datetime.now())

    print(f"\n{'='*60}")
    print(f"🇪🇺 EUROPEAN MORNING BRIEF — {today}")
    print(f"{'='*60}\n")

    # Verifica se já foi gerado hoje
    if not force:
        existing = get_briefing_by_date(today)
        if existing:
            print(f"ℹ️  Briefing para {today} já existe. Use force=True para regenerar.")
            return {"status": "already_exists", "date": today, "briefing": existing}

    # Passo 1: Coleta
    if use_mock:
        print("🧪 Modo de teste: usando notícias de exemplo...")
        news_items = fallback_mock_news()
    else:
        news_items = collect_all_news(hours=24)

    if not news_items:
        print("⚠️  Nenhuma notícia coletada. Usando fallback de exemplo...")
        news_items = fallback_mock_news()

    # Passo 2: Processamento com IA
    try:
        briefing_data = generate_briefing(news_items, date_label_pt)
    except Exception as e:
        print(f"❌ Erro na geração do briefing: {e}")
        traceback.print_exc()
        return {"status": "error", "error": str(e)}

    # Passo 3: Conversão para HTML e Markdown
    content_html = briefing_to_html(briefing_data, today)
    content_markdown = briefing_to_markdown(briefing_data, today)

    # Passo 4: Salvar no banco
    news_count = len(briefing_data.get("news", []))
    reading_time = briefing_data.get("reading_time", 4)
    topics = briefing_data.get("topics", [])
    sources = list({item.get("source", "") for item in briefing_data.get("news", [])})
    title = f"European Morning Brief — {briefing_data.get('date_label', today)}"

    briefing_id = save_briefing(
        date=today,
        title=title,
        content_html=content_html,
        content_markdown=content_markdown,
        news_count=news_count,
        reading_time=reading_time,
        sources=sources,
        topics=topics,
    )

    # Marca as notícias usadas
    used_urls = {item.get("url") for item in briefing_data.get("news", [])}
    for item in news_items:
        item["used"] = item.get("url") in used_urls

    save_news_items(briefing_id, news_items)
    update_topics_stats(topics)

    print(f"\n✅ Briefing salvo com ID {briefing_id} ({news_count} notícias, {reading_time} min)")

    # Passo 5: Envio por e-mail (se configurado)
    if Config.MAIL_ENABLED:
        try:
            from src.processor.mailer import send_briefing_email
            send_briefing_email(content_markdown, title, today)
        except Exception as e:
            print(f"⚠️  Erro ao enviar e-mail: {e}")

    return {
        "status": "success",
        "briefing_id": briefing_id,
        "date": today,
        "news_count": news_count,
    }


def _format_date_pt(dt: datetime) -> str:
    """Formata a data em português do Brasil."""
    days = ["Segunda-feira", "Terça-feira", "Quarta-feira",
            "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    months = ["janeiro", "fevereiro", "março", "abril", "maio", "junho",
              "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]

    day_name = days[dt.weekday()]
    month_name = months[dt.month - 1]
    return f"{day_name}, {dt.day} de {month_name} de {dt.year}"
