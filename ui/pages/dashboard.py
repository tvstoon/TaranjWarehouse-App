from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QFrame, QGridLayout)
from PySide6.QtCore import Qt
from services.inventory import InventoryService  # <--- این خط باید بالای فایل باشه
from utils.pdate import PersianDate


class DashboardPage(QWidget):
    """Dashboard with statistics and charts"""
    
    def __init__(self):
        super().__init__()
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel('داشبورد')
        title.setProperty('class', 'title')
        layout.addWidget(title)
        
        # Stats cards
        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(15)
        
        self.stat_cards = {}
        stat_items = [
            ('total_items', 'تعداد انواع کالا', '#0F4C5C'),
            ('total_qty', 'موجودی کل', '#2D9C5B'),
            ('low_stock', 'کالاهای کم‌موجود', '#E8B344'),
            ('zero_stock', 'کالاهای بدون موجودی', '#C9425A'),
        ]
        
        for i, (key, label, color) in enumerate(stat_items):
            card = self.create_stat_card(label, '0', color)
            self.stat_cards[key] = card
            self.stats_layout.addWidget(card, i // 2, i % 2)
        
        layout.addLayout(self.stats_layout)
        
        # Recent activity
        activity_label = QLabel('فعالیت‌های اخیر')
        activity_label.setStyleSheet('font-size: 14pt; font-weight: bold;')
        layout.addWidget(activity_label)
        
        self.activity_frame = QFrame()
        self.activity_frame.setProperty('class', 'card')
        activity_layout = QVBoxLayout(self.activity_frame)
        
        self.activity_label = QLabel('در حال بارگذاری...')
        activity_layout.addWidget(self.activity_label)
        
        layout.addWidget(self.activity_frame)
        
        layout.addStretch()
    
    def create_stat_card(self, title: str, value: str, color: str) -> QFrame:
        """Create a statistics card"""
        card = QFrame()
        card.setProperty('class', 'card')
        card.setStyleSheet(f'''
            QFrame[class="card"] {{
                background-color: white;
                border-radius: 10px;
                border-left: 5px solid {color};
                padding: 20px;
            }}
        ''')
        
        layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setStyleSheet('font-size: 12pt; color: #6C757D;')
        
        value_label = QLabel(value)
        value_label.setObjectName('value')
        value_label.setStyleSheet(f'font-size: 24pt; font-weight: bold; color: {color};')
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        
        return card
    
    def refresh(self):
        """Refresh dashboard data"""
        stats = InventoryService.get_dashboard_stats()
        
        # Update stat cards
        for key, value in stats.items():
            if key in self.stat_cards:
                card = self.stat_cards[key]
                value_label = card.findChild(QLabel, 'value')
                if value_label:
                    value_label.setText(PersianDate.to_persian_digits(str(value)))
        
        # Update recent activity
        recent_txs = InventoryService.get_transactions()[:5]  # <--- این خط اصلاح شد
        
        activity_text = ''
        for tx in recent_txs:
            tx_type = {'IN': 'ورود', 'OUT': 'خروج', 'ADJ': 'اصلاحیه'}.get(tx['type'], tx['type'])
            time = PersianDate.to_persian(tx['created_at'])
            activity_text += f"{tx_type}: {tx['item_name']} - {tx['qty']} عدد ({time})\n"
        
        self.activity_label.setText(activity_text or 'فعالیتی ثبت نشده است')
