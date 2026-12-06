from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QPushButton, QLabel, QStackedWidget, QFrame, QSplitter)
from PySide6.QtCore import Qt
from ui.theme import Theme
from ui.pages.dashboard import DashboardPage
from ui.pages.items import ItemsPage
from ui.pages.move import MovePage
from ui.pages.transactions import TransactionsPage
from ui.pages.reports import ReportsPage
from ui.pages.settings import SettingsPage


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('سیستم مدیریت انبار ترنج')
        self.setMinimumSize(1280, 720)
        self.setLayoutDirection(Qt.RightToLeft)
        
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        splitter = QSplitter(Qt.Horizontal)
        splitter.setChildrenCollapsible(False)
        
        sidebar = self.create_sidebar()
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        top_bar = self.create_top_bar()
        content_layout.addWidget(top_bar)
        
        self.page_stack = QStackedWidget()
        content_layout.addWidget(self.page_stack)
        
        self.add_pages()
        
        splitter.addWidget(content)
        splitter.addWidget(sidebar)
        splitter.setStretchFactor(0, 1)
        splitter.setSizes([1000, 220])
        
        main_layout.addWidget(splitter)
        self.show_page(0)
    
    def create_sidebar(self) -> QWidget:
        sidebar = QFrame()
        sidebar.setProperty('class', 'sidebar')
        sidebar.setMinimumWidth(200)
        sidebar.setMaximumWidth(280)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(12, 20, 12, 20)
        layout.setSpacing(8)
        
        brand_frame = QFrame()
        brand_layout = QVBoxLayout(brand_frame)
        brand_layout.setContentsMargins(12, 0, 12, 20)
        
        app_title = QLabel('سیستم انبارداری')
        app_title.setStyleSheet('font-size: 18pt; font-weight: 700; color: #FFFFFF; padding: 8px 0;')
        app_subtitle = QLabel('ترنج')
        app_subtitle.setStyleSheet('font-size: 11pt; color: rgba(255, 255, 255, 0.60);')
        
        brand_layout.addWidget(app_title, alignment=Qt.AlignRight)
        brand_layout.addWidget(app_subtitle, alignment=Qt.AlignRight)
        layout.addWidget(brand_frame)
        
        separator = QFrame()
        separator.setFrameShape(QFrame.HLine)
        separator.setStyleSheet(f'background-color: {Theme.DARK_BORDER}; max-height: 1px;')
        layout.addWidget(separator)
        layout.addSpacing(10)
        
        self.nav_buttons = []
        
        # لیست منوها رو درست کردم (خروج کالا هم اضافه شد)
        nav_items = [
            ('داشبورد', ''),
            ('کالاها و قطعات', ''),
            ('ورود کالا', ''),
            ('خروج کالا', ''),
            ('تاریخچه تراکنش‌ها', ''),
            ('گزارشات', ''),
            ('تنظیمات', '')
        ]
        
        for i, (text, icon) in enumerate(nav_items):
            btn = QPushButton(text)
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
        
        theme_btn = QPushButton('تغییر تم (روشن/تیره)')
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
        
        return top_bar
    
    def add_pages(self):
        # اینجا پارامترها رو درست کردم که کرش نکنه
        self.page_stack.addWidget(DashboardPage())
        self.page_stack.addWidget(ItemsPage())
        self.page_stack.addWidget(MovePage(is_out=False)) # ورود کالا
        self.page_stack.addWidget(MovePage(is_out=True))  # خروج کالا
        self.page_stack.addWidget(TransactionsPage())
        self.page_stack.addWidget(ReportsPage())
        self.page_stack.addWidget(SettingsPage(self))     # نیاز به self داشت
    
    def show_page(self, index: int):
        self.page_stack.setCurrentIndex(index)
        
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty('active', 'true' if i == index else 'false')
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        
        titles = ['داشبورد', 'کالاها و قطعات', 'ورود کالا', 'خروج کالا', 'تاریخچه تراکنش‌ها', 'گزارشات', 'تنظیمات']
        if 0 <= index < len(titles):
            self.page_title_label.setText(titles[index])
        
        current_page = self.page_stack.currentWidget()
        if hasattr(current_page, 'refresh'):
            current_page.refresh()
    
    def toggle_theme(self):
        from PySide6.QtWidgets import QApplication
        Theme.toggle_theme(QApplication.instance())
