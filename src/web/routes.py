"""
Módulo Web — Rotas Flask
"""

import json
from datetime import datetime
from flask import Flask, render_template, jsonify, request, abort

from src.database.db import (
    init_db, get_latest_briefing, get_briefing_by_date,
    get_briefing_history, get_briefing_by_id,
    get_topics_stats, search_briefings
)
from config import Config


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="../../templates",
        static_folder="../../static",
    )
    app.config.from_object(Config)

    with app.app_context():
        init_db()

    # Registra rotas
    _register_routes(app)
    _register_api_routes(app)

    return app


def _register_routes(app: Flask):

    @app.route("/")
    def index():
        briefing = get_latest_briefing()
        history = get_briefing_history(7)

        if briefing:
            briefing["sources_list"] = json.loads(briefing.get("sources_json", "[]"))
            briefing["topics_list"] = json.loads(briefing.get("topics_json", "[]"))

        return render_template(
            "index.html",
            briefing=briefing,
            history=history,
            page="home"
        )

    @app.route("/historico")
    def history():
        briefings = get_briefing_history(60)
        for b in briefings:
            b["topics_list"] = json.loads(b.get("topics_json", "[]"))
        return render_template("history.html", briefings=briefings, page="history")

    @app.route("/briefing/<date_str>")
    def briefing_by_date(date_str: str):
        # Validação básica do formato
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            abort(404)

        briefing = get_briefing_by_date(date_str)
        if not briefing:
            abort(404)

        briefing["sources_list"] = json.loads(briefing.get("sources_json", "[]"))
        briefing["topics_list"] = json.loads(briefing.get("topics_json", "[]"))

        history = get_briefing_history(7)
        return render_template("index.html", briefing=briefing, history=history, page="archive")

    @app.route("/estatisticas")
    def stats():
        topics = get_topics_stats(20)
        history = get_briefing_history(90)
        total = len(history)
        return render_template(
            "stats.html",
            topics=topics,
            total_briefings=total,
            history=history,
            page="stats"
        )

    @app.route("/busca")
    def search():
        query = request.args.get("q", "").strip()
        results = []
        if query and len(query) >= 3:
            results = search_briefings(query)
        return render_template("search.html", query=query, results=results, page="search")

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404


def _register_api_routes(app: Flask):
    """Endpoints de API para uso programático."""

    @app.route("/api/latest")
    def api_latest():
        briefing = get_latest_briefing()
        if not briefing:
            return jsonify({"error": "Nenhum briefing disponível"}), 404
        return jsonify(briefing)

    @app.route("/api/briefing/<date_str>")
    def api_briefing(date_str: str):
        briefing = get_briefing_by_date(date_str)
        if not briefing:
            return jsonify({"error": "Briefing não encontrado"}), 404
        return jsonify(briefing)

    @app.route("/api/history")
    def api_history():
        limit = min(int(request.args.get("limit", 30)), 90)
        return jsonify(get_briefing_history(limit))

    @app.route("/api/topics")
    def api_topics():
        return jsonify(get_topics_stats(20))

    @app.route("/api/generate", methods=["POST"])
    def api_generate():
        """
        Endpoint para disparar geração manual do briefing.
        Protegido por chave de API simples.
        """
        api_key = request.headers.get("X-API-Key", "")
        expected = app.config.get("SECRET_KEY", "")
        if api_key != expected:
            return jsonify({"error": "Não autorizado"}), 401

        use_mock = request.json.get("mock", False) if request.json else False
        force = request.json.get("force", False) if request.json else False

        from src.processor.pipeline import run_pipeline
        result = run_pipeline(use_mock=use_mock, force=force)
        return jsonify(result)
