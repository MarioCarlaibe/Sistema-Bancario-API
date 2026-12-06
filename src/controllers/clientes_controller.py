from decimal import Decimal

from src.error_types.errors import HttpConflictError, HttpNotFoundError
from src.models.clientes import PessoaFisica, PessoaJuridica
from src.models.sqlite.interfaces.clientes_repository import ClientesRepositoryInterface

CLIENTES = {"pf": PessoaFisica, "pj": PessoaJuridica}


def format_cliente(tipo: str, cliente) -> dict:
    data = {
        "id": cliente.id, "tipo": tipo, "celular": cliente.celular,
        "email": cliente.email, "categoria": cliente.categoria, "saldo": f"{cliente.saldo:.2f}",
    }
    if tipo == "pf":
        data.update(nome_completo=cliente.nome_completo, idade=cliente.idade,
                    renda_mensal=f"{cliente.renda_mensal:.2f}")
    else:
        data.update(razao_social=cliente.razao_social, cnpj=cliente.cnpj,
                    faturamento_mensal=f"{cliente.faturamento_mensal:.2f}")
    return data


class ClienteCreatorController:
    def __init__(self, repository: ClientesRepositoryInterface) -> None:
        self.__repository = repository

    def create(self, tipo: str, dados: dict) -> dict:
        cliente = self.__repository.create(tipo, dados)
        return {"data": format_cliente(tipo, cliente)}


class ClienteListerController:
    def __init__(self, repository: ClientesRepositoryInterface) -> None:
        self.__repository = repository

    def list(self, tipo: str) -> dict:
        clientes = [format_cliente(tipo, cliente) for cliente in self.__repository.list(tipo)]
        return {"data": clientes, "count": len(clientes)}


class SaqueController:
    def __init__(self, repository: ClientesRepositoryInterface) -> None:
        self.__repository = repository

    def withdraw(self, tipo: str, cliente_id: int, valor: Decimal) -> dict:
        cliente = self.__repository.get(tipo, cliente_id)
        if cliente is None:
            raise HttpNotFoundError("Cliente não encontrado.")

        saldo = Decimal(str(cliente.saldo))
        novo_saldo = CLIENTES[tipo]().sacar_dinheiro(saldo, valor)
        if not self.__repository.save_saque(tipo, cliente_id, saldo, novo_saldo, valor):
            raise HttpConflictError("O saldo mudou durante a operação. Tente novamente.")
        return {"data": {"id": cliente_id, "tipo": tipo, "valor": f"{valor:.2f}", "saldo": f"{novo_saldo:.2f}"}}


class ExtratoController:
    def __init__(self, repository: ClientesRepositoryInterface) -> None:
        self.__repository = repository

    def statement(self, tipo: str, cliente_id: int) -> dict:
        extrato = self.__repository.get_extrato(tipo, cliente_id)
        if extrato is None:
            raise HttpNotFoundError("Cliente não encontrado.")

        cliente, registros = extrato
        saques = [
            {"id": saque.id, "valor": f"{Decimal(saque.valor) / 100:.2f}",
             "data_hora": saque.data_hora.isoformat(timespec="seconds") + "Z"}
            for saque in registros
        ]
        dados = CLIENTES[tipo]().realizar_extrato(Decimal(str(cliente.saldo)), saques)
        return {"data": {"id": cliente_id, "tipo": tipo, **dados}}
