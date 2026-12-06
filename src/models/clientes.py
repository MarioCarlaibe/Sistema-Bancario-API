from abc import ABC, abstractmethod
from decimal import Decimal

from src.error_types.errors import HttpUnprocessableEntityError


class Cliente(ABC):
    @abstractmethod
    def sacar_dinheiro(self, saldo: Decimal, valor: Decimal) -> Decimal:
        pass

    @abstractmethod
    def realizar_extrato(self, saldo: Decimal, saques: list[dict]) -> dict:
        pass


class ContaCliente(Cliente):
    def __init__(self, limite_saque: Decimal) -> None:
        self.limite_saque = limite_saque

    def sacar_dinheiro(self, saldo: Decimal, valor: Decimal) -> Decimal:
        if valor <= 0:
            raise HttpUnprocessableEntityError("O valor do saque deve ser maior que zero.")
        if valor > self.limite_saque:
            raise HttpUnprocessableEntityError(f"O limite por saque é R$ {self.limite_saque:.2f}.")
        if valor > saldo:
            raise HttpUnprocessableEntityError("Saldo insuficiente para o saque.")
        return saldo - valor

    def realizar_extrato(self, saldo: Decimal, saques: list[dict]) -> dict:
        return {"saldo": f"{saldo:.2f}", "limite_por_saque": f"{self.limite_saque:.2f}", "saques": saques}


class PessoaFisica(ContaCliente):
    def __init__(self) -> None:
        super().__init__(Decimal("1000.00"))


class PessoaJuridica(ContaCliente):
    def __init__(self) -> None:
        super().__init__(Decimal("5000.00"))
