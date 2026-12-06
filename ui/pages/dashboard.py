from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QFrame, QGridLayout)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve, QTimer
from PySide6.QtGui import QPainter, QColor, QPen
from services.inventory import InventoryService
from utils.pdate import PersianDate
from database.db import Database

try:
    import pyqtgraph as pg
    PYQTGRAPH_AVAILABLE = True
except ImportError:
    PYQTGRAPH_AVAILABLE = False


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        
        # Set opacity for fade-in animation
        self.setWindowOpacity(0)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)
        
        # Title
        title = QLabel('داشبورد')
        title.setProperty('class', 'title')
        layout.addWidget(title)
        
        # Stats cards with glassmorphism
        self.stats_layout = QGridLayout()
        self.stats_layout.setSpacing(15)
        
        self.stat_cards = {}
        stat_items = [
            ('total_items', 'تعداد انواع کالا', '#32C98A'),
            ('total_qty', 'موجودی کل', '#32C98A'),
            ('low_stock', 'کالاهای کم‌موجود', '#F0A43A'),
            ('zero_stock', 'کالاهای بدون موجودی', '#F05252'),
        ]
        
        for i, (key, label, color) in enumerate(stat_items):
            card = self.create_stat_card(label, '0', color)
            self.stat_cards[key] = card
            self.stats_layout.addWidget(card, i // 2, i % 2)
        
        layout.addLayout(self.stats_layout)
        
        # Chart section
        chart_label = QLabel('نمودار ورود و خروج (30 روز اخیر)')
        chart_label.setStyleSheet('font-size: 14pt; font-weight: bold; margin-top: 10px;')
        layout.addWidget(chart_label)
        
        self.chart_frame = QFrame()
        self.chart_frame.setProperty('class', 'card')
        chart_layout = QVBoxLayout(self.chart_frame)
        
        if PYQTGRAPH_AVAILABLE:
            # Configure PyQtGraph
            pg.setConfigOptions(antialias=True)
            
            self.plot_widget = pg.PlotWidget()
            self.plot_widget.setBackground('transparent')
            self.plot_widget.showGrid(x=True, y=True, alpha=0.1)
            self.plot_widget.setLabel('right', 'تعداد')
            self.plot_widget.getAxis('right').setStyle(tickTextOffset=10)
            self.plot_widget.getAxis('right').setPen(color=(255, 255, 255, 100))
            self.plot_widget.getAxis('right').setTextPen(color=(255, 255, 255, 180))
            self.plot_widget.getAxis('bottom').setPen(color=(255, 255, 255, 100))
            self.plot_widget.getAxis('bottom').setTextPen(color=(255, 255, 255, 180))
            self.plot_widget.setMinimumHeight(300)
            
            chart_layout.addWidget(self.plot_widget)
        else:
            no_chart_label = QLabel('نصب pyqtgraph برای نمایش نمودار الزامی است:\npip install pyqtgraph')
            no_chart_label.setAlignment(Qt.AlignCenter)
            no_chart_label.setStyleSheet('color: rgba(255, 255, 255, 0.60); padding: 60px;')
            chart_layout.addWidget(no_chart_label)
        
        layout.addWidget(self.chart_frame)
        
        # Recent activity
        activity_label = QLabel('فعالیت‌های اخیر')
        activity_label.setStyleSheet('font-size: 14pt; font-weight: bold;')
        layout.addWidget(activity_label)
        
        self.activity_frame = QFrame()
        self.activity_frame.setProperty('class', 'card')
        activity_layout = QVBoxLayout(self.activity_frame)
        
        self.activity_label = QLabel('در حال بارگذاری...')
        self.activity_label.setStyleSheet('line-height: 1.6;')
        activity_layout.addWidget(self.activity_label)
        
        layout.addWidget(self.activity_frame)
        
        layout.addStretch()
        
        # Start fade-in animation
        QTimer.singleShot(50, self.animate_fade_in)
    
    def animate_fade_in(self):
        """Fade-in animation for page"""
        self.animation = QPropertyAnimation(self, b"windowOpacity")
        self.animation.setDuration(500)
        self.animation.setStartValue(0)
        self.animation.setEndValue(1)
        self.animation.setEasingCurve(QEasingCurve.OutCubic)
        self.animation.start()
    
    def create_stat_card(self, title: str, value: str, color: str) -> QFrame:
        """Create a glassmorphic statistics card"""
        card = QFrame()
        card.setProperty('class', 'card')
        card.setStyleSheet(f'''
            QFrame[class="card"] {{
                background-color: rgba(255, 255, 255, 0.08);
                border-radius: 16px;
                border: 1px solid rgba(255, 255, 255, 0.15);
                border-left: 4px solid {color};
                padding: 24px;
                min-height: 120px;
            }}
        ''')
        
        layout = QVBoxLayout(card)
        layout.setSpacing(10)
        
        title_label = QLabel(title)
        title_label.setStyleSheet('''
            font-size: 11pt;
            color: rgba(255, 255, 255, 0.70);
            font-weight: 500;
        ''')
        
        value_label = QLabel(value)
        value_label.setObjectName('value')
        value_label.setStyleSheet(f'''
            font-size: 32pt;
            font-weight: 700;
            color: {color};
            letter-spacing: -1px;
        ''')
        
        layout.addWidget(title_label)
        layout.addWidget(value_label)
        layout.addStretch()
        
        return card
    
    def load_chart_data(self):
        """Load and display chart data"""
        if not PYQTGRAPH_AVAILABLE:
            return
        
        # Get last 30 days of transaction data
        from datetime import datetime, timedelta
        
        end_date = datetime.now()
        start_date = end_date - timedelta(days=30)
        
        # Query IN transactions by day
        in_data = Database.query('''
            SELECT DATE(created_at) as day, SUM(qty) as total
            FROM transactions
            WHERE type = 'IN' AND created_at >= ? AND created_at <= ?
            GROUP BY DATE(created_at)
            ORDER BY day
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        # Query OUT transactions by day
        out_data = Database.query('''
            SELECT DATE(created_at) as day, SUM(qty) as total
            FROM transactions
            WHERE type = 'OUT' AND created_at >= ? AND created_at <= ?
            GROUP BY DATE(created_at)
            ORDER BY day
        ''', (start_date.strftime('%Y-%m-%d'), end_date.strftime('%Y-%m-%d')))
        
        # Prepare data for plotting
        in_dict = {row['day']: row['total'] for row in in_data}
        out_dict = {row['day']: row['total'] for row in out_data}
        
        # Generate all days in range
        days = []
        in_values = []
        out_values = []
        
        current_date = start_date
        while current_date <= end_date:
            day_str = current_date.strftime('%Y-%m-%d')
            days.append((current_date - start_date).days)
            in_values.append(in_dict.get(day_str, 0))
            out_values.append(out_dict.get(day_str, 0))
            current_date += timedelta(days=1)
        
        # Clear previous plots
        self.plot_widget.clear()
        
        # Plot IN data (green)
        pen_in = pg.mkPen(color='#32C98A', width=3)
        self.plot_widget.plot(
            days, in_values,
            pen=pen_in,
            name='ورود',
            fillLevel=0,
            fillBrush=(50, 201, 138, 30)
        )
        
        # Plot OUT data (red)
        pen_out = pg.mkPen(color='#F05252', width=3)
        self.plot_widget.plot(
            days, out_values,
            pen=pen_out,
            name='خروج',
            fillLevel=0,
            fillBrush=(240, 82, 82, 30)
        )
        
        # Add legend
        self.plot_widget.addLegend(offset=(10, 10))
    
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
        
        # Update chart
        self.load_chart_data()
        
        # Update recent activity
        recent_txs = InventoryService.get_transactions()[:10]
        
        activity_html = '<div style="line-height: 1.8;">'
        for tx in recent_txs:
            tx_type = {'IN': 'ورود', 'OUT': 'خروج', 'ADJ': 'اصلاحیه'}.get(tx['type'], tx['type'])
            time = PersianDate.to_persian(tx['created_at'])
            
            # Color based on type
            if tx['type'] == 'IN':
                color = '#32C98A'
            elif tx['type'] == 'OUT':
                color = '#F05252'
            else:
                color = '#F0A43A'
            
            activity_html += f'''
                <div style="margin-bottom: 8px; padding: 8px; background-color: rgba(255, 255, 255, 0.03); border-radius: 6px; border-right: 3px solid {color};">
                    <span style="color: {color}; font-weight: 600;">{tx_type}</span>:
                    <span style="color: rgba(255, 255, 255, 0.90);">{tx['item_name']}</span>
                    - <span style="color: rgba(255, 255, 255, 0.70);">{tx['qty']} عدد</span>
                    <br>
                    <span style="color: rgba(255, 255, 255, 0.50); font-size: 9pt;">{time}</span>
                </div>
            '''
        
        activity_html += '</div>'
        
        self.activity_label.setText(activity_html if recent_txs else 'فعالیتی ثبت نشده است')
        
        # Animate refresh
        self.animate_fade_in()
