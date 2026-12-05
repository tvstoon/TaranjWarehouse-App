from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont, QFontDatabase
from pathlib import Path


class Theme:
    """Application theming and styles"""
    
    # Color palette
    PRIMARY = '#0F4C5C'
    PRIMARY_DARK = '#0A3540'
    ACCENT = '#E8B344'
    DANGER = '#C9425A'
    SUCCESS = '#2D9C5B'
    MUTED = '#6C757D'
    LINE = '#DEE2E6'
    BACKGROUND = '#F8F9FA'
    
    _current_theme = 'light'
    
    @staticmethod
    def apply_light_theme(app: QApplication):
        """Apply light theme stylesheet"""
        Theme._current_theme = 'light'
        
        qss = f'''
        * {{
            font-family: "Segoe UI", Tahoma, Arial;
            font-size: 11pt;
        }}
        
        QMainWindow {{
            background-color: {Theme.BACKGROUND};
        }}
        
        QPushButton {{
            background-color: {Theme.PRIMARY};
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 20px;
            min-height: 32px;
        }}
        
        QPushButton:hover {{
            background-color: {Theme.PRIMARY_DARK};
        }}
        
        QPushButton:pressed {{
            background-color: #05232B;
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.ACCENT};
            color: #000;
        }}
        
        QPushButton[class="accent"]:hover {{
            background-color: #D4A03D;
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
        }}
        
        QPushButton[class="danger"]:hover {{
            background-color: #A8364A;
        }}
        
        QPushButton[class="secondary"] {{
            background-color: {Theme.MUTED};
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: #5A6268;
        }}
        
        QLineEdit, QTextEdit, QComboBox, QSpinBox {{
            border: 1px solid {Theme.LINE};
            border-radius: 4px;
            padding: 6px;
            background-color: white;
            min-height: 28px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border: 2px solid {Theme.PRIMARY};
        }}
        
        QTableWidget, QTableView {{
            border: 1px solid {Theme.LINE};
            border-radius: 8px;
            background-color: white;
            gridline-color: {Theme.LINE};
            selection-background-color: {Theme.PRIMARY};
            selection-color: white;
        }}
        
        QTableWidget::item, QTableView::item {{
            padding: 5px;
        }}
        
        QHeaderView::section {{
            background-color: {Theme.PRIMARY};
            color: white;
            padding: 8px;
            border: none;
            font-weight: bold;
        }}
        
        QLabel[class="title"] {{
            font-size: 18pt;
            font-weight: bold;
            color: {Theme.PRIMARY};
        }}
        
        QLabel[class="subtitle"] {{
            font-size: 14pt;
            color: {Theme.MUTED};
        }}
        
        QFrame[class="card"] {{
            background-color: white;
            border-radius: 10px;
            border: 1px solid {Theme.LINE};
            padding: 16px;
        }}
        
        QScrollBar:vertical {{
            border: none;
            background: {Theme.BACKGROUND};
            width: 10px;
            border-radius: 5px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {Theme.MUTED};
            border-radius: 5px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {Theme.PRIMARY};
        }}
        
        QListWidget {{
            border: 1px solid {Theme.LINE};
            border-radius: 8px;
            background-color: white;
        }}
        
        QListWidget::item:selected {{
            background-color: {Theme.PRIMARY};
            color: white;
        }}
        
        QListWidget::item:hover {{
            background-color: {Theme.BACKGROUND};
        }}
        '''
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def apply_dark_theme(app: QApplication):
        """Apply dark theme stylesheet"""
        Theme._current_theme = 'dark'
        
        # Dark theme colors
        BG_DARK = '#1E1E1E'
        BG_CARD = '#2D2D2D'
        TEXT = '#E0E0E0'
        BORDER = '#3E3E3E'
        
        qss = f'''
        * {{
            font-family: "Segoe UI", Tahoma, Arial;
            font-size: 11pt;
            color: {TEXT};
        }}
        
        QMainWindow {{
            background-color: {BG_DARK};
        }}
        
        QPushButton {{
            background-color: {Theme.PRIMARY};
            color: white;
            border: none;
            border-radius: 8px;
            padding: 10px 20px;
            min-height: 32px;
        }}
        
        QPushButton:hover {{
            background-color: {Theme.PRIMARY_DARK};
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.ACCENT};
            color: #000;
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
        }}
        
        QPushButton[class="secondary"] {{
            background-color: {Theme.MUTED};
        }}
        
        QLineEdit, QTextEdit, QComboBox, QSpinBox {{
            border: 1px solid {BORDER};
            border-radius: 4px;
            padding: 6px;
            background-color: {BG_CARD};
            min-height: 28px;
        }}
        
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
            border: 2px solid {Theme.PRIMARY};
        }}
        
        QTableWidget, QTableView {{
            border: 1px solid {BORDER};
            border-radius: 8px;
            background-color: {BG_CARD};
            gridline-color: {BORDER};
            selection-background-color: {Theme.PRIMARY};
            selection-color: white;
        }}
        
        QHeaderView::section {{
            background-color: {Theme.PRIMARY};
            color: white;
            padding: 8px;
            border: none;
            font-weight: bold;
        }}
        
        QLabel[class="title"] {{
            font-size: 18pt;
            font-weight: bold;
            color: {Theme.ACCENT};
        }}
        
        QFrame[class="card"] {{
            background-color: {BG_CARD};
            border-radius: 10px;
            border: 1px solid {BORDER};
            padding: 16px;
        }}
        
        QListWidget {{
            border: 1px solid {BORDER};
            border-radius: 8px;
            background-color: {BG_CARD};
        }}
        
        QListWidget::item:selected {{
            background-color: {Theme.PRIMARY};
            color: white;
        }}
        '''
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def toggle_theme(app: QApplication):
        """Toggle between light and dark themes"""
        if Theme._current_theme == 'light':
            Theme.apply_dark_theme(app)
        else:
            Theme.apply_light_theme(app)
