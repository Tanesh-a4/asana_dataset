"""
Database management module.

Handles SQLite database creation, connection, and schema initialization.
"""

import sqlite3
import os
from pathlib import Path
from typing import Optional
from contextlib import contextmanager


class Database:
    """SQLite database manager."""
    
    def __init__(self, db_path: str, schema_path: Optional[str] = None):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file.
            schema_path: Path to schema.sql file. If None, looks in project root.
        """
        self.db_path = Path(db_path)
        self.schema_path = Path(schema_path) if schema_path else self._find_schema_path()
        self._connection: Optional[sqlite3.Connection] = None
    
    def _find_schema_path(self) -> Path:
        """Find the schema.sql file."""
        # Try relative to this file
        project_root = Path(__file__).parent.parent
        schema_path = project_root / "schema.sql"
        
        if schema_path.exists():
            return schema_path
        
        # Try current directory
        if Path("schema.sql").exists():
            return Path("schema.sql")
        
        raise FileNotFoundError("Could not find schema.sql file")
    
    @property
    def connection(self) -> sqlite3.Connection:
        """Get or create database connection."""
        if self._connection is None:
            # Ensure directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            self._connection = sqlite3.connect(str(self.db_path))
            self._connection.row_factory = sqlite3.Row
            
            # Enable foreign keys
            self._connection.execute("PRAGMA foreign_keys = ON")
        
        return self._connection
    
    def close(self):
        """Close database connection."""
        if self._connection:
            self._connection.close()
            self._connection = None
    
    def initialize_schema(self):
        """Create all tables from schema.sql."""
        print(f"Initializing database schema from {self.schema_path}")
        
        with open(self.schema_path, 'r') as f:
            schema_sql = f.read()
        
        # Execute the schema
        self.connection.executescript(schema_sql)
        self.connection.commit()
        
        print("Schema initialized successfully")
    
    def reset(self):
        """Drop and recreate the database."""
        self.close()
        
        if self.db_path.exists():
            os.remove(self.db_path)
            print(f"Removed existing database: {self.db_path}")
        
        self.initialize_schema()
    
    def get_table_counts(self) -> dict:
        """Get row counts for all tables."""
        cursor = self.connection.cursor()
        
        # Get all table names
        cursor.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        tables = [row[0] for row in cursor.fetchall()]
        
        counts = {}
        for table in tables:
            cursor.execute(f"SELECT COUNT(*) FROM {table}")
            counts[table] = cursor.fetchone()[0]
        
        return counts
    
    def print_summary(self):
        """Print a summary of database contents."""
        counts = self.get_table_counts()
        
        print("\n" + "=" * 50)
        print("DATABASE SUMMARY")
        print("=" * 50)
        
        total = 0
        for table, count in sorted(counts.items()):
            print(f"  {table}: {count:,}")
            total += count
        
        print("-" * 50)
        print(f"  Total records: {total:,}")
        print("=" * 50 + "\n")
    
    @contextmanager
    def transaction(self):
        """Context manager for database transactions."""
        try:
            yield self.connection
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            raise e
    
    def vacuum(self):
        """Compact the database."""
        print("Compacting database...")
        self.connection.execute("VACUUM")
        print("Database compacted")
    
    def analyze(self):
        """Update database statistics."""
        print("Analyzing database...")
        self.connection.execute("ANALYZE")
        print("Database analyzed")


def create_database(
    output_path: str = "output/asana_simulation.sqlite",
    schema_path: Optional[str] = None,
    reset: bool = True
) -> Database:
    """
    Create and initialize a new database.
    
    Args:
        output_path: Path for the SQLite database file.
        schema_path: Path to schema.sql file.
        reset: If True, drop existing database.
        
    Returns:
        Initialized Database instance.
    """
    db = Database(output_path, schema_path)
    
    if reset:
        db.reset()
    elif not db.db_path.exists():
        db.initialize_schema()
    
    return db
