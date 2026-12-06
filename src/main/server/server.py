import os

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from src.error_types.errors import HttpError
from src.main.composer.clientes_composer import clientes_composer
from src.main.routes.clientes_routes import clientes_routes
from src.models.sqlite.settings.connection import DBConnectionHandler, DEFAULT_DATABASE_PATH


def create_app(database_path=None) -> Flask:
    database = DBConnectionHandler(database_path or os.getenv("DATABASE_PATH") or DEFAULT_DATABASE_PATH)
    database.initialize()
    app = Flask(__name__)
    app.register_blueprint(clientes_routes(clientes_composer(database)))

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.errorhandler(HttpError)
    def handle_error(error):
        return jsonify(error={"message": str(error)}), error.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(error):
        response = error.get_response()
        response.set_data(app.json.dumps({"error": {"message": error.description}}))
        response.content_type = "application/json"
        return response

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        app.logger.exception("Erro na requisição %s %s", request.method, request.path)
        return jsonify(error={"message": "Erro interno."}), 500

    return app
