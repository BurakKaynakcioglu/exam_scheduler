import random
import os
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from DB.database import get_derslikler, get_ogrenciler


class PDFReportGenerator:
    def __init__(self, program: list, istatistikler: dict, department: str):
        self.program = program
        self.istatistikler = istatistikler
        self.department = department

    def generate_report(self, file_path=None):
        try:
            font_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'Fonts')
            pdfmetrics.registerFont(TTFont('DejaVu', os.path.join(font_dir, 'DejaVuSans.ttf')))
            pdfmetrics.registerFont(TTFont('DejaVu-Bold', os.path.join(font_dir, 'DejaVuSans-Bold.ttf')))

            derslikler = get_derslikler(bolum_adi=self.department)
            derslik_kapasite = {d['derslik_kodu']: d['kapasite'] for d in derslikler}
            if file_path is None:
                base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                output_dir = os.path.join(base_dir, 'oturma_planlari')
                os.makedirs(output_dir, exist_ok=True)

            for sinav in self.program:
                ogrenciler = get_ogrenciler(bolum_adi=self.department, ders_kodu=sinav['ders_kodu'])
                ogrenciler = sorted(ogrenciler, key=lambda x: x['ad_soyad'])
                random.seed(42)
                random.shuffle(ogrenciler)

                derslikler_list = [k.strip() for k in sinav['derslik_kodu'].split(',')]
                derslik_ogrencileri = {k: [] for k in derslikler_list}

                derslik_kalan_kapasite = {k: derslik_kapasite.get(k, 0) for k in derslikler_list}
                ogr_idx = 0
                while ogr_idx < len(ogrenciler):
                    atandi = False
                    for d_kod in derslikler_list:
                        if derslik_kalan_kapasite[d_kod] > 0:
                            derslik_ogrencileri[d_kod].append(ogrenciler[ogr_idx])
                            derslik_kalan_kapasite[d_kod] -= 1
                            ogr_idx += 1
                            atandi = True
                            if ogr_idx >= len(ogrenciler):
                                break
                    if not atandi:
                        break

                if file_path is not None:
                    c = canvas.Canvas(file_path, pagesize=A4)
                else:
                    now = datetime.now().strftime('%Y%m%d_%H%M%S')
                    file_name = f"{self.istatistikler['sinav_turu']}_{sinav['ders_kodu']}_{now}.pdf"
                    full_path = os.path.join(output_dir, file_name)
                    c = canvas.Canvas(full_path, pagesize=A4)

                self.draw_sinif_oturma_planlari(c, sinav, derslikler, derslikler_list, derslik_ogrencileri)
                self.draw_ogrenci_listesi_sayfasi(c, sinav, ogrenciler, derslikler, derslik_ogrencileri)
                c.save()

            return True
        except Exception as e:
            print(f"PDF rapor oluşturulurken hata oluştu: {e}")
            return False

    def draw_sinif_oturma_planlari(self, c, sinav, derslikler, derslikler_list, derslik_ogrencileri):
        for d_kod in derslikler_list:
            ogr_list = derslik_ogrencileri[d_kod]
            derslik_info = next((d for d in derslikler if d['derslik_kodu'] == d_kod), None)
            if not derslik_info:
                continue
            en = derslik_info['enine_sira']
            boy = derslik_info['boyuna_sira']
            sira_yapisi = derslik_info['sira_yapisi']
            derslik_adi = derslik_info['derslik_adi']

            c.setFillColorRGB(0.85, 0.92, 1)
            c.roundRect(20, 787, 555, 35, 8, fill=1, stroke=0)
            c.setFillColorRGB(0.2, 0.3, 0.5)
            c.setFont("DejaVu-Bold", 14)
            c.drawString(30, 800, f"Sınav: {sinav['ders_adi']} ({sinav['ders_kodu']})")
            c.setFont("DejaVu", 12)
            c.setFillColorRGB(0.1, 0.2, 0.4)
            c.drawString(30, 770, f"Derslik: {derslik_adi} ({d_kod})")
            c.drawString(30, 755, f"Tarih: {sinav['tarih']}  Saat: {sinav['baslangic_saat']} - {sinav['bitis_saat']}")
            c.drawString(30, 740, f"Öğrenci Sayısı: {len(ogr_list)}")

            start_x = 35
            start_y = 655
            sira_w = 41
            sira_h = 28
            padding_x = 10
            padding_y = 10

            tahta_x = start_x
            tahta_y = start_y + sira_h + padding_y
            tahta_w = en * sira_w * sira_yapisi + (en - 1) * padding_x
            tahta_h = 20
            c.setFillColorRGB(0.13, 0.38, 0.09)
            c.roundRect(tahta_x, tahta_y, tahta_w, tahta_h, 3, fill=1)
            c.setFillColorRGB(1, 1, 1)
            c.setFont("DejaVu-Bold", 10)
            c.drawCentredString(tahta_x + tahta_w/2, tahta_y + tahta_h/2 - 3, "TAHTA")
            c.setFillColorRGB(0, 0, 0)

            sira_bg = (0.87, 0.72, 0.49)
            sira_stroke = (0.7, 0.5, 0.2)

            ogrenci_idx = 0
            for row in range(boy):
                for col in range(en):
                    x = start_x + col * (sira_w * sira_yapisi + padding_x)
                    y = start_y - row * (sira_h + padding_y)
                    for k in range(sira_yapisi):
                        kutu_x = x + k * sira_w
                        kutu_y = y
                        c.setFillColorRGB(*sira_bg)
                        c.roundRect(kutu_x, kutu_y, sira_w, sira_h, 5, fill=1, stroke=0)
                        c.setStrokeColorRGB(*sira_stroke)
                        c.roundRect(kutu_x, kutu_y, sira_w, sira_h, 5, fill=0, stroke=1)
                        c.setFillColorRGB(0, 0, 0)
                    if sira_yapisi == 2:
                        yerlestirilecek_koltuklar = [1]
                    elif sira_yapisi == 3:
                        yerlestirilecek_koltuklar = [0, 2]
                    elif sira_yapisi == 4:
                        yerlestirilecek_koltuklar = [0, 3]
                    else:
                        yerlestirilecek_koltuklar = list(range(sira_yapisi))

                    for k in yerlestirilecek_koltuklar:
                        if ogrenci_idx < len(ogr_list):
                            ogr = ogr_list[ogrenci_idx]
                            ogr['seat_row'] = row + 1
                            ogr['seat_col'] = col + 1

                            if k == 0:
                                side_label = 'sol'
                            elif k == sira_yapisi - 1:
                                side_label = 'sağ'
                            ogr['seat_side'] = side_label

                            kutu_x = x + k * sira_w
                            kutu_y = y
                            ad_soyad = ogr['ad_soyad']
                            try:
                                ad, soyad = ad_soyad.rsplit(None, 1)
                            except ValueError:
                                ad, soyad = ad_soyad, ''
                            c.setFont("DejaVu", 7)
                            c.setFillColorRGB(0.1, 0.2, 0.2)
                            c.drawCentredString(kutu_x + sira_w/2, kutu_y + sira_h/2 + 2, ad)
                            c.setFont("DejaVu-Bold", 7)
                            c.setFillColorRGB(0.2, 0.3, 0.3)
                            c.drawCentredString(kutu_x + sira_w/2, kutu_y + sira_h/2 - 8, soyad)
                            c.setFillColorRGB(0, 0, 0)
                            ogrenci_idx += 1

            c.showPage()

    def draw_ogrenci_listesi_sayfasi(self, c, sinav, ogrenciler, derslikler, derslik_ogrencileri):
        c.setFillColorRGB(0.95, 0.95, 1)
        c.roundRect(20, 787, 555, 35, 8, fill=1, stroke=0)
        c.setFillColorRGB(0.2, 0.3, 0.5)
        c.setFont("DejaVu-Bold", 14)
        c.drawString(30, 800, f"Sınav: {sinav['ders_adi']} ({sinav['ders_kodu']})")
        c.setFont("DejaVu", 12)
        c.setFillColorRGB(0.1, 0.2, 0.4)
        c.drawString(30, 770, f"Tarih: {sinav['tarih']}  Saat: {sinav['baslangic_saat']} - {sinav['bitis_saat']}")
        c.drawString(30, 755, f"Toplam Öğrenci: {len(ogrenciler)}")

        c.setFont("DejaVu-Bold", 11)
        c.setFillColorRGB(0.2, 0.3, 0.5)
        col_x = [40, 90, 240, 350, 450, 540]
        c.drawString(col_x[0]+2, 720, "No")
        c.drawString(col_x[1]+2, 720, "Ad Soyad")
        c.drawString(col_x[2]+2, 720, "Öğrenci No")
        c.drawString(col_x[3]+2, 720, "Derslik")
        c.drawString(col_x[4] + 2, 728, "Koltuk")
        c.setFont("DejaVu", 8)
        c.setFillColorRGB(0.4, 0.5, 0.7)
        c.drawString(col_x[4] + 2, 720, "satır/sütun/taraf")

        c.setStrokeColorRGB(0.2, 0.3, 0.5)
        c.setLineWidth(1)
        c.line(col_x[0], 715, col_x[5], 715)

        ogrenciler_numara_sirali = sorted(ogrenciler, key=lambda x: int(x.get('ogrenci_no', 0)))
        c.setFont("DejaVu", 10)
        c.setFillColorRGB(0, 0, 0)
        y = 700
        row_height = 18

        page_top_y = 715
        last_row_bottom_y = None

        for idx, ogr in enumerate(ogrenciler_numara_sirali, 1):
            derslik_adi = None
            for d_kod, ogr_list in derslik_ogrencileri.items():
                if ogr in ogr_list:
                    derslik_info = next((d for d in derslikler if d['derslik_kodu'] == d_kod), None)
                    derslik_adi = derslik_info['derslik_adi'] if derslik_info else d_kod
                    break

            c.setFillColorRGB(0, 0, 0)
            c.setFont("DejaVu", 10)
            c.drawString(col_x[0]+2, y + 2, str(idx))
            c.drawString(col_x[1]+2, y + 2, ogr['ad_soyad'])
            c.drawString(col_x[2]+2, y + 2, str(ogr.get('ogrenci_no', '')))
            c.drawString(col_x[3]+2, y + 2, derslik_adi or "-")

            sr = ogr.get('seat_row')
            sc = ogr.get('seat_col')
            ss = ogr.get('seat_side')
            if sr and sc and ss:
                seat_str = f"{sr}/{sc}/{ss}"
            else:
                seat_str = "-"
            c.drawString(col_x[4]+2, y + 2, seat_str)

            c.setStrokeColorRGB(0.8, 0.8, 0.8)
            c.setLineWidth(0.5)

            current_row_bottom_y = y - 3
            c.line(col_x[0], current_row_bottom_y, col_x[5], current_row_bottom_y)

            last_row_bottom_y = current_row_bottom_y

            y -= row_height

            if y < 40:
                c.setStrokeColorRGB(0.2, 0.3, 0.5)
                c.setLineWidth(1)
                for x in col_x:
                    c.line(x, page_top_y, x, last_row_bottom_y)

                c.setStrokeColorRGB(0.2, 0.3, 0.5)
                c.setLineWidth(1)
                c.line(col_x[0], last_row_bottom_y, col_x[5], last_row_bottom_y)

                c.showPage()

                c.setFont("DejaVu-Bold", 11)
                c.setFillColorRGB(0.2, 0.3, 0.5)
                c.drawString(col_x[0]+2, 720, "No")
                c.drawString(col_x[1]+2, 720, "Ad Soyad")
                c.drawString(col_x[2]+2, 720, "Öğrenci No")
                c.drawString(col_x[3]+2, 720, "Derslik")
                c.drawString(col_x[4] + 2, 728, "Koltuk")
                c.setFont("DejaVu", 8)
                c.setFillColorRGB(0.4, 0.5, 0.7)
                c.drawString(col_x[4] + 2, 720, "satır/sütun/taraf")
                c.setStrokeColorRGB(0.2, 0.3, 0.5)
                c.setLineWidth(1)
                c.line(col_x[0], 715, col_x[5], 715)

                c.setFont("DejaVu", 10)
                c.setFillColorRGB(0, 0, 0)
                y = 700

                page_top_y = 715
                last_row_bottom_y = None

        if last_row_bottom_y is not None:
            c.setStrokeColorRGB(0.2, 0.3, 0.5)
            c.setLineWidth(1)
            for x in col_x:
                c.line(x, page_top_y, x, last_row_bottom_y)

            c.setStrokeColorRGB(0.2, 0.3, 0.5)
            c.setLineWidth(1)
            c.line(col_x[0], last_row_bottom_y, col_x[5], last_row_bottom_y)