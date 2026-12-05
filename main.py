import sys
import os
from pathlib import Path
from PySide6.QtWidgets import QApplication, QSplashScreen, QWidget, QLineEdit, QComboBox, QPushButton
from PySide6.QtCore import Qt, QTimer, QEvent, QObject
from PySide6.QtGui import QPixmap, QPainter, QLinearGradient, QColor, QFont

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from database.db import Database
from ui.main_window import MainWindow
from ui.theme import Theme


class EnterKeyFilter(QObject):
    """Global event filter to make Enter key navigate to next field like Tab"""
    
    def eventFilter(self, obj, event):
        if event.type() == QEvent.KeyPress and event.key() == Qt.Key_Return:
            # Skip if modifier keys are pressed
            if event.modifiers() != Qt.NoModifier:
                return False
            
            # Skip for objects with 'noenter' property
            if obj.property('noenter'):
                return False
            
            # Allow Enter in multiline text edits
            if isinstance(obj, QLineEdit) and obj.property('multiline'):
                return False
            
            # Allow Enter in open combo boxes
            if isinstance(obj, QComboBox) and obj.view().isVisible():
                return False
            
            # Check if next focus widget is a default button
            next_widget = obj.nextInFocusChain()
            if isinstance(next_widget, QPushButton) and next_widget.isDefault():
                return False
            
            # Move focus to next widget
            if obj.focusProxy():
                obj = obj.focusProxy()
            obj.nextInFocusChain().setFocus()
            return True
        
        return False


class SplashScreen(QSplashScreen):
    """Custom splash screen with Persian text and animations"""
    
    def __init__(self):
        # Create gradient background
        pixmap = QPixmap(760, 480)
        pixmap.fill(Qt.transparent)
        
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Gradient background
        gradient = QLinearGradient(0, 0, 760, 480)
        gradient.setColorAt(0, QColor(20, 98, 117))
        gradient.setColorAt(1, QColor(6, 38, 46))
        painter.fillRect(0, 0, 760, 480, gradient)
        
        # Title text
        painter.setPen(QColor(255, 241, 168))
        font = QFont('Arial', 48, QFont.Bold)
        painter.setFont(font)
        painter.drawText(pixmap.rect(), Qt.AlignCenter, 'انبارداری ترنج')
        
        painter.end()
        
        super().__init__(pixmap)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint)


def main():
    app = QApplication(sys.argv)
    app.setLayoutDirection(Qt.RightToLeft)
    
    # Apply theme
    Theme.apply_light_theme(app)
    
    # Install global Enter key filter
    enter_filter = EnterKeyFilter()
    app.installEventFilter(enter_filter)
    
    # Show splash screen
    splash = SplashScreen()
    splash.show()
    app.processEvents()
    
    # Initialize database
    try:
        Database.init()
    except Exception as e:
        from PySide6.QtWidgets import QMessageBox
        QMessageBox.critical(None, 'خطا', f'راه‌اندازی پایگاه داده ناموفق بود:\n{str(e)}')
        sys.exit(1)
    
    # Create main window
    main_window = MainWindow()
    
    # Close splash and show main window after 2 seconds
    QTimer.singleShot(2000, lambda: (splash.close(), main_window.show()))
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
