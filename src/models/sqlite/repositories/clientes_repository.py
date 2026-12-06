from decimal import Decimal

from sqlalchemy import select, update

from src.models.sqlite.entities import PessoaFisicaTable, PessoaJuridicaTable, SaqueTable
from src.models.sqlite.interfaces.clientes_repository import ClientesRepositoryInterface
from src.models.sqlite.settings.connection import DBConnectionHandler

TABLES = {"pf": PessoaFisicaTable, "pj": PessoaJuridicaTable}
SAQUE_FIELDS = {"pf": "pessoa_fisica_id", "pj": "pessoa_juridica_id"}


class ClientesRepository(ClientesRepositoryInterface):
    def __init__(self, database: DBConnectionHandler) -> None:
        self.__session = database.session

    def create(self, tipo: str, dados: dict):
        cliente = TABLES[tipo](**dados)
        with self.__session.begin() as session:
            session.add(cliente)
        return cliente

    def list(self, tipo: str) -> list:
        table = TABLES[tipo]
        with self.__session() as session:
            return list(session.scalars(select(table).order_by(table.id)))

    def get(self, tipo: str, cliente_id: int):
        with self.__session() as session:
            return session.get(TABLES[tipo], cliente_id)

    def save_saque(self, tipo: str, cliente_id: int, saldo_anterior: Decimal, novo_saldo: Decimal, valor: Decimal) -> bool:
        table = TABLES[tipo]
        with self.__session.begin() as session:
            result = session.execute(
                update(table)
                .where(table.id == cliente_id, table.saldo == float(saldo_anterior))
                .values(saldo=float(novo_saldo))
            )
            if result.rowcount != 1:
                return False
            session.add(SaqueTable(**{SAQUE_FIELDS[tipo]: cliente_id}, valor=int(valor * 100)))
        return True

    def get_extrato(self, tipo: str, cliente_id: int):
        # Uma consulta mantém saldo e saques no mesmo retrato do banco.
        table = TABLES[tipo]
        reference = getattr(SaqueTable, SAQUE_FIELDS[tipo])
        statement = (
            select(table, SaqueTable)
            .outerjoin(SaqueTable, reference == table.id)
            .where(table.id == cliente_id)
            .order_by(SaqueTable.id.desc())
        )
        with self.__session() as session:
            rows = session.execute(statement).all()
        if not rows:
            return None
        return rows[0][0], [saque for _, saque in rows if saque is not None]
