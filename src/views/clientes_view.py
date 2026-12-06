from src.controllers.clientes_controller import (
    ClienteCreatorController, ClienteListerController, ExtratoController, SaqueController,
)
from src.validators.clientes_validator import SaqueCreate, validate_cliente, validate_json
from src.views.http_types import HttpRequest, HttpResponse


class ClienteCreatorView:
    def __init__(self, controller: ClienteCreatorController) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        dados = validate_cliente(request.tipo, request.body)
        return HttpResponse(201, self.__controller.create(request.tipo, dados))


class ClienteListerView:
    def __init__(self, controller: ClienteListerController) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        return HttpResponse(200, self.__controller.list(request.tipo))


class SaqueView:
    def __init__(self, controller: SaqueController) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        dados = validate_json(SaqueCreate, request.body)
        return HttpResponse(201, self.__controller.withdraw(request.tipo, request.cliente_id, dados["valor"]))


class ExtratoView:
    def __init__(self, controller: ExtratoController) -> None:
        self.__controller = controller

    def handle(self, request: HttpRequest) -> HttpResponse:
        return HttpResponse(200, self.__controller.statement(request.tipo, request.cliente_id))
