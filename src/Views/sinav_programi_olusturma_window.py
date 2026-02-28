from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QCheckBox, QDateEdit, QTimeEdit,
    QComboBox, QSpinBox, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QGroupBox
)
from PyQt6.QtCore import Qt, QDate, QTime

from DB.database import get_dersler
from Algorithm.sinav_algoritma import sinav_programi_olustur
from Views.sinav_programi_gosterim_window import SinavProgramiGosterimWindow

class SinavProgramiOlusturmaWindow(QMainWindow):
    def __init__(self, user_info: dict):
        super().__init__()
        self.user_info = user_info
        self.selected_dersler = []
        self.all_dersler = []
        self.istisna_sureler = {}
        self.init_ui()
        self.load_dersler()
                
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle("Sınav Programı Oluştur - Kısıtlar")

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("📅 Sınav Programı Kısıtları")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { border: none; background-color: #f8f9fa; border-radius: 10px; }")
        
        scroll_widget = QWidget()
        scroll_widget.setStyleSheet("background-color: #f8f9fa; border-radius: 10px;")
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setSpacing(20)
        
        self.create_ders_secimi_section(scroll_layout)
        
        self.create_tarih_gun_section(scroll_layout)
        
        self.create_sinav_turu_section(scroll_layout)
        
        self.create_sinav_suresi_section(scroll_layout)
        
        self.create_bekleme_suresi_section(scroll_layout)
        
        self.create_ayni_zaman_kisiti_section(scroll_layout)
        
        scroll.setWidget(scroll_widget)
        main_layout.addWidget(scroll)
        
        self.create_bottom_buttons(main_layout)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
    
    def create_groupbox(self, title, border_color):
        group = QGroupBox(title)
        group.setStyleSheet(f"""
            QGroupBox {{
                font-size: 16px;
                font-weight: bold;
                color: #2c3e50;
                border: 2px solid {border_color};
                border-radius: 8px;
                margin-top: 10px;
                padding-top: 15px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }}
        """)
        return group
    
    def style_dateedit(self, date_edit):
        date_edit.setCalendarPopup(True)
        date_edit.setStyleSheet("""
            QDateEdit {
                padding: 5px;
                font-size: 13px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        calendar = date_edit.calendarWidget()
        calendar.setStyleSheet("""
            QCalendarWidget QWidget { background-color: white; color: black; }
            QCalendarWidget QAbstractItemView:enabled {
                color: black;
                selection-background-color: #3498db;
                selection-color: white;
            }
            QCalendarWidget QToolButton { color: black; }
            QCalendarWidget QSpinBox { color: black; }
            QCalendarWidget QMenu { color: black; }
        """)
    
    def create_ders_secimi_section(self, layout):
        group = self.create_groupbox("1️⃣ Ders Seçimi", "#3498db")
        group_layout = QVBoxLayout(group)
        
        info_label = QLabel("📋 Programa dahil olmaması istenen dersleri işaretleyerek çıkarın:")
        info_label.setStyleSheet("font-size: 13px; color: #2c3e50; font-weight: normal;")
        group_layout.addWidget(info_label)
        
        self.ders_table = QTableWidget()
        self.ders_table.setColumnCount(6)
        self.ders_table.setHorizontalHeaderLabels([
            "Çıkar", "Ders Kodu", "Ders Adı", "Öğretim Elemanı", "Sınıf", "Tür"
        ])
        
        header = self.ders_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        
        self.ders_table.setColumnWidth(0, 60)
        self.ders_table.setColumnWidth(4, 60)
        self.ders_table.setColumnWidth(5, 80)
        
        self.ders_table.setFixedHeight(350)
        self.ders_table.verticalHeader().setVisible(False)
        self.ders_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.ders_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.ders_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.ders_table.setShowGrid(True)
        self.ders_table.cellClicked.connect(self.toggle_checkbox)
        self.ders_table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                color: #2c3e50;
                gridline-color: #bdc3c7;
            }
            QTableWidget::item {
                border: none;
                padding: 8px;
                font-size: 13px;
            }
            QTableWidget::item:hover {
                background-color: #f8f9fa;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #2c3e50; /* Keep selected text color same as normal */
            }
            QHeaderView::section {
                background-color: #e9ecef;
                padding: 10px;
                font-weight: bold;
                border: none;
                color: #2c3e50;
                font-size: 14px;
            }
        """)
        
        group_layout.addWidget(self.ders_table)
        layout.addWidget(group)
    
    def create_tarih_gun_section(self, layout):
        group = self.create_groupbox("2️⃣ Sınav Tarihleri ve Günleri", "#28a745")
        group_layout = QVBoxLayout(group)
        
        date_layout = QHBoxLayout()
        tarih_label = QLabel("📅 Sınav Tarih Aralığı:")
        tarih_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        date_layout.addWidget(tarih_label)
        
        self.baslangic_tarih = QDateEdit()
        self.baslangic_tarih.setDate(QDate.currentDate())
        self.style_dateedit(self.baslangic_tarih)

        baslangic_label = QLabel("Başlangıç:")
        baslangic_label.setStyleSheet("color: #2c3e50;")
        date_layout.addWidget(baslangic_label)
        date_layout.addWidget(self.baslangic_tarih)
        
        self.bitis_tarih = QDateEdit()
        self.bitis_tarih.setDate(QDate.currentDate().addDays(14))
        self.style_dateedit(self.bitis_tarih)
        
        bitis_label = QLabel("Bitiş:")
        bitis_label.setStyleSheet("color: #2c3e50;")
        date_layout.addWidget(bitis_label)
        date_layout.addWidget(self.bitis_tarih)
        date_layout.addStretch()
        
        group_layout.addLayout(date_layout)
        
        gun_label = QLabel("🚫 Sınav Programına Dahil Olmayacak Günler:")
        gun_label.setStyleSheet("font-weight: bold; margin-top: 10px; color: #2c3e50;")
        group_layout.addWidget(gun_label)
        
        gun_layout = QHBoxLayout()
        gun_layout.setSpacing(15)
        self.gun_checkboxes = {}
        gunler = ["Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar"]
        for gun in gunler:
            cb = QCheckBox(gun)
            cb.setStyleSheet("""
                QCheckBox {
                    font-size: 13px; 
                    color: #2c3e50;
                    padding: 8px 12px;
                    border: 2px solid #bdc3c7;
                    border-radius: 5px;
                    background-color: white;
                }
                QCheckBox:hover {
                    border-color: #e74c3c;
                    background-color: #fdf2f2;
                }
                QCheckBox::indicator {
                    width: 16px;
                    height: 16px;
                    border: 2px solid #bdc3c7;
                    border-radius: 3px;
                    background-color: white;
                }
                QCheckBox::indicator:checked {
                    background-color: #e74c3c;
                    border-color: #c0392b;
                }
            """)
            if gun in ["Cumartesi", "Pazar"]:
                cb.setChecked(True)
            self.gun_checkboxes[gun] = cb
            gun_layout.addWidget(cb)
        gun_layout.addStretch()
        group_layout.addLayout(gun_layout)
        
        saat_layout = QHBoxLayout()
        saat_label = QLabel("🕐 Sınav Saatleri:")
        saat_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        saat_layout.addWidget(saat_label)
        
        self.baslangic_saat = QTimeEdit()
        self.baslangic_saat.setTime(QTime(9, 0))
        self.baslangic_saat.setDisplayFormat("HH:mm")
        self.baslangic_saat.setStyleSheet("""
            QTimeEdit {
                padding: 5px;
                font-size: 13px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        baslangic_saat_label = QLabel("Başlangıç:")
        baslangic_saat_label.setStyleSheet("color: #2c3e50;")
        saat_layout.addWidget(baslangic_saat_label)
        saat_layout.addWidget(self.baslangic_saat)
        
        self.bitis_saat = QTimeEdit()
        self.bitis_saat.setTime(QTime(20, 0))
        self.bitis_saat.setDisplayFormat("HH:mm")
        self.bitis_saat.setStyleSheet("""
            QTimeEdit {
                padding: 5px;
                font-size: 13px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        bitis_saat_label = QLabel("Bitiş:")
        bitis_saat_label.setStyleSheet("color: #2c3e50;")
        saat_layout.addWidget(bitis_saat_label)
        saat_layout.addWidget(self.bitis_saat)
        saat_layout.addStretch()
        
        group_layout.addLayout(saat_layout)
        layout.addWidget(group)
    
    def create_sinav_turu_section(self, layout):
        group = self.create_groupbox("3️⃣ Sınav Türü", "#ffc107")
        group_layout = QHBoxLayout(group)
        
        sinav_turu_label = QLabel("📝 Sınav Türünü Seçin:")
        sinav_turu_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        group_layout.addWidget(sinav_turu_label)
        
        self.sinav_turu_combo = QComboBox()
        self.sinav_turu_combo.addItems(["Vize", "Final", "Bütünleme"])
        self.sinav_turu_combo.setStyleSheet("""
            QComboBox {
                padding: 8px;
                font-size: 14px;
                min-width: 150px;
                color: #2c3e50;
                background-color: white;
                selection-background-color: #3498db;
                selection-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        group_layout.addWidget(self.sinav_turu_combo)
        group_layout.addStretch()
        
        layout.addWidget(group)
    
    def create_sinav_suresi_section(self, layout):
        group = self.create_groupbox("4️⃣ Sınav Süresi", "#17a2b8")
        group_layout = QVBoxLayout(group)
        
        default_layout = QHBoxLayout()
        varsayilan_label = QLabel("⏱️ Varsayılan Sınav Süresi:")
        varsayilan_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        default_layout.addWidget(varsayilan_label)
        
        self.varsayilan_sure = QSpinBox()
        self.varsayilan_sure.setRange(30, 300)
        self.varsayilan_sure.setValue(75)
        self.varsayilan_sure.setSuffix(" dakika")
        self.varsayilan_sure.setStyleSheet("""
            QSpinBox {
                padding: 5px;
                font-size: 14px;
                min-width: 120px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        default_layout.addWidget(self.varsayilan_sure)
        default_layout.addStretch()
        
        group_layout.addLayout(default_layout)
        
        istisna_label = QLabel("⚠️ İstisna Süreler (Varsayılandan farklı olan dersler):")
        istisna_label.setStyleSheet("font-weight: bold; margin-top: 10px; color: #2c3e50;")
        group_layout.addWidget(istisna_label)
        
        istisna_layout = QHBoxLayout()
        
        ders_label = QLabel("Ders:")
        ders_label.setStyleSheet("color: #2c3e50;")
        istisna_layout.addWidget(ders_label)
        self.istisna_ders_combo = QComboBox()
        self.istisna_ders_combo.setStyleSheet("""
            QComboBox {
                padding: 5px;
                font-size: 13px;
                min-width: 200px;
                color: #2c3e50;
                background-color: white;
                selection-background-color: #3498db;
                selection-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        istisna_layout.addWidget(self.istisna_ders_combo)
        
        sure_label = QLabel("Süre:")
        sure_label.setStyleSheet("color: #2c3e50;")
        istisna_layout.addWidget(sure_label)
        self.istisna_sure_spin = QSpinBox()
        self.istisna_sure_spin.setRange(0, 300)
        self.istisna_sure_spin.setValue(90)
        self.istisna_sure_spin.setSuffix(" dakika")
        self.istisna_sure_spin.setStyleSheet("""
            QSpinBox {
                padding: 5px;
                font-size: 13px;
                min-width: 120px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        istisna_layout.addWidget(self.istisna_sure_spin)
        
        istisna_ekle_btn = QPushButton("➕ Ekle")
        istisna_ekle_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px 15px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        istisna_ekle_btn.clicked.connect(self.add_istisna_sure)
        istisna_layout.addWidget(istisna_ekle_btn)
        istisna_layout.addStretch()
        
        group_layout.addLayout(istisna_layout)
        
        self.istisna_list_label = QLabel("📋 İstisna Süreler: Henüz eklenmedi")
        self.istisna_list_label.setStyleSheet("font-size: 12px; color: #2c3e50; margin-top: 5px;")
        group_layout.addWidget(self.istisna_list_label)
        
        layout.addWidget(group)
    
    def create_bekleme_suresi_section(self, layout):
        group = self.create_groupbox("5️⃣ Bekleme Süresi", "#e74c3c")
        group_layout = QHBoxLayout(group)
        
        bekleme_label = QLabel("⏳ Sınavlar Arası Bekleme Süresi:")
        bekleme_label.setStyleSheet("color: #2c3e50; font-weight: bold;")
        group_layout.addWidget(bekleme_label)
        
        self.bekleme_suresi = QSpinBox()
        self.bekleme_suresi.setRange(0, 60)
        self.bekleme_suresi.setValue(15)
        self.bekleme_suresi.setSuffix(" dakika")
        self.bekleme_suresi.setStyleSheet("""
            QSpinBox {
                padding: 5px;
                font-size: 14px;
                min-width: 120px;
                color: #2c3e50;
                background-color: white;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
            }
        """)
        group_layout.addWidget(self.bekleme_suresi)
        
        info = QLabel("(Bir sınav bittiğinde sonraki sınav başlayana kadar geçecek süre)")
        info.setStyleSheet("font-size: 12px; color: #2c3e50; font-weight: normal;")
        group_layout.addWidget(info)
        group_layout.addStretch()
        
        layout.addWidget(group)
    
    def create_ayni_zaman_kisiti_section(self, layout):
        group = self.create_groupbox("6️⃣ Sınavların Aynı Zamana Denk Gelmemesi", "#6f42c1")
        group_layout = QVBoxLayout(group)
        self.ayni_zaman_checkbox = QCheckBox(
            "🚫 Hiçbir dersin sınavı aynı anda olamaz "
            "(Bir sınav başladığında bitene kadar başka sınav başlamaz)"
        )
        self.ayni_zaman_checkbox.setStyleSheet("""
            QCheckBox {
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                background-color: white;
            }
            QCheckBox:hover {
                border-color: #6f42c1;
                background-color: #f8f9fa;
            }
            QCheckBox::indicator {
                width: 22px;
                height: 22px;
                border: 2px solid #bdc3c7;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #6f42c1;
                border-color: #5a2d91;
            }
        """)
        self.ayni_zaman_checkbox.setChecked(True)

        group_layout.addWidget(self.ayni_zaman_checkbox)

        info = QLabel(
            "ℹ️ Bu seçenek işaretli olduğunda, tüm sınavlar sırayla yapılır. "
            "İşaretli değilse, farklı derslikler aynı anda kullanılabilir."
        )
        info.setStyleSheet("font-size: 12px; color: #6c757d; font-weight: normal; margin-top: 5px;")
        info.setWordWrap(True)
        group_layout.addWidget(info)
        layout.addWidget(group)
    
    def create_bottom_buttons(self, layout):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(15)
        
        cancel_btn = QPushButton("❌ İptal")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                padding: 12px 30px;
                border-radius: 5px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        cancel_btn.clicked.connect(self.close)
        
        create_btn = QPushButton("✅ Programı Oluştur")
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 12px 30px;
                border-radius: 5px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        create_btn.clicked.connect(self.create_program)
        
        button_layout.addStretch()
        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_btn)
        
        layout.addLayout(button_layout)
    
    def load_dersler(self):
        user_department = self.user_info['department']
        self.all_dersler = get_dersler(bolum_adi=user_department)
        
        self.ders_table.setRowCount(0)
        self.istisna_ders_combo.clear()
        
        for ders in self.all_dersler:
            row = self.ders_table.rowCount()
            self.ders_table.insertRow(row)
            
            checkbox = QCheckBox()
            checkbox.setStyleSheet("""
                QCheckBox {
                    padding: 5px;
                }
                QCheckBox::indicator {
                    width: 24px;
                    height: 24px;
                    border: 2px solid #bdc3c7;
                    border-radius: 4px;
                    background-color: white;
                }
                QCheckBox::indicator:checked {
                    background-color: #e74c3c;
                    border-color: #c0392b;
                }
            """)
            checkbox.stateChanged.connect(lambda: None)
            
            checkbox_widget = QWidget()
            checkbox_layout = QHBoxLayout(checkbox_widget)
            checkbox_layout.addWidget(checkbox)
            checkbox_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            checkbox_layout.setContentsMargins(5, 5, 5, 5)
            self.ders_table.setCellWidget(row, 0, checkbox_widget)
            
            self.ders_table.setItem(row, 1, QTableWidgetItem(ders['ders_kodu']))
            self.ders_table.setItem(row, 2, QTableWidgetItem(ders['ders_adi']))
            self.ders_table.setItem(row, 3, QTableWidgetItem(ders['ogretim_elemani']))
            self.ders_table.setItem(row, 4, QTableWidgetItem(str(ders['sinif'])))
            self.ders_table.setItem(row, 5, QTableWidgetItem(ders['ders_turu']))
            
            self.istisna_ders_combo.addItem(
                f"{ders['ders_kodu']} - {ders['ders_adi']}", 
                ders['ders_kodu']
            )
    
    def add_istisna_sure(self):
        ders_kodu = self.istisna_ders_combo.currentData()
        sure = self.istisna_sure_spin.value()
        
        if ders_kodu:
            self.istisna_sureler[ders_kodu] = sure
            self.update_istisna_list()
    
    def toggle_checkbox(self, row, column):
        if column != 0:
            checkbox_widget = self.ders_table.cellWidget(row, 0)
            if checkbox_widget:
                checkbox = checkbox_widget.findChild(QCheckBox)
                if checkbox:
                    checkbox.setChecked(not checkbox.isChecked())
    
    def update_istisna_list(self):
        if self.istisna_sureler:
            text = "📋 İstisna Süreler: "
            items = [f"{kod} ({sure} dk)" for kod, sure in self.istisna_sureler.items()]
            text += ", ".join(items)
            self.istisna_list_label.setText(text)
            self.istisna_list_label.setStyleSheet("font-size: 12px; color: #28a745; margin-top: 5px; font-weight: bold;")
        else:
            self.istisna_list_label.setText("📋 İstisna Süreler: Henüz eklenmedi")
            self.istisna_list_label.setStyleSheet("font-size: 12px; color: #2c3e50; margin-top: 5px;")
    
    def create_program(self):
        selected_dersler = []
        for row in range(self.ders_table.rowCount()):
            checkbox_widget = self.ders_table.cellWidget(row, 0)
            checkbox = checkbox_widget.findChild(QCheckBox)
            if not checkbox.isChecked():
                ders_kodu = self.ders_table.item(row, 1).text()
                selected_dersler.append(ders_kodu)
        
        hariç_gunler = [gun for gun, cb in self.gun_checkboxes.items() if cb.isChecked()]
        
        kisitlar = {
            'dersler': selected_dersler,
            'baslangic_tarih': self.baslangic_tarih.date().toString("yyyy-MM-dd"),
            'bitis_tarih': self.bitis_tarih.date().toString("yyyy-MM-dd"),
            'hariç_gunler': hariç_gunler,
            'baslangic_saat': self.baslangic_saat.time().toString("HH:mm"),
            'bitis_saat': self.bitis_saat.time().toString("HH:mm"),
            'sinav_turu': self.sinav_turu_combo.currentText(),
            'varsayilan_sure': self.varsayilan_sure.value(),
            'istisna_sureler': self.istisna_sureler,
            'bekleme_suresi': self.bekleme_suresi.value(),
            'ayni_zaman_kisiti': self.ayni_zaman_checkbox.isChecked()
        }
        
        if not selected_dersler:
            QMessageBox.warning(self, "Uyarı", "En az bir ders seçilmelidir!")
            return
        
        if self.baslangic_tarih.date() > self.bitis_tarih.date():
            QMessageBox.warning(self, "Uyarı", "Başlangıç tarihi bitiş tarihinden önce olmalıdır!")
            return
        
        if self.baslangic_saat.time() >= self.bitis_saat.time():
            QMessageBox.warning(self, "Uyarı", "Başlangıç saati bitiş saatinden önce olmalıdır!")
            return
        
        print(len(kisitlar["dersler"]))
        print(kisitlar)
        
        result = sinav_programi_olustur(kisitlar, self.user_info['department'])
        
        if result['success']:
            program = result['program']
            istatistikler = result['istatistikler']
            
            self.program_dialog = SinavProgramiGosterimWindow(
                     self.user_info,
                     program,
                     istatistikler,
                )
            self.program_dialog.show()
            
        else:
            error_message = result['message']
            QMessageBox.critical(
                self, 
                "Sınav Programı Oluşturulamadı", 
                f"❌ Program oluşturulurken hata oluştu:\n\n{error_message}"
            )