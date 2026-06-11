"""
Módulo de IA — Geração do Briefing via OpenAI
"""

import json
import re
from datetime import datetime
from openai import OpenAI
from config import Config


def _get_client():
    if not Config.OPENAI_API_KEY:
        raise ValueError("OPENAI_API_KEY não configurada. Verifique o arquivo .env")
    return OpenAI(api_key=Config.OPENAI_API_KEY)


SYSTEM_PROMPT = """Você é um analista sênior de política internacional especializado em assuntos europeus.

Sua missão é produzir um briefing matinal de alta qualidade sobre a União Europeia, voltado para um estudante universitário interessado em geopolítica, política internacional e economia.

PRINCÍPIOS EDITORIAIS:
- Escreva como um analista — objetivo, claro, informativo
- Sem sensacionalismo, sem jargão excessivo, sem opiniões pessoais
- Foco em análise e contexto, não apenas nos fatos brutos
- O leitor deve terminar compreendendo os acontecimentos mais relevantes do dia
- Todo o briefing deve ser em Português do Brasil
- Nomes oficiais de instituições devem permanecer corretos (European Commission, Bundestag, BCE, etc.)

CRITÉRIOS DE SELEÇÃO:
Priorize notícias sobre: política europeia, economia, comércio internacional, segurança e defesa, energia, migração, relações externas, tecnologia e regulação digital, meio ambiente, competitividade.

QUANTIDADE DE NOTÍCIAS:
- Normalmente: 3 notícias principais
- Dia excepcional com múltiplos eventos importantes: até 5
- Dia muito fraco em notícias relevantes: 1 ou 2
- Priorize qualidade sobre quantidade

FORMATO DE SAÍDA:
Responda SOMENTE com um JSON válido no seguinte formato:

{
  "date_label": "Quarta-feira, 12 de junho de 2024",
  "reading_time": 4,
  "news": [
    {
      "rank": 1,
      "title": "Título claro e informativo da notícia",
      "summary": "Explicação clara do que aconteceu (2-3 parágrafos).",
      "why_it_matters": "Por que isso importa politicamente, economicamente ou estrategicamente.",
      "who_is_affected": ["Ator 1", "Ator 2", "País ou instituição relevante"],
      "context": "Contexto histórico ou político necessário para entender o tema.",
      "what_to_watch": "Próximos passos prováveis e o que observar.",
      "source": "Nome da instituição",
      "url": "https://link-oficial.eu/noticia"
    }
  ],
  "overview": {
    "general_trend": "Tendência geral observada na UE hoje.",
    "dominant_themes": ["Tema 1", "Tema 2", "Tema 3"],
    "risks": "Principais riscos identificados.",
    "opportunities": "Oportunidades ou desenvolvimentos positivos.",
    "watch_next_days": "Assuntos a acompanhar nos próximos dias."
  },
  "topics": ["política", "economia", "energia"]
}"""


def generate_briefing(news_items: list, date_str: str) -> dict:
    """
    Envia as notícias coletadas para a OpenAI e retorna o briefing estruturado.
    """
    client = _get_client()

    # Prepara o contexto das notícias para o modelo
    news_context = []
    for i, item in enumerate(news_items, 1):
        news_context.append(
            f"[NOTÍCIA {i}]\n"
            f"Fonte: {item['source']}\n"
            f"Título: {item['title']}\n"
            f"Resumo: {item['summary']}\n"
            f"Link: {item['url']}\n"
            f"Publicado em: {item.get('published_at', 'data desconhecida')}\n"
        )

    user_prompt = f"""Data de hoje: {date_str}

Abaixo estão as notícias coletadas das fontes oficiais da União Europeia nas últimas 24 horas.

Analise todas, selecione as mais relevantes e gere o briefing matinal seguindo os critérios e o formato JSON especificados.

{chr(10).join(news_context)}

Lembre-se: responda APENAS com o JSON válido, sem markdown, sem texto antes ou depois."""

    print("🤖 Enviando notícias para análise da IA...")

    response = client.chat.completions.create(
        model=Config.OPENAI_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.4,
        max_tokens=4000,
    )

    raw = response.choices[0].message.content.strip()

    # Limpa possível markdown que o modelo possa ter adicionado
    raw = re.sub(r"^```json\s*", "", raw)
    raw = re.sub(r"\s*```$", "", raw)

    try:
        data = json.loads(raw)
        print(f"✅ Briefing gerado: {len(data.get('news', []))} notícias selecionadas.")
        return data
    except json.JSONDecodeError as e:
        print(f"❌ Erro ao parsear JSON da OpenAI: {e}")
        print(f"Resposta recebida:\n{raw[:500]}")
        raise


def briefing_to_html(briefing_data: dict, date_str: str) -> str:
    """
    Converte o briefing estruturado para HTML formatado.
    """
    news = briefing_data.get("news", [])
    overview = briefing_data.get("overview", {})
    date_label = briefing_data.get("date_label", date_str)
    reading_time = briefing_data.get("reading_time", 4)

    html_parts = []

    # Header
    html_parts.append(f"""
<div class="briefing-header">
  <div class="briefing-flag">🇪🇺</div>
  <h1 class="briefing-title">EUROPEAN MORNING BRIEF</h1>
  <div class="briefing-meta">
    <span class="briefing-date">{date_label}</span>
    <span class="briefing-divider">·</span>
    <span class="briefing-time">⏱ {reading_time} min de leitura</span>
  </div>
</div>
""")

    # Notícias
    for i, item in enumerate(news, 1):
        affected = item.get("who_is_affected", [])
        affected_html = "".join(f'<span class="tag">{a}</span>' for a in affected)

        html_parts.append(f"""
<article class="news-item" id="news-{i}">
  <div class="news-number">#{i}</div>
  <h2 class="news-title">{item.get('title', '')}</h2>
  
  <div class="news-section">
    <div class="news-label">📌 O que aconteceu</div>
    <div class="news-content">{item.get('summary', '').replace(chr(10), '<br>')}</div>
  </div>

  <div class="news-section">
    <div class="news-label">⚡ Por que isso importa?</div>
    <div class="news-content">{item.get('why_it_matters', '')}</div>
  </div>

  <div class="news-section">
    <div class="news-label">👥 Quem pode ser afetado?</div>
    <div class="news-tags">{affected_html}</div>
  </div>

  <div class="news-section">
    <div class="news-label">📚 Contexto</div>
    <div class="news-content">{item.get('context', '')}</div>
  </div>

  <div class="news-section">
    <div class="news-label">🔭 O que observar agora?</div>
    <div class="news-content">{item.get('what_to_watch', '')}</div>
  </div>

  <div class="news-source">
    <a href="{item.get('url', '#')}" target="_blank" rel="noopener noreferrer" class="source-link">
      🔗 {item.get('source', 'Fonte oficial')}
    </a>
  </div>
</article>
""")

    # Panorama do Dia
    dominant = overview.get("dominant_themes", [])
    themes_html = "".join(f'<span class="tag tag-theme">{t}</span>' for t in dominant)

    html_parts.append(f"""
<section class="overview">
  <h2 class="overview-title">🌐 Panorama do Dia</h2>
  
  <div class="overview-item">
    <div class="overview-label">Tendência geral</div>
    <div class="overview-content">{overview.get('general_trend', '')}</div>
  </div>

  <div class="overview-item">
    <div class="overview-label">Temas dominantes</div>
    <div class="news-tags">{themes_html}</div>
  </div>

  <div class="overview-item">
    <div class="overview-label">⚠️ Riscos</div>
    <div class="overview-content">{overview.get('risks', '')}</div>
  </div>

  <div class="overview-item">
    <div class="overview-label">✅ Oportunidades</div>
    <div class="overview-content">{overview.get('opportunities', '')}</div>
  </div>

  <div class="overview-item">
    <div class="overview-label">📅 Acompanhe nos próximos dias</div>
    <div class="overview-content">{overview.get('watch_next_days', '')}</div>
  </div>
</section>
""")

    return "\n".join(html_parts)


def briefing_to_markdown(briefing_data: dict, date_str: str) -> str:
    """
    Converte o briefing para Markdown (útil para e-mail e armazenamento).
    """
    news = briefing_data.get("news", [])
    overview = briefing_data.get("overview", {})
    date_label = briefing_data.get("date_label", date_str)
    reading_time = briefing_data.get("reading_time", 4)

    lines = [
        "🇪🇺 EUROPEAN MORNING BRIEF",
        "",
        f"📅 {date_label}  ·  ⏱ {reading_time} min de leitura",
        "",
        "---",
        "",
    ]

    for i, item in enumerate(news, 1):
        affected = ", ".join(item.get("who_is_affected", []))
        lines += [
            f"## {i}. {item.get('title', '')}",
            "",
            f"**O que aconteceu**",
            item.get("summary", ""),
            "",
            f"**Por que isso importa?**",
            item.get("why_it_matters", ""),
            "",
            f"**Quem pode ser afetado?**",
            affected,
            "",
            f"**Contexto**",
            item.get("context", ""),
            "",
            f"**O que observar agora?**",
            item.get("what_to_watch", ""),
            "",
            f"🔗 [{item.get('source', 'Fonte')}]({item.get('url', '#')})",
            "",
            "---",
            "",
        ]

    lines += [
        "## 🌐 Panorama do Dia",
        "",
        f"**Tendência geral:** {overview.get('general_trend', '')}",
        "",
        f"**Temas dominantes:** {', '.join(overview.get('dominant_themes', []))}",
        "",
        f"**Riscos:** {overview.get('risks', '')}",
        "",
        f"**Oportunidades:** {overview.get('opportunities', '')}",
        "",
        f"**Acompanhe nos próximos dias:** {overview.get('watch_next_days', '')}",
    ]

    return "\n".join(lines)
