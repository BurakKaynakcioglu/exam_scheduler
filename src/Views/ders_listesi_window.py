from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QHeaderView, QFrame, QLineEdit
)
from PyQt6.QtCore import Qt
from DB.database import get_dersler, get_ogrenciler

class DersListesiWindow(QMainWindow):    
    def __init__(self, user_info: dict):
        super().__init__()
        self.user_info = user_info
        self.selected_ders_kodu = None
        self.all_dersler = []
        self.init_ui()
        self.load_dersler()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle(f"Ders Listesi - {self.user_info['department']}")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        ders_panel = self.create_ders_panel()
        main_layout.addWidget(ders_panel, 1)
        
        ogrenci_panel = self.create_ogrenci_panel()
        main_layout.addWidget(ogrenci_panel, 1)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
        
    def create_ders_panel(self):
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 5px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        
        header_container = QWidget()
        header_container.setStyleSheet("""
            QWidget {
                background-color: #e9ecef;
                border-radius: 5px;
                padding: 20px 10px;
            }
        """)
        header_layout = QHBoxLayout(header_container)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(0)
        
        self.ders_title = QLabel("📘 Dersler")
        self.ders_title.setStyleSheet("""
            font-size: 14px; 
            font-weight: bold; 
            color: #2c3e50;
            background-color: transparent;
        """)
        self.ders_title.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        header_layout.addWidget(self.ders_title)
        
        header_layout.addStretch()
        
        search_label = QLabel("🔍")
        search_label.setStyleSheet("""
            font-size: 14px; 
            color: #2c3e50;
            background-color: transparent;
        """)
        header_layout.addWidget(search_label)
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ders kodu ara...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: #2c3e50;
                min-width: 170px;
            }
            QLineEdit:focus {
                border: 2px solid #28a745;
            }
        """)
        self.search_input.textChanged.connect(self.filter_dersler)
        header_layout.addWidget(self.search_input)
        header_layout.addSpacing(10)
        
        layout.addWidget(header_container)
        
        self.ders_table = QTableWidget()
        self.ders_table.setColumnCount(6)
        self.ders_table.setHorizontalHeaderLabels([
            "Sınıf", "Ders Kodu", "Ders Adı", "Öğretim Elemanı", "Ders Türü", ""
        ])
        
        self.ders_table.setStyleSheet("""
            QTableWidget {
                border: 2px solid #dee2e6;
                border-radius: 8px;
                background-color: white;
                gridline-color: #e9ecef;
            }
            QTableWidget::item {
                padding: 5px;
                color: #2c3e50;
            }
            QHeaderView::section {
                background-color: #28a745;
                color: white;
                padding: 10px 5px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        self.ders_table.horizontalHeader().setStretchLastSection(False)
        self.ders_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.ders_table.setColumnWidth(0, 50)
        self.ders_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        self.ders_table.setColumnWidth(1, 80)
        self.ders_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        self.ders_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        self.ders_table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        self.ders_table.setColumnWidth(4, 70)

        self.ders_table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        self.ders_table.setColumnWidth(5, 100)
        self.ders_table.verticalHeader().setVisible(False)
        self.ders_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.ders_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        layout.addWidget(self.ders_table)
        
        self.ders_stats = QLabel("Dersler yükleniyor...")
        self.ders_stats.setStyleSheet("""
            font-size: 12px; 
            color: #6c757d; 
            font-style: italic;
            padding: 5px;
        """)
        self.ders_stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.ders_stats)
        
        return panel
    
    def create_ogrenci_panel(self):
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 5px;
            }
        """)
        layout = QVBoxLayout(panel)
        layout.setSpacing(15)
        
        self.ogrenci_title = QLabel("👨‍🎓 Öğrenciler")
        self.ogrenci_title.setStyleSheet("""
            font-size: 14px; 
            font-weight: bold; 
            color: #2c3e50;
            padding: 10px;
            background-color: #e9ecef;
            border-radius: 5px;
        """)
        self.ogrenci_title.setWordWrap(True)
        self.ogrenci_title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        layout.addWidget(self.ogrenci_title)
        
        self.ogrenci_table = QTableWidget()
        self.ogrenci_table.setColumnCount(3)
        self.ogrenci_table.setHorizontalHeaderLabels([
            "Öğrenci No", "Ad Soyad", "Sınıf"
        ])
        

        self.ogrenci_table.setStyleSheet("""
            QTableWidget {
                border: 2px solid #dee2e6;
                border-radius: 8px;
                background-color: white;
                gridline-color: #e9ecef;
            }
            QTableWidget::item {
                padding: 8px;
                color: #2c3e50;
            }
            QHeaderView::section {
                background-color: #17a2b8;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
                font-size: 13px;
            }
        """)
        
        self.ogrenci_table.horizontalHeader().setStretchLastSection(True)
        self.ogrenci_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.ogrenci_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.ogrenci_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.ogrenci_table.verticalHeader().setVisible(False)
        self.ogrenci_table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
        self.ogrenci_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        
        layout.addWidget(self.ogrenci_table)
        
        self.ogrenci_stats = QLabel("Bir ders seçin")
        self.ogrenci_stats.setStyleSheet("""
            font-size: 12px; 
            color: #6c757d; 
            font-style: italic;
            padding: 5px;
        """)
        self.ogrenci_stats.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.ogrenci_stats)
        
        return panel
    
    def load_dersler(self):
        try:
            self.all_dersler = get_dersler(bolum_adi=self.user_info['department'])
            self.display_dersler(self.all_dersler)
            
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Dersler yüklenirken hata oluştu:\n{str(e)}")
    
    def display_dersler(self, dersler):
        self.ders_table.setRowCount(len(dersler))
        
        self.ders_stats.setText(f"Toplam {len(dersler)} ders")
        
        for row, ders in enumerate(dersler):
            sinif_item = QTableWidgetItem(str(ders['sinif']))
            sinif_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.ders_table.setItem(row, 0, sinif_item)
            
            kod_item = QTableWidgetItem(ders['ders_kodu'])
            kod_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.ders_table.setItem(row, 1, kod_item)
            
            ad_item = QTableWidgetItem(ders['ders_adi'])
            self.ders_table.setItem(row, 2, ad_item)
            
            ogretmen_item = QTableWidgetItem(ders['ogretim_elemani'])
            self.ders_table.setItem(row, 3, ogretmen_item)
            
            tur_item = QTableWidgetItem(ders['ders_turu'])
            tur_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if ders['ders_turu'] == 'Zorunlu':
                tur_item.setBackground(Qt.GlobalColor.lightGray)
            else:
                tur_item.setBackground(Qt.GlobalColor.yellow)
            
            self.ders_table.setItem(row, 4, tur_item)
            
            btn = QPushButton("Görüntüle")
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #007bff;
                    color: white;
                    padding: 5px 10px;
                    border: none;
                    border-radius: 4px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #0056b3;
                }
            """)
            btn.clicked.connect(lambda checked, dk=ders['ders_kodu']: self.load_ogrenciler(dk))
            self.ders_table.setCellWidget(row, 5, btn)
    
    def filter_dersler(self):
        search_text = self.search_input.text().strip().upper()
        
        if not search_text:
            self.display_dersler(self.all_dersler)
        else:
            filtered = [d for d in self.all_dersler if search_text in d['ders_kodu'].upper()]
            self.display_dersler(filtered)
    
    def load_ogrenciler(self, ders_kodu: str):
        try:
            self.selected_ders_kodu = ders_kodu
            
            dersler = get_dersler(bolum_adi=self.user_info['department'])
            ders_bilgi = next((d for d in dersler if d['ders_kodu'] == ders_kodu), None)
            
            if ders_bilgi:
                self.ogrenci_title.setText(
                    f"👨‍🎓 {ders_bilgi['ders_kodu']} - {ders_bilgi['ders_adi']}\n"
                    f"Öğretim Elemanı: {ders_bilgi['ogretim_elemani']} | "
                    f"Sınıf: {ders_bilgi['sinif']} | "
                    f"Tür: {ders_bilgi['ders_turu']}"
                )
            else:
                self.ogrenci_title.setText(f"👨‍🎓 Öğrenciler - {ders_kodu}")
            
            ogrenciler = get_ogrenciler(
                bolum_adi=self.user_info['department'],
                ders_kodu=ders_kodu
            )
            
            self.ogrenci_table.setRowCount(len(ogrenciler))
            
            for row, ogr in enumerate(ogrenciler):
                no_item = QTableWidgetItem(ogr['ogrenci_no'])
                no_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.ogrenci_table.setItem(row, 0, no_item)
                
                ad_item = QTableWidgetItem(ogr['ad_soyad'])
                self.ogrenci_table.setItem(row, 1, ad_item)
                
                sinif_item = QTableWidgetItem(str(ogr['sinif']))
                sinif_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.ogrenci_table.setItem(row, 2, sinif_item)
            
            self.ogrenci_stats.setText(f"Toplam {len(ogrenciler)} öğrenci")
            
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Öğrenciler yüklenirken hata oluştu:\n{str(e)}")
