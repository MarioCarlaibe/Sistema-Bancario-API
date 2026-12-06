from dataclasses import dataclass


@dataclass
class HttpRequest:
    tipo: str
    body: object = None
    cliente_id: int | None = None


@dataclass
class HttpResponse:
    status_code: int
    body: dict
