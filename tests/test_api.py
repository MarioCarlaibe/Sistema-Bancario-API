from decimal import Decimal

import pytest

from src.main.server.server import create_app
from src.models.sqlite.repositories.clientes_repository import ClientesRepository
from src.models.sqlite.settings.connection import DBConnectionHandler

CONTACT = {"celular": "11900000000", "email": "teste@example.com", "categoria": "teste", "saldo": "3000.00"}
PF = {**CONTACT, "nome_completo": "Pessoa Teste", "idade": 30, "renda_mensal": "4000.00"}
PJ = {**CONTACT, "razao_social": "Empresa Teste", "cnpj": "00000000000100", "faturamento_mensal": "15000.00"}


@pytest.fixture
def client(tmp_path):
    return create_app(tmp_path / "teste.db").test_client()


def test_create_and_list_both_types(client):
    for tipo, dados in [("pf", PF), ("pj", PJ)]:
        created = client.post(f"/clientes/{tipo}", json=dados)
        assert created.status_code == 201
        assert created.json["data"]["tipo"] == tipo
        assert client.get(f"/clientes/{tipo}").json == {"data": [created.json["data"]], "count": 1}


def test_limits_and_statement_persist_across_app_instances(tmp_path):
    path = tmp_path / "contas.db"
    client = create_app(path).test_client()
    for tipo, dados in [("pf", PF), ("pj", PJ)]:
        created = client.post(f"/clientes/{tipo}", json=dados)
        assert created.json["data"]["id"] == 1

    denied = client.post("/clientes/pf/1/saques", json={"valor": "1500.25"})
    allowed = client.post("/clientes/pj/1/saques", json={"valor": "1500.25"})
    assert denied.status_code == 422
    assert allowed.status_code == 201
    assert allowed.json["data"]["saldo"] == "1499.75"

    restarted = create_app(path).test_client()
    pf_extrato = restarted.get("/clientes/pf/1/extrato").json["data"]
    pj_extrato = restarted.get("/clientes/pj/1/extrato").json["data"]
    assert pf_extrato["saldo"] == "3000.00" and pf_extrato["saques"] == []
    assert pj_extrato["saldo"] == "1499.75" and pj_extrato["saques"][0]["valor"] == "1500.25"


def test_stale_balance_does_not_add_a_second_transaction(tmp_path):
    database = DBConnectionHandler(tmp_path / "saques.db")
    database.initialize(seed=True)
    repository = ClientesRepository(database)
    original, updated, value = map(Decimal, ("2500", "1500", "1000"))
    assert repository.save_saque("pf", 1, original, updated, value)
    assert not repository.save_saque("pf", 1, original, updated, value)
    cliente, saques = repository.get_extrato("pf", 1)
    assert cliente.saldo == 1500 and len(saques) == 1


def test_invalid_json_and_invalid_client_data(client):
    assert client.post("/clientes/pf", data="{", content_type="application/json").status_code == 400
    assert client.post("/clientes/pf", json={**PF, "email": "invalido"}).status_code == 422
    assert client.post("/clientes/pj", json={**PJ, "cnpj": "123"}).status_code == 422
    assert client.get("/clientes/pf").json["count"] == 0


@pytest.mark.parametrize("value", ["0.00", "0.001", "NaN", -1, True])
def test_invalid_withdraw_amount(client, value):
    response = client.post("/clientes/pf/1/saques", json={"valor": value})
    assert response.status_code == 422
    assert "valor" in response.json["error"]["message"]


@pytest.mark.parametrize("url", ["/clientes/xx", "/clientes/pf/999/extrato", "/clientes/pj/9223372036854775808/extrato"])
def test_missing_client_or_type(client, url):
    response = client.get(url)
    assert response.status_code == 404 and "error" in response.json


def test_http_error_keeps_allow_header(client):
    response = client.get("/clientes/pf/1/saques")
    assert response.status_code == 405 and "POST" in response.headers["Allow"]
