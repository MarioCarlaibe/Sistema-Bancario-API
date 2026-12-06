from flask import Blueprint, jsonify, request

from src.error_types.errors import HttpNotFoundError
from src.views.http_types import HttpRequest


def clientes_routes(views: dict) -> Blueprint:
    blueprint = Blueprint("clientes", __name__)

    @blueprint.url_value_preprocessor
    def validate_path(_endpoint, values):
        if values is None:
            return
        if values["tipo"] not in ("pf", "pj"):
            raise HttpNotFoundError("Tipo de cliente inválido. Use pf ou pj.")
        if "cliente_id" in values and not 1 <= values["cliente_id"] <= 2**63 - 1:
            raise HttpNotFoundError("Cliente não encontrado.")

    @blueprint.post("/clientes/<tipo>")
    def create_cliente(tipo):
        response = views["create"].handle(HttpRequest(tipo, body=request.get_json(silent=True)))
        return jsonify(response.body), response.status_code

    @blueprint.get("/clientes/<tipo>")
    def list_clientes(tipo):
        response = views["list"].handle(HttpRequest(tipo))
        return jsonify(response.body), response.status_code

    @blueprint.post("/clientes/<tipo>/<int:cliente_id>/saques")
    def create_saque(tipo, cliente_id):
        http_request = HttpRequest(tipo, body=request.get_json(silent=True), cliente_id=cliente_id)
        response = views["withdraw"].handle(http_request)
        return jsonify(response.body), response.status_code

    @blueprint.get("/clientes/<tipo>/<int:cliente_id>/extrato")
    def get_extrato(tipo, cliente_id):
        response = views["statement"].handle(HttpRequest(tipo, cliente_id=cliente_id))
        return jsonify(response.body), response.status_code

    return blueprint
