import sys
import os
import atexit

from PyQt6.QtWidgets import QApplication

from DB.database import init_db
from Views.login_window import LoginWindow
from Views.admin_window import AdminWindow
from Views.koordinator_window import KoordinatorWindow

def cleanup_temp_pdf():
    try:
        src_dir = os.path.dirname(os.path.abspath(__file__))
        temp_pdf_path = os.path.join(src_dir, "temp_file.pdf")
        if os.path.exists(temp_pdf_path):
            os.remove(temp_pdf_path)
            print(f"Kapanışta geçici PDF silindi: {temp_pdf_path}")
            
        for fname in os.listdir(src_dir):
            if fname.lower().endswith('.xlsx'):
                fpath = os.path.join(src_dir, fname)
                try:
                    os.remove(fpath)
                    print(f"Kapanışta Excel dosyası silindi: {fpath}")
                except Exception as e:
                    print(f"Excel dosyası silinemedi: {fpath} - {e}")
                    
        oturma_dir = os.path.join(src_dir, 'oturma_planlari')
        if os.path.exists(oturma_dir) and os.path.isdir(oturma_dir):
            import shutil
            try:
                shutil.rmtree(oturma_dir)
                print(f"Kapanışta oturma_planlari klasörü ve içeriği silindi: {oturma_dir}")
            except Exception as e:
                print(f"oturma_planlari klasörü silinemedi: {oturma_dir} - {e}")
    except Exception as e:
        print(f"Kapanışta temizlik hatası: {e}")

atexit.register(cleanup_temp_pdf)

class ExamSchedulerApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.login_window = None
        self.main_window = None
        init_db()
        
    def show_login(self):
        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.show_main_window)
        self.login_window.show()
        
    def show_main_window(self, user_info: dict):
        if user_info['role'] == 'admin':
            self.main_window = AdminWindow(user_info)
            self.main_window.logout_signal.connect(self.handle_logout)
        else:
            self.main_window = KoordinatorWindow(user_info)
            self.main_window.logout_signal.connect(self.handle_logout)
        
        self.main_window.show()
        
    def handle_logout(self):
        if self.main_window:
            self.main_window.close()
            self.main_window = None
        self.show_login()
        
    def run(self):
        self.show_login()
        return self.app.exec()

if __name__ == "__main__":
    app = ExamSchedulerApp()
    sys.exit(app.run())
