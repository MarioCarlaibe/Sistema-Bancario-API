from src.models.sqlite.settings.connection import DBConnectionHandler, DEFAULT_DATABASE_PATH


if __name__ == "__main__":
    DBConnectionHandler(DEFAULT_DATABASE_PATH).initialize(seed=True)
    print(f"Banco de demonstração pronto em {DEFAULT_DATABASE_PATH}")
