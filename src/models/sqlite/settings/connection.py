from contextlib import closing
from pathlib import Path
from sqlite3 import connect

from sqlalchemy import URL, create_engine, event
from sqlalchemy.orm import sessionmaker

PROJECT_ROOT = Path(__file__).resolve().parents[4]
DEFAULT_DATABASE_PATH = PROJECT_ROOT / "database.db"


class DBConnectionHandler:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = Path(database_path).resolve()
        self.engine = create_engine(URL.create("sqlite", database=str(self.database_path)))
        self.session = sessionmaker(bind=self.engine, expire_on_commit=False)
        event.listen(self.engine, "connect", self.__enable_foreign_keys)

    @staticmethod
    def __enable_foreign_keys(connection, _record) -> None:
        connection.execute("PRAGMA foreign_keys = ON")

    def initialize(self, seed: bool = False) -> None:
        scripts = PROJECT_ROOT / "init"
        with closing(connect(self.database_path)) as connection:
            connection.executescript((scripts / "schema.sql").read_text(encoding="utf-8"))
            if seed:
                connection.executescript((scripts / "seed.sql").read_text(encoding="utf-8"))
