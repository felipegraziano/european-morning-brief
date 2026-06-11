"""
Módulo de Coleta — RSS Feeds das Instituições da UE
"""

import feedparser
import requests
import hashlib
from datetime import datetime, timedelta
from email.utils import parsedate_to_datetime
from config import Config


HEADERS = {
    "User-Agent": "EuropeanMorningBrief/1.0 (news aggregator for EU institutions; educational use)"
}


def _parse_date(entry) -> str | None:
    """Tenta extrair a data de publicação de um item RSS."""
    for attr in ("published", "updated", "created"):
        val = getattr(entry, attr, None)
        if val:
            try:
                dt = parsedate_to_datetime(val)
                return dt.isoformat()
            except Exception:
                try:
                    return datetime.strptime(val[:19], "%Y-%m-%dT%H:%M:%S").isoformat()
                except Exception:
                    pass
    return None


def _is_recent(date_str: str | None, hours: int = 24) -> bool:
    """Verifica se a notícia foi publicada nas últimas N horas."""
    if not date_str:
        return True  # Se sem data, inclui por precaução
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        # Remove timezone para comparar
        if dt.tzinfo:
            dt = dt.replace(tzinfo=None)
        cutoff = datetime.utcnow() - timedelta(hours=hours)
        return dt >= cutoff
    except Exception:
        return True


def _deduplicate(items: list) -> list:
    """Remove notícias duplicadas por hash do título."""
    seen = set()
    unique = []
    for item in items:
        key = hashlib.md5(item["title"].lower().strip().encode()).hexdigest()
        if key not in seen:
            seen.add(key)
            unique.append(item)
    return unique


def _is_administrative_noise(title: str, summary: str) -> bool:
    """Filtra comunicados puramente administrativos de baixa relevância."""
    noise_patterns = [
        "accreditation", "press badge", "registration for press",
        "media accreditation", "webcast", "livestream available",
        "vacancy notice", "job opening", "traineeship",
        "out of office", "office hours", "calendar reminder",
        "weekly agenda", "summary of", "corrigendum",
    ]
    combined = (title + " " + summary).lower()
    return any(p in combined for p in noise_patterns)


def fetch_rss(source_name: str, url: str) -> list:
    """Faz o fetch de um RSS feed e retorna lista de itens normalizados."""
    items = []
    try:
        response = requests.get(url, headers=HEADERS, timeout=15)
        feed = feedparser.parse(response.content)

        for entry in feed.entries:
            title = getattr(entry, "title", "").strip()
            summary = getattr(entry, "summary", "") or getattr(entry, "description", "")
            link = getattr(entry, "link", "")
            date_str = _parse_date(entry)

            if not title or not link:
                continue

            # Remove tags HTML do summary
            import re
            summary = re.sub(r"<[^>]+>", " ", summary).strip()
            summary = re.sub(r"\s+", " ", summary)

            if _is_administrative_noise(title, summary):
                continue

            items.append({
                "title": title,
                "summary": summary[:1500],
                "url": link,
                "source": source_name,
                "published_at": date_str,
            })

    except Exception as e:
        print(f"⚠️  Erro ao buscar {source_name} ({url}): {e}")

    return items


def collect_all_news(hours: int = 24) -> list:
    """
    Coleta notícias de todas as fontes configuradas.
    Retorna lista deduplificada de notícias das últimas N horas.
    """
    all_items = []

    print("📡 Iniciando coleta de notícias das instituições da UE...")

    for source_name, feed_config in Config.RSS_FEEDS.items():
        primary_url = feed_config["url"]
        backup_url = feed_config.get("backup")

        print(f"  → {source_name}...")
        items = fetch_rss(source_name, primary_url)

        if not items and backup_url:
            print(f"    ↳ Tentando backup de {source_name}...")
            items = fetch_rss(source_name, backup_url)

        # Se mesmo assim não trouxer nada, tenta uma busca direta
        if not items:
            print(f"    ⚠️  Sem notícias de {source_name}")
        else:
            recent = [i for i in items if _is_recent(i["published_at"], hours)]
            print(f"    ✅ {len(recent)} notícias recentes (últimas {hours}h)")
            all_items.extend(recent)

    # Deduplica
    unique_items = _deduplicate(all_items)
    print(f"\n📰 Total de notícias únicas coletadas: {len(unique_items)}")

    return unique_items


def fallback_mock_news() -> list:
    """
    Retorna notícias de exemplo para testes locais sem conexão.
    Útil para desenvolvimento e demonstração.
    """
    now = datetime.utcnow().isoformat()
    return [
        {
            "title": "Comissão Europeia anuncia novo pacote de regulação de IA",
            "summary": "A Comissão Europeia apresentou hoje diretrizes de implementação para o AI Act, estabelecendo categorias de risco e prazos de conformidade para empresas que operam no mercado único digital europeu.",
            "url": "https://ec.europa.eu/commission/presscorner/detail/en/ip_24_example1",
            "source": "European Commission",
            "published_at": now,
        },
        {
            "title": "BCE mantém taxa de juros em 3,5% em reunião de junho",
            "summary": "O Banco Central Europeu decidiu manter as taxas de juro de referência inalteradas, sinalizando cautela diante da persistência da inflação em serviços e das incertezas geopolíticas na região.",
            "url": "https://www.ecb.europa.eu/press/pr/date/2024/html/example.en.html",
            "source": "European Central Bank",
            "published_at": now,
        },
        {
            "title": "Parlamento Europeu aprova nova diretiva sobre salário mínimo",
            "summary": "Os eurodeputados aprovaram em plenário a diretiva europeia que estabelece critérios comuns para a definição de salários mínimos adequados nos Estados-membros, com impacto direto sobre 24 milhões de trabalhadores europeus.",
            "url": "https://www.europarl.europa.eu/news/en/press-room/example",
            "source": "European Parliament",
            "published_at": now,
        },
        {
            "title": "Conselho da UE debate extensão de sanções à Rússia por mais seis meses",
            "summary": "Os ministros dos 27 países membros discutem a renovação do pacote de sanções econômicas impostas à Rússia após a invasão da Ucrânia, com foco no setor energético e nas exportações de tecnologia dual-use.",
            "url": "https://www.consilium.europa.eu/pt/press/press-releases/example",
            "source": "Council of the EU",
            "published_at": now,
        },
    ]
