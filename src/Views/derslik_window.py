from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QComboBox, QHeaderView, QFrame
)
from PyQt6.QtCore import pyqtSignal
from DB.database import get_derslikler, add_derslik, delete_derslik, update_derslik
from Views.sinif_gorunum_window import SinifGorumWindow


class DerslikWindow(QMainWindow):
    window_closed = pyqtSignal()
    
    def __init__(self, user_info: dict):
        super().__init__()
        self.user_info = user_info
        self.selected_row = None
        self.init_ui()
        self.load_derslikler()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle("Derslik Yönetimi")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        form_panel = self.create_form_panel()
        main_layout.addWidget(form_panel, 1)
        
        list_panel = self.create_list_panel()
        main_layout.addWidget(list_panel, 2)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
        
    def create_form_panel(self):
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
            }
        """)
        layout = QVBoxLayout(panel)
        
        title = QLabel("Derslik Bilgileri")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)
        
        self.bolum_input = self.create_input("Bölüm Adı:", layout)
        self.bolum_input.setReadOnly(True)
        self.bolum_input.setText(self.user_info.get('department', ''))
        self.bolum_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)
        self.kod_input = self.create_input("Derslik Kodu:", layout)
        self.ad_input = self.create_input("Derslik Adı:", layout)
        self.enine_input = self.create_input("Enine Sıra (Sütun):", layout)
        self.boyuna_input = self.create_input("Boyuna Sıra (Satır):", layout)
        
        self.enine_input.textChanged.connect(self.hesapla_kapasite)
        self.boyuna_input.textChanged.connect(self.hesapla_kapasite)
        
        sira_label = QLabel("Sıra Yapısı:")
        sira_label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        self.sira_combo = QComboBox()
        self.sira_combo.addItems(["2", "3", "4"])
        self.sira_combo.setStyleSheet("""
            QComboBox {
                padding: 6px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                selection-background-color: #3498db;
                selection-color: white;
                color: #2c3e50;
            }
        """)
        self.sira_combo.currentTextChanged.connect(self.hesapla_kapasite)
        layout.addWidget(sira_label)
        layout.addWidget(self.sira_combo)
        
        kapasite_label = QLabel("Kapasite (Otomatik):")
        kapasite_label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        self.kapasite_display = QLabel("0")
        self.kapasite_display.setStyleSheet("""
            QLabel {
                padding: 8px;
                border: 2px solid #28a745;
                border-radius: 5px;
                background-color: #d4edda;
                color: #155724;
                font-size: 16px;
                font-weight: bold;
            }
        """)
        layout.addWidget(kapasite_label)
        layout.addWidget(self.kapasite_display)
        
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(10)
        
        self.ekle_btn = QPushButton("Ekle")
        self.ekle_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        self.ekle_btn.clicked.connect(self.ekle_derslik)
        
        self.guncelle_btn = QPushButton("Güncelle")
        self.guncelle_btn.setStyleSheet("""
            QPushButton {
                background-color: #ffc107;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #e0a800;
            }
        """)
        self.guncelle_btn.clicked.connect(self.guncelle_derslik)
        self.guncelle_btn.setEnabled(False)
        
        self.sil_btn = QPushButton("Sil")
        self.sil_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        self.sil_btn.clicked.connect(self.sil_derslik)
        self.sil_btn.setEnabled(False)
        
        self.temizle_btn = QPushButton("Temizle")
        self.temizle_btn.setStyleSheet("""
            QPushButton {
                background-color: #6c757d;
                color: white;
                padding: 10px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #5a6268;
            }
        """)
        self.temizle_btn.clicked.connect(self.temizle_form)
        
        btn_layout.addWidget(self.ekle_btn)
        btn_layout.addWidget(self.guncelle_btn)
        btn_layout.addWidget(self.sil_btn)
        btn_layout.addWidget(self.temizle_btn)
        
        layout.addLayout(btn_layout)
        layout.addStretch()
        
        return panel
    
    def create_list_panel(self):
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setSpacing(10)
        
        header_layout = QHBoxLayout()
        title = QLabel("Derslik Listesi")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        search_label = QLabel("Derslik Kodu:")
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Ara...")
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                min-width: 200px;
                background-color: white;
                color: #2c3e50;
            }
        """)
        self.search_input.textChanged.connect(self.ara_derslik)
        
        header_layout.addWidget(search_label)
        header_layout.addWidget(self.search_input)
        
        layout.addLayout(header_layout)
        
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "Bölüm", "Kod", "Ad", "Kapasite", 
            "Enine", "Boyuna", "Sıra Yapısı", "İşlem"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(7, QHeaderView.ResizeMode.Fixed)
        self.table.setColumnWidth(7, 100)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setShowGrid(True)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #bdc3c7;
                color: #2c3e50;
                gridline-color: #bdc3c7;
            }
            QTableWidget::item {
                border: none;
                padding: 5px;
            }
            QTableWidget::item:selected {
                background-color: #007bff;
            }
            QHeaderView::section {
                background-color: #e9ecef;
                padding: 8px;
                font-weight: bold;
                border: none;
                color: #2c3e50;
            }
        """)
        self.table.cellClicked.connect(self.secili_satir)
        
        layout.addWidget(self.table)
        
        return panel
    
    def create_input(self, label_text, layout):
        label = QLabel(label_text)
        label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        input_field = QLineEdit()
        input_field.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: #2c3e50;
            }
        """)
        layout.addWidget(label)
        layout.addWidget(input_field)
        return input_field
    
    def load_derslikler(self):
        user_department = self.user_info.get('department', '')
        derslikler = get_derslikler(bolum_adi=user_department)
        self.table.setRowCount(0)
        
        for derslik in derslikler:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(derslik['bolum_adi']))
            self.table.setItem(row, 1, QTableWidgetItem(derslik['derslik_kodu']))
            self.table.setItem(row, 2, QTableWidgetItem(derslik['derslik_adi']))
            self.table.setItem(row, 3, QTableWidgetItem(str(derslik['kapasite'])))
            self.table.setItem(row, 4, QTableWidgetItem(str(derslik['enine_sira'])))
            self.table.setItem(row, 5, QTableWidgetItem(str(derslik['boyuna_sira'])))
            self.table.setItem(row, 6, QTableWidgetItem(str(derslik['sira_yapisi'])))
            
            gorunum_btn = QPushButton("Görüntüle")
            gorunum_btn.setStyleSheet("""
                QPushButton {
                    background-color: #17a2b8;
                    color: white;
                    padding: 5px ;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #138496;
                }
            """)
            gorunum_btn.clicked.connect(lambda checked, r=row: self.gorunum_goster(r))
            self.table.setCellWidget(row, 7, gorunum_btn)
    
    def hesapla_kapasite(self):
        try:
            enine = int(self.enine_input.text()) if self.enine_input.text() else 0
            boyuna = int(self.boyuna_input.text()) if self.boyuna_input.text() else 0
            sira_yapisi = int(self.sira_combo.currentText())
            
            kisi_per_sira = 1 if sira_yapisi == 2 else 2
            kapasite = enine * boyuna * kisi_per_sira
            
            self.kapasite_display.setText(str(kapasite))
        except:
            self.kapasite_display.setText("0")
    
    def ekle_derslik(self):
        if not self.validate_form():
            return
        
        try:
            enine = int(self.enine_input.text())
            boyuna = int(self.boyuna_input.text())
            sira_yapisi = int(self.sira_combo.currentText())
            kisi_per_sira = 1 if sira_yapisi == 2 else 2
            kapasite = enine * boyuna * kisi_per_sira
            
            success = add_derslik(
                bolum_adi=self.bolum_input.text().strip(),
                derslik_kodu=self.kod_input.text().strip(),
                derslik_adi=self.ad_input.text().strip(),
                kapasite=kapasite,
                enine_sira=enine,
                boyuna_sira=boyuna,
                sira_yapisi=sira_yapisi
            )
            
            if success:
                self.load_derslikler()
                self.temizle_form()
            else:
                QMessageBox.warning(
                    self, 
                    "Uyarı", 
                    f"'{self.kod_input.text().strip()}' derslik kodu zaten kullanılıyor!\n"
                    "Lütfen farklı bir derslik kodu giriniz."
                )
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Derslik eklenemedi:\n{str(e)}")
    
    def guncelle_derslik(self):
        if self.selected_row is None:
            return
        
        if not self.validate_form():
            return
        
        try:
            old_kod = self.table.item(self.selected_row, 1).text()
            
            enine = int(self.enine_input.text())
            boyuna = int(self.boyuna_input.text())
            sira_yapisi = int(self.sira_combo.currentText())
            kisi_per_sira = 1 if sira_yapisi == 2 else 2
            kapasite = enine * boyuna * kisi_per_sira
            
            success = update_derslik(
                old_kod=old_kod,
                bolum_adi=self.bolum_input.text().strip(),
                derslik_kodu=self.kod_input.text().strip(),
                derslik_adi=self.ad_input.text().strip(),
                kapasite=kapasite,
                enine_sira=enine,
                boyuna_sira=boyuna,
                sira_yapisi=sira_yapisi
            )
            
            if success:
                self.load_derslikler()
                self.temizle_form()
            else:
                QMessageBox.warning(
                    self, 
                    "Uyarı", 
                    f"'{self.kod_input.text().strip()}' derslik kodu zaten kullanılıyor!\n"
                    "Lütfen farklı bir derslik kodu giriniz."
                )
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Güncelleme başarısız:\n{str(e)}")
    
    def sil_derslik(self):
        if self.selected_row is None:
            return
        
        user_department = self.user_info.get('department', '')
        derslikler = get_derslikler(bolum_adi=user_department)
        
        if len(derslikler) <= 1:
            QMessageBox.warning(
                self,
                "Uyarı",
                "Son dersliği silemezsiniz!\n\n"
                "Bölümünüzde en az bir derslik olmalıdır."
            )
            return
        
        reply = QMessageBox.question(
            self, "Onay", 
            "Bu dersliği silmek istediğinizden emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                derslik_kodu = self.table.item(self.selected_row, 1).text()
                success = delete_derslik(derslik_kodu)
                
                if success:
                    self.load_derslikler()
                    self.temizle_form()
                else:
                    QMessageBox.warning(self, "Uyarı", "Derslik bulunamadı!")
            except Exception as e:
                QMessageBox.critical(self, "Hata", f"Silme başarısız:\n{str(e)}")
    
    def secili_satir(self, row, column):
        self.selected_row = row

        self.bolum_input.setText(self.table.item(row, 0).text())
        self.kod_input.setText(self.table.item(row, 1).text())
        self.ad_input.setText(self.table.item(row, 2).text())
        self.enine_input.setText(self.table.item(row, 4).text())
        self.boyuna_input.setText(self.table.item(row, 5).text())
        self.sira_combo.setCurrentText(self.table.item(row, 6).text())
        self.kod_input.setReadOnly(True)
        self.kod_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: #e9ecef;
                color: #6c757d;
            }
        """)

        self.ekle_btn.setEnabled(False)
        self.guncelle_btn.setEnabled(True)
        self.sil_btn.setEnabled(True)
    
    def temizle_form(self):
        self.bolum_input.setText(self.user_info.get('department', ''))
        self.kod_input.clear()
        self.kod_input.setReadOnly(False)
        self.kod_input.setStyleSheet("""
            QLineEdit {
                padding: 6px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                background-color: white;
                color: #2c3e50;
            }
        """)
        self.ad_input.clear()
        self.enine_input.clear()
        self.boyuna_input.clear()
        self.sira_combo.setCurrentIndex(0)
        self.kapasite_display.setText("0")
        
        self.selected_row = None
        self.ekle_btn.setEnabled(True)
        self.guncelle_btn.setEnabled(False)
        self.sil_btn.setEnabled(False)
        
        self.table.clearSelection()
    
    def validate_form(self):
        if not self.bolum_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Bölüm adı boş olamaz!")
            return False
        
        if not self.kod_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Derslik kodu boş olamaz!")
            return False
        
        if not self.ad_input.text().strip():
            QMessageBox.warning(self, "Uyarı", "Derslik adı boş olamaz!")
            return False
        
        try:
            enine = int(self.enine_input.text())
            if enine <= 0:
                raise ValueError
        except:
            QMessageBox.warning(self, "Uyarı", "Enine sıra geçerli bir sayı olmalı!")
            return False
        
        try:
            boyuna = int(self.boyuna_input.text())
            if boyuna <= 0:
                raise ValueError
        except:
            QMessageBox.warning(self, "Uyarı", "Boyuna sıra geçerli bir sayı olmalı!")
            return False
        
        return True
    
    def ara_derslik(self):
        search_text = self.search_input.text().strip().lower()
        user_department = self.user_info.get('department', '')
        
        if not search_text:
            self.load_derslikler()
            return
        
        derslikler = get_derslikler(bolum_adi=user_department)
        filtered = [d for d in derslikler if search_text in d['derslik_kodu'].lower()]
        
        self.table.setRowCount(0)
        
        for derslik in filtered:
            row = self.table.rowCount()
            self.table.insertRow(row)
            
            self.table.setItem(row, 0, QTableWidgetItem(derslik['bolum_adi']))
            self.table.setItem(row, 1, QTableWidgetItem(derslik['derslik_kodu']))
            self.table.setItem(row, 2, QTableWidgetItem(derslik['derslik_adi']))
            self.table.setItem(row, 3, QTableWidgetItem(str(derslik['kapasite'])))
            self.table.setItem(row, 4, QTableWidgetItem(str(derslik['enine_sira'])))
            self.table.setItem(row, 5, QTableWidgetItem(str(derslik['boyuna_sira'])))
            self.table.setItem(row, 6, QTableWidgetItem(str(derslik['sira_yapisi'])))
            
            gorunum_btn = QPushButton("Görüntüle")
            gorunum_btn.setStyleSheet("""
                QPushButton {
                    background-color: #17a2b8;
                    color: white;
                    padding: 5px 10px;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #138496;
                }
            """)
            gorunum_btn.clicked.connect(lambda checked, r=row: self.gorunum_goster(r))
            self.table.setCellWidget(row, 7, gorunum_btn)
    
    def gorunum_goster(self, row):
        derslik_info = {
            'bolum': self.table.item(row, 0).text(),
            'kod': self.table.item(row, 1).text(),
            'ad': self.table.item(row, 2).text(),
            'kapasite': int(self.table.item(row, 3).text()),
            'enine': int(self.table.item(row, 4).text()),
            'boyuna': int(self.table.item(row, 5).text()),
            'sira_yapisi': int(self.table.item(row, 6).text())
        }
        
        self.gorunum_window = SinifGorumWindow(derslik_info)
        self.gorunum_window.show()
    
    def closeEvent(self, event):
        self.window_closed.emit()
        event.accept()
