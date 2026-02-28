from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QFrame, QScrollArea
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QColor, QPen, QBrush, QFont


class SinifGorumWidget(QWidget):    
    def __init__(self, satir: int, sutun: int, sira_yapisi: int):
        super().__init__()
        self.satir = satir
        self.sutun = sutun
        self.sira_yapisi = sira_yapisi
        
        if self.sira_yapisi == 2:
            self.sira_genislik = 70
        elif self.sira_yapisi == 3:
            self.sira_genislik = 100
        else:
            self.sira_genislik = 130
            
        self.sira_yukseklik = 50
        self.bosluk = 20
        self.tahta_yukseklik = 60
        
        genislik = self.sutun * (self.sira_genislik + self.bosluk) + 100
        yukseklik = self.satir * (self.sira_yukseklik + self.bosluk) + self.tahta_yukseklik + 100
        self.setMinimumSize(genislik, yukseklik)
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        self.draw_board(painter)
        
        self.draw_desks(painter)
        
    def draw_board(self, painter):
        x = 50
        y = 20
        genislik = self.sutun * (self.sira_genislik + self.bosluk) - self.bosluk
        
        painter.setBrush(QBrush(QColor("#2d5016")))
        painter.setPen(QPen(QColor("#1a3009"), 3))
        painter.drawRect(x, y, genislik, self.tahta_yukseklik)
        
        painter.setPen(QPen(QColor("white")))
        font = QFont("Arial", 16, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(x, y, genislik, self.tahta_yukseklik, 
                        Qt.AlignmentFlag.AlignCenter, "TAHTA")
        
    def draw_desks(self, painter):
        baslangic_x = 50
        baslangic_y = self.tahta_yukseklik + 50
        
        for satir_idx in range(self.satir):
            for sutun_idx in range(self.sutun):
                x = baslangic_x + sutun_idx * (self.sira_genislik + self.bosluk)
                y = baslangic_y + satir_idx * (self.sira_yukseklik + self.bosluk)
                
                self.draw_single_desk(painter, x, y, satir_idx, sutun_idx)
                
    def draw_single_desk(self, painter, x, y, satir_idx, sutun_idx):
        painter.setBrush(QBrush(QColor("#d4a574")))
        painter.setPen(QPen(QColor("#8b6f47"), 2))
        painter.drawRoundedRect(x, y, self.sira_genislik, self.sira_yukseklik, 5, 5)
        
        self.draw_seats(painter, x, y)
        
    def draw_seats(self, painter, x, y):
        koltuk_genislik = 20
        koltuk_yukseklik = 30
        
        if self.sira_yapisi == 2:
            seat_x = x + 10
            seat_y = y + (self.sira_yukseklik - koltuk_yukseklik) / 2
            self.draw_seat(painter, seat_x, seat_y, koltuk_genislik, koltuk_yukseklik, True)
            
            seat_x_right = x + self.sira_genislik - koltuk_genislik - 10
            self.draw_seat(painter, seat_x_right, seat_y, koltuk_genislik, koltuk_yukseklik, False)
            
        elif self.sira_yapisi == 3:
            seat_y = y + (self.sira_yukseklik - koltuk_yukseklik) / 2
            
            seat_x_left = x + 5
            self.draw_seat(painter, seat_x_left, seat_y, koltuk_genislik, koltuk_yukseklik, True)
            
            seat_x_middle = x + (self.sira_genislik - koltuk_genislik) / 2
            self.draw_seat(painter, seat_x_middle, seat_y, koltuk_genislik, koltuk_yukseklik, False)
            
            seat_x_right = x + self.sira_genislik - koltuk_genislik - 5
            self.draw_seat(painter, seat_x_right, seat_y, koltuk_genislik, koltuk_yukseklik, True)
            
        elif self.sira_yapisi == 4:
            seat_y = y + (self.sira_yukseklik - koltuk_yukseklik) / 2
            bosluk = (self.sira_genislik - 4 * koltuk_genislik) / 5
            
            seat_x_left = x + bosluk
            self.draw_seat(painter, seat_x_left, seat_y, koltuk_genislik, koltuk_yukseklik, True)
            
            seat_x_left_middle = x + 2 * bosluk + koltuk_genislik
            self.draw_seat(painter, seat_x_left_middle, seat_y, koltuk_genislik, koltuk_yukseklik, False)
            
            seat_x_right_middle = x + 3 * bosluk + 2 * koltuk_genislik
            self.draw_seat(painter, seat_x_right_middle, seat_y, koltuk_genislik, koltuk_yukseklik, False)
            
            seat_x_right = x + 4 * bosluk + 3 * koltuk_genislik
            self.draw_seat(painter, seat_x_right, seat_y, koltuk_genislik, koltuk_yukseklik, True)
            
    def draw_seat(self, painter, x, y, width, height, occupied):
        if occupied:
            painter.setBrush(QBrush(QColor("#4a90e2")))
            painter.setPen(QPen(QColor("#2c5aa0"), 2))
        else:
            painter.setBrush(QBrush(QColor("#e0e0e0")))
            pen = QPen(QColor("#999999"), 1, Qt.PenStyle.DashLine)
            painter.setPen(pen)
            
        painter.drawEllipse(int(x), int(y), int(width), int(height))


class SinifGorumWindow(QMainWindow):
    def __init__(self, derslik_info: dict):
        super().__init__()
        self.derslik_info = derslik_info
        self.init_ui()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle(f"Sınıf Oturma Düzeni - {self.derslik_info['kod']}")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        self.create_header(main_layout)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: 2px solid #bdc3c7;
                border-radius: 10px;
                background-color: white;
            }
        """)
        
        sinif_widget = SinifGorumWidget(
            satir=self.derslik_info['boyuna'],
            sutun=self.derslik_info['enine'],
            sira_yapisi=self.derslik_info['sira_yapisi']
        )
        
        scroll_area.setWidget(sinif_widget)
        main_layout.addWidget(scroll_area)
        
        self.create_legend(main_layout)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
        
    def create_header(self, layout):
        header_frame = QFrame()
        header_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        header_layout = QVBoxLayout(header_frame)
        
        title = QLabel(f"🏫 {self.derslik_info['ad']}")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        info_layout = QHBoxLayout()
        
        sira_yapisi = self.derslik_info['sira_yapisi']
        ek = "'li" if sira_yapisi == 2 else "'lü"
        
        info_items = [
            f"Kod: {self.derslik_info['kod']}",
            f"Bölüm: {self.derslik_info['bolum']}",
            f"Kapasite: {self.derslik_info['kapasite']} kişi",
            f"Düzen: {self.derslik_info['boyuna']} Satır × {self.derslik_info['enine']} Sütun",
            f"Sıra Yapısı: {sira_yapisi}{ek}"
        ]
        
        for item in info_items:
            label = QLabel(item)
            label.setStyleSheet("font-size: 13px; color: #555; padding: 5px;")
            info_layout.addWidget(label)
            
        header_layout.addLayout(info_layout)
        layout.addWidget(header_frame)
        
    def create_legend(self, layout):
        legend_frame = QFrame()
        legend_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 15px;
            }
        """)
        legend_layout = QHBoxLayout(legend_frame)
        
        title = QLabel("📋 Açıklama:")
        title.setStyleSheet("font-weight: bold; font-size: 14px; color: #2c3e50;")
        legend_layout.addWidget(title)
        
        occupied_label = QLabel("🔵 Oturulabilir Yer")
        occupied_label.setStyleSheet("font-size: 13px; color: #555;")
        legend_layout.addWidget(occupied_label)
        
        empty_label = QLabel("⚪ Boş Yer")
        empty_label.setStyleSheet("font-size: 13px; color: #555;")
        legend_layout.addWidget(empty_label)
        
        if self.derslik_info['sira_yapisi'] == 2:
            rule_label = QLabel("• 2'li sıralarda sadece sol tarafa oturulur")
        else:
            rule_label = QLabel(f"• {self.derslik_info['sira_yapisi']}'lü sıralarda sadece iki uca oturulur")
            
        rule_label.setStyleSheet("font-size: 13px; color: #e74c3c; font-weight: bold;")
        legend_layout.addWidget(rule_label)
        
        legend_layout.addStretch()
        layout.addWidget(legend_frame)
