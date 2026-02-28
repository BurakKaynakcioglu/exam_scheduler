from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QMessageBox, QFrame, QScrollArea, QLineEdit
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from DB.database import get_user_by_department, add_user as db_add_user, get_all_departments


class AdminWindow(QMainWindow):
    logout_signal = pyqtSignal()
    
    def __init__(self, user_info: dict):
        super().__init__()
        self.user_info = user_info
        self.selected_bolum = None
        self.init_ui()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle(f"Sınav Planlama Sistemi - Admin")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(40, 40, 40, 40)
        
        title_label = QLabel("Admin Paneli")
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        
        main_layout.addWidget(title_label)
        
        content_layout = QHBoxLayout()
        content_layout.setSpacing(20)
        
        left_frame = QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        left_layout = QVBoxLayout(left_frame)
        left_layout.setSpacing(10)
        
        left_title = QLabel("Bölüm Seçimi")
        left_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        left_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        left_layout.addWidget(left_title)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)
        
        self.create_bolum_buttons()
        
        left_layout.addWidget(self.scroll_area)
        
        right_frame = QFrame()
        right_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border-radius: 10px;
                padding: 10px;
            }
        """)
        right_layout = QVBoxLayout(right_frame)
        right_layout.setSpacing(0)
        
        right_title = QLabel("Yeni Kullanıcı Ekle")
        right_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        right_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_layout.addWidget(right_title)
        
        username_label = QLabel("Kullanıcı Adı:")
        username_label.setStyleSheet("font-weight: bold; color: #34495e;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Kullanıcı adını giriniz")
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        
        password_label = QLabel("Şifre:")
        password_label.setStyleSheet("font-weight: bold; color: #34495e; padding-top: 20px")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Şifreyi giriniz")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        
        dept_label = QLabel("Bölüm:")
        dept_label.setStyleSheet("font-weight: bold; color: #34495e; padding-top: 20px")
        self.dept_input = QLineEdit()
        self.dept_input.setPlaceholderText("Bölüm adını giriniz (örn: Bilgisayar Mühendisliği)")
        self.dept_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 14px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        
        save_button = QPushButton("💾 Kullanıcı Ekle")
        save_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 15px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #229954;
            }
        """)
        save_button.clicked.connect(self.add_user)
        
        right_layout.addWidget(username_label)
        right_layout.addWidget(self.username_input)
        right_layout.addWidget(password_label)
        right_layout.addWidget(self.password_input)
        right_layout.addWidget(dept_label)
        right_layout.addWidget(self.dept_input)
        right_layout.addSpacing(20)
        right_layout.addWidget(save_button)
        right_layout.addStretch()
        
        content_layout.addWidget(left_frame, 1)
        content_layout.addWidget(right_frame, 1)
        
        main_layout.addLayout(content_layout)
        
        bottom_layout = QHBoxLayout()
        
        logout_button = QPushButton("Çıkış Yap")
        logout_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                padding: 15px 30px;
                border: none;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
        """)
        logout_button.clicked.connect(self.handle_logout)
        
        bottom_layout.addStretch()
        bottom_layout.addWidget(logout_button)
        
        main_layout.addLayout(bottom_layout)
        
        self.setStyleSheet("QMainWindow { background-color: white; }")
    
    def create_bolum_buttons(self):
        bolumler = self.get_bolumler()
        
        buttons_frame = QFrame()
        buttons_frame.setStyleSheet("""
            QFrame {
                background-color: #e9ecef;
                border-radius: 15px;
                padding: 15px;
            }
        """)
        buttons_layout = QVBoxLayout(buttons_frame)
        buttons_layout.setSpacing(15)
        
        colors = ["#3498db", "#9b59b6", "#f39c12", "#e74c3c", "#16a085", "#2ecc71", "#e67e22"]
        
        for index, bolum_adi in enumerate(bolumler):
            color = colors[index % len(colors)]
            btn = QPushButton(f"📚  {bolum_adi}")
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {color};
                    color: white;
                    padding: 12px;
                    border: none;
                    border-radius: 10px;
                    font-size: 15px;
                    font-weight: bold;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: {self.darken_color(color)};
                }}
                QPushButton:pressed {{
                    background-color: {self.darken_color(color, 0.3)};
                }}
            """)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, b=bolum_adi: self.select_bolum(b))
            buttons_layout.addWidget(btn)
        
        self.scroll_area.setWidget(buttons_frame)
    
    def add_user(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        role = "Bölüm Koordinatörü"
        department = self.dept_input.text().strip()
        
        if not username:
            QMessageBox.warning(self, "Hata", "Kullanıcı adı boş olamaz!")
            return
        
        if not password:
            QMessageBox.warning(self, "Hata", "Şifre boş olamaz!")
            return
        
        if not department:
            QMessageBox.warning(self, "Hata", "Bölüm Koordinatörü için bölüm girmelisiniz!")
            return
        
        existing_user = get_user_by_department(department)
        if existing_user:
            QMessageBox.warning(
                self, 
                "Hata", 
                f"'{department}' bölümü için zaten bir koordinatör var!\n"
                f"Kullanıcı: {existing_user['username']}\n"
                f"Bölüm: {existing_user['department']}"
            )
            return
        
        try:
            success = db_add_user(
                username=username,
                password=password,
                role=role,
                department=department
            )
            
            if success:
                QMessageBox.information(self, "Başarılı", f"'{username}' kullanıcısı başarıyla eklendi!")
                
                self.username_input.clear()
                self.password_input.clear()
                self.dept_input.clear()
                
                self.create_bolum_buttons()
            else:
                QMessageBox.warning(self, "Hata", "Bu kullanıcı adı zaten kullanımda!")
            
        except Exception as e:
            QMessageBox.critical(self, "Hata", f"Kullanıcı eklenirken hata oluştu:\n{e}")
    
    def get_bolumler(self):
        try:
            bolumler = get_all_departments()
            return bolumler if bolumler else ["Bölüm bulunamadı"]
        except Exception as e:
            print(f"Hata: {e}")
            return ["Bölüm yüklenemedi"]
    
    def darken_color(self, hex_color: str, factor: float = 0.2) -> str:
        color_map = {
            "#3498db": "#2980b9",
            "#9b59b6": "#8e44ad",
            "#f39c12": "#e67e22",
            "#e74c3c": "#c0392b",
            "#95a5a6": "#7f8c8d",
            "#16a085": "#138d75",
            "#2ecc71": "#27ae60",
            "#e67e22": "#d35400"
        }
        return color_map.get(hex_color, hex_color)
    
    def select_bolum(self, bolum_adi: str):
        self.selected_bolum = bolum_adi
        
        admin_user_for_bolum = {
            'username': self.user_info['username'],
            'role': 'Admin',
            'department': bolum_adi
        }
        
        from Views.koordinator_window import KoordinatorWindow
        self.koordinator_window = KoordinatorWindow(admin_user_for_bolum)
        
        self.koordinator_window.logout_signal.connect(self.handle_koordinator_logout)
        
        self.koordinator_window.show()
    
    def handle_koordinator_logout(self):
        if self.koordinator_window:
            self.koordinator_window.close()
            self.koordinator_window = None
    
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
