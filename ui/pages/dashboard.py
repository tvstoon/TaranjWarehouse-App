from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QFrame, QGridLayout)
from PySide6.QtCore import Qt
from services.inventory import InventoryService
from utils.pdate import PersianDate

class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        title = QLabel('داشبورد')
        title.setProperty('class', 'title')
        layout.addWidget(title)
        
        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(15)
        self.stat_cards = {}
        stat_items = [
            ('total_items', 'تعداد انواع کالا', '#00A8E8'),
            ('total_qty', 'موجودی کل', '#4CAF50'),
            ('low_stock', 'کالاهای کم‌موجود', '#FF9800'),
            ('zero_stock', 'کالاهای بدون موجودی', '#E53935'),
        ]
        for i, (key, label, color) in enumerate(stat_items):
            card = self.create_stat_card(label, '0', color)
            self.stat_cards[key] = card
            self.stats_layout.addWidget(card, i // 2, i % 2)
        layout.addLayout(self.stats_layout)
        
        activity_label = QLabel('فعالیت‌های اخیر')
        activity_label.setStyleSheet('font-size: 14pt; font-weight: bold; margin-top: 10px;')
        layout.addWidget(activity_label)
        
        self.activity_frame = QFrame()
        self.activity_frame.setProperty('class', 'card')
        activity_layout = QVBoxLayout(self.activity_frame)
        
        self.activity_label = QLabel('در حال بارگذاری...')
        self.activity_label.setStyleSheet('line-height: 1.6; font-size: 11pt;')
        activity_layout.addWidget(self.activity_label)
        
        layout.addWidget(self.activity_frame)
        layout.addStretch()
    
    def create_stat_card(self, title: str, value: str, color: str) -> QFrame:
        card = QFrame()
        card.setProperty('class', 'card')
        card.setStyleSheet(f'border-right: 4px solid {color}; border-radius: 10px;')
        layout = QVBoxLayout(card)
        
        title_label = QLabel(title)
        title_label.setStyleSheet('font-size: 11pt; color: #AAAAAA;')
        
        value_label = QLabel(value)
        value_label.setObjectName('value')
        value_label.setStyleSheet(f'font-size: 24pt; font-weight: bold; color: {color};')
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        return card
    
    def refresh(self):
        stats = InventoryService.get_dashboard_stats()
        for key, value in stats.items():
            if key in self.stat_cards:
                card = self.stat_cards[key]
                value_label = card.findChild(QLabel, 'value')
                if value_label:
                    value_label.setText(PersianDate.to_persian_digits(str(value)))
        
        recent_txs = InventoryService.get_transactions()[:10]
        activity_text = ''
        for tx in recent_txs:
            tx_type = {'IN': 'ورود', 'OUT': 'خروج', 'ADJ': 'اصلاحیه'}.get(tx['type'], tx['type'])
            time = PersianDate.to_persian(tx['created_at'])
            activity_text += f"{tx_type}: {tx['item_name']} - {tx['qty']} عدد ({time})\n"
        
        self.activity_label.setText(activity_text or 'فعالیتی ثبت نشده است')
