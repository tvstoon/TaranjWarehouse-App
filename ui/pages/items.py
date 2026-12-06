from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                               QDialog, QFormLayout, QComboBox, QSpinBox, QTextEdit,
                               QMessageBox, QFileDialog, QHeaderView, QFrame)
from PySide6.QtCore import Qt
from datetime import datetime
from database.db import Database
from services.inventory import InventoryService
from services.barcode import BarcodeService
from services.export import ExportService
from utils.pdate import PersianDate
import pandas as pd


class QuickActionWidget(QWidget):
    """Widget containing (+) and (-) buttons for quick stock adjustment"""
    def __init__(self, item_id, item_name, current_qty, parent_callback):
        super().__init__()
        self.item_id = item_id
        self.item_name = item_name
        self.current_qty = current_qty
        self.parent_callback = parent_callback
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(4, 0, 4, 0)
        layout.setSpacing(4)
        
        # Decrease button
        minus_btn = QPushButton('−')
        minus_btn.setProperty('class', 'icon-btn')
        minus_btn.setToolTip('کاهش موجودی')
        minus_btn.setFixedSize(28, 28)
        minus_btn.setStyleSheet('''
            QPushButton {
                font-size: 16pt;
                font-weight: bold;
                background-color: rgba(214, 69, 69, 0.15);
                border: 1px solid rgba(214, 69, 69, 0.30);
                color: #D64545;
            }
            QPushButton:hover {
                background-color: rgba(214, 69, 69, 0.25);
                border-color: #D64545;
            }
        ''')
        minus_btn.clicked.connect(self.decrease_stock)
        
        # Increase button
        plus_btn = QPushButton('+')
        plus_btn.setProperty('class', 'icon-btn')
        plus_btn.setToolTip('افزایش موجودی')
        plus_btn.setFixedSize(28, 28)
        plus_btn.setStyleSheet('''
            QPushButton {
                font-size: 16pt;
                font-weight: bold;
                background-color: rgba(46, 158, 107, 0.15);
                border: 1px solid rgba(46, 158, 107, 0.30);
                color: #2E9E6B;
            }
            QPushButton:hover {
                background-color: rgba(46, 158, 107, 0.25);
                border-color: #2E9E6B;
            }
        ''')
        plus_btn.clicked.connect(self.increase_stock)
        
        layout.addWidget(minus_btn)
        layout.addWidget(plus_btn)
    
    def increase_stock(self):
        """Increase stock by 1 using real transaction"""
        try:
            # Create IN transaction using InventoryService
            transaction_data = [{
                'item_id': self.item_id,
                'qty': 1,
                'notes': 'افزایش سریع موجودی'
            }]
            
            InventoryService.register_transactions('IN', transaction_data)
            
            QMessageBox.information(
                self,
                'موفقیت',
                f'موجودی {self.item_name} با موفقیت افزایش یافت'
            )
            
            # Refresh parent table
            self.parent_callback()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                'خطا',
                f'خطا در افزایش موجودی:\n{str(e)}'
            )
    
    def decrease_stock(self):
        """Decrease stock by 1 with confirmation"""
        # Check current stock
        item = Database.query('SELECT qty FROM items WHERE id = ?', (self.item_id,))
        if not item or item[0]['qty'] < 1:
            QMessageBox.warning(
                self,
                'هشدار',
                'موجودی فعلی صفر است و نمی‌توان آن را کاهش داد'
            )
            return
        
        # Confirmation dialog
        reply = QMessageBox.question(
            self,
            'تأیید کاهش موجودی',
            f'آیا از کاهش موجودی «{self.item_name}» اطمینان دارید؟\n\n'
            f'موجودی فعلی: {item[0]["qty"]} عدد\n'
            f'موجودی جدید: {item[0]["qty"] - 1} عدد',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        try:
            # Create OUT transaction using InventoryService
            transaction_data = [{
                'item_id': self.item_id,
                'qty': 1,
                'person': 'کاهش سریع',
                'phone': '',
                'notes': 'کاهش سریع موجودی'
            }]
            
            InventoryService.register_transactions('OUT', transaction_data)
            
            QMessageBox.information(
                self,
                'موفقیت',
                f'موجودی {self.item_name} با موفقیت کاهش یافت'
            )
            
            # Refresh parent table
            self.parent_callback()
            
        except Exception as e:
            QMessageBox.critical(
                self,
                'خطا',
                f'خطا در کاهش موجودی:\n{str(e)}'
            )


class ItemDialog(QDialog):
    def __init__(self, parent=None, item_id=None):
        super().__init__(parent)
        self.item_id = item_id
        self.setWindowTitle('کالا جدید' if item_id is None else 'ویرایش کالا')
        self.setMinimumWidth(550)
        layout = QFormLayout(self)
        layout.setSpacing(12)
        
        self.name_edit = QLineEdit()
        self.sku_edit = QLineEdit()
        self.barcode_edit = QLineEdit()
        self.category_combo = QComboBox()
        self.brand_combo = QComboBox()
        self.model_edit = QLineEdit()
        self.specs_edit = QTextEdit()
        self.specs_edit.setMaximumHeight(80)
        self.qty_spin = QSpinBox()
        self.qty_spin.setMaximum(999999)
        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setMaximum(999999)
        self.min_stock_spin.setValue(1)
        self.buy_price_spin = QSpinBox()
        self.buy_price_spin.setMaximum(999999999)
        self.sell_price_spin = QSpinBox()
        self.sell_price_spin.setMaximum(999999999)
        self.location_edit = QLineEdit()
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(80)
        
        self.category_combo.addItem('-- انتخاب کنید --', 0)
        for cat in Database.query('SELECT id, name FROM categories ORDER BY name'):
            self.category_combo.addItem(cat['name'], cat['id'])
        
        self.brand_combo.addItem('-- انتخاب کنید --', 0)
        for brand in Database.query('SELECT id, name FROM brands ORDER BY name'):
            self.brand_combo.addItem(brand['name'], brand['id'])
        
        layout.addRow('نام *:', self.name_edit)
        layout.addRow('SKU:', self.sku_edit)
        layout.addRow('بارکد:', self.barcode_edit)
        layout.addRow('دسته‌بندی:', self.category_combo)
        layout.addRow('برند:', self.brand_combo)
        layout.addRow('مدل:', self.model_edit)
        layout.addRow('مشخصات:', self.specs_edit)
        layout.addRow('موجودی:', self.qty_spin)
        layout.addRow('حداقل موجودی *:', self.min_stock_spin)
        layout.addRow('قیمت خرید:', self.buy_price_spin)
        layout.addRow('قیمت فروش:', self.sell_price_spin)
        layout.addRow('محل انبار:', self.location_edit)
        layout.addRow('یادداشت:', self.notes_edit)
        
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('💾 ذخیره')
        save_btn.setProperty('class', 'accent')
        save_btn.clicked.connect(self.save)
        cancel_btn = QPushButton('انصراف')
        cancel_btn.setProperty('class', 'secondary')
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addStretch()
        btn_layout.addWidget(cancel_btn)
        btn_layout.addWidget(save_btn)
        layout.addRow(btn_layout)
        
        if item_id:
            self.load_item()
    
    def load_item(self):
        item = Database.query('SELECT * FROM items WHERE id = ?', (self.item_id,))
        if not item:
            return
        item = item[0]
        self.name_edit.setText(item['name'] or '')
        self.sku_edit.setText(item['sku'] or '')
        self.barcode_edit.setText(item['barcode'] or '')
        self.model_edit.setText(item['model'] or '')
        self.specs_edit.setPlainText(item['specs'] or '')
        self.qty_spin.setValue(item['qty'])
        self.min_stock_spin.setValue(item['min_stock'])
        self.buy_price_spin.setValue(item['buy_price'] or 0)
        self.sell_price_spin.setValue(item['sell_price'] or 0)
        self.location_edit.setText(item['location'] or '')
        self.notes_edit.setPlainText(item['notes'] or '')
        
        if item['category_id']:
            idx = self.category_combo.findData(item['category_id'])
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
        
        if item['brand_id']:
            idx = self.brand_combo.findData(item['brand_id'])
            if idx >= 0:
                self.brand_combo.setCurrentIndex(idx)
    
    def save(self):
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, 'خطا', 'نام کالا الزامی است')
            return
        
        barcode = self.barcode_edit.text().strip()
        if not barcode:
            barcode = BarcodeService.generate_barcode_number()
        
        existing = Database.query(
            'SELECT id FROM items WHERE barcode = ? AND id != ?',
            (barcode, self.item_id or 0)
        )
        if existing:
            QMessageBox.warning(self, 'خطا', 'این بارکد قبلاً استفاده شده است')
            return
        
        category_id = self.category_combo.currentData()
        if category_id == 0:
            category_id = None
        
        brand_id = self.brand_combo.currentData()
        if brand_id == 0:
            brand_id = None
        
        now = PersianDate.now()
        
        try:
            if self.item_id:
                Database.execute('''
                    UPDATE items SET name=?, sku=?, barcode=?, category_id=?, brand_id=?,
                    model=?, specs=?, qty=?, min_stock=?, buy_price=?, sell_price=?,
                    location=?, notes=?
                    WHERE id=?
                ''', (
                    name, self.sku_edit.text().strip() or None, barcode, category_id, brand_id,
                    self.model_edit.text().strip() or None, self.specs_edit.toPlainText().strip() or None,
                    self.qty_spin.value(), self.min_stock_spin.value(),
                    self.buy_price_spin.value() or None, self.sell_price_spin.value() or None,
                    self.location_edit.text().strip() or None, self.notes_edit.toPlainText().strip() or None,
                    self.item_id
                ))
            else:
                Database.execute('''
                    INSERT INTO items(name, sku, barcode, category_id, brand_id, model, specs,
                    qty, min_stock, buy_price, sell_price, location, notes, active, created_at)
                    VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?)
                ''', (
                    name, self.sku_edit.text().strip() or None, barcode, category_id, brand_id,
                    self.model_edit.text().strip() or None, self.specs_edit.toPlainText().strip() or None,
                    self.qty_spin.value(), self.min_stock_spin.value(),
                    self.buy_price_spin.value() or None, self.sell_price_spin.value() or None,
                    self.location_edit.text().strip() or None, self.notes_edit.toPlainText().strip() or None,
                    now
                ))
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره‌سازی:\n{str(e)}')


class ItemsPage(QWidget):
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        
        # Header with actions
        header = QHBoxLayout()
        
        title = QLabel('📦 مدیریت کالاها و قطعات')
        title.setProperty('class', 'title')
        header.addWidget(title)
        header.addStretch()
        
        new_btn = QPushButton('➕ کالا جدید')
        new_btn.setProperty('class', 'accent')
        new_btn.clicked.connect(self.add_item)
        
        edit_btn = QPushButton('✏️ ویرایش')
        edit_btn.clicked.connect(self.edit_item)
        
        delete_btn = QPushButton('🗑️ حذف')
        delete_btn.setProperty('class', 'danger')
        delete_btn.clicked.connect(self.delete_item)
        
        header.addWidget(new_btn)
        header.addWidget(edit_btn)
        header.addWidget(delete_btn)
        
        layout.addLayout(header)
        
        # Secondary actions
        actions_row = QHBoxLayout()
        actions_row.addStretch()
        
        import_excel_btn = QPushButton('📥 ورود از اکسل')
        import_excel_btn.setProperty('class', 'secondary')
        import_excel_btn.clicked.connect(self.import_from_excel)
        
        excel_btn = QPushButton('📊 خروجی Excel')
        excel_btn.setProperty('class', 'secondary')
        excel_btn.clicked.connect(self.export_excel)
        
        clear_all_btn = QPushButton('🗑️ پاک کردن همه')
        clear_all_btn.setProperty('class', 'danger')
        clear_all_btn.clicked.connect(self.clear_all_items)
        
        actions_row.addWidget(import_excel_btn)
        actions_row.addWidget(excel_btn)
        actions_row.addWidget(clear_all_btn)
        
        layout.addLayout(actions_row)
        
        # Search
        search_frame = QFrame()
        search_frame.setProperty('class', 'card')
        search_layout = QHBoxLayout(search_frame)
        
        search_label = QLabel('🔍 جستجو:')
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('نام، بارکد، مدل، SKU...')
        self.search_edit.textChanged.connect(self.load_items)
        
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)
        
        layout.addWidget(search_frame)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            'نام', 'SKU', 'بارکد', 'دسته‌بندی', 'برند', 
            'موجودی', 'عملیات سریع', 'حداقل', 'محل', 'قیمت خرید', 'قیمت فروش'
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_item)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.setAlternatingRowColors(True)
        
        layout.addWidget(self.table)
        
        self.load_items()
    
    def load_items(self):
        """Load items into table with quick action buttons"""
        search = self.search_edit.text().strip()
        where = ''
        
        if search:
            where = f"AND (i.name LIKE '%{search}%' OR i.barcode LIKE '%{search}%' OR i.model LIKE '%{search}%' OR i.sku LIKE '%{search}%')"
        
        items = InventoryService.get_items(where_clause=where)
        
        self.table.setRowCount(len(items))
        
        for row_idx, item in enumerate(items):
            self.table.setItem(row_idx, 0, QTableWidgetItem(item['name']))
            self.table.setItem(row_idx, 1, QTableWidgetItem(item['sku'] or ''))
            self.table.setItem(row_idx, 2, QTableWidgetItem(item['barcode']))
            self.table.setItem(row_idx, 3, QTableWidgetItem(item['category']))
            self.table.setItem(row_idx, 4, QTableWidgetItem(item['brand']))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(item['qty'])))
            
            # Add quick action buttons in column 6
            action_widget = QuickActionWidget(
                item['id'], 
                item['name'], 
                item['qty'],
                self.load_items
            )
            self.table.setCellWidget(row_idx, 6, action_widget)
            
            self.table.setItem(row_idx, 7, QTableWidgetItem(str(item['min_stock'])))
            self.table.setItem(row_idx, 8, QTableWidgetItem(item['location'] or ''))
            self.table.setItem(row_idx, 9, QTableWidgetItem(str(item['buy_price'] or '')))
            self.table.setItem(row_idx, 10, QTableWidgetItem(str(item['sell_price'] or '')))
            
            self.table.item(row_idx, 0).setData(Qt.UserRole, item['id'])
        
        self.table.resizeColumnsToContents()
        self.table.setColumnWidth(6, 80)  # Fixed width for action buttons
    
    def add_item(self):
        """Add new item"""
        dialog = ItemDialog(self)
        if dialog.exec():
            self.load_items()
    
    def edit_item(self):
        """Edit selected item"""
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, 'هشدار', 'لطفاً یک ردیف را انتخاب کنید')
            return
        
        item_id = self.table.item(row, 0).data(Qt.UserRole)
        dialog = ItemDialog(self, item_id)
        if dialog.exec():
            self.load_items()
    
    def delete_item(self):
        """Delete selected item (soft delete)"""
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, 'هشدار', 'لطفاً یک ردیف را انتخاب کنید')
            return
        
        item_id = self.table.item(row, 0).data(Qt.UserRole)
        item_name = self.table.item(row, 0).text()
        
        reply = QMessageBox.question(
            self, 'تأیید',
            f'آیا از حذف کالای «{item_name}» اطمینان دارید؟',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            Database.execute('UPDATE items SET active = 0 WHERE id = ?', (item_id,))
            self.load_items()
    
    def clear_all_items(self):
        """Clear all items (soft delete all)"""
        reply = QMessageBox.warning(
            self, 'هشدار شدید',
            '⚠️ آیا از پاک کردن تمام کالاها اطمینان دارید؟\n\n'
            'این عملیات همه کالاها را غیرفعال می‌کند.\n'
            'این عملیات قابل بازگشت نیست!',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                Database.execute('UPDATE items SET active = 0 WHERE active = 1')
                self.load_items()
                QMessageBox.information(self, 'موفق', 'تمام کالاها پاک شدند')
            except Exception as e:
                QMessageBox.critical(self, 'خطا', f'خطا در پاک کردن:\n{str(e)}')
    
    def import_from_excel(self):
        """Import items from Excel file"""
        path, _ = QFileDialog.getOpenFileName(
            self, 'انتخاب فایل اکسل', '',
            'Excel Files (*.xlsx *.xls)'
        )
        
        if not path:
            return
        
        try:
            df = pd.read_excel(path)
            df.columns = df.columns.str.lower().str.strip()
            
            required_cols = ['name', 'barcode']
            if not all(col in df.columns for col in required_cols):
                QMessageBox.warning(
                    self, 'خطا',
                    f'فایل اکسل باید حداقل ستون‌های زیر را داشته باشد:\n{", ".join(required_cols)}'
                )
                return
            
            imported = 0
            duplicates = 0
            errors = []
            
            for idx, row in df.iterrows():
                try:
                    name = str(row.get('name', '')).strip()
                    barcode = str(row.get('barcode', '')).strip()
                    
                    if not name or not barcode:
                        continue
                    
                    existing = Database.query('SELECT id FROM items WHERE barcode = ?', (barcode,))
                    if existing:
                        duplicates += 1
                        continue
                    
                    sku = str(row.get('sku', '')).strip() or None
                    qty = int(row.get('qty', 0)) if pd.notna(row.get('qty')) else 0
                    min_stock = int(row.get('min_stock', 1)) if pd.notna(row.get('min_stock')) else 1
                    
                    now = PersianDate.now()
                    Database.execute('''
                        INSERT INTO items(name, sku, barcode, qty, min_stock, active, created_at)
                        VALUES(?, ?, ?, ?, ?, 1, ?)
                    ''', (name, sku, barcode, qty, min_stock, now))
                    
                    imported += 1
                    
                except Exception as e:
                    errors.append(f'ردیف {idx + 2}: {str(e)}')
            
            message = f'ورود انجام شد:\n• وارد شده: {imported}\n• تکراری: {duplicates}'
            if errors:
                message += f'\n• خطا: {len(errors)}'
            
            QMessageBox.information(self, 'نتیجه ورود', message)
            self.load_items()
            
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در خواندن فایل اکسل:\n{str(e)}')
    
    def export_excel(self):
        """Export items to Excel"""
        items = InventoryService.get_items()
        data = [dict(item) for item in items]
        
        try:
            path = ExportService.to_excel(data, 'items', 'لیست کالاها')
            QMessageBox.information(self, 'موفق', f'فایل ذخیره شد:\n{path}')
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره فایل:\n{str(e)}')
    
    def refresh(self):
        """Refresh page"""
        self.load_items()
