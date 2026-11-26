"""
CRUD repository for SortLab experiment history in SQLite.
"""
from datetime import datetime
from typing import Dict, List, Optional, Any

from sortlab.database.connection import DatabaseConnection
from sortlab.database.models import ExperimentRecord
from sortlab.utils.logger import get_logger

logger = get_logger("ExperimentRepository")


class ExperimentRepository:
    """Provides high-level data access methods for ExperimentRecord persistence."""

    def __init__(self, connection: Optional[DatabaseConnection] = None) -> None:
        self.conn_manager = connection or DatabaseConnection.get_instance()

    def insert(self, record: ExperimentRecord) -> int:
        """Inserts a single experiment record and returns its primary key ID."""
        if not record.timestamp:
            record.timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        query = """
        INSERT INTO experiments (
            timestamp, algorithm_id, algorithm_name, dataset_size, dataset_type,
            sorting_order, execution_time_sec, comparisons, swaps, writes,
            theoretical_complexity, space_complexity, is_verified_correct, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (
                record.timestamp,
                record.algorithm_id,
                record.algorithm_name,
                record.dataset_size,
                record.dataset_type,
                record.sorting_order,
                record.execution_time_sec,
                record.comparisons,
                record.swaps,
                record.writes,
                record.theoretical_complexity,
                record.space_complexity,
                1 if record.is_verified_correct else 0,
                record.notes or ""
            ))
            conn.commit()
            record.id = cursor.lastrowid
            logger.debug(f"Inserted experiment record ID={record.id} for {record.algorithm_name}")
            return record.id

    def insert_batch(self, records: List[ExperimentRecord]) -> int:
        """Inserts multiple records in a single transaction."""
        if not records:
            return 0

        query = """
        INSERT INTO experiments (
            timestamp, algorithm_id, algorithm_name, dataset_size, dataset_type,
            sorting_order, execution_time_sec, comparisons, swaps, writes,
            theoretical_complexity, space_complexity, is_verified_correct, notes
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        tuples = []
        for r in records:
            if not r.timestamp:
                r.timestamp = now_str
            tuples.append((
                r.timestamp,
                r.algorithm_id,
                r.algorithm_name,
                r.dataset_size,
                r.dataset_type,
                r.sorting_order,
                r.execution_time_sec,
                r.comparisons,
                r.swaps,
                r.writes,
                r.theoretical_complexity,
                r.space_complexity,
                1 if r.is_verified_correct else 0,
                r.notes or ""
            ))

        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, tuples)
            conn.commit()
            logger.info(f"Batch inserted {len(records)} experiment records.")
            return len(records)

    def get_by_id(self, record_id: int) -> Optional[ExperimentRecord]:
        """Retrieves a single record by primary key."""
        query = "SELECT * FROM experiments WHERE id = ?"
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (record_id,))
            row = cursor.fetchone()
            return ExperimentRecord.from_row(row) if row else None

    def get_all(self, limit: int = 500, offset: int = 0) -> List[ExperimentRecord]:
        """Retrieves all experiment records ordered by timestamp descending."""
        query = "SELECT * FROM experiments ORDER BY id DESC LIMIT ? OFFSET ?"
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (limit, offset))
            return [ExperimentRecord.from_row(row) for row in cursor.fetchall()]

    def search(
        self,
        query_text: str = "",
        algorithm_name: str = "",
        limit: int = 500
    ) -> List[ExperimentRecord]:
        """Filters experiments by substring matching on text fields."""
        sql = "SELECT * FROM experiments WHERE 1=1"
        params: List[Any] = []

        if algorithm_name and algorithm_name != "All Algorithms":
            sql += " AND algorithm_name = ?"
            params.append(algorithm_name)

        if query_text.strip():
            sql += " AND (algorithm_name LIKE ? OR dataset_type LIKE ? OR sorting_order LIKE ? OR notes LIKE ?)"
            like_val = f"%{query_text.strip()}%"
            params.extend([like_val, like_val, like_val, like_val])

        sql += " ORDER BY id DESC LIMIT ?"
        params.append(limit)

        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(sql, tuple(params))
            return [ExperimentRecord.from_row(row) for row in cursor.fetchall()]

    def delete_by_id(self, record_id: int) -> bool:
        """Deletes a record by ID."""
        query = "DELETE FROM experiments WHERE id = ?"
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, (record_id,))
            conn.commit()
            return cursor.rowcount > 0

    def clear_all(self) -> int:
        """Wipes all experiment history."""
        query = "DELETE FROM experiments"
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            conn.commit()
            count = cursor.rowcount
            logger.info(f"Cleared all {count} records from experiments table.")
            return count

    def count(self) -> int:
        """Returns total number of experiment records."""
        query = "SELECT COUNT(*) FROM experiments"
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query)
            return cursor.fetchone()[0]

    def get_summary(self) -> Dict[str, Any]:
        """Calculates aggregate statistics over all experiments."""
        with self.conn_manager.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT 
                    COUNT(*),
                    AVG(execution_time_sec),
                    MIN(execution_time_sec),
                    SUM(is_verified_correct)
                FROM experiments
            """)
            total, avg_time, min_time, total_verified = cursor.fetchone()

            if not total or total == 0:
                return {
                    "total": 0,
                    "avg_time_sec": 0.0,
                    "min_time_sec": 0.0,
                    "verified_pct": 100.0,
                    "fastest_algo": "N/A"
                }

            cursor.execute("""
                SELECT algorithm_name FROM experiments
                ORDER BY execution_time_sec ASC LIMIT 1
            """)
            fastest_row = cursor.fetchone()
            fastest_algo = fastest_row[0] if fastest_row else "N/A"

            verified_pct = (total_verified / total) * 100.0 if total > 0 else 100.0

            return {
                "total": total,
                "avg_time_sec": round(avg_time or 0.0, 6),
                "min_time_sec": round(min_time or 0.0, 6),
                "verified_pct": round(verified_pct, 1),
                "fastest_algo": fastest_algo
            }
