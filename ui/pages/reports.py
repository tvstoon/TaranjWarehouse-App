from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                               QListWidget, QTableWidget, QTableWidgetItem, QLineEdit,
                               QMessageBox, QFrame)
from PySide6.QtCore import Qt
from services.inventory import InventoryService
from services.export import ExportService
from database.db import Database
from utils.pdate import PersianDate


class ReportsPage(QWidget):
    """Reports generation page"""
    
    def __init__(self):
        super().__init__()
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Left: Report list
        left_panel = QFrame()
        left_panel.setProperty('class', 'card')
        left_panel.setMaximumWidth(300)
        left_layout = QVBoxLayout(left_panel)
        
        list_title = QLabel('گزارش‌ها')
        list_title.setProperty('class', 'subtitle')
        left_layout.addWidget(list_title)
        
        self.report_list = QListWidget()
        self.report_list.addItems([
            'گزارش موجودی فعلی انبار',
            'موجودی بر اساس برند',
            'موجودی بر اساس دسته‌بندی',
            'گزارش تمام ورودها',
            'گزارش تمام خروج‌ها',
            'خروج کالا بر اساس نام گیرنده',
            'ورود و خروج در بازه زمانی',
            'کالاهای کم‌موجود',
            'کالاهای بدون موجودی',
        ])
        self.report_list.currentRowChanged.connect(self.on_report_changed)
        left_layout.addWidget(self.report_list)
        
        layout.addWidget(left_panel)
        
        # Right: Report display
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        
        # Header
        header = QHBoxLayout()
        self.report_title = QLabel('گزارش موجودی فعلی انبار')
        self.report_title.setProperty('class', 'title')
        header.addWidget(self.report_title)
        header.addStretch()
        
        excel_btn = QPushButton('خروجی Excel')
        excel_btn.setProperty('class', 'secondary')
        excel_btn.clicked.connect(self.export_excel)
        
        pdf_btn = QPushButton('خروجی PDF')
        pdf_btn.setProperty('class', 'secondary')
        pdf_btn.clicked.connect(self.export_pdf)
        
        header.addWidget(excel_btn)
        header.addWidget(pdf_btn)
        
        right_layout.addLayout(header)
        
        # Date filters
        self.date_panel = QFrame()
        date_layout = QHBoxLayout(self.date_panel)
        date_layout.addWidget(QLabel('از تاریخ:'))
        self.from_edit = QLineEdit()
        self.from_edit.setPlaceholderText('1403/01/01')
        date_layout.addWidget(self.from_edit)
        
        date_layout.addWidget(QLabel('تا تاریخ:'))
        self.to_edit = QLineEdit()
        self.to_edit.setPlaceholderText('1403/12/29')
        date_layout.addWidget(self.to_edit)
        
        generate_btn = QPushButton('تولید گزارش')
        generate_btn.setProperty('class', 'accent')
        generate_btn.clicked.connect(self.generate_report)
        date_layout.addWidget(generate_btn)
        
        date_layout.addStretch()
        
        right_layout.addWidget(self.date_panel)
        self.date_panel.hide()
        
        # Table
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        right_layout.addWidget(self.table)
        
        self.count_label = QLabel()
        right_layout.addWidget(self.count_label)
        
        layout.addWidget(right_panel, stretch=1)
        
        # Initial report
        self.report_list.setCurrentRow(0)
        self.current_data = []
    
    def on_report_changed(self, index):
        """Handle report selection change"""
        if index < 0:
            return
        
        titles = [
            'گزارش موجودی فعلی انبار',
            'موجودی بر اساس برند',
            'موجودی بر اساس دسته‌بندی',
            'گزارش تمام ورودها',
            'گزارش تمام خروج‌ها',
            'خروج کالا بر اساس نام گیرنده',
            'ورود و خروج در بازه زمانی',
            'کالاهای کم‌موجود',
            'کالاهای بدون موجودی',
        ]
        
        self.report_title.setText(titles[index])
        
        # Show/hide date filters
        date_reports = [3, 4, 5, 6]
        if index in date_reports:
            self.date_panel.show()
        else:
            self.date_panel.hide()
            self.generate_report()
    
    def generate_report(self):
        """Generate selected report"""
        index = self.report_list.currentRow()
        
        from_date, to_date = None, None
        if self.date_panel.isVisible():
            from_date, to_date = PersianDate.parse_date_range(
                self.from_edit.text().strip(),
                self.to_edit.text().strip()
            )
        
        try:
            if index == 0:
                # Current inventory
                data = InventoryService.get_items()
            elif index == 1:
                # By brand
                data = Database.query('''
                    SELECT COALESCE(b.name, 'بدون برند') as برند,
                           COUNT(*) as "تعداد انواع کالا",
                           SUM(i.qty) as "مجموع موجودی",
                           SUM(i.qty * COALESCE(i.buy_price, 0)) as "ارزش تقریبی"
                    FROM items i
                    LEFT JOIN brands b ON b.id = i.brand_id
                    WHERE i.active = 1
                    GROUP BY b.id
                    ORDER BY "مجموع موجودی" DESC
                ''')
            elif index == 2:
                # By category
                data = Database.query('''
                    SELECT COALESCE(c.name, 'بدون دسته‌بندی') as دسته‌بندی,
                           COUNT(*) as "تعداد انواع کالا",
                           SUM(i.qty) as "مجموع موجودی",
                           SUM(i.qty * COALESCE(i.buy_price, 0)) as "ارزش تقریبی"
                    FROM items i
                    LEFT JOIN categories c ON c.id = i.category_id
                    WHERE i.active = 1
                    GROUP BY c.id
                    ORDER BY "مجموع موجودی" DESC
                ''')
            elif index == 3:
                # All IN
                data = InventoryService.get_transactions('IN', from_date=from_date, to_date=to_date)
            elif index == 4:
                # All OUT
                data = InventoryService.get_transactions('OUT', from_date=from_date, to_date=to_date)
            elif index == 5:
                # OUT by person
                data = Database.query('''
                    SELECT COALESCE(person, '') as "نام گیرنده",
                           COALESCE(org, '') as "شرکت یا سازمان",
                           COALESCE(phone, '') as تلفن,
                           COUNT(*) as "تعداد دفعات",
                           SUM(qty) as "مجموع تعداد"
                    FROM transactions
                    WHERE type = 'OUT' AND created_at >= ? AND created_at <= ?
                    GROUP BY person, org, phone
                    ORDER BY "مجموع تعداد" DESC
                ''', (from_date or '0000-01-01', to_date or '9999-12-31'))
            elif index == 6:
                # All transactions
                data = InventoryService.get_transactions(from_date=from_date, to_date=to_date)
            elif index == 7:
                # Low stock
                data = InventoryService.get_low_stock_items()
            elif index == 8:
                # Zero stock
                data = InventoryService.get_zero_stock_items()
            else:
                data = []
            
            self.current_data = [dict(row) for row in data]
            self.display_data(self.current_data)
            
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در تولید گزارش:\n{str(e)}')
    
    def display_data(self, data):
        """Display data in table"""
        if not data:
            self.table.setRowCount(0)
            self.table.setColumnCount(0)
            self.count_label.setText('داده‌ای یافت نشد')
            return
        
        # Set columns
        columns = list(data[0].keys())
        if 'id' in columns:
            columns.remove('id')
        
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels(columns)
        self.table.setRowCount(len(data))
        
        # Fill data
        for row_idx, row_data in enumerate(data):
            for col_idx, col_name in enumerate(columns):
                value = row_data.get(col_name, '')
                if isinstance(value, (int, float)):
                    value = PersianDate.to_persian_digits(str(value))
                else:
                    value = str(value or '')
                
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(value))
        
        self.table.resizeColumnsToContents()
        self.count_label.setText(f'{PersianDate.to_persian_digits(str(len(data)))} ردیف')
    
    def export_excel(self):
        """Export to Excel"""
        if not self.current_data:
            QMessageBox.warning(self, 'هشدار', 'ابتدا گزارش را تولید کنید')
            return
        
        try:
            title = self.report_title.text()
            path = ExportService.to_excel(self.current_data, 'report', title)
            QMessageBox.information(self, 'موفق', f'فایل ذخیره شد:\n{path}')
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره:\n{str(e)}')
    
    def export_pdf(self):
        """Export to PDF"""
        if not self.current_data:
            QMessageBox.warning(self, 'هشدار', 'ابتدا گزارش را تولید کنید')
            return
        
        try:
            title = self.report_title.text()
            path = ExportService.to_pdf(self.current_data, 'report', title)
            QMessageBox.information(self, 'موفق', f'فایل ذخیره شد:\n{path}')
        except Exception as e:
            QMessageBox.critical(self, 'خطا', f'خطا در ذخیره:\n{str(e)}')
    
    def refresh(self):
        """Refresh page"""
        self.generate_report()
