"""
Resumo Semanal — Gerado automaticamente todo domingo
"""

import json
from datetime import datetime, timedelta
from openai import OpenAI
from src.database.db import get_briefing_history, save_briefing
from config import Config


def generate_weekly_summary():
    """Gera um resumo consolidado da semana europeia."""
    client = OpenAI(api_key=Config.OPENAI_API_KEY)

    # Busca briefings da última semana
    history = get_briefing_history(7)
    if not history:
        print("⚠️  Nenhum briefing disponível para resumo semanal.")
        return

    # Coleta os markdowns
    from src.database.db import get_briefing_by_id
    contents = []
    for b in history:
        full = get_briefing_by_id(b["id"])
        if full and full.get("content_markdown"):
            contents.append(f"--- {b['date']} ---\n{full['content_markdown'][:2000]}")

    if not contents:
        return

    combined = "\n\n".join(contents)
    today = datetime.now()
    week_start = (today - timedelta(days=6)).strftime("%d/%m")
    week_end = today.strftime("%d/%m/%Y")

    prompt = f"""Com base nos briefings diários da semana de {week_start} a {week_end}, produza um resumo semanal da União Europeia.

BRIEFINGS DA SEMANA:
{combined}

Estruture o resumo em JSON com:
{{
  "date_label": "Semana de {week_start} a {week_end}",
  "reading_time": 6,
  "news": [
    {{
      "rank": 1,
      "title": "Tema mais importante da semana",
      "summary": "Síntese dos acontecimentos relacionados ao longo da semana",
      "why_it_matters": "Por que este tema dominou a agenda europeia",
      "who_is_affected": ["ator1", "ator2"],
      "context": "Contexto e evolução ao longo da semana",
      "what_to_watch": "O que esperar na próxima semana",
      "source": "Múltiplas fontes",
      "url": ""
    }}
  ],
  "overview": {{
    "general_trend": "Tendência geral da semana",
    "dominant_themes": ["tema1", "tema2"],
    "risks": "Principais riscos identificados na semana",
    "opportunities": "Oportunidades ou desenvolvimentos positivos",
    "watch_next_days": "O que acompanhar na próxima semana"
  }},
  "topics": ["política", "economia"]
}}

Responda APENAS com o JSON."""

    response = client.chat.completions.create(
        model=Config.OPENAI_MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=3000,
    )

    import re
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    data = json.loads(raw)

    from src.ai.openai_processor import briefing_to_html, briefing_to_markdown
    week_date = f"semana-{today.strftime('%Y-W%U')}"
    content_html = briefing_to_html(data, week_date)
    content_markdown = briefing_to_markdown(data, week_date)

    save_briefing(
        date=week_date,
        title=f"Resumo Semanal — {data.get('date_label', week_date)}",
        content_html=content_html,
        content_markdown=content_markdown,
        news_count=len(data.get("news", [])),
        reading_time=data.get("reading_time", 6),
        sources=["Resumo Semanal"],
        topics=data.get("topics", []),
    )

    print(f"✅ Resumo semanal gerado: {week_date}")
