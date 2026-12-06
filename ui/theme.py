from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont


class Theme:
    """Enterprise-Grade Theme System with Perfect Contrast"""
    
    # Enterprise Dark Theme Colors
    DARK_BG = '#0A0E1A'
    DARK_SURFACE = '#141B2D'
    DARK_SURFACE_ELEVATED = '#1C2436'
    DARK_BORDER = '#2A3447'
    DARK_TEXT_PRIMARY = '#FFFFFF'
    DARK_TEXT_SECONDARY = '#B8C5D6'
    DARK_TEXT_MUTED = '#7E8B9A'
    
    # Enterprise Light Theme Colors
    LIGHT_BG = '#F5F7FA'
    LIGHT_SURFACE = '#FFFFFF'
    LIGHT_SURFACE_ELEVATED = '#FAFBFC'
    LIGHT_BORDER = '#E1E8ED'
    LIGHT_TEXT_PRIMARY = '#1A202C'
    LIGHT_TEXT_SECONDARY = '#4A5568'
    LIGHT_TEXT_MUTED = '#718096'
    
    # Brand Colors (Work in Both Themes)
    PRIMARY = '#0F4C5C'
    PRIMARY_HOVER = '#0D3E4A'
    ACCENT = '#E8B344'
    ACCENT_HOVER = '#D4A03D'
    SUCCESS = '#2E9E6B'
    SUCCESS_HOVER = '#25855A'
    DANGER = '#D64545'
    DANGER_HOVER = '#B93A3A'
    WARNING = '#F2B705'
    WARNING_HOVER = '#D9A604'
    
    _current_theme = 'dark'
    
    @staticmethod
    def apply_dark_theme(app: QApplication):
        """Apply Enterprise Dark Theme with Perfect Contrast"""
        Theme._current_theme = 'dark'
        
        qss = f'''
        * {{
            font-family: "Segoe UI", "Tahoma", "Arial", sans-serif;
            font-size: 10pt;
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QMainWindow {{
            background-color: {Theme.DARK_BG};
        }}
        
        QWidget {{
            background-color: transparent;
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        /* ==================== BUTTONS ==================== */
        QPushButton {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            min-height: 32px;
            font-weight: 600;
            font-size: 10pt;
        }}
        
        QPushButton:hover {{
            background-color: {Theme.PRIMARY_HOVER};
        }}
        
        QPushButton:pressed {{
            background-color: {Theme.PRIMARY};
            padding-top: 11px;
        }}
        
        QPushButton:disabled {{
            background-color: {Theme.DARK_SURFACE};
            color: {Theme.DARK_TEXT_MUTED};
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.ACCENT};
            color: {Theme.DARK_BG};
        }}
        
        QPushButton[class="accent"]:hover {{
            background-color: {Theme.ACCENT_HOVER};
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QPushButton[class="danger"]:hover {{
            background-color: {Theme.DANGER_HOVER};
        }}
        
        QPushButton[class="secondary"] {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: {Theme.DARK_SURFACE};
        }}
        
        QPushButton[class="success"] {{
            background-color: {Theme.SUCCESS};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QPushButton[class="success"]:hover {{
            background-color: {Theme.SUCCESS_HOVER};
        }}
        
        QPushButton[class="icon-btn"] {{
            background-color: transparent;
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 4px;
            padding: 6px;
            min-height: 28px;
            min-width: 32px;
        }}
        
        QPushButton[class="icon-btn"]:hover {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
            border-color: {Theme.PRIMARY};
        }}
        
        /* ==================== INPUTS ==================== */
        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox {{
            background-color: {Theme.DARK_SURFACE};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 6px;
            padding: 8px 12px;
            min-height: 36px;
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
            border: 2px solid {Theme.PRIMARY};
            background-color: {Theme.DARK_SURFACE_ELEVATED};
        }}
        
        QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled, QSpinBox:disabled {{
            background-color: {Theme.DARK_BG};
            color: {Theme.DARK_TEXT_MUTED};
        }}
        
        QComboBox {{
            background-color: {Theme.DARK_SURFACE};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 6px;
            padding: 8px 12px;
            min-height: 36px;
        }}
        
        QComboBox:focus {{
            border: 2px solid {Theme.PRIMARY};
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 6px;
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
            padding: 4px;
        }}
        
        QComboBox QAbstractItemView::item {{
            padding: 8px;
            border-radius: 4px;
        }}
        
        /* ==================== TABLES ==================== */
        QTableWidget, QTableView {{
            background-color: {Theme.DARK_SURFACE};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 8px;
            gridline-color: {Theme.DARK_BORDER};
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QTableWidget::item, QTableView::item {{
            padding: 10px;
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QTableWidget::item:selected, QTableView::item:selected {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QHeaderView::section {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
            color: {Theme.DARK_TEXT_PRIMARY};
            padding: 12px;
            border: none;
            border-bottom: 2px solid {Theme.DARK_BORDER};
            border-right: 1px solid {Theme.DARK_BORDER};
            font-weight: 700;
            font-size: 10pt;
        }}
        
        /* ==================== LABELS ==================== */
        QLabel {{
            color: {Theme.DARK_TEXT_PRIMARY};
            background-color: transparent;
        }}
        
        QLabel[class="title"] {{
            font-size: 24pt;
            font-weight: 700;
            color: {Theme.DARK_TEXT_PRIMARY};
            letter-spacing: -0.5px;
        }}
        
        QLabel[class="subtitle"] {{
            font-size: 16pt;
            font-weight: 600;
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QLabel[class="muted"] {{
            color: {Theme.DARK_TEXT_MUTED};
        }}
        
        QLabel[class="secondary"] {{
            color: {Theme.DARK_TEXT_SECONDARY};
        }}
        
        /* ==================== FRAMES & CARDS ==================== */
        QFrame[class="card"] {{
            background-color: {Theme.DARK_SURFACE};
            border-radius: 12px;
            border: 1px solid {Theme.DARK_BORDER};
            padding: 20px;
        }}
        
        QFrame[class="sidebar"] {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
            border-right: 1px solid {Theme.DARK_BORDER};
        }}
        
        /* ==================== SCROLLBARS ==================== */
        QScrollBar:vertical {{
            border: none;
            background: {Theme.DARK_BG};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {Theme.DARK_BORDER};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {Theme.PRIMARY};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            border: none;
            background: {Theme.DARK_BG};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {Theme.DARK_BORDER};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {Theme.PRIMARY};
        }}
        
        /* ==================== DIALOGS ==================== */
        QDialog {{
            background-color: {Theme.DARK_BG};
        }}
        
        QMessageBox {{
            background-color: {Theme.DARK_BG};
        }}
        
        QMessageBox QLabel {{
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        /* ==================== LIST WIDGETS ==================== */
        QListWidget {{
            background-color: {Theme.DARK_SURFACE};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: 1px solid {Theme.DARK_BORDER};
            border-radius: 8px;
            padding: 4px;
        }}
        
        QListWidget::item {{
            color: {Theme.DARK_TEXT_PRIMARY};
            border-radius: 6px;
            padding: 10px;
            margin: 2px;
        }}
        
        QListWidget::item:selected {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QListWidget::item:hover {{
            background-color: {Theme.DARK_SURFACE_ELEVATED};
        }}
        '''
        
        app.setStyleSheet(qss)
    
    @staticmethod
    def apply_light_theme(app: QApplication):
        """Apply Enterprise Light Theme with Perfect Contrast"""
        Theme._current_theme = 'light'
        
        qss = f'''
        * {{
            font-family: "Segoe UI", "Tahoma", "Arial", sans-serif;
            font-size: 10pt;
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        QMainWindow {{
            background-color: {Theme.LIGHT_BG};
        }}
        
        QWidget {{
            background-color: transparent;
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        /* ==================== BUTTONS ==================== */
        QPushButton {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
            border: none;
            border-radius: 6px;
            padding: 10px 20px;
            min-height: 32px;
            font-weight: 600;
            font-size: 10pt;
        }}
        
        QPushButton:hover {{
            background-color: {Theme.PRIMARY_HOVER};
        }}
        
        QPushButton:pressed {{
            background-color: {Theme.PRIMARY};
            padding-top: 11px;
        }}
        
        QPushButton:disabled {{
            background-color: {Theme.LIGHT_BORDER};
            color: {Theme.LIGHT_TEXT_MUTED};
        }}
        
        QPushButton[class="accent"] {{
            background-color: {Theme.ACCENT};
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        QPushButton[class="accent"]:hover {{
            background-color: {Theme.ACCENT_HOVER};
        }}
        
        QPushButton[class="danger"] {{
            background-color: {Theme.DANGER};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QPushButton[class="danger"]:hover {{
            background-color: {Theme.DANGER_HOVER};
        }}
        
        QPushButton[class="secondary"] {{
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
        }}
        
        QPushButton[class="secondary"]:hover {{
            background-color: {Theme.LIGHT_BORDER};
        }}
        
        QPushButton[class="success"] {{
            background-color: {Theme.SUCCESS};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QPushButton[class="success"]:hover {{
            background-color: {Theme.SUCCESS_HOVER};
        }}
        
        QPushButton[class="icon-btn"] {{
            background-color: transparent;
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 4px;
            padding: 6px;
            min-height: 28px;
            min-width: 32px;
        }}
        
        QPushButton[class="icon-btn"]:hover {{
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
            border-color: {Theme.PRIMARY};
        }}
        
        /* ==================== INPUTS ==================== */
        QLineEdit, QTextEdit, QPlainTextEdit, QSpinBox {{
            background-color: {Theme.LIGHT_SURFACE};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 6px;
            padding: 8px 12px;
            min-height: 36px;
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QSpinBox:focus {{
            border: 2px solid {Theme.PRIMARY};
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
        }}
        
        QLineEdit:disabled, QTextEdit:disabled, QPlainTextEdit:disabled, QSpinBox:disabled {{
            background-color: {Theme.LIGHT_BG};
            color: {Theme.LIGHT_TEXT_MUTED};
        }}
        
        QComboBox {{
            background-color: {Theme.LIGHT_SURFACE};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 6px;
            padding: 8px 12px;
            min-height: 36px;
        }}
        
        QComboBox:focus {{
            border: 2px solid {Theme.PRIMARY};
        }}
        
        QComboBox::drop-down {{
            border: none;
            padding-right: 8px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {Theme.LIGHT_SURFACE};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 6px;
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
            padding: 4px;
        }}
        
        QComboBox QAbstractItemView::item {{
            padding: 8px;
            border-radius: 4px;
        }}
        
        /* ==================== TABLES ==================== */
        QTableWidget, QTableView {{
            background-color: {Theme.LIGHT_SURFACE};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 8px;
            gridline-color: {Theme.LIGHT_BORDER};
            selection-background-color: {Theme.PRIMARY};
            selection-color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QTableWidget::item, QTableView::item {{
            padding: 10px;
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        QTableWidget::item:selected, QTableView::item:selected {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QHeaderView::section {{
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            padding: 12px;
            border: none;
            border-bottom: 2px solid {Theme.LIGHT_BORDER};
            border-right: 1px solid {Theme.LIGHT_BORDER};
            font-weight: 700;
            font-size: 10pt;
        }}
        
        /* ==================== LABELS ==================== */
        QLabel {{
            color: {Theme.LIGHT_TEXT_PRIMARY};
            background-color: transparent;
        }}
        
        QLabel[class="title"] {{
            font-size: 24pt;
            font-weight: 700;
            color: {Theme.LIGHT_TEXT_PRIMARY};
            letter-spacing: -0.5px;
        }}
        
        QLabel[class="subtitle"] {{
            font-size: 16pt;
            font-weight: 600;
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        QLabel[class="muted"] {{
            color: {Theme.LIGHT_TEXT_MUTED};
        }}
        
        QLabel[class="secondary"] {{
            color: {Theme.LIGHT_TEXT_SECONDARY};
        }}
        
        /* ==================== FRAMES & CARDS ==================== */
        QFrame[class="card"] {{
            background-color: {Theme.LIGHT_SURFACE};
            border-radius: 12px;
            border: 1px solid {Theme.LIGHT_BORDER};
            padding: 20px;
        }}
        
        QFrame[class="sidebar"] {{
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
            border-right: 1px solid {Theme.LIGHT_BORDER};
        }}
        
        /* ==================== SCROLLBARS ==================== */
        QScrollBar:vertical {{
            border: none;
            background: {Theme.LIGHT_BG};
            width: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {Theme.LIGHT_BORDER};
            border-radius: 6px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {Theme.PRIMARY};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        QScrollBar:horizontal {{
            border: none;
            background: {Theme.LIGHT_BG};
            height: 12px;
            border-radius: 6px;
        }}
        
        QScrollBar::handle:horizontal {{
            background: {Theme.LIGHT_BORDER};
            border-radius: 6px;
            min-width: 30px;
        }}
        
        QScrollBar::handle:horizontal:hover {{
            background: {Theme.PRIMARY};
        }}
        
        /* ==================== DIALOGS ==================== */
        QDialog {{
            background-color: {Theme.LIGHT_BG};
        }}
        
        QMessageBox {{
            background-color: {Theme.LIGHT_BG};
        }}
        
        QMessageBox QLabel {{
            color: {Theme.LIGHT_TEXT_PRIMARY};
        }}
        
        /* ==================== LIST WIDGETS ==================== */
        QListWidget {{
            background-color: {Theme.LIGHT_SURFACE};
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border: 1px solid {Theme.LIGHT_BORDER};
            border-radius: 8px;
            padding: 4px;
        }}
        
        QListWidget::item {{
            color: {Theme.LIGHT_TEXT_PRIMARY};
            border-radius: 6px;
            padding: 10px;
            margin: 2px;
        }}
        
        QListWidget::item:selected {{
            background-color: {Theme.PRIMARY};
            color: {Theme.DARK_TEXT_PRIMARY};
        }}
        
        QListWidget::item:hover {{
            background-color: {Theme.LIGHT_SURFACE_ELEVATED};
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
    
    @staticmethod
    def get_current_theme() -> str:
        """Get current theme name"""
        return Theme._current_theme
