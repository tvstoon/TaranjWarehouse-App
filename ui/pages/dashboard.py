from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QFrame, QGridLayout, QScrollArea)
from PySide6.QtCore import Qt
from services.inventory import InventoryService
from utils.pdate import PersianDate
from ui.theme import Theme


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        
        # Main scroll area for dashboard
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)
        
        # Welcome section
        welcome_label = QLabel('خوش آمدید')
        welcome_label.setProperty('class', 'title')
        layout.addWidget(welcome_label)
        
        # Stats cards grid
        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(16)
        
        self.stat_cards = {}
        stat_items = [
            ('total_items', 'تعداد انواع کالا', '📦', Theme.PRIMARY),
            ('total_qty', 'موجودی کل', '📊', Theme.SUCCESS),
            ('low_stock', 'کالاهای کم‌موجود', '⚠️', Theme.WARNING),
            ('zero_stock', 'کالاهای بدون موجودی', '❌', Theme.DANGER),
        ]
        
        for i, (key, label, icon, color) in enumerate(stat_items):
            card = self.create_stat_card(label, '0', icon, color)
            self.stat_cards[key] = card
            self.stats_layout.addWidget(card, i // 2, i % 2)
        
        layout.addLayout(self.stats_layout)
        
        # Recent activity section
        activity_label = QLabel('فعالیت‌های اخیر')
        activity_label.setStyleSheet('''
            font-size: 16pt;
            font-weight: 700;
            margin-top: 10px;
        ''')
        layout.addWidget(activity_label)
        
        self.activity_frame = QFrame()
        self.activity_frame.setProperty('class', 'card')
        activity_layout = QVBoxLayout(self.activity_frame)
        
        self.activity_label = QLabel('در حال بارگذاری...')
        self.activity_label.setWordWrap(True)
        self.activity_label.setTextFormat(Qt.RichText)
        activity_layout.addWidget(self.activity_label)
        
        layout.addWidget(self.activity_frame)
        
        layout.addStretch()
        
        scroll.setWidget(container)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)
    
    def create_stat_card(self, title: str, value: str, icon: str, color: str) -> QFrame:
        """Create enterprise statistics card"""
        card = QFrame()
        card.setProperty('class', 'card')
        
        # Custom styling for stat cards
        is_dark = Theme.get_current_theme() == 'dark'
        bg_color = Theme.DARK_SURFACE if is_dark else Theme.LIGHT_SURFACE
        
        card.setStyleSheet(f'''
            QFrame[class="card"] {{
                background-color: {bg_color};
                border-radius: 12px;
                border-left: 4px solid {color};
                padding: 20px;
                min-height: 110px;
            }}
        ''')
        
        layout = QVBoxLayout(card)
        layout.setSpacing(12)
        
        # Icon and title row
        top_row = QHBoxLayout()
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet('font-size: 28pt;')
        
        title_label = QLabel(title)
        title_label.setStyleSheet(f'''
            font-size: 11pt;
            font-weight: 600;
            color: {Theme.DARK_TEXT_SECONDARY if is_dark else Theme.LIGHT_TEXT_SECONDARY};
        ''')
        
        top_row.addWidget(icon_label)
        top_row.addStretch()
        top_row.addWidget(title_label)
        
        layout.addLayout(top_row)
        
        # Value
        value_label = QLabel(value)
        value_label.setObjectName('value')
        value_label.setStyleSheet(f'''
            font-size: 36pt;
            font-weight: 700;
            color: {color};
            letter-spacing: -1px;
        ''')
        value_label.setAlignment(Qt.AlignRight)
        
        layout.addWidget(value_label)
        layout.addStretch()
        
        return card
    
    def refresh(self):
        """Refresh dashboard data"""
        # Update stats
        stats = InventoryService.get_dashboard_stats()
        
        for key, value in stats.items():
            if key in self.stat_cards:
                card = self.stat_cards[key]
                value_label = card.findChild(QLabel, 'value')
                if value_label:
                    value_label.setText(PersianDate.to_persian_digits(str(value)))
        
        # Update recent activity
        recent_txs = InventoryService.get_transactions()[:15]
        
        is_dark = Theme.get_current_theme() == 'dark'
        item_bg = 'rgba(255, 255, 255, 0.03)' if is_dark else 'rgba(0, 0, 0, 0.02)'
        text_color = Theme.DARK_TEXT_PRIMARY if is_dark else Theme.LIGHT_TEXT_PRIMARY
        muted_color = Theme.DARK_TEXT_MUTED if is_dark else Theme.LIGHT_TEXT_MUTED
        
        activity_html = f'<div style="line-height: 1.6; color: {text_color};">'
        
        for tx in recent_txs:
            tx_type = {'IN': 'ورود', 'OUT': 'خروج', 'ADJ': 'اصلاحیه'}.get(tx['type'], tx['type'])
            time = PersianDate.to_persian(tx['created_at'])
            
            # Color and icon based on type
            if tx['type'] == 'IN':
                color = Theme.SUCCESS
                icon = '⬆️'
            elif tx['type'] == 'OUT':
                color = Theme.DANGER
                icon = '⬇️'
            else:
                color = Theme.WARNING
                icon = '🔄'
            
            activity_html += f'''
                <div style="
                    margin-bottom: 10px;
                    padding: 14px;
                    background-color: {item_bg};
                    border-radius: 8px;
                    border-right: 3px solid {color};
                ">
                    <div style="margin-bottom: 6px;">
                        <span style="color: {color}; font-weight: 700; font-size: 11pt;">
                            {icon} {tx_type}
                        </span>
                        <span style="color: {text_color}; font-size: 11pt; margin: 0 8px;">
                            {tx['item_name']}
                        </span>
                        <span style="color: {muted_color}; font-size: 10pt;">
                            ({tx['qty']} عدد)
                        </span>
                    </div>
                    <div style="color: {muted_color}; font-size: 9pt;">
                        📅 {time}
                    </div>
                </div>
            '''
        
        activity_html += '</div>'
        
        self.activity_label.setText(activity_html if recent_txs else 
                                    f'<div style="text-align: center; padding: 40px; color: {muted_color};">فعالیتی ثبت نشده است</div>')
