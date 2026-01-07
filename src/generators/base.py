"""
Base generator class with common functionality.
"""

import sqlite3
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Any, Dict, Optional
from datetime import datetime

from ..config import Settings
from ..utils import generate_gid, generate_timestamp

logger = logging.getLogger(__name__)


class BaseGenerator(ABC):
    """Base class for all entity generators."""
    
    def __init__(
        self,
        settings: Settings,
        db_connection: sqlite3.Connection
    ):
        """
        Initialize the generator.
        
        Args:
            settings: Application settings
            db_connection: SQLite database connection
        """
        self.settings = settings
        self.db = db_connection
        self.generated_count = 0
    
    @abstractmethod
    def generate(self, **kwargs) -> List[Any]:
        """
        Generate entities.
        
        Returns:
            List of generated entity objects
        """
        pass
    
    def insert_batch(
        self,
        table: str,
        columns: List[str],
        records: List[tuple],
        batch_size: Optional[int] = None
    ) -> int:
        """
        Insert records in batches.
        
        Args:
            table: Table name
            columns: Column names
            records: List of tuples with values
            batch_size: Records per batch (defaults to settings)
            
        Returns:
            Number of records inserted
        """
        if not records:
            return 0
        
        batch_size = batch_size or self.settings.db_batch_size
        
        placeholders = ", ".join(["?" for _ in columns])
        column_str = ", ".join(columns)
        sql = f"INSERT OR IGNORE INTO {table} ({column_str}) VALUES ({placeholders})"
        
        cursor = self.db.cursor()
        inserted = 0
        
        for i in range(0, len(records), batch_size):
            batch = records[i:i + batch_size]
            try:
                cursor.executemany(sql, batch)
                inserted += cursor.rowcount
            except sqlite3.Error as e:
                logger.error(f"Error inserting into {table}: {e}")
                logger.debug(f"Failed batch: {batch[:5]}...")
        
        self.db.commit()
        return inserted
    
    def get_existing_ids(self, table: str, id_column: str = "gid") -> set:
        """
        Get all existing IDs from a table.
        
        Args:
            table: Table name
            id_column: ID column name
            
        Returns:
            Set of existing IDs
        """
        cursor = self.db.cursor()
        cursor.execute(f"SELECT {id_column} FROM {table}")
        return {row[0] for row in cursor.fetchall()}
    
    def get_count(self, table: str) -> int:
        """Get record count from a table."""
        cursor = self.db.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        return cursor.fetchone()[0]
    
    def get_random_from_table(
        self,
        table: str,
        id_column: str = "gid",
        count: int = 1,
        where: Optional[str] = None
    ) -> List[str]:
        """
        Get random IDs from a table.
        
        Args:
            table: Table name
            id_column: ID column name
            count: Number of random IDs
            where: Optional WHERE clause
            
        Returns:
            List of random IDs
        """
        cursor = self.db.cursor()
        
        sql = f"SELECT {id_column} FROM {table}"
        if where:
            sql += f" WHERE {where}"
        sql += f" ORDER BY RANDOM() LIMIT {count}"
        
        cursor.execute(sql)
        return [row[0] for row in cursor.fetchall()]
    
    def generate_gid(self) -> str:
        """Generate a unique GID."""
        return generate_gid()
    
    def generate_timestamp(self, **kwargs) -> str:
        """Generate a timestamp."""
        return generate_timestamp(**kwargs)
    
    def log_progress(self, entity_type: str, count: int, total: int):
        """Log generation progress."""
        percent = (count / total * 100) if total > 0 else 100
        logger.info(f"Generated {count}/{total} {entity_type} ({percent:.1f}%)")
