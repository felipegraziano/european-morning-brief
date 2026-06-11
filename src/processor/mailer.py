"""
Módulo de E-mail — Envio opcional do briefing por e-mail
"""

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from config import Config


def send_briefing_email(content_markdown: str, subject: str, date_str: str):
    """Envia o briefing por e-mail para os destinatários configurados."""

    if not Config.MAIL_SERVER or not Config.MAIL_USERNAME:
        print("⚠️  Configuração de e-mail incompleta. Pulando envio.")
        return

    recipients = [r.strip() for r in Config.MAIL_RECIPIENTS if r.strip()]
    if not recipients:
        print("⚠️  Nenhum destinatário configurado.")
        return

    # Converte Markdown básico para HTML simples
    html_body = _markdown_to_email_html(content_markdown)

    msg = MIMEMultipart("alternative")
    msg["Subject"] = subject
    msg["From"] = Config.MAIL_FROM or Config.MAIL_USERNAME
    msg["To"] = ", ".join(recipients)

    part_text = MIMEText(content_markdown, "plain", "utf-8")
    part_html = MIMEText(html_body, "html", "utf-8")

    msg.attach(part_text)
    msg.attach(part_html)

    try:
        with smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT) as server:
            server.ehlo()
            server.starttls()
            server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
            server.sendmail(msg["From"], recipients, msg.as_string())

        print(f"✅ E-mail enviado para: {', '.join(recipients)}")

    except Exception as e:
        print(f"❌ Falha ao enviar e-mail: {e}")
        raise


def _markdown_to_email_html(md: str) -> str:
    """Conversão simples de Markdown para HTML para e-mail."""
    import re

    lines = md.split("\n")
    html_lines = []
    in_article = False

    for line in lines:
        if line.startswith("## "):
            if in_article:
                html_lines.append("</div>")
            html_lines.append(f'<div style="margin: 20px 0; padding: 16px; border-left: 3px solid #003399; background: #f8f9ff;">')
            html_lines.append(f'<h2 style="color: #003399; margin: 0 0 12px 0; font-size: 18px;">{line[3:]}</h2>')
            in_article = True
        elif line.startswith("**") and line.endswith("**"):
            html_lines.append(f'<p style="font-weight: bold; color: #333; margin: 10px 0 4px 0;">{line[2:-2]}</p>')
        elif line == "---":
            if in_article:
                html_lines.append("</div>")
                in_article = False
        elif line.startswith("🇪🇺"):
            html_lines.append(f'<h1 style="color: #003399; font-size: 22px; text-align: center; padding: 20px 0;">{line}</h1>')
        elif line.startswith("📅"):
            html_lines.append(f'<p style="text-align: center; color: #666; margin: 0 0 20px 0;">{line}</p>')
        elif line.startswith("🔗"):
            url_match = re.search(r"\[(.*?)\]\((.*?)\)", line)
            if url_match:
                html_lines.append(f'<p><a href="{url_match.group(2)}" style="color: #003399;">{url_match.group(1)}</a></p>')
        elif line.strip():
            html_lines.append(f'<p style="color: #444; line-height: 1.6; margin: 6px 0;">{line}</p>')

    if in_article:
        html_lines.append("</div>")

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="font-family: Georgia, serif; max-width: 680px; margin: 0 auto; padding: 20px; background: #fff;">
<div style="border-top: 4px solid #003399; padding-top: 20px;">
{''.join(html_lines)}
</div>
<p style="text-align: center; color: #999; font-size: 12px; margin-top: 30px; border-top: 1px solid #eee; padding-top: 10px;">
European Morning Brief · Gerado automaticamente
</p>
</body>
</html>"""
