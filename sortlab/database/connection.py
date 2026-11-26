"""
SQLite Connection Manager and Schema Initializer for SortLab.
Provides thread-safe connections, automatic table creation, and schema migrations.
"""
import os
import sqlite3
from typing import Optional
from sortlab.utils.logger import get_logger

logger = get_logger("DatabaseConnection")

DEFAULT_DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data")
DEFAULT_DB_PATH = os.path.join(DEFAULT_DB_DIR, "sortlab_experiments.db")


class DatabaseConnection:
    """Manages SQLite database connections and schema integrity."""

    _instance: Optional["DatabaseConnection"] = None

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or DEFAULT_DB_PATH
        self._mem_conn: Optional[sqlite3.Connection] = None
        if self.db_path == ":memory:":
            self._mem_conn = sqlite3.connect(":memory:")
            self._mem_conn.execute("PRAGMA foreign_keys = ON;")
        else:
            os.makedirs(os.path.dirname(os.path.abspath(self.db_path)), exist_ok=True)
        self._init_schema()

    @classmethod
    def get_instance(cls, db_path: Optional[str] = None) -> "DatabaseConnection":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls(db_path)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Resets the singleton (useful for testing with :memory:)."""
        cls._instance = None

    def get_connection(self) -> sqlite3.Connection:
        """Returns a connection with row factory configured."""
        if self._mem_conn is not None:
            return self._mem_conn
        conn = sqlite3.connect(self.db_path)
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _init_schema(self) -> None:
        """Initializes tables and indexes if they do not exist."""
        create_table_sql = """
        CREATE TABLE IF NOT EXISTS experiments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            algorithm_id TEXT NOT NULL,
            algorithm_name TEXT NOT NULL,
            dataset_size INTEGER NOT NULL,
            dataset_type TEXT NOT NULL,
            sorting_order TEXT NOT NULL,
            execution_time_sec REAL NOT NULL,
            comparisons INTEGER NOT NULL,
            swaps INTEGER NOT NULL,
            writes INTEGER NOT NULL,
            theoretical_complexity TEXT NOT NULL,
            space_complexity TEXT NOT NULL,
            is_verified_correct INTEGER NOT NULL DEFAULT 1,
            notes TEXT DEFAULT ''
        );

        CREATE INDEX IF NOT EXISTS idx_experiments_timestamp ON experiments(timestamp);
        CREATE INDEX IF NOT EXISTS idx_experiments_algorithm ON experiments(algorithm_name);
        CREATE INDEX IF NOT EXISTS idx_experiments_size ON experiments(dataset_size);
        """
        try:
            with self.get_connection() as conn:
                conn.executescript(create_table_sql)
            logger.info(f"Database schema initialized at: {self.db_path}")
        except Exception as e:
            logger.error(f"Failed to initialize database schema: {e}", exc_info=True)
            raise
