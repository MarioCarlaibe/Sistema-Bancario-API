from src.controllers.clientes_controller import (
    ClienteCreatorController, ClienteListerController, ExtratoController, SaqueController,
)
from src.models.sqlite.repositories.clientes_repository import ClientesRepository
from src.models.sqlite.settings.connection import DBConnectionHandler
from src.views.clientes_view import ClienteCreatorView, ClienteListerView, ExtratoView, SaqueView


def clientes_composer(database: DBConnectionHandler) -> dict:
    repository = ClientesRepository(database)
    return {
        "create": ClienteCreatorView(ClienteCreatorController(repository)),
        "list": ClienteListerView(ClienteListerController(repository)),
        "withdraw": SaqueView(SaqueController(repository)),
        "statement": ExtratoView(ExtratoController(repository)),
    }
