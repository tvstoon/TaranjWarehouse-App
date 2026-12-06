from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QStackedWidget, QFrame)
from PySide6.QtCore import Qt

from ui.pages.dashboard import DashboardPage
from ui.pages.items import ItemsPage
from ui.pages.move import MovePage
from ui.pages.transactions import TransactionsPage
from ui.pages.reports import ReportsPage
from ui.pages.settings import SettingsPage
from ui.theme import Theme


class MainWindow(QMainWindow):
    """Main application window with sidebar navigation"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle('انبارداری ترنج')
        self.setMinimumSize(1200, 700)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = self.create_sidebar()
        
        # Content area
        self.content_stack = QStackedWidget()
        
        # Create pages
        self.pages = {
            'dashboard': DashboardPage(),
            'items': ItemsPage(),
            'receive': MovePage(is_out=False),
            'issue': MovePage(is_out=True),
            'transactions': TransactionsPage(),
            'reports': ReportsPage(),
            'settings': SettingsPage(self),
        }
        
        for page in self.pages.values():
            self.content_stack.addWidget(page)
        
        # Add to main layout
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Show dashboard by default
        self.show_page('dashboard')
    
    def create_sidebar(self) -> QWidget:
        """Create sidebar with navigation buttons"""
        sidebar = QFrame()
        sidebar.setProperty('class', 'sidebar')
        # فاصله اضافه اینجا برداشته شد
        sidebar.setStyleSheet('''
            QFrame[class="sidebar"] {
                background-color: rgba(255, 255, 255, 0.05);
                border-right: 1px solid rgba(255, 255, 255, 0.10);
                min-width: 220px;
                max-width: 220px;
            }
            QPushButton {
                text-align: right;
                padding: 14px 20px;
                margin: 4px 10px;
                border: 1px solid transparent;
                border-radius: 10px;
                background-color: transparent;
                color: rgba(255, 255, 255, 0.80);
                font-size: 11pt;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.08);
                color: white;
            }
            QPushButton:checked {
                background-color: rgba(255, 255, 255, 0.12);
                border: 1px solid rgba(255, 255, 255, 0.20);
                color: white;
            }
        ''')
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 0)
        layout.setSpacing(5)
        
        # Logo/Title
        title = QLabel('انبارداری ترنج')
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet('color: white; font-size: 18pt; font-weight: bold; padding: 20px;')
        layout.addWidget(title)
        
        # Navigation buttons
        nav_items = [
            ('dashboard', 'داشبورد'),
            ('items', 'کالاها و قطعات'),
            ('receive', 'ورود کالا'),
            ('issue', 'خروج کالا'),
            ('transactions', 'لیست تراکنش‌ها'),
            ('reports', 'گزارش‌گیری'),
            ('settings', 'تنظیمات'),
        ]
        
        self.nav_buttons = {}
        
        for page_id, label in nav_items:
            btn = QPushButton(label)
            btn.setCheckable(True)
            btn.clicked.connect(lambda checked, p=page_id: self.show_page(p))
            layout.addWidget(btn)
            self.nav_buttons[page_id] = btn
        
        layout.addStretch()
        
        # About button at bottom
        about_btn = QPushButton('درباره')
        about_btn.clicked.connect(self.show_about)
        layout.addWidget(about_btn)
        
        return sidebar
    
    def show_page(self, page_id: str):
        """Switch to specified page"""
        if page_id in self.pages:
            # Update button states
            for pid, btn in self.nav_buttons.items():
                btn.setChecked(pid == page_id)
                
            page = self.pages[page_id]
            self.content_stack.setCurrentWidget(page)
            
            # Refresh page if it has a refresh method
            if hasattr(page, 'refresh'):
                page.refresh()
    
    def show_about(self):
        """Show about dialog"""
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.information(
            self,
            'درباره',
            'نرم‌افزار مدیریت انبار قطعات کامپیوتری\n\n'
            'نسخه: 2.0.0 (Python)\n'
            'سازنده اصلی: سمیار سیروسیان\n'
            'تماس: 09928995491\n\n'
            'تبدیل از C# به Python با PySide6'
        )
