from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                               QTableWidget, QTableWidgetItem, QComboBox, QLineEdit,
                               QMessageBox)
from PySide6.QtCore import Qt
from services.inventory import InventoryService
from services.export import ExportService
from utils.pdate import PersianDate


class TransactionsPage(QWidget):
    """Transactions list and management"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header = QHBoxLayout()
        title = QLabel('لیست تراکنش‌ها')
        title.setProperty('class', 'title')
        header.addWidget(title)
        header.addStretch()
        
        excel_btn = QPushButton('خروجی Excel')
        excel_btn.setProperty('class', 'secondary')
        excel_btn.clicked.connect(self.export_excel)
        
        pdf_btn = QPushButton('خروجی PDF')
        pdf_btn.setProperty('class', 'secondary')
        pdf_btn.clicked.connect(self.export_pdf)
        
        header.addWidget(excel_btn)
        header.addWidget(pdf_btn)
        
        layout.addLayout(header)
        
        # Filters
        filter_layout = QHBoxLayout()
        
        filter_layout.addWidget(QLabel('نوع:'))
        self.type_combo = QComboBox()
        self.type_combo.addItems(['همه', 'ورود', 'خروج', 'اصلاحیه'])
        self.type_combo.currentIndexChanged.connect(self.load_transactions)
        filter_layout.addWidget(self.type_combo)
        
        filter_layout.addWidget(QLabel('از تاریخ:'))
        self.from_edit = QLineEdit()
        self.from_edit.setPlaceholderText('1403/01/01')
        filter_layout.addWidget(self.from_edit)
        
        filter_layout.addWidget(QLabel('تا تاریخ:'))
        self.to_edit = QLineEdit()
        self.to_edit.setPlaceholderText('1403/12/29')
        filter_layout.addWidget(self.to_edit)
        
        search_btn = QPushButton('جستجو')
        search_btn.clicked.connect(self.load_transactions)
        filter_layout.addWidget(search_btn)
        
        filter_layout.addStretch()
        
        layout.addLayout(filter_layout)
        
        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'شناسه', 'تاریخ', 'نوع', 'کالا', 'تعداد', 'موجودی پس از',
            'گیرنده', 'سازمان', 'شماره سند', 'یادداشت'
        ])
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        
        layout.addWidget(self.table)
        
        self.load_transactions()
    
    def load_transactions(self):
        """Load transactions into table"""
        # Get type filter
        type_text = self.type_combo.currentText()
        tx_type = None
        if type_text == 'ورود':
            tx_type = 'IN'
        elif type_text == 'خروج':
            tx_type = 'OUT'
        elif type_text == 'اصلاحیه':
            tx_type = 'ADJ'
        
        # Get date range
        from_date, to_date = PersianDate.parse_date_range(
            self.from_edit.text().strip(),
            self.to_edit.text().strip()
        )
        
        # Load transactions
        transactions = InventoryService.get_transactions(
            tx_type=tx_type,
            from_date=from_date,
            to_date=to_date
        )
        
        self.table.setRowCount(len(transactions))
        
        type_map = {'IN': 'ورود', 'OUT': 'خروج', 'ADJ': 'اصلاحیه'}
        
        for row_idx, tx in enumerate(transactions):
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(tx['id'])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(PersianDate.to_persian(tx['created_at'])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(type_map.get(tx['type'], tx['type'])))
            self.table.setItem(row_idx, 3, QTableWidgetItem(tx['item_name']))
            self.table.setItem(row_idx, 4, QTableWidgetItem(str(tx['qty'])))
            self.table.setItem(row_idx, 5, QTableWidgetItem(str(tx['balance_after'])))
            self.table.setItem(row_idx, 6, QTableWidgetItem(tx['person'] or ''))
            self.table.setItem(row_idx, 7, QTableWidgetItem(tx['org'] or ''))
            self.table.setItem(row_idx, 8, QTableWidgetItem(tx['doc_no'] or ''))
            self.table.setItem(row_idx, 9, QTableWidgetItem(tx['notes'] or ''))
        
        self.table.resizeColumnsToContents()
    
    def export_excel(self):
        """Export to Excel"""
        rows = self.get_filtered_transactions()
        if not rows:
            QMessageBox.warning(self, 'هشدار', 'داده‌ای برای خروجی وجود ندارد')
            return
        
        try:
            path = ExportService.to_excel(rows, 'transactions', 'لیست تراکنش‌ها')
            QMessageBox.information(self, 'موفق', f'فایل ذخیره شد:\n{path}')
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره:\n{str(e)}')
    
    def export_pdf(self):
        """Export to PDF"""
        rows = self.get_filtered_transactions()
        if not rows:
            QMessageBox.warning(self, 'هشدار', 'داده‌ای برای خروجی وجود ندارد')
            return
        
        try:
            path = ExportService.to_pdf(rows, 'transactions', 'لیست تراکنش‌ها')
            QMessageBox.information(self, 'موفق', f'فایل ذخیره شد:\n{path}')
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره:\n{str(e)}')
    
    def get_filtered_transactions(self):
        """Get current filtered transactions as list of dicts"""
        type_text = self.type_combo.currentText()
        tx_type = None
        if type_text == 'ورود':
            tx_type = 'IN'
        elif type_text == 'خروج':
            tx_type = 'OUT'
        elif type_text == 'اصلاحیه':
            tx_type = 'ADJ'
        
        from_date, to_date = PersianDate.parse_date_range(
            self.from_edit.text().strip(),
            self.to_edit.text().strip()
        )
        
        transactions = InventoryService.get_transactions(
            tx_type=tx_type,
            from_date=from_date,
            to_date=to_date
        )
        
        return [dict(tx) for tx in transactions]
    
    def refresh(self):
        """Refresh page"""
        self.load_transactions()
