from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
                               QLineEdit, QTextEdit, QSpinBox, QMessageBox, QFileDialog,
                               QFormLayout, QFrame, QTableWidget, QTableWidgetItem)
from PySide6.QtCore import Qt
from database.db import Database
from services.backup import BackupService
from ui.theme import Theme
from utils.pdate import PersianDate


class SettingsPage(QWidget):
    """Settings and configuration page"""
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Title
        title = QLabel('تنظیمات')
        title.setProperty('class', 'title')
        layout.addWidget(title)
        
        # Company Info Section
        company_frame = QFrame()
        company_frame.setProperty('class', 'card')
        company_layout = QFormLayout(company_frame)
        
        section_title = QLabel('اطلاعات شرکت')
        section_title.setStyleSheet('font-size: 14pt; font-weight: bold;')
        company_layout.addRow(section_title)
        
        self.company_name_edit = QLineEdit()
        self.company_name_edit.setText(Database.get_setting('company_name', 'شرکت فناوری ترنج'))
        company_layout.addRow('نام شرکت:', self.company_name_edit)
        
        self.company_phone_edit = QLineEdit()
        self.company_phone_edit.setText(Database.get_setting('company_phone', ''))
        company_layout.addRow('تلفن:', self.company_phone_edit)
        
        self.company_address_edit = QTextEdit()
        self.company_address_edit.setMaximumHeight(60)
        self.company_address_edit.setPlainText(Database.get_setting('company_address', ''))
        company_layout.addRow('آدرس:', self.company_address_edit)
        
        save_company_btn = QPushButton('ذخیره اطلاعات شرکت')
        save_company_btn.setProperty('class', 'accent')
        save_company_btn.clicked.connect(self.save_company_info)
        company_layout.addRow(save_company_btn)
        
        layout.addWidget(company_frame)
        
        # Backup Section
        backup_frame = QFrame()
        backup_frame.setProperty('class', 'card')
        backup_layout = QVBoxLayout(backup_frame)
        
        section_title = QLabel('تنظیمات پشتیبان‌گیری')
        section_title.setStyleSheet('font-size: 14pt; font-weight: bold;')
        backup_layout.addWidget(section_title)
        
        form_layout = QFormLayout()
        
        self.backup_time_edit = QLineEdit()
        self.backup_time_edit.setText(Database.get_setting('backup_time', '23:00'))
        self.backup_time_edit.setPlaceholderText('HH:MM')
        form_layout.addRow('ساعت پشتیبان‌گیری خودکار:', self.backup_time_edit)
        
        self.backup_keep_spin = QSpinBox()
        self.backup_keep_spin.setRange(1, 365)
        self.backup_keep_spin.setValue(int(Database.get_setting('backup_keep', '30')))
        form_layout.addRow('تعداد پشتیبان نگهداری:', self.backup_keep_spin)
        
        self.backup_dir_edit = QLineEdit()
        self.backup_dir_edit.setText(Database.get_setting('backup_dir', str(BackupService.get_backup_dir())))
        self.backup_dir_edit.setReadOnly(True)
        
        dir_btn_layout = QHBoxLayout()
        dir_btn_layout.addWidget(self.backup_dir_edit)
        choose_dir_btn = QPushButton('انتخاب')
        choose_dir_btn.clicked.connect(self.choose_backup_dir)
        dir_btn_layout.addWidget(choose_dir_btn)
        form_layout.addRow('مسیر پشتیبان:', dir_btn_layout)
        
        backup_layout.addLayout(form_layout)
        
        # Backup buttons
        btn_layout = QHBoxLayout()
        
        save_backup_btn = QPushButton('ذخیره تنظیمات')
        save_backup_btn.setProperty('class', 'accent')
        save_backup_btn.clicked.connect(self.save_backup_settings)
        btn_layout.addWidget(save_backup_btn)
        
        manual_backup_btn = QPushButton('پشتیبان‌گیری دستی')
        manual_backup_btn.clicked.connect(self.manual_backup)
        btn_layout.addWidget(manual_backup_btn)
        
        restore_btn = QPushButton('بازیابی از پشتیبان')
        restore_btn.setProperty('class', 'danger')
        restore_btn.clicked.connect(self.restore_backup)
        btn_layout.addWidget(restore_btn)
        
        btn_layout.addStretch()
        
        backup_layout.addLayout(btn_layout)
        
        # Backup history
        history_label = QLabel('تاریخچه پشتیبان‌گیری')
        history_label.setStyleSheet('font-size: 12pt; font-weight: bold; margin-top: 10px;')
        backup_layout.addWidget(history_label)
        
        self.backup_table = QTableWidget()
        self.backup_table.setColumnCount(5)
        self.backup_table.setHorizontalHeaderLabels(['نوع', 'وضعیت', 'مسیر', 'پیام', 'تاریخ'])
        self.backup_table.setMaximumHeight(200)
        backup_layout.addWidget(self.backup_table)
        
        layout.addWidget(backup_frame)
        
        # Theme toggle
        theme_btn = QPushButton('تغییر تم (روشن/تیره)')
        theme_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(theme_btn)
        
        layout.addStretch()
        
        self.load_backup_history()
    
    def save_company_info(self):
        """Save company information"""
        Database.set_setting('company_name', self.company_name_edit.text().strip())
        Database.set_setting('company_phone', self.company_phone_edit.text().strip())
        Database.set_setting('company_address', self.company_address_edit.toPlainText().strip())
        
        QMessageBox.information(self, 'موفق', 'اطلاعات شرکت ذخیره شد')
    
    def save_backup_settings(self):
        """Save backup settings"""
        Database.set_setting('backup_time', self.backup_time_edit.text().strip())
        Database.set_setting('backup_keep', str(self.backup_keep_spin.value()))
        Database.set_setting('backup_dir', self.backup_dir_edit.text().strip())
        
        QMessageBox.information(self, 'موفق', 'تنظیمات پشتیبان‌گیری ذخیره شد')
    
    def choose_backup_dir(self):
        """Choose backup directory"""
        dir_path = QFileDialog.getExistingDirectory(self, 'انتخاب مسیر پشتیبان')
        if dir_path:
            self.backup_dir_edit.setText(dir_path)
    
    def manual_backup(self):
        """Create manual backup"""
        success, path_or_error = BackupService.create_backup('manual')
        
        if success:
            QMessageBox.information(self, 'موفق', f'پشتیبان ایجاد شد:\n{path_or_error}')
            self.load_backup_history()
        else:
            QMessageBox.critical(self, 'خطا', f'خطا در ایجاد پشتیبان:\n{path_or_error}')
    
    def restore_backup(self):
        """Restore from backup file"""
        path, _ = QFileDialog.getOpenFileName(
            self, 'انتخاب فایل پشتیبان', '',
            'Database Files (*.db)'
        )
        
        if not path:
            return
        
        reply = QMessageBox.warning(
            self, 'هشدار',
            'بازیابی از پشتیبان، تمام داده‌های فعلی را جایگزین می‌کند.\n'
            'آیا ادامه می‌دهید؟',
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply != QMessageBox.Yes:
            return
        
        success, message = BackupService.restore_backup(path)
        
        if success:
            QMessageBox.information(
                self, 'موفق',
                'بازیابی موفق بود. برنامه باید مجدداً راه‌اندازی شود.'
            )
            # TODO: Restart application
        else:
            QMessageBox.critical(self, 'خطا', message)
    
    def load_backup_history(self):
        """Load backup history into table"""
        history = BackupService.get_backup_history()
        
        self.backup_table.setRowCount(len(history))
        
        for row_idx, backup in enumerate(history):
            self.backup_table.setItem(row_idx, 0, QTableWidgetItem(backup['kind'] or ''))
            self.backup_table.setItem(row_idx, 1, QTableWidgetItem(backup['status'] or ''))
            self.backup_table.setItem(row_idx, 2, QTableWidgetItem(backup['path'] or ''))
            self.backup_table.setItem(row_idx, 3, QTableWidgetItem(backup['message'] or ''))
            self.backup_table.setItem(row_idx, 4, QTableWidgetItem(
                PersianDate.to_persian(backup['created_at'])
            ))
        
        self.backup_table.resizeColumnsToContents()
    
    def toggle_theme(self):
        """Toggle between light and dark themes"""
        from PySide6.QtWidgets import QApplication
        Theme.toggle_theme(QApplication.instance())
    
    def refresh(self):
        """Refresh page"""
        self.load_backup_history()
