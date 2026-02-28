from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QMessageBox, QFileDialog, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from DB.database import get_derslikler, yukle_ders_listesi, get_dersler, yukle_ogrenci_listesi, get_ogrenciler, sil_tum_dersleri, sil_tum_ogrencileri


class KoordinatorWindow(QMainWindow):
    logout_signal = pyqtSignal()
    
    def __init__(self, user_info: dict):
        super().__init__()
        self.user_info = user_info
        self.derslik_window = None
        self.ders_listesi_path = None
        self.ogrenci_listesi_path = None
        self.has_derslik = self.check_derslik_exists()
        self.has_ders = self.check_ders_exists()
        self.has_ogrenci = self.check_ogrenci_exists()
        self.init_ui()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle(f"Sınav Planlama Sistemi - Koordinatör - {self.user_info['username']}")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setSpacing(25)
        layout.setContentsMargins(40, 40, 40, 40)
        
        welcome_label = QLabel(f"Hoş Geldiniz, {self.user_info['username']}!")
        welcome_font = QFont()
        welcome_font.setPointSize(20)
        welcome_font.setBold(True)
        welcome_label.setFont(welcome_font)
        welcome_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        
        info_label = QLabel(
            f"Bölüm: {self.user_info['department']} | "
            f"Rol: {self.user_info['role']}"
        )
        info_label.setStyleSheet("""
            color: #7f8c8d; 
            font-size: 13px;
            background-color: #e9ecef;
            padding: 12px;
            border-radius: 8px;
        """)
        info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        menu_label = QLabel("📋 İşlemler")
        menu_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #2c3e50; margin-top: 10px;")
        
        menu_frame = QWidget()
        menu_layout = QHBoxLayout(menu_frame)
        menu_layout.setSpacing(15)
        
        derslik_btn = QPushButton("📚 Derslik Yönetimi")
        derslik_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                padding: 20px 30px;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: bold;
                min-height: 80px;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
        """)
        derslik_btn.clicked.connect(self.open_derslik_window)
        menu_layout.addWidget(derslik_btn)
        
        if self.has_ders:
            ders_frame = QWidget()
            ders_vlayout = QVBoxLayout(ders_frame)
            ders_vlayout.setSpacing(8)
            ders_vlayout.setContentsMargins(0, 0, 0, 0)
            ders_vlayout.addStretch()
            
            ders_goruntule_btn = QPushButton("📘 Ders Listesi")
            ders_goruntule_btn.setStyleSheet("""
                QPushButton {
                    background-color: #28a745;
                    color: white;
                    padding: 20px 30px;
                    border: none;
                    border-radius: 10px;
                    font-size: 15px;
                    font-weight: bold;
                    min-height: 80px;
                }
                QPushButton:hover {
                    background-color: #218838;
                }
            """)
            ders_goruntule_btn.clicked.connect(self.open_ders_listesi_window)
            ders_vlayout.addWidget(ders_goruntule_btn)
            
            ders_reload_btn = QPushButton("🔄 Yeniden Dosya Yükle")
            ders_reload_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ffc107;
                    color: #000;
                    padding: 8px 15px;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #e0a800;
                }
            """)
            ders_reload_btn.clicked.connect(self.reload_ders_listesi)
            ders_vlayout.addWidget(ders_reload_btn)
            ders_vlayout.addStretch()
            
            menu_layout.addWidget(ders_frame)
        else:
            ders_upload_frame = self.create_upload_section(
                "📘 Ders Listesi",
                "ders"
            )
            menu_layout.addWidget(ders_upload_frame)
        
        if self.has_ogrenci:
            ogrenci_frame = QWidget()
            ogrenci_vlayout = QVBoxLayout(ogrenci_frame)
            ogrenci_vlayout.setSpacing(8)
            ogrenci_vlayout.setContentsMargins(0, 0, 0, 0)
            ogrenci_vlayout.addStretch()
            
            ogrenci_goruntule_btn = QPushButton("👨‍🎓 Öğrenci Listesi")
            ogrenci_goruntule_btn.setStyleSheet("""
                QPushButton {
                    background-color: #17a2b8;
                    color: white;
                    padding: 20px 30px;
                    border: none;
                    border-radius: 10px;
                    font-size: 15px;
                    font-weight: bold;
                    min-height: 80px;
                }
                QPushButton:hover {
                    background-color: #138496;
                }
            """)
            ogrenci_goruntule_btn.clicked.connect(self.open_ogrenci_listesi_window)
            ogrenci_vlayout.addWidget(ogrenci_goruntule_btn)
            
            ogrenci_reload_btn = QPushButton("🔄 Yeniden Dosya Yükle")
            ogrenci_reload_btn.setStyleSheet("""
                QPushButton {
                    background-color: #ffc107;
                    color: #000;
                    padding: 8px 15px;
                    border: none;
                    border-radius: 5px;
                    font-size: 12px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #e0a800;
                }
            """)
            ogrenci_reload_btn.clicked.connect(self.reload_ogrenci_listesi)
            ogrenci_vlayout.addWidget(ogrenci_reload_btn)            
            ogrenci_vlayout.addStretch()
            
            menu_layout.addWidget(ogrenci_frame)
        else:
            ogrenci_upload_frame = self.create_upload_section(
                "👨‍🎓 Öğrenci Listesi",
                "ogrenci"
            )
            menu_layout.addWidget(ogrenci_upload_frame)
        
        sinav_programi_frame = QWidget()
        sinav_programi_vlayout = QVBoxLayout(sinav_programi_frame)
        sinav_programi_vlayout.setSpacing(8)
        sinav_programi_vlayout.setContentsMargins(0, 0, 0, 0)
        sinav_programi_vlayout.addStretch()
        
        self.sinav_programi_btn = QPushButton("📅 Sınav Programı\n Oluştur")
        self.sinav_programi_btn.setStyleSheet("""
            QPushButton {
                background-color: #6f42c1;
                color: white;
                padding: 20px 30px;
                border: none;
                border-radius: 10px;
                font-size: 15px;
                font-weight: bold;
                min-height: 80px;
            }
            QPushButton:hover:enabled {
                background-color: #5a32a3;
            }
            QPushButton:disabled {
                background-color: #9ca3af;
                color: #d1d5db;
            }
        """)
        self.sinav_programi_btn.clicked.connect(self.create_exam_schedule)
        
        self.sinav_programi_btn.setEnabled(self.has_ders and self.has_ogrenci)
        
        sinav_programi_vlayout.addWidget(self.sinav_programi_btn)
        sinav_programi_vlayout.addStretch()
        
        menu_layout.addWidget(sinav_programi_frame)
        
        logout_button = QPushButton("Çıkış Yap")
        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #dc3545;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c82333;
            }
        """)
        logout_button.clicked.connect(self.handle_logout)
        
        layout.addWidget(welcome_label)
        layout.addWidget(info_label)
        layout.addWidget(menu_label)
        layout.addStretch()
        layout.addWidget(menu_frame)
        
        if not self.has_derslik:
            warning_label = QLabel(
                "⚠️ Uyarı: Bölümünüze ait derslik bulunmamaktadır.\n"
                "Dosya yüklemeden önce lütfen Derslik Yönetimi'nden en az bir derslik ekleyin."
            )
            warning_label.setStyleSheet("""
                color: #856404;
                font-size: 12px;
                background-color: #fff3cd;
                padding: 15px;
                border-radius: 8px;
                border: 2px solid #ffc107;
                margin-top: 15px;
            """)
            warning_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout.addWidget(warning_label)
        
        layout.addStretch()
        layout.addWidget(logout_button)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
    
    def check_derslik_exists(self):
        try:
            user_department = self.user_info.get('department', '')
            derslikler = get_derslikler(bolum_adi=user_department)
            return len(derslikler) > 0
        except Exception as e:
            print(f"Derslik kontrolü hatası: {e}")
            return False
    
    def check_ders_exists(self):
        try:
            user_department = self.user_info.get('department', '')
            dersler = get_dersler(bolum_adi=user_department)
            return len(dersler) > 0
        except Exception as e:
            print(f"Ders kontrolü hatası: {e}")
            return False
    
    def check_ogrenci_exists(self):
        try:
            user_department = self.user_info.get('department', '')
            ogrenciler = get_ogrenciler(bolum_adi=user_department)
            return len(ogrenciler) > 0
        except Exception as e:
            print(f"Öğrenci kontrolü hatası: {e}")
            return False
    
    def create_upload_section(self, title: str, file_type: str):
        frame = QFrame()
        
        if not self.has_derslik:
            frame.setStyleSheet("""
                QFrame {
                    background-color: #e9ecef;
                    border-radius: 10px;
                    padding: 15px;
                    border: 2px solid #dee2e6;
                }
            """)
        else:
            frame.setStyleSheet("""
                QFrame {
                    background-color: #f8f9fa;
                    border-radius: 10px;
                    padding: 15px;
                    border: 2px solid #dee2e6;
                }
            """)
        
        layout = QVBoxLayout(frame)
        layout.setSpacing(10)
        
        title_label = QLabel(title)
        if not self.has_derslik:
            title_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #6c757d;")
        else:
            title_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #2c3e50;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(title_label)
        
        if file_type == "ders":
            self.ders_path_label = QLabel("Dosya seçilmedi" if self.has_derslik else "Derslik ekleyin")
            self.ders_path_label.setStyleSheet("font-size: 10px; color: #999; font-style: italic;")
            self.ders_path_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.ders_path_label.setWordWrap(True)
            path_label = self.ders_path_label
        else:
            self.ogrenci_path_label = QLabel("Dosya seçilmedi" if self.has_derslik else "Derslik ekleyin")
            self.ogrenci_path_label.setStyleSheet("font-size: 10px; color: #999; font-style: italic;")
            self.ogrenci_path_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.ogrenci_path_label.setWordWrap(True)
            path_label = self.ogrenci_path_label
        
        select_btn = QPushButton("📂 Dosya Seç")
        select_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 8px 15px;
                border: none;
                border-radius: 5px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        select_btn.clicked.connect(lambda: self.select_excel_file(file_type))
        select_btn.setEnabled(self.has_derslik)
        
        upload_btn = QPushButton("⬆️ Yükle")
        upload_btn.setStyleSheet("""
            QPushButton {
                background-color: #007bff;
                color: white;
                padding: 8px 15px;
                border: none;
                border-radius: 5px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0056b3;
            }
            QPushButton:disabled {
                background-color: #6c757d;
            }
        """)
        upload_btn.clicked.connect(lambda: self.upload_excel_file(file_type))
        upload_btn.setEnabled(False)
        
        if file_type == "ders":
            self.ders_upload_btn = upload_btn
            self.ders_select_btn = select_btn
        else:
            self.ogrenci_upload_btn = upload_btn
            self.ogrenci_select_btn = select_btn
        
        layout.addWidget(path_label)
        layout.addWidget(select_btn)
        layout.addWidget(upload_btn)
        
        return frame
    
    def select_excel_file(self, file_type: str):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            f"{'Ders' if file_type == 'ders' else 'Öğrenci'} Listesi Excel Dosyası Seçin",
            "",
            "Excel Dosyaları (*.xlsx *.xls);;Tüm Dosyalar (*)"
        )
        
        if file_path:
            if file_type == "ders":
                self.ders_listesi_path = file_path
                self.ders_path_label.setText(f"📄 {file_path.split('/')[-1]}")
                self.ders_path_label.setStyleSheet("font-size: 11px; color: #28a745; font-weight: bold;")
                self.ders_upload_btn.setEnabled(True)
            else:
                self.ogrenci_listesi_path = file_path
                self.ogrenci_path_label.setText(f"📄 {file_path.split('/')[-1]}")
                self.ogrenci_path_label.setStyleSheet("font-size: 11px; color: #28a745; font-weight: bold;")
                self.ogrenci_upload_btn.setEnabled(True)
    
    def upload_excel_file(self, file_type: str):
        file_path = self.ders_listesi_path if file_type == "ders" else self.ogrenci_listesi_path
        
        if not file_path:
            QMessageBox.warning(self, "Uyarı", "Lütfen önce bir dosya seçin!")
            return
        
        try:
            if file_type == "ders":
                result = yukle_ders_listesi(file_path, self.user_info['department'])
                
                if result['success']:
                    message = f"✅ {result['message']}\n\n"
                    message += f"📄 Dosya: {file_path.split('/')[-1]}\n"
                    message += f"📚 Yüklenen Ders Sayısı: {result['eklenen']}"
                    
                    if result['hatalar']:
                        message += f"\n\n⚠️ {len(result['hatalar'])} hata oluştu:\n"
                        message += "\n".join(result['hatalar'][:5])
                        if len(result['hatalar']) > 5:
                            message += f"\n... ve {len(result['hatalar']) - 5} hata daha"
                    
                    QMessageBox.information(self, "Başarılı", message)
                    
                    self.ders_listesi_path = None
                    self.ders_path_label.setText("Dosya seçilmedi")
                    self.ders_path_label.setStyleSheet("font-size: 10px; color: #999; font-style: italic;")
                    self.ders_upload_btn.setEnabled(False)
                    
                    self.has_ders = self.check_ders_exists()
                    self.init_ui()
                else:
                    QMessageBox.critical(self, "Hata", result['message'])
            else:
                result = yukle_ogrenci_listesi(file_path, self.user_info['department'])
                
                if result['success']:
                    message = f"✅ {result['message']}\n\n"
                    message += f"📄 Dosya: {file_path.split('/')[-1]}\n"
                    message += f"👨‍🎓 Yüklenen Öğrenci Kaydı: {result['eklenen']}"
                    
                    if result['hatalar']:
                        message += f"\n\n⚠️ {len(result['hatalar'])} hata oluştu:\n"
                        message += "\n".join(result['hatalar'][:5])
                        if len(result['hatalar']) > 5:
                            message += f"\n... ve {len(result['hatalar']) - 5} hata daha"
                    
                    QMessageBox.information(self, "Başarılı", message)
                    
                    self.ogrenci_listesi_path = None
                    self.ogrenci_path_label.setText("Dosya seçilmedi")
                    self.ogrenci_path_label.setStyleSheet("font-size: 10px; color: #999; font-style: italic;")
                    self.ogrenci_upload_btn.setEnabled(False)
                    
                    self.has_ogrenci = self.check_ogrenci_exists()
                    self.init_ui()
                else:
                    QMessageBox.critical(self, "Hata", result['message'])
        except Exception as e:
            QMessageBox.critical(
                self,
                "Hata",
                f"Dosya yüklenirken bir hata oluştu:\n{str(e)}"
            )
    
    def open_derslik_window(self):
        from Views.derslik_window import DerslikWindow
        self.derslik_window = DerslikWindow(self.user_info)
        self.derslik_window.window_closed.connect(self.refresh_upload_sections)
        self.derslik_window.show()
    
    def open_ders_listesi_window(self):
        from Views.ders_listesi_window import DersListesiWindow
        self.ders_listesi_window = DersListesiWindow(self.user_info)
        self.ders_listesi_window.show()
    
    def open_ogrenci_listesi_window(self):
        from Views.ogrenci_listesi_window import OgrenciListesiWindow
        self.ogrenci_listesi_window = OgrenciListesiWindow(self.user_info)
        self.ogrenci_listesi_window.show()
    
    def create_exam_schedule(self):
        from Views.sinav_programi_olusturma_window import SinavProgramiOlusturmaWindow
        self.sinav_programi_window = SinavProgramiOlusturmaWindow(self.user_info)
        self.sinav_programi_window.show()
    
    def reload_ders_listesi(self):
        reply = QMessageBox.question(
            self,
            "Uyarı",
            "⚠️ Tüm ders verileri silinecek!\n\n"
            "Bu işlem geri alınamaz. Devam etmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = sil_tum_dersleri(self.user_info['department'])
            
            if result['success']:
                QMessageBox.information(
                    self,
                    "Başarılı",
                    f"✅ {result['message']}\n\n"
                    f"Şimdi yeni ders listesi yükleyebilirsiniz."
                )
                self.has_ders = self.check_ders_exists()
                self.init_ui()
            else:
                QMessageBox.critical(self, "Hata", result['message'])
    
    def reload_ogrenci_listesi(self):
        reply = QMessageBox.question(
            self,
            "Uyarı",
            "⚠️ Tüm öğrenci verileri silinecek!\n\n"
            "Bu işlem geri alınamaz. Devam etmek istiyor musunuz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            result = sil_tum_ogrencileri(self.user_info['department'])
            
            if result['success']:
                QMessageBox.information(
                    self,
                    "Başarılı",
                    f"✅ {result['message']}\n\n"
                    f"Şimdi yeni öğrenci listesi yükleyebilirsiniz."
                )
                self.has_ogrenci = self.check_ogrenci_exists()
                self.init_ui()
            else:
                QMessageBox.critical(self, "Hata", result['message'])
    
    def refresh_upload_sections(self):
        old_derslik = self.has_derslik
        old_ders = self.has_ders
        old_ogrenci = self.has_ogrenci
        
        self.has_derslik = self.check_derslik_exists()
        self.has_ders = self.check_ders_exists()
        self.has_ogrenci = self.check_ogrenci_exists()
        
        if old_derslik != self.has_derslik or old_ders != self.has_ders or old_ogrenci != self.has_ogrenci:
            self.init_ui()
    
    def handle_logout(self):
        reply = QMessageBox.question(
            self,
            "Çıkış",
            "Çıkış yapmak istediğinizden emin misiniz?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.logout_signal.emit()
            self.close()
