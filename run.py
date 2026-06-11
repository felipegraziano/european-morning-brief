"""
European Morning Brief — Runner CLI
Uso: python run.py [--mock] [--force] [--server] [--weekly]
"""

import argparse
import sys
import os

# Garante que o diretório do projeto está no path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.database.db import init_db


def main():
    parser = argparse.ArgumentParser(
        description="European Morning Brief — Gerenciador do Pipeline"
    )
    parser.add_argument("--mock", action="store_true",
                        help="Usa notícias de exemplo (sem conexão com internet)")
    parser.add_argument("--force", action="store_true",
                        help="Regenera o briefing mesmo que já exista para hoje")
    parser.add_argument("--server", action="store_true",
                        help="Inicia o servidor web com o agendador")
    parser.add_argument("--weekly", action="store_true",
                        help="Gera o resumo semanal manualmente")
    parser.add_argument("--init-db", action="store_true",
                        help="Inicializa o banco de dados")

    args = parser.parse_args()

    # Inicializa o banco sempre
    init_db()

    if args.init_db:
        print("✅ Banco de dados inicializado.")
        return

    if args.weekly:
        from src.processor.weekly import generate_weekly_summary
        generate_weekly_summary()
        return

    if args.server:
        _start_server_with_scheduler()
        return

    # Por padrão: gera o briefing
    from src.processor.pipeline import run_pipeline
    result = run_pipeline(use_mock=args.mock, force=args.force)

    if result["status"] == "success":
        print(f"\n🎉 Briefing gerado com sucesso! ID: {result['briefing_id']}")
        print(f"   Notícias: {result['news_count']}")
        print(f"   Acesse: http://localhost:5000\n")
    elif result["status"] == "already_exists":
        print(f"\nℹ️  Briefing para hoje já existe. Use --force para regenerar.")
    else:
        print(f"\n❌ Erro: {result.get('error', 'desconhecido')}")
        sys.exit(1)


def _start_server_with_scheduler():
    """Inicia Flask + APScheduler juntos."""
    from src.processor.scheduler import create_scheduler
    from src.web.routes import create_app
    import signal

    app = create_app()
    scheduler = create_scheduler()
    scheduler.start()

    print("⏰ Agendador iniciado.")
    print(f"   Próxima execução: {_next_run(scheduler)}")

    def shutdown(sig, frame):
        print("\n🛑 Encerrando agendador...")
        scheduler.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    print("🌐 Servidor iniciado em http://0.0.0.0:5000\n")
    app.run(host="0.0.0.0", port=5000, debug=False, use_reloader=False)


def _next_run(scheduler) -> str:
    try:
        job = scheduler.get_job("daily_briefing")
        if job and job.next_run_time:
            return job.next_run_time.strftime("%d/%m/%Y %H:%M %Z")
    except Exception:
        pass
    return "desconhecida"


if __name__ == "__main__":
    main()
