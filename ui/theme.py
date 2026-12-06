from PySide6.QtWidgets import QApplication

class Theme:
    _current_theme = 'dark'
    
    @staticmethod
    def apply_light_theme(app: QApplication):
        Theme._current_theme = 'light'
        qss = '''
        * { font-family: "Vazirmatn", "Segoe UI", Tahoma; font-size: 11pt; color: #111111; }
        QMainWindow { background-color: #F3F3F3; }
        QFrame[class="sidebar"] { background-color: #FFFFFF; border-left: 1px solid #E0E0E0; }
        QPushButton { background-color: transparent; border: none; padding: 12px 15px; text-align: right; color: #333333; border-radius: 8px; margin: 2px 8px; }
        QPushButton:hover { background-color: #E8E8E8; }
        QPushButton[class="accent"] { background-color: #0078D7; color: white; }
        QPushButton[class="danger"] { background-color: #D32F2F; color: white; }
        QLabel[class="title"] { font-size: 18pt; font-weight: bold; color: #111111; }
        QFrame[class="card"] { background-color: #FFFFFF; border: 1px solid #E0E0E0; border-radius: 10px; }
        QTableWidget { background-color: #FFFFFF; color: #111111; border: 1px solid #E0E0E0; gridline-color: #E0E0E0; }
        QHeaderView::section { background-color: #F0F0F0; color: #111111; padding: 8px; border: none; font-weight: bold; }
        QLineEdit, QComboBox, QSpinBox { background-color: #FFFFFF; color: #111111; border: 1px solid #CCCCCC; padding: 6px; border-radius: 6px; }
        '''
        app.setStyleSheet(qss)
    
    @staticmethod
    def apply_dark_theme(app: QApplication):
        Theme._current_theme = 'dark'
        qss = '''
        * { font-family: "Vazirmatn", "Segoe UI", Tahoma; font-size: 11pt; color: #FFFFFF; }
        QMainWindow { background-color: #121212; }
        QWidget { background-color: #121212; }
        QFrame[class="sidebar"] { background-color: #1E1E1E; border-left: 1px solid #333333; }
        QPushButton { background-color: transparent; border: none; padding: 12px 15px; text-align: right; color: #DDDDDD; border-radius: 8px; margin: 2px 8px; }
        QPushButton:hover { background-color: #333333; color: #FFFFFF; }
        QPushButton[class="accent"] { background-color: #00A8E8; color: #000000; font-weight: bold; }
        QPushButton[class="danger"] { background-color: #E53935; color: #FFFFFF; }
        QLabel[class="title"] { font-size: 18pt; font-weight: bold; color: #FFFFFF; }
        QLabel { color: #FFFFFF; }
        QFrame[class="card"] { background-color: #1E1E1E; border: 1px solid #333333; border-radius: 10px; }
        QTableWidget { background-color: #1E1E1E; color: #FFFFFF; border: 1px solid #333333; gridline-color: #333333; }
        QTableWidget::item { color: #FFFFFF; padding: 5px; }
        QHeaderView::section { background-color: #2D2D2D; color: #FFFFFF; padding: 8px; border: none; font-weight: bold; }
        QLineEdit, QComboBox, QSpinBox, QTextEdit { background-color: #2D2D2D; color: #FFFFFF; border: 1px solid #444444; padding: 6px; border-radius: 6px; }
        QComboBox QAbstractItemView { background-color: #2D2D2D; color: #FFFFFF; }
        '''
        app.setStyleSheet(qss)
    
    @staticmethod
    def toggle_theme(app: QApplication):
        if Theme._current_theme == 'light':
            Theme.apply_dark_theme(app)
        else:
            Theme.apply_light_theme(app)
