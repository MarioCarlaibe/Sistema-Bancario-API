from abc import ABC, abstractmethod
from decimal import Decimal


class ClientesRepositoryInterface(ABC):
    @abstractmethod
    def create(self, tipo: str, dados: dict):
        pass

    @abstractmethod
    def list(self, tipo: str) -> list:
        pass

    @abstractmethod
    def get(self, tipo: str, cliente_id: int):
        pass

    @abstractmethod
    def save_saque(self, tipo: str, cliente_id: int, saldo_anterior: Decimal, novo_saldo: Decimal, valor: Decimal) -> bool:
        pass

    @abstractmethod
    def get_extrato(self, tipo: str, cliente_id: int):
        pass
