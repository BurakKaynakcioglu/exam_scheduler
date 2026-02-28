from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView,
    QMessageBox, QFrame
)
from PyQt6.QtCore import Qt

from Reports.excel_generator import ExcelReportGenerator
from Reports.pdf_generator import PDFReportGenerator

import os
from datetime import datetime
import sys
from collections import defaultdict

class SinavProgramiGosterimWindow(QMainWindow):
    def __init__(self, user_info: dict, program: list, istatistikler: dict):
        super().__init__()
        self.user_info = user_info
        self.program = program
        self.istatistikler = istatistikler
        self.init_ui()
        
    def init_ui(self):
        self.showMaximized()
        self.setWindowTitle("Sınav Programı Gösterimi")
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(5)
        main_layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("✅ Sınav Programı Başarıyla Oluşturuldu!")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("""
            font-size: 20px; 
            font-weight: bold; 
            color: #28a745;
            padding: 10px;
        """)
        main_layout.addWidget(title)

        stats_text = (
            f"📊 İstatistikler: "
            f"Toplam {self.istatistikler['toplam_ders']} sınav, "
            f"{self.istatistikler['toplam_gun']} gün, "
            f"{self.istatistikler['kullanilan_derslik_sayisi']} derslik | "
            f"Sınav Türü: {self.istatistikler['sinav_turu']}"
        )
        stats_label = QLabel(stats_text)
        stats_label.setStyleSheet("""
            font-size: 13px; 
            color: #2c3e50;
            padding: 10px;
            background-color: #e9ecef;
            border-radius: 5px;
        """)
        main_layout.addWidget(stats_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("QScrollArea { background-color: white; border: none; }")

        scroll_content = QWidget()
        scroll_content.setStyleSheet("QWidget { background-color: white; }")
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(5)

        program_by_date = defaultdict(list)
        for sinav in self.program:
            program_by_date[sinav['tarih']].append(sinav)

        for tarih, sinavlar in sorted(program_by_date.items()):
            spacer = QWidget()
            spacer.setFixedHeight(10)
            scroll_layout.addWidget(spacer)

            header = QLabel(f"📅 {tarih} ({sinavlar[0]['gun']})")
            header.setStyleSheet("""
                font-size: 15px;
                font-weight: bold;
                color: #28a745;
                background-color: #e9ecef;
                padding: 8px 12px;
                border-radius: 5px;
            """)
            scroll_layout.addWidget(header)

            frame = QFrame()
            frame_layout = QVBoxLayout(frame)
            frame_layout.setContentsMargins(5, 5, 5, 5)

            table = QTableWidget()
            table.setColumnCount(8)
            table.setHorizontalHeaderLabels([
                "Başlangıç", "Bitiş", "Sınıf",
                "Ders Kodu", "Ders Adı", "Derslik", "Öğrenci", "Oturma Planı"
            ])
            table.setRowCount(len(sinavlar))

            for row, sinav in enumerate(sinavlar):
                table.setItem(row, 0, QTableWidgetItem(sinav['baslangic_saat']))
                table.setItem(row, 1, QTableWidgetItem(sinav['bitis_saat']))

                sinif_item = QTableWidgetItem(str(sinav['sinif']))
                sinif_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(row, 2, sinif_item)

                table.setItem(row, 3, QTableWidgetItem(sinav['ders_kodu']))
                table.setItem(row, 4, QTableWidgetItem(sinav['ders_adi']))
                table.setItem(row, 5, QTableWidgetItem(sinav['derslik_adi']))

                ogr_item = QTableWidgetItem(str(sinav['ogrenci_sayisi']))
                ogr_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                table.setItem(row, 6, ogr_item)

                oturma_btn = QPushButton("Görüntüle")
                oturma_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #4a90e2;
                        color: white;
                        padding: 3px;
                        border-radius: 5px;
                        font-size: 12px;
                        font-weight: bold;
                    }
                    QPushButton:hover {
                        background-color: #357ab8;
                    }
                """)
                oturma_btn.clicked.connect(lambda checked, s=sinav: self.create_and_show_oturma_pdf(s, self.istatistikler))
                table.setCellWidget(row, 7, oturma_btn)

            table.verticalHeader().setVisible(False)
            table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
            table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)
            table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(0, 70)
            table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(1, 70)
            table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(2, 60)
            table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(3, 100)
            for col in range(4, table.columnCount() - 1):
                table.horizontalHeader().setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
            table.horizontalHeader().setSectionResizeMode(table.columnCount() - 1, QHeaderView.ResizeMode.Fixed)
            table.setColumnWidth(table.columnCount() - 1, 130)
            table.setFixedHeight(40 + len(sinavlar) * 35)
            for row in range(table.rowCount()):
                table.setRowHeight(row, 33)

            table.setStyleSheet("""
                QTableWidget {
                    border: 2px solid #dee2e6;
                    border-radius: 8px;
                    background-color: white;
                    gridline-color: #e9ecef;
                }
                QTableWidget::item {
                    padding: 6px;
                    color: #2c3e50;
                }
                QHeaderView::section {
                    background-color: #28a745;
                    color: white;
                    padding: 8px 5px;
                    border: none;
                    font-weight: bold;
                    font-size: 13px;
                }
            """)

            frame_layout.addWidget(table)
            scroll_layout.addWidget(frame)

        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)

        button_layout = QHBoxLayout()
        button_layout.addStretch()

        toplu_oturma_btn = QPushButton("🪑 Oturma Planı İndir")
        toplu_oturma_btn.setStyleSheet("""
            QPushButton {
                background-color: #ff9800;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #f57c00;
            }
        """)
        toplu_oturma_btn.clicked.connect(lambda: self.export_oturma_plani(self.program, self.istatistikler))
        button_layout.addWidget(toplu_oturma_btn)

        excel_btn = QPushButton("📅 Programı İndir")
        excel_btn.setStyleSheet("""
            QPushButton {
                background-color: #17a2b8;
                color: white;
                padding: 10px 20px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #138496;
            }
        """)
        excel_btn.clicked.connect(lambda: self.export_to_excel(self.program, self.istatistikler))
        button_layout.addWidget(excel_btn)

        close_btn = QPushButton("✅ Tamam")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #28a745;
                color: white;
                padding: 10px 30px;
                border-radius: 5px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #218838;
            }
        """)
        close_btn.clicked.connect(self.close)
        button_layout.addWidget(close_btn)
        main_layout.addLayout(button_layout)

        self.setStyleSheet("QMainWindow { background-color: white; }")
        
    def export_to_excel(self, program: list, istatistikler: dict):
        sinav_turu = istatistikler['sinav_turu']
        now = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{sinav_turu}_{now}.xlsx"
        file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), filename)
        generator = ExcelReportGenerator(program, istatistikler)
        try:
            success = generator.generate_report(file_path)
            if success:
                msg_box = QMessageBox(self)
                msg_box.setWindowTitle("Başarılı")
                filename_only = os.path.basename(file_path)
                msg_box.setText(f"✅ Excel raporu başarıyla oluşturuldu!\n\n📁 Dosya: {filename_only}\n\nDosyayı şimdi açmak ister misiniz?")
                msg_box.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
                msg_box.setStyleSheet("""
                    QMessageBox QLabel {
                        color: white;
                        font-size: 13px;
                        min-width: 350px;
                    }
                    QMessageBox QPushButton {
                        background-color: #27ae60;
                        color: white;
                        border: none;
                        padding: 8px 20px;
                        border-radius: 4px;
                        font-weight: bold;
                        min-width: 80px;
                    }
                    QMessageBox QPushButton:hover {
                        background-color: #229954;
                    }
                """)
                reply = msg_box.exec()
                if reply == QMessageBox.StandardButton.Yes:
                    if sys.platform.startswith('darwin'):
                        os.system(f'open "{file_path}"')
                    elif sys.platform.startswith('win'):
                        os.startfile(file_path)
                    elif sys.platform.startswith('linux'):
                        os.system(f'xdg-open "{file_path}"')
            else:
                QMessageBox.critical(
                    self,
                    "Hata",
                    f"❌ Excel dosyası oluşturulamadı!"
                )
        except Exception as e:
            QMessageBox.critical(
                self,
                "Hata",
                f"❌ Excel dosyası oluşturulurken hata oluştu:\n\n{str(e)}"
            )

    def export_oturma_plani(self, program: list, istatistikler: dict):
        generator = PDFReportGenerator(program, istatistikler, self.user_info['department'])
        success = generator.generate_report()
        if success:
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Başarılı")
            msg_box.setText(
                "✅ PDF oturma planları başarıyla oluşturuldu!\n\n"
                "📁 Dosyalar 'oturma_planlari' klasörü içine kaydedildi."
            )
            msg_box.setStyleSheet("""
                QMessageBox QLabel {
                    color: white;
                    font-size: 13px;
                    min-width: 350px;
                }
                QMessageBox QPushButton {
                    background-color: #27ae60;
                    color: white;
                    border: none;
                    padding: 8px 20px;
                    border-radius: 4px;
                    font-weight: bold;
                    min-width: 80px;
                }
                QMessageBox QPushButton:hover {
                    background-color: #229954;
                }
            """)
            msg_box.exec()
        else:
            QMessageBox.critical(
                self,
                "Hata",
                "❌ PDF oturma planı dosyaları oluşturulamadı!"
            )

    def create_and_show_oturma_pdf(self, sinav: dict, istatistikler: dict):
        import os
        import sys

        src_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        temp_pdf_path = os.path.join(src_dir, "temp_file.pdf")

        program = [sinav]
        generator = PDFReportGenerator(program, istatistikler, self.user_info['department'])
        success = generator.generate_report(file_path=temp_pdf_path)

        if not (success and os.path.exists(temp_pdf_path)):
            QMessageBox.critical(
                self,
                "Hata",
                "❌ Oturma planı PDF dosyası oluşturulamadı!"
            )
            return

        try:
            if sys.platform.startswith('darwin'):
                os.system(f'open "{temp_pdf_path}"')
            elif sys.platform.startswith('win'):
                os.startfile(temp_pdf_path)
            elif sys.platform.startswith('linux'):
                os.system(f'xdg-open "{temp_pdf_path}"')
        except Exception as e:
            QMessageBox.warning(self, "Uyarı", f"PDF harici uygulamada açılamadı!\n{e}")

