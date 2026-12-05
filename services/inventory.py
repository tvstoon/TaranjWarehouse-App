import sqlite3
from datetime import datetime
from typing import List, Dict, Tuple, Optional
from database.db import Database


class InventoryService:
    """Inventory and transaction management"""
    
    @staticmethod
    def get_items(where_clause: str = '', order_by: str = 'i.name') -> List[sqlite3.Row]:
        """Get items with joins to categories and brands"""
        sql = f'''
            SELECT 
                i.id, i.name, i.sku, i.barcode, i.qty, i.min_stock,
                i.buy_price, i.sell_price, i.location, i.model, i.specs, i.notes,
                COALESCE(c.name, '') as category,
                COALESCE(b.name, '') as brand,
                i.category_id, i.brand_id, i.created_at
            FROM items i
            LEFT JOIN categories c ON c.id = i.category_id
            LEFT JOIN brands b ON b.id = i.brand_id
            WHERE i.active = 1 {where_clause}
            ORDER BY {order_by}
        '''
        return Database.query(sql)
    
    @staticmethod
    def get_transactions(tx_type: str = None, item_id: int = None, 
                        from_date: str = None, to_date: str = None,
                        tx_id: int = None) -> List[sqlite3.Row]:
        """Get transactions with item details"""
        where_parts = []
        params = []
        
        if tx_type:
            where_parts.append('t.type = ?')
            params.append(tx_type)
        
        if item_id:
            where_parts.append('t.item_id = ?')
            params.append(item_id)
        
        if from_date:
            where_parts.append('t.created_at >= ?')
            params.append(from_date)
        
        if to_date:
            where_parts.append('t.created_at <= ?')
            params.append(to_date)
        
        if tx_id:
            where_parts.append('t.id = ?')
            params.append(tx_id)
        
        where_clause = ' AND '.join(where_parts) if where_parts else '1=1'
        
        sql = f'''
            SELECT 
                t.id, t.type, t.qty, t.balance_after, t.person, t.org,
                t.phone, t.doc_no, t.notes, t.created_at, t.corrects_id,
                i.name as item_name, i.barcode, i.sku,
                COALESCE(b.name, '') as brand,
                COALESCE(c.name, '') as category,
                i.model
            FROM transactions t
            JOIN items i ON i.id = t.item_id
            LEFT JOIN brands b ON b.id = i.brand_id
            LEFT JOIN categories c ON c.id = i.category_id
            WHERE {where_clause}
            ORDER BY t.created_at DESC, t.id DESC
        '''
        
        return Database.query(sql, tuple(params))
    
    @staticmethod
    def register_transactions(tx_type: str, lines: List[Tuple[int, int]], 
                            person: str = '', org: str = '', phone: str = '',
                            doc_no: str = '', notes: str = '') -> Tuple[bool, str, List[int]]:
        """
        Register multiple transactions atomically
        Returns: (success, error_message, transaction_ids)
        """
        conn = Database.get_connection()
        tx_ids = []
        
        try:
            conn.execute('BEGIN TRANSACTION')
            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            for item_id, qty in lines:
                # Get current stock
                cursor = conn.execute('SELECT qty, name FROM items WHERE id = ?', (item_id,))
                row = cursor.fetchone()
                
                if not row:
                    raise ValueError(f'کالا با شناسه {item_id} یافت نشد')
                
                current_qty = row['qty']
                item_name = row['name']
                
                # Validate stock for OUT transactions
                if tx_type == 'OUT' and qty > current_qty:
                    raise ValueError(f'موجودی «{item_name}» فقط {current_qty} عدد است')
                
                # Calculate new quantity
                if tx_type == 'IN':
                    new_qty = current_qty + qty
                elif tx_type == 'OUT':
                    new_qty = current_qty - qty
                else:  # ADJ
                    new_qty = qty  # For adjustments, qty is the new absolute value
                
                # Update item quantity
                conn.execute('UPDATE items SET qty = ? WHERE id = ?', (new_qty, item_id))
                
                # Insert transaction
                cursor = conn.execute('''
                    INSERT INTO transactions(
                        type, item_id, qty, balance_after, person, org, phone, 
                        doc_no, notes, created_at
                    ) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (tx_type, item_id, qty, new_qty, person, org, phone, doc_no, notes, now))
                
                tx_ids.append(cursor.lastrowid)
            
            conn.commit()
            
            # Audit log
            Database.audit(f'Register {tx_type}', f'{len(lines)} items, TX IDs: {tx_ids}')
            
            return True, '', tx_ids
            
        except Exception as e:
            conn.rollback()
            return False, str(e), []
        
        finally:
            conn.close()
    
    @staticmethod
    def check_low_stock(item_id: int) -> Optional[str]:
        """Check if item is low on stock and return alert message"""
        row = Database.query(
            'SELECT name, qty, min_stock FROM items WHERE id = ?',
            (item_id,)
        )
        
        if row and row[0]['qty'] <= row[0]['min_stock']:
            return f"کالای «{row[0]['name']}» رسید به کمتر از حداقل موجودی ({row[0]['min_stock']}). موجودی فعلی: {row[0]['qty']}"
        
        return None
    
    @staticmethod
    def get_low_stock_items() -> List[sqlite3.Row]:
        """Get items where qty <= min_stock and qty > 0"""
        return InventoryService.get_items(
            where_clause='AND i.qty <= i.min_stock AND i.qty > 0',
            order_by='i.qty ASC, i.name'
        )
    
    @staticmethod
    def get_zero_stock_items() -> List[sqlite3.Row]:
        """Get items with zero stock"""
        return InventoryService.get_items(
            where_clause='AND i.qty = 0',
            order_by='i.name'
        )
    
    @staticmethod
    def get_dashboard_stats() -> Dict[str, int]:
        """Get dashboard statistics"""
        return {
            'total_items': Database.scalar('SELECT COUNT(*) FROM items WHERE active = 1') or 0,
            'total_qty': Database.scalar('SELECT SUM(qty) FROM items WHERE active = 1') or 0,
            'low_stock': Database.scalar('SELECT COUNT(*) FROM items WHERE active = 1 AND qty <= min_stock AND qty > 0') or 0,
            'zero_stock': Database.scalar('SELECT COUNT(*) FROM items WHERE active = 1 AND qty = 0') or 0,
        }
    
    @staticmethod
    def get_top_items(limit: int = 10, by_value: bool = False) -> List[sqlite3.Row]:
        """Get top items by quantity or value"""
        if by_value:
            sql = '''
                SELECT name, qty, buy_price, (qty * COALESCE(buy_price, 0)) as value
                FROM items WHERE active = 1 AND qty > 0
                ORDER BY value DESC LIMIT ?
            '''
        else:
            sql = '''
                SELECT name, qty FROM items 
                WHERE active = 1 AND qty > 0
                ORDER BY qty DESC LIMIT ?
            '''
        return Database.query(sql, (limit,))
