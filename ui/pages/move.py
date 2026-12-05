from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                               QTableWidget, QTableWidgetItem, QLineEdit, QTextEdit,
                               QMessageBox, QFileDialog, QFrame)
from PySide6.QtCore import Qt
from services.inventory import InventoryService
from services.barcode import BarcodeService
from services.export import ExportService
from database.db import Database


class MovePage(QWidget):
    """IN/OUT transaction page with cart"""
    
    def __init__(self, is_out=False):
        super().__init__()
        self.is_out = is_out
        self.cart = []  # [(item_id, name, barcode, qty, stock)]
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Title
        title = QLabel('خروج کالا' if is_out else 'ورود کالا')
        title.setProperty('class', 'title')
        layout.addWidget(title)
        
        # Barcode input
        barcode_frame = QFrame()
        barcode_frame.setProperty('class', 'card')
        barcode_layout = QHBoxLayout(barcode_frame)
        
        barcode_label = QLabel('بارکد:')
        self.barcode_edit = QLineEdit()
        self.barcode_edit.setPlaceholderText('اسکن یا وارد کنید...')
        self.barcode_edit.returnPressed.connect(self.process_barcode)
        
        photo_btn = QPushButton('از عکس')
        photo_btn.clicked.connect(self.scan_from_photo)
        
        barcode_layout.addWidget(barcode_label)
        barcode_layout.addWidget(self.barcode_edit, stretch=1)
        barcode_layout.addWidget(photo_btn)
        
        layout.addWidget(barcode_frame)
        
        # Cart
        cart_label = QLabel('لیست اقلام')
        cart_label.setStyleSheet('font-size: 14pt; font-weight: bold;')
        layout.addWidget(cart_label)
        
        self.cart_table = QTableWidget()
        self.cart_table.setColumnCount(5)
        self.cart_table.setHorizontalHeaderLabels(['نام', 'بارکد', 'موجودی فعلی', 'تعداد', 'عملیات'])
        layout.addWidget(self.cart_table)
        
        # Transaction details
        details_frame = QFrame()
        details_frame.setProperty('class', 'card')
        details_layout = QVBoxLayout(details_frame)
        
        if is_out:
            person_layout = QHBoxLayout()
            person_layout.addWidget(QLabel('گیرنده *:'))
            self.person_edit = QLineEdit()
            person_layout.addWidget(self.person_edit)
            details_layout.addLayout(person_layout)
            
            phone_layout = QHBoxLayout()
            phone_layout.addWidget(QLabel('تلفن *:'))
            self.phone_edit = QLineEdit()
            phone_layout.addWidget(self.phone_edit)
            details_layout.addLayout(phone_layout)
            
            org_layout = QHBoxLayout()
            org_layout.addWidget(QLabel('سازمان:'))
            self.org_edit = QLineEdit()
            org_layout.addWidget(self.org_edit)
            details_layout.addLayout(org_layout)
        
        doc_layout = QHBoxLayout()
        doc_layout.addWidget(QLabel('شماره سند:'))
        self.doc_edit = QLineEdit()
        doc_layout.addWidget(self.doc_edit)
        details_layout.addLayout(doc_layout)
        
        notes_layout = QHBoxLayout()
        notes_layout.addWidget(QLabel('یادداشت:'))
        self.notes_edit = QTextEdit()
        self.notes_edit.setMaximumHeight(60)
        notes_layout.addWidget(self.notes_edit)
        details_layout.addLayout(notes_layout)
        
        layout.addWidget(details_frame)
        
        # Register button
        register_btn = QPushButton('ثبت نهایی')
        register_btn.setProperty('class', 'accent')
        register_btn.clicked.connect(self.register)
        layout.addWidget(register_btn)
    
    def process_barcode(self):
        """Process barcode input"""
        code = self.barcode_edit.text().strip()
        if not code:
            return
        
        # Find item by barcode
        items = Database.query(
            'SELECT id, name, barcode, qty FROM items WHERE barcode = ? AND active = 1',
            (code,)
        )
        
        if not items:
            QMessageBox.warning(self, 'خطا', f'کالایی با بارکد «{code}» یافت نشد')
            return
        
        item = items[0]
        self.add_to_cart(item['id'], item['name'], item['barcode'], 1, item['qty'])
        self.barcode_edit.clear()
    
    def scan_from_photo(self):
        """Scan barcode from photo file"""
        path, _ = QFileDialog.getOpenFileName(
            self, 'انتخاب تصویر', '',
            'Images (*.png *.jpg *.jpeg *.bmp)'
        )
        
        if not path:
            return
        
        code = BarcodeService.decode_from_image(path)
        if code:
            self.barcode_edit.setText(code)
            self.process_barcode()
        else:
            QMessageBox.warning(self, 'خطا', 'بارکدی در تصویر یافت نشد')
    
    def add_to_cart(self, item_id, name, barcode, qty, stock):
        """Add item to cart"""
        # Check if item already in cart
        for i, (cid, cname, cbarcode, cqty, cstock) in enumerate(self.cart):
            if cid == item_id:
                new_qty = cqty + qty
                
                if self.is_out and new_qty > stock:
                    QMessageBox.warning(
                        self, 'خطا',
                        f'موجودی «{name}» فقط {stock} عدد است'
                    )
                    return
                
                self.cart[i] = (cid, cname, cbarcode, new_qty, stock)
                self.update_cart_display()
                return
        
        # Add new item
        if self.is_out and qty > stock:
            QMessageBox.warning(
                self, 'خطا',
                f'موجودی «{name}» فقط {stock} عدد است'
            )
            return
        
        self.cart.append((item_id, name, barcode, qty, stock))
        self.update_cart_display()
    
    def update_cart_display(self):
        """Update cart table"""
        self.cart_table.setRowCount(len(self.cart))
        
        for row, (item_id, name, barcode, qty, stock) in enumerate(self.cart):
            self.cart_table.setItem(row, 0, QTableWidgetItem(name))
            self.cart_table.setItem(row, 1, QTableWidgetItem(barcode))
            self.cart_table.setItem(row, 2, QTableWidgetItem(str(stock)))
            self.cart_table.setItem(row, 3, QTableWidgetItem(str(qty)))
            
            remove_btn = QPushButton('حذف')
            remove_btn.setProperty('class', 'danger')
            remove_btn.clicked.connect(lambda checked, r=row: self.remove_from_cart(r))
            self.cart_table.setCellWidget(row, 4, remove_btn)
    
    def remove_from_cart(self, row):
        """Remove item from cart"""
        if 0 <= row < len(self.cart):
            self.cart.pop(row)
            self.update_cart_display()
    
    def register(self):
        """Register transactions"""
        if not self.cart:
            QMessageBox.warning(self, 'خطا', 'لیست اقلام خالی است')
            return
        
        person = ''
        phone = ''
        org = ''
        
        if self.is_out:
            person = self.person_edit.text().strip()
            phone = self.phone_edit.text().strip()
            org = self.org_edit.text().strip()
            
            if not person:
                QMessageBox.warning(self, 'خطا', 'نام گیرنده الزامی است')
                return
            
            if not phone:
                QMessageBox.warning(self, 'خطا', 'شماره تماس الزامی است')
                return
        
        doc_no = self.doc_edit.text().strip()
        notes = self.notes_edit.toPlainText().strip()
        
        # Prepare lines
        lines = [(item_id, qty) for item_id, _, _, qty, _ in self.cart]
        
        # Register
        tx_type = 'OUT' if self.is_out else 'IN'
        success, error, tx_ids = InventoryService.register_transactions(
            tx_type, lines, person, org, phone, doc_no, notes
        )
        
        if not success:
            QMessageBox.critical(self, 'خطا', f'خطا در ثبت:\n{error}')
            return
        
        # Success
        QMessageBox.information(
            self, 'موفق',
            f'ثبت شد: {len(lines)} قلم (تراکنش‌های {", ".join(map(str, tx_ids))})'
        )
        
        # Check low stock alerts
        if self.is_out:
            alerts = []
            for item_id, _, _, _, _ in self.cart:
                alert = InventoryService.check_low_stock(item_id)
                if alert:
                    alerts.append(alert)
            
            if alerts:
                QMessageBox.warning(self, 'هشدار کم‌موجودی', '\n\n'.join(alerts))
            
            # Offer receipt
            reply = QMessageBox.question(
                self, 'رسید',
                'آیا می‌خواهید رسید چاپ شود؟',
                QMessageBox.Yes | QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                try:
                    path = ExportService.create_receipt(tx_ids)
                    QMessageBox.information(self, 'موفق', f'رسید ذخیره شد:\n{path}')
                except Exception as e:
                    QMessageBox.critical(self, 'خطا', f'خطا در ایجاد رسید:\n{str(e)}')
        
        # Clear form
        self.cart.clear()
        self.update_cart_display()
        self.doc_edit.clear()
        self.notes_edit.clear()
        
        if self.is_out:
            self.person_edit.clear()
            self.phone_edit.clear()
            self.org_edit.clear()
    
    def refresh(self):
        """Refresh page"""
        self.cart.clear()
        self.update_cart_display()
