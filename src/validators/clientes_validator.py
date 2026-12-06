from decimal import Decimal
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from src.error_types.errors import HttpBadRequestError, HttpUnprocessableEntityError

Money = Annotated[Decimal, Field(ge=0, le=999_999_999.99, decimal_places=2)]


class ClienteCreate(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    celular: str = Field(min_length=1, max_length=25)
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    categoria: str = Field(min_length=1, max_length=40)
    saldo: Money = Decimal("0.00")


class PessoaFisicaCreate(ClienteCreate):
    nome_completo: str = Field(min_length=1, max_length=120)
    renda_mensal: Money
    idade: int = Field(strict=True, ge=18, le=130)


class PessoaJuridicaCreate(ClienteCreate):
    razao_social: str = Field(min_length=1, max_length=120)
    cnpj: str = Field(pattern=r"^[0-9]{14}$")
    faturamento_mensal: Money


class SaqueCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    valor: Annotated[Money, Field(gt=0)]


def validate_json(model: type[BaseModel], body: object) -> dict:
    if not isinstance(body, dict):
        raise HttpBadRequestError("Envie um objeto JSON no corpo da requisição.")
    try:
        return model.model_validate(body).model_dump()
    except ValidationError as error:
        message = "; ".join(
            f"{'.'.join(map(str, item['loc']))}: {item['msg']}"
            for item in error.errors(include_input=False)
        )
        raise HttpUnprocessableEntityError(message) from error


def validate_cliente(tipo: Literal["pf", "pj"], body: object) -> dict:
    return validate_json(PessoaFisicaCreate if tipo == "pf" else PessoaJuridicaCreate, body)
