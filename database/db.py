import sqlite3
import os
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any


class Database:
    """SQLite database management"""
    
    DATA_DIR = Path(os.getenv('PROGRAMDATA', os.path.expanduser('~'))) / 'TaranjWarehouse'
    DB_PATH = DATA_DIR / 'warehouse.db'
    
    @classmethod
    def init(cls):
        """Initialize database with schema and seed data"""
        cls.DATA_DIR.mkdir(parents=True, exist_ok=True)
        
        conn = cls.get_connection()
        
        # Read and execute schema
        if getattr(sys, 'frozen', False):
            schema_path = Path(sys._MEIPASS) / 'database' / 'schema.sql'
        else:
            schema_path = Path(__file__).parent / 'schema.sql'
            
        with open(schema_path, 'r', encoding='utf-8') as f:
            conn.executescript(f.read())
        
        # Seed initial data
        if cls.get_setting('seeded') is None:
            categories = [
                'هارد SSD', 'هارد HDD', 'رم', 'پردازنده (CPU)', 'کارت گرافیک',
                'مادربرد', 'کارت شبکه', 'کیس', 'منبع تغذیه (پاور)', 'کابل و تبدیل'
            ]
            brands = [
                'Samsung', 'Western Digital', 'Kingston', 'Crucial', 'Seagate',
                'ASUS', 'MSI', 'Gigabyte', 'Intel', 'AMD'
            ]
            
            for cat in categories:
                conn.execute('INSERT OR IGNORE INTO categories(name) VALUES(?)', (cat,))
            
            for brand in brands:
                conn.execute('INSERT OR IGNORE INTO brands(name) VALUES(?)', (brand,))
            
            cls.set_setting('seeded', '1')
            conn.commit()
        
        conn.close()
    
    @staticmethod
    def get_connection() -> sqlite3.Connection:
        """Get database connection with pragmas"""
        conn = sqlite3.connect(str(Database.DB_PATH))
        conn.execute('PRAGMA foreign_keys = ON')
        conn.execute('PRAGMA busy_timeout = 5000')
        conn.row_factory = sqlite3.Row
        return conn
    
    @staticmethod
    def execute(sql: str, params: tuple = ()) -> int:
        """Execute non-query SQL"""
        conn = Database.get_connection()
        cursor = conn.execute(sql, params)
        conn.commit()
        rowcount = cursor.rowcount
        conn.close()
        return rowcount
    
    @staticmethod
    def query(sql: str, params: tuple = ()) -> List[sqlite3.Row]:
        """Execute query and return rows"""
        conn = Database.get_connection()
        cursor = conn.execute(sql, params)
        rows = cursor.fetchall()
        conn.close()
        return rows
    
    @staticmethod
    def scalar(sql: str, params: tuple = ()) -> Any:
        """Execute query and return single value"""
        conn = Database.get_connection()
        cursor = conn.execute(sql, params)
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None
    
    @staticmethod
    def audit(action: str, details: str = ''):
        """Log audit entry"""
        try:
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            Database.execute(
                'INSERT INTO audit_log(action, details, created_at) VALUES(?, ?, ?)',
                (action, details, now)
            )
        except:
            pass  # Don't let audit failures block operations
    
    @staticmethod
    def get_setting(key: str, default: str = '') -> Optional[str]:
        """Get setting value"""
        value = Database.scalar('SELECT v FROM settings WHERE k = ?', (key,))
        return value if value is not None else default
    
    @staticmethod
    def set_setting(key: str, value: str):
        """Set setting value"""
        Database.execute(
            'INSERT OR REPLACE INTO settings(k, v) VALUES(?, ?)',
            (key, value)
        )
