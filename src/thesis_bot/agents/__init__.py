from dataclasses import dataclass

from duckdb import DuckDBPyConnection


@dataclass
class Deps:
    chunks_db: DuckDBPyConnection
    n_headers: int
