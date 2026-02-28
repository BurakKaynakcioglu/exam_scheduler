from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from DB.database import authenticate


class LoginWindow(QMainWindow):
    login_successful = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle("Sınav Planlama Sistemi - Giriş")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(80, 80, 80, 80)
        
        title_label = QLabel("Sınav Planlama Sistemi")
        title_font = QFont()
        title_font.setPointSize(25)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("color: #2c3e50; margin-bottom: 10px;")
        
        main_layout.addWidget(title_label)
        
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: #e9ecef;
                border-radius: 10px;
            }
        """)
        form_layout = QVBoxLayout(form_frame)
        
        username_label = QLabel("Kullanıcı Adı:")
        username_label.setStyleSheet("color: #2c3e50; font-weight: bold; padding-bottom: 3px;")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Kullanıcı adınızı girin")
        self.username_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 13px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.username_input.returnPressed.connect(self.handle_login)
        
        password_label = QLabel("Şifre:")
        password_label.setStyleSheet("color: #2c3e50; font-weight: bold; padding-top: 15px; padding-bottom: 3px;")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Şifrenizi girin")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            QLineEdit {
                padding: 8px;
                border: 2px solid #bdc3c7;
                border-radius: 5px;
                font-size: 13px;
                background-color: white;
                color: #2c3e50;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
            }
        """)
        self.password_input.returnPressed.connect(self.handle_login)
        
        form_layout.addWidget(username_label)
        form_layout.addWidget(self.username_input)
        form_layout.addWidget(password_label)
        form_layout.addWidget(self.password_input)
        
        main_layout.addWidget(form_frame)
        
        self.login_button = QPushButton("Giriş Yap")
        self.login_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.login_button.setStyleSheet("""
            QPushButton {
                background-color: #3498db;
                color: white;
                padding: 12px;
                border: none;
                border-radius: 5px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
            QPushButton:pressed {
                background-color: #21618c;
            }
        """)
        self.login_button.clicked.connect(self.handle_login)
        
        main_layout.addWidget(self.login_button)
        main_layout.addStretch()
        
        self.setStyleSheet("""
            QMainWindow {
                background-color: white;
            }
        """)
        
    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(
                self, 
                "Uyarı", 
                "Lütfen kullanıcı adı ve şifre giriniz."
            )
            return
        
        user = authenticate(username, password)
        
        if user:
            self.login_successful.emit({
                'id': user['id'], 
                'username': user['username'],
                'role': user['role'],
                'department': user['department']
            })
            self.close()
        else:
            QMessageBox.critical(
                self,
                "Hata",
                "Kullanıcı adı veya şifre hatalı!"
            )
            self.password_input.clear()
            self.password_input.setFocus()
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()
