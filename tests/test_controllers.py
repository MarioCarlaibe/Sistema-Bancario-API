from datetime import datetime
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from src.controllers.clientes_controller import (
    ClienteCreatorController, ClienteListerController, ExtratoController, SaqueController,
)
from src.error_types.errors import HttpConflictError, HttpNotFoundError, HttpUnprocessableEntityError
from src.models.sqlite.interfaces.clientes_repository import ClientesRepositoryInterface


@pytest.fixture
def repository():
    return Mock(spec=ClientesRepositoryInterface)


@pytest.fixture
def pf():
    return SimpleNamespace(id=1, nome_completo="Ana Exemplo", idade=30, renda_mensal=2000,
                           celular="11900000001", email="ana@example.com", categoria="basica", saldo=2000)


def test_create_client(repository, pf):
    repository.create.return_value = pf
    dados = {name: value for name, value in vars(pf).items() if name != "id"}
    result = ClienteCreatorController(repository).create("pf", dados)

    repository.create.assert_called_once_with("pf", dados)
    assert result["data"]["id"] == 1
    assert result["data"]["saldo"] == "2000.00"


def test_list_clients(repository, pf):
    repository.list.return_value = [pf]
    result = ClienteListerController(repository).list("pf")

    repository.list.assert_called_once_with("pf")
    assert result["count"] == 1
    assert result["data"][0]["nome_completo"] == "Ana Exemplo"


def test_list_empty(repository):
    repository.list.return_value = []
    assert ClienteListerController(repository).list("pj") == {"data": [], "count": 0}


@pytest.mark.parametrize(("tipo", "valor", "saldo"), [("pf", "1000", "5000"), ("pj", "5000", "1000")])
def test_withdraw_at_the_type_limit(repository, tipo, valor, saldo):
    repository.get.return_value = SimpleNamespace(saldo=6000.0)
    result = SaqueController(repository).withdraw(tipo, 1, Decimal(valor))

    assert result["data"]["saldo"] == f"{Decimal(saldo):.2f}"
    repository.save_saque.assert_called_once_with(tipo, 1, Decimal("6000.0"), Decimal(saldo), Decimal(valor))


@pytest.mark.parametrize(("tipo", "valor", "saldo", "mensagem"), [
    ("pf", "1000.01", 8000, "limite"),
    ("pj", "5000.01", 8000, "limite"),
    ("pf", "500", 100, "Saldo insuficiente"),
    ("pf", "0", 100, "maior que zero"),
])
def test_rejected_withdraw_does_not_write(repository, tipo, valor, saldo, mensagem):
    repository.get.return_value = SimpleNamespace(saldo=saldo)

    with pytest.raises(HttpUnprocessableEntityError, match=mensagem):
        SaqueController(repository).withdraw(tipo, 1, Decimal(valor))

    repository.save_saque.assert_not_called()


def test_withdraw_missing_client(repository):
    repository.get.return_value = None
    with pytest.raises(HttpNotFoundError):
        SaqueController(repository).withdraw("pf", 999, Decimal("10"))
    repository.save_saque.assert_not_called()


def test_withdraw_with_changed_balance(repository):
    repository.get.return_value = SimpleNamespace(saldo=100)
    repository.save_saque.return_value = False
    with pytest.raises(HttpConflictError):
        SaqueController(repository).withdraw("pf", 1, Decimal("10"))


def test_statement_with_transaction(repository):
    saque = SimpleNamespace(id=1, valor=1250, data_hora=datetime(2026, 12, 6, 12))
    repository.get_extrato.return_value = (SimpleNamespace(saldo=87.5), [saque])

    result = ExtratoController(repository).statement("pj", 1)

    assert result == {"data": {
        "id": 1, "tipo": "pj", "saldo": "87.50", "limite_por_saque": "5000.00",
        "saques": [{"id": 1, "valor": "12.50", "data_hora": "2026-12-06T12:00:00Z"}],
    }}


def test_statement_missing_client(repository):
    repository.get_extrato.return_value = None
    with pytest.raises(HttpNotFoundError):
        ExtratoController(repository).statement("pj", 999)
