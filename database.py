from pathlib import Path
from tinydb import TinyDB

DB_PATH = Path(__file__).parent / "database.json"


class DatabaseConnector:

    __instance = None

    def __new__(cls):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
            cls.__instance.db = TinyDB(DB_PATH)

        return cls.__instance

    def get_table(self, table_name):
        return self.db.table(table_name)
