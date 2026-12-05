from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                               QTableWidget, QTableWidgetItem, QLineEdit, QLabel,
                               QDialog, QFormLayout, QComboBox, QSpinBox, QTextEdit,
                               QMessageBox, QFileDialog)
from PySide6.QtCore import Qt
from datetime import datetime
from database.db import Database
from services.inventory import InventoryService
from services.barcode import BarcodeService
from services.export import ExportService
from utils.pdate import PersianDate


class ItemDialog(QDialog):
    """Dialog for adding/editing items"""
    
    def __init__(self, parent=None, item_id=None):
        super().__init__(parent)
        self.item_id = item_id
        self.setWindowTitle('کالا جدید' if item_id is None else 'ویرایش کالا')
        self.setMinimumWidth(500)
        
        layout = QFormLayout(self)
        
        # Form fields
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
        
        # Load categories and brands
        self.category_combo.addItem('-- انتخاب کنید --', 0)
        for cat in Database.query('SELECT id, name FROM categories ORDER BY name'):
            self.category_combo.addItem(cat['name'], cat['id'])
        
        self.brand_combo.addItem('-- انتخاب کنید --', 0)
        for brand in Database.query('SELECT id, name FROM brands ORDER BY name'):
            self.brand_combo.addItem(brand['name'], brand['id'])
        
        # Add fields to form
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
        
        # Buttons
        btn_layout = QHBoxLayout()
        save_btn = QPushButton('ذخیره')
        save_btn.setProperty('class', 'accent')
        save_btn.clicked.connect(self.save)
        cancel_btn = QPushButton('انصراف')
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addRow(btn_layout)
        
        # Load existing item
        if item_id:
            self.load_item()
    
    def load_item(self):
        """Load existing item data"""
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
        
        # Set combo boxes
        if item['category_id']:
            idx = self.category_combo.findData(item['category_id'])
            if idx >= 0:
                self.category_combo.setCurrentIndex(idx)
        
        if item['brand_id']:
            idx = self.brand_combo.findData(item['brand_id'])
            if idx >= 0:
                self.brand_combo.setCurrentIndex(idx)
    
    def save(self):
        """Save item"""
        name = self.name_edit.text().strip()
        if not name:
            QMessageBox.warning(self, 'خطا', 'نام کالا الزامی است')
            return
        
        barcode = self.barcode_edit.text().strip()
        if not barcode:
            barcode = BarcodeService.generate_barcode_number()
        
        # Check barcode uniqueness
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
                # Update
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
                Database.audit('Update Item', f'ID: {self.item_id}, Name: {name}')
            else:
                # Insert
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
                Database.audit('Add Item', f'Name: {name}, Barcode: {barcode}')
            
            self.accept()
            
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره‌سازی:\n{str(e)}')


class ItemsPage(QWidget):
    """Items management page"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel('کالاها و قطعات')
        title.setProperty('class', 'title')
        header.addWidget(title)
        header.addStretch()
        
        # Buttons
        new_btn = QPushButton('کالا جدید')
        new_btn.setProperty('class', 'accent')
        new_btn.clicked.connect(self.add_item)
        
        edit_btn = QPushButton('ویرایش')
        edit_btn.clicked.connect(self.edit_item)
        
        delete_btn = QPushButton('حذف')
        delete_btn.setProperty('class', 'danger')
        delete_btn.clicked.connect(self.delete_item)
        
        excel_btn = QPushButton('خروجی Excel')
        excel_btn.setProperty('class', 'secondary')
        excel_btn.clicked.connect(self.export_excel)
        
        header.addWidget(new_btn)
        header.addWidget(edit_btn)
        header.addWidget(delete_btn)
        header.addWidget(excel_btn)
        
        layout.addLayout(header)
        
        # Search
        search_layout = QHBoxLayout()
        search_label = QLabel('جستجو:')
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('نام، بارکد، مدل...')
        self.search_edit.textChanged.connect(self.load_items)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)
        search_layout.addStretch()
        
        layout.addLayout(search_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'نام', 'SKU', 'بارکد', 'دسته‌بندی', 'برند', 'موجودی', 
            'حداقل', 'محل', 'قیمت خرید', 'قیمت فروش'
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.doubleClicked.connect(self.edit_item)
        
        layout.addWidget(self.table)
        
        self.load_items()
    
    def load_items(self):
        """Load items into table"""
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
            self.table.setItem(row_idx, 6, QTableWidgetItem(str(item['min_stock'])))
            self.table.setItem(row_idx, 7, QTableWidgetItem(item['location'] or ''))
            self.table.setItem(row_idx, 8, QTableWidgetItem(str(item['buy_price'] or '')))
            self.table.setItem(row_idx, 9, QTableWidgetItem(str(item['sell_price'] or '')))
            
            # Store item ID in row
            self.table.item(row_idx, 0).setData(Qt.UserRole, item['id'])
        
        self.table.resizeColumnsToContents()
    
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
            Database.audit('Delete Item', f'ID: {item_id}, Name: {item_name}')
            self.load_items()
    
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
