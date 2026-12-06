from PySide6.QtWidgets import QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QPushButton,QLabel,QStackedWidget,QFrame
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon, QStyle
from ui.theme import Theme
from ui.pages.dashboard import DashboardPage
from ui.pages.items import ItemsPage
from ui.pages.move import MovePage
from ui.pages.transactions import TransactionsPage
from ui.pages.reports import ReportsPage
from ui.pages.settings import SettingsPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle("سامانه مدیریت موجودی"); self.resize(1280,800); self.setLayoutDirection(Qt.RightToLeft)
        base=QWidget(); base.setLayoutDirection(Qt.RightToLeft); outer=QHBoxLayout(base); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        self.sidebar=QFrame(); self.sidebar.setProperty("class","sidebar"); self.sidebar.setFixedWidth(230); sl=QVBoxLayout(self.sidebar); sl.setContentsMargins(12,20,12,16); sl.setSpacing(8)
        brand=QLabel("مدیریت موجودی"); brand.setProperty("class","title"); brand.setAlignment(Qt.AlignCenter); sl.addWidget(brand); sl.addSpacing(15)
        self.stack=QStackedWidget(); self.stack.setLayoutDirection(Qt.RightToLeft); self.pages=[DashboardPage(),ItemsPage(),MovePage(is_out=False),MovePage(is_out=True),TransactionsPage(),ReportsPage(),SettingsPage(self)]
        self.nav_names=["داشبورد","کالاها","ورود کالا","خروج کالا","تراکنش‌ها","گزارش‌ها","تنظیمات"]
        styles=[QStyle.SP_ComputerIcon,QStyle.SP_FileDialogListView,QStyle.SP_ArrowDown,QStyle.SP_ArrowUp,QStyle.SP_FileDialogDetailedView,QStyle.SP_FileDialogContentsView,QStyle.SP_FileDialogInfoView]
        self.nav=[]
        for i,(name,page,sp) in enumerate(zip(self.nav_names,self.pages,styles)):
            self.stack.addWidget(page); b=QPushButton(name); b.setProperty("class","nav"); b.setCheckable(True); b.setIcon(self.style().standardIcon(sp)); b.setLayoutDirection(Qt.RightToLeft); b.clicked.connect(lambda checked=False,index=i:self.show_page(index)); sl.addWidget(b); self.nav.append(b)
        sl.addStretch(1); outer.addWidget(self.sidebar); outer.addWidget(self.stack,1); self.setCentralWidget(base); self.show_page(0)
    def show_page(self,index):
        if 0<=index<len(self.pages):
            self.stack.setCurrentIndex(index)
            for i,b in enumerate(self.nav): b.setChecked(i==index)
