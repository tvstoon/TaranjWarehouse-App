import shutil
import sqlite3
from pathlib import Path
from datetime import datetime
from typing import List, Tuple
from database.db import Database


class BackupService:
    """Database backup and restore"""
    
    @staticmethod
    def get_backup_dir() -> Path:
        """Get backup directory path"""
        backup_dir = Database.get_setting('backup_dir', '')
        if not backup_dir:
            backup_dir = str(Database.DATA_DIR / 'Backups')
            Database.set_setting('backup_dir', backup_dir)
        
        path = Path(backup_dir)
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @staticmethod
    def create_backup(kind: str = 'manual') -> Tuple[bool, str]:
        """
        Create database backup
        kind: 'manual', 'auto', 'safety'
        """
        try:
            backup_dir = BackupService.get_backup_dir()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_path = backup_dir / f'warehouse_{timestamp}.db'
            
            # Use SQLite backup API
            source_conn = Database.get_connection()
            backup_conn = sqlite3.connect(str(backup_path))
            
            source_conn.backup(backup_conn)
            
            backup_conn.close()
            source_conn.close()
            
            # Log backup
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            Database.execute(
                'INSERT INTO backups(path, kind, status, message, created_at) VALUES(?, ?, ?, ?, ?)',
                (str(backup_path), kind, 'ok', '', now)
            )
            
            Database.audit('Backup', f'{kind} backup created: {backup_path.name}')
            
            # Prune old backups
            BackupService.prune_backups()
            
            return True, str(backup_path)
            
        except Exception as e:
            # Log failure
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            Database.execute(
                'INSERT INTO backups(path, kind, status, message, created_at) VALUES(?, ?, ?, ?, ?)',
                ('', kind, 'error', str(e), now)
            )
            return False, str(e)
    
    @staticmethod
    def restore_backup(backup_path: str) -> Tuple[bool, str]:
        """Restore database from backup"""
        try:
            if not Path(backup_path).exists():
                return False, 'فایل پشتیبان یافت نشد'
            
            # Create safety backup first
            BackupService.create_backup('safety')
            
            # Close all connections by recreating connection
            # Copy backup over current database
            shutil.copy2(backup_path, Database.DB_PATH)
            
            Database.audit('Restore', f'Restored from {Path(backup_path).name}')
            
            return True, 'بازیابی با موفقیت انجام شد'
            
        except Exception as e:
            return False, f'خطا در بازیابی: {str(e)}'
    
    @staticmethod
    def prune_backups(keep: int = None):
        """Delete old backups, keep last N"""
        if keep is None:
            keep = int(Database.get_setting('backup_keep', '30'))
        
        backups = Database.query(
            'SELECT path FROM backups WHERE status = ? ORDER BY created_at DESC',
            ('ok',)
        )
        
        # Delete old backup files
        for row in backups[keep:]:
            try:
                path = Path(row['path'])
                if path.exists():
                    path.unlink()
            except:
                pass
    
    @staticmethod
    def get_backup_history() -> List[sqlite3.Row]:
        """Get backup history"""
        return Database.query(
            'SELECT * FROM backups ORDER BY created_at DESC LIMIT 50'
        )
    
    @staticmethod
    def should_auto_backup() -> bool:
        """Check if auto backup should run"""
        backup_time = Database.get_setting('backup_time', '23:00')
        hour, minute = map(int, backup_time.split(':'))
        
        now = datetime.now()
        
        # Check if we're in the backup hour
        if now.hour != hour:
            return False
        
        # Check if we already backed up today
        today = now.strftime('%Y-%m-%d')
        last_auto = Database.query(
            "SELECT created_at FROM backups WHERE kind = 'auto' AND created_at LIKE ? ORDER BY created_at DESC LIMIT 1",
            (f'{today}%',)
        )
        
        return len(last_auto) == 0
