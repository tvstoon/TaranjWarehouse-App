from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QStackedWidget, QFrame, QSplitter)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon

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
        sidebar = self.create_sidebar()
        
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
        main_layout.addWidget(sidebar)
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Show dashboard by default
        self.show_page('dashboard')
    
    def create_sidebar(self) -> QWidget:
        """Create sidebar with navigation buttons"""
        sidebar = QFrame()
        sidebar.setProperty('class', 'sidebar')
        sidebar.setStyleSheet(f'''
            QFrame[class="sidebar"] {{
                background-color: {Theme.PRIMARY};
                min-width: 200px;
                max-width: 200px;
            }}
            QPushButton {{
                text-align: right;
                padding: 15px 20px;
                border: none;
                border-radius: 0;
                color: white;
                font-size: 12pt;
            }}
            QPushButton:hover {{
                background-color: {Theme.PRIMARY_DARK};
            }}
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
        
        for page_id, label in nav_items:
            btn = QPushButton(label)
            btn.clicked.connect(lambda checked, p=page_id: self.show_page(p))
            layout.addWidget(btn)
        
        layout.addStretch()
        
        # About button at bottom
        about_btn = QPushButton('درباره')
        about_btn.clicked.connect(self.show_about)
        layout.addWidget(about_btn)
        
        return sidebar
    
    def show_page(self, page_id: str):
        """Switch to specified page"""
        if page_id in self.pages:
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
