import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator


"""
Class that handle the SQLite database and provides connections
"""
class SQLConnectionManager:
    def __init__(self, db_path: str) -> None:
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)


    @contextmanager
    def get_connection(self) -> Iterator[sqlite3.Connection]:
        connection = sqlite3.connect(
            self.db_path,
            timeout=30.0
        )
        try:
            yield connection
            connection.commit()
        except:
            connection.rollback()
            raise
        finally:
            connection.close()