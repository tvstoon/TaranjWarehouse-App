from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QStackedWidget, QFrame, QSplitter)
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon
from ui.theme import Theme


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('سیستم مدیریت انبار ترنج')
        self.setMinimumSize(1280, 720)
        
        # Set RTL layout
        self.setLayoutDirection(Qt.RightToLeft)
        
        # Main container
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create splitter for resizable sidebar
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        
        # Sidebar
        sidebar = self.create_sidebar()
        
        # Content area with page stack
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Top bar
        top_bar = self.create_top_bar()
        content_layout.addWidget(top_bar)
        
        # Page stack
        self.page_stack = QStackedWidget()
        content_layout.addWidget(self.page_stack)
        
        # Add pages
        self.add_pages()
        
        # Add to splitter (RTL: content first, then sidebar)
        splitter.addWidget(content)
        splitter.addWidget(sidebar)
        splitter.setStretchFactor(0, 1)
        splitter.setSizes([1000, 220])
        
        main_layout.addWidget(splitter)
        
        # Show dashboard by default
        self.show_page(0)
    
    def create_sidebar(self) -> QWidget:
        """Create professional sidebar with navigation"""
        sidebar = QFrame()
        sidebar.setProperty('class', 'sidebar')
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(280)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(8)
        
        # Logo/Brand area
        brand_frame = QFrame()
        brand_layout = QVBoxLayout(brand_frame)
        brand_layout.setContentsMargins(12, 0, 12, 20)
        
        app_title = QLabel('سیستم انبارداری')
        app_title.setStyleSheet('''
            font-size: 18pt;
            font-weight: 700;
            color: #FFFFFF;
            padding: 8px 0;
        ''')
        
        app_subtitle = QLabel('ترنج')
        app_subtitle.setProperty('class', 'muted')
        app_subtitle.setStyleSheet('''
            font-size: 11pt;
            color: rgba(255, 255, 255, 0.60);
        ''')
        
        brand_layout.addWidget(app_title, alignment=Qt.AlignRight)
        brand_layout.addWidget(app_subtitle, alignment=Qt.AlignRight)
        
        layout.addWidget(brand_frame)
        
        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f'background-color: {Theme.DARK_BORDER}; max-height: 1px;')
        layout.addWidget(separator)
        
        layout.addSpacing(10)
        
        # Navigation buttons
        self.nav_buttons = []
        
        nav_items = [
            ('داشبورد', '📊'),
            ('کالاها و قطعات', '📦'),
            ('ثبت تراکنش', '📝'),
            ('تاریخچه تراکنش‌ها', '📋'),
            ('گزارشات', '📈'),
            ('تنظیمات', '⚙️'),
        ]
        
        for i, (text, icon) in enumerate(nav_items):
            btn = QPushButton(f'{icon}  {text}')
            btn.setStyleSheet('''
                QPushButton {
                    background-color: transparent;
                    color: rgba(255, 255, 255, 0.80);
                    border: none;
                    border-radius: 8px;
                    padding: 14px 16px;
                    text-align: right;
                    font-size: 11pt;
                    font-weight: 500;
                }
                QPushButton:hover {
                    background-color: rgba(15, 76, 92, 0.30);
                    color: #FFFFFF;
                }
                QPushButton[active="true"] {
                    background-color: #0F4C5C;
                    color: #FFFFFF;
                    font-weight: 600;
                }
            ''')
            btn.clicked.connect(lambda checked, idx=i: self.show_page(idx))
            btn.setProperty('active', 'false')
            layout.addWidget(btn)
            self.nav_buttons.append(btn)
        
        layout.addStretch()
        
        # Bottom section - Theme toggle
        theme_btn = QPushButton('🌓  تغییر تم')
        theme_btn.setStyleSheet('''
            QPushButton {
                background-color: rgba(255, 255, 255, 0.05);
                color: rgba(255, 255, 255, 0.70);
                border: 1px solid rgba(255, 255, 255, 0.10);
                border-radius: 8px;
                padding: 12px 16px;
                text-align: right;
                font-size: 10pt;
            }
            QPushButton:hover {
                background-color: rgba(255, 255, 255, 0.10);
                color: #FFFFFF;
            }
        ''')
        theme_btn.clicked.connect(self.toggle_theme)
        layout.addWidget(theme_btn)
        
        return sidebar
    
    def create_top_bar(self) -> QWidget:
        """Create top bar with page title and actions"""
        top_bar = QFrame()
        top_bar.setStyleSheet(f'''
            QFrame {{
                background-color: transparent;
                border-bottom: 1px solid {Theme.DARK_BORDER};
                padding: 16px 24px;
            }}
        ''')
        
        layout = QHBoxLayout(top_bar)
        layout.setContentsMargins(24, 16, 24, 16)
        
        self.page_title_label = QLabel('داشبورد')
        self.page_title_label.setProperty('class', 'subtitle')
        
        layout.addWidget(self.page_title_label)
        layout.addStretch()
        
        # User info (optional)
        user_label = QLabel('👤 مدیر سیستم')
        user_label.setProperty('class', 'secondary')
        user_label.setStyleSheet('font-size: 10pt; padding: 8px;')
        layout.addWidget(user_label)
        
        return top_bar
    
    def add_pages(self):
        """Add all pages to the stack"""
        from ui.pages.dashboard import DashboardPage
        from ui.pages.items import ItemsPage
        from ui.pages.move import MovePage
        from ui.pages.transactions import TransactionsPage
        from ui.pages.reports import ReportsPage
        from ui.pages.settings import SettingsPage
        
        self.page_stack.addWidget(DashboardPage())
        self.page_stack.addWidget(ItemsPage())
        self.page_stack.addWidget(MovePage())
        self.page_stack.addWidget(TransactionsPage())
        self.page_stack.addWidget(ReportsPage())
        self.page_stack.addWidget(SettingsPage())
    
    def show_page(self, index: int):
        """Show page and update navigation"""
        self.page_stack.setCurrentIndex(index)
        
        # Update active state
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty('active', 'true' if i == index else 'false')
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        # Update title
        titles = ['داشبورد', 'کالاها و قطعات', 'ثبت تراکنش', 
                  'تاریخچه تراکنش‌ها', 'گزارشات', 'تنظیمات']
        if 0 <= index < len(titles):
            self.page_title_label.setText(titles[index])
        
        # Refresh page data if method exists
        current_page = self.page_stack.currentWidget()
        if hasattr(current_page, 'refresh'):
            current_page.refresh()
    
    def toggle_theme(self):
        """Toggle between light and dark theme"""
        from PySide6.QtWidgets import QApplication
        Theme.toggle_theme(QApplication.instance())
