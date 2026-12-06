from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class PessoaFisicaTable(Base):
    __tablename__ = "pessoa_fisica"

    id = Column(Integer, primary_key=True)
    renda_mensal = Column(Float)
    idade = Column(Integer)
    nome_completo = Column(String)
    celular = Column(String)
    email = Column(String)
    categoria = Column(String)
    saldo = Column(Float)


class PessoaJuridicaTable(Base):
    __tablename__ = "pessoa_juridica"

    id = Column(Integer, primary_key=True)
    faturamento_mensal = Column(Float, nullable=False)
    razao_social = Column(String, nullable=False)
    cnpj = Column(String, nullable=False)
    celular = Column(String, nullable=False)
    email = Column(String, nullable=False)
    categoria = Column(String, nullable=False)
    saldo = Column(Float, nullable=False)


class SaqueTable(Base):
    __tablename__ = "saques"

    id = Column(Integer, primary_key=True)
    pessoa_fisica_id = Column(Integer, ForeignKey("pessoa_fisica.id"))
    pessoa_juridica_id = Column(Integer, ForeignKey("pessoa_juridica.id"))
    valor = Column(Integer, nullable=False)
    data_hora = Column(DateTime, nullable=False, server_default=func.current_timestamp())
