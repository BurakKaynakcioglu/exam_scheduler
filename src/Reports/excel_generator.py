from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from datetime import datetime

class ExcelReportGenerator:    
    def __init__(self, program, istatistikler):

        self.program = program
        self.istatistikler = istatistikler
        self.wb = Workbook()
        
       
        self.HEADER_COLOR = "1F4E78"  
        self.SUBHEADER_COLOR = "4472C4"  
        self.ALT_ROW_COLOR = "D9E1F2"  
        self.TITLE_COLOR = "1F4E78" 
        
     
        self.thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
        
        self.thick_border = Border(
            left=Side(style='medium'),
            right=Side(style='medium'),
            top=Side(style='medium'),
            bottom=Side(style='medium')
        )

    def generate_report(self, file_path):
        try:
            if 'Sheet' in self.wb.sheetnames:
                del self.wb['Sheet']
            
            self._create_gunluk_detay_sheet()
            self._create_ders_detaylari_sheet()
            self._create_istatistik_analiz_sheet()
    
            self.wb.save(file_path)
            return True
            
        except Exception as e:
            print(f"❌ Excel oluşturma hatası: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _create_gunluk_detay_sheet(self):
        ws = self.wb.create_sheet("Günlük Detay")
        
        ws.merge_cells('A1:F1')
        title_cell = ws['A1']
        title_cell.value = f"GÜNLÜK SINAV PROGRAMI DETAYI - {self.istatistikler['sinav_turu']}"
        title_cell.font = Font(size=14, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color=self.TITLE_COLOR, end_color=self.TITLE_COLOR, fill_type="solid")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        tarih_map = {}
        for sinav in self.program:
            tarih = sinav['tarih']
            if tarih not in tarih_map:
                tarih_map[tarih] = []
            tarih_map[tarih].append(sinav)
        row = 3
        for tarih in sorted(tarih_map.keys()):
            tarih_dt = datetime.strptime(tarih, '%Y-%m-%d')
            gun_adi = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar'][tarih_dt.weekday()]
            ws.merge_cells(f'A{row}:F{row}')
            gun_cell = ws[f'A{row}']
            gun_cell.value = f"📅 {tarih} - {gun_adi}"
            gun_cell.font = Font(size=12, bold=True, color="FFFFFF")
            gun_cell.fill = PatternFill(start_color=self.SUBHEADER_COLOR, end_color=self.SUBHEADER_COLOR, fill_type="solid")
            gun_cell.alignment = Alignment(horizontal='center', vertical='center')
            ws.row_dimensions[row].height = 22
            row += 1
            headers = ['BAŞLANGIÇ', 'BİTİŞ', 'DERS', 'ÖĞRENCİ', 'SINIF', 'DERSLİK']
            for col_idx, header in enumerate(headers, 1):
                cell = ws.cell(row=row, column=col_idx)
                cell.value = header
                cell.font = Font(bold=True, size=10)
                cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = self.thin_border
            ws.row_dimensions[row].height = 20
            row += 1
            sinavlar = sorted(tarih_map[tarih], key=lambda x: x['baslangic_saat'])
            for sinav in sinavlar:
                ws.cell(row=row, column=1).value = sinav['baslangic_saat']
                ws.cell(row=row, column=2).value = sinav['bitis_saat']
                ws.cell(row=row, column=3).value = f"{sinav['ders_kodu']} - {sinav['ders_adi']}"
                ws.cell(row=row, column=4).value = sinav['ogrenci_sayisi']
                ws.cell(row=row, column=5).value = sinav['sinif']
                ws.cell(row=row, column=6).value = sinav['derslik_adi']

                for col_idx in range(1, 7):
                    cell = ws.cell(row=row, column=col_idx)
                    cell.alignment = Alignment(horizontal='center', vertical='center')
                    cell.border = self.thin_border
                ws.row_dimensions[row].height = 18
                row += 1
          
            row += 2
    
        ws.column_dimensions['A'].width = 12
        ws.column_dimensions['B'].width = 12
        ws.column_dimensions['C'].width = 45
        ws.column_dimensions['D'].width = 10
        ws.column_dimensions['E'].width = 15
        ws.column_dimensions['F'].width = 20

    def _create_ders_detaylari_sheet(self):
        ws = self.wb.create_sheet("Ders Detayları")
        
        ws.merge_cells('A1:G1')
        title_cell = ws['A1']
        title_cell.value = f"DERS DETAYLARI - {self.istatistikler['sinav_turu']}"
        title_cell.font = Font(size=14, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color=self.TITLE_COLOR, end_color=self.TITLE_COLOR, fill_type="solid")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        headers = ['DERS KODU', 'DERS ADI', 'ÖĞRETİM ELEMANI', 'DERS TÜRÜ', 'SINIF', 'ÖĞRENCİ SAYISI', 'SINAV TARİHİ']
        for col_idx, header in enumerate(headers, 1):
            cell = ws.cell(row=3, column=col_idx)
            cell.value = header
            cell.font = Font(bold=True, size=11, color="FFFFFF")
            cell.fill = PatternFill(start_color=self.HEADER_COLOR, end_color=self.HEADER_COLOR, fill_type="solid")
            cell.alignment = Alignment(horizontal='center', vertical='center')
            cell.border = self.thick_border
        ws.row_dimensions[3].height = 22
        
        row = 4
        for sinav in sorted(self.program, key=lambda x: (x['tarih'], x['baslangic_saat'])):
            ws.cell(row=row, column=1).value = sinav['ders_kodu']
            ws.cell(row=row, column=2).value = sinav['ders_adi']
            ws.cell(row=row, column=3).value = sinav.get('ogretim_elemani', 'Belirtilmemiş')
            ws.cell(row=row, column=4).value = sinav.get('ders_turu', 'Zorunlu')
            ws.cell(row=row, column=5).value = f"{sinav['sinif']}. Sınıf"
            ws.cell(row=row, column=6).value = sinav['ogrenci_sayisi']
            tarih_dt = datetime.strptime(sinav['tarih'], '%Y-%m-%d')
            gun_adi = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar'][tarih_dt.weekday()]
            ws.cell(row=row, column=7).value = f"{sinav['tarih']} ({gun_adi}) {sinav['baslangic_saat']}-{sinav['bitis_saat']}"
            
            fill_color = self.ALT_ROW_COLOR if row % 2 == 0 else "FFFFFF"
            for col_idx in range(1, 8):
                cell = ws.cell(row=row, column=col_idx)
                cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
                cell.alignment = Alignment(horizontal='center', vertical='center')
                cell.border = self.thin_border
            
            ws.row_dimensions[row].height = 18
            row += 1
        
        ws.column_dimensions['A'].width = 15
        ws.column_dimensions['B'].width = 35
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 15
        ws.column_dimensions['E'].width = 12
        ws.column_dimensions['F'].width = 12
        ws.column_dimensions['G'].width = 35

    def _create_istatistik_analiz_sheet(self):
        ws = self.wb.create_sheet("İstatistikler")
        
        ws.merge_cells('A1:D1')
        title_cell = ws['A1']
        title_cell.value = f"SINAV PROGRAMI İSTATİSTİKLERİ - {self.istatistikler['sinav_turu']}"
        title_cell.font = Font(size=14, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color=self.TITLE_COLOR, end_color=self.TITLE_COLOR, fill_type="solid")
        title_cell.alignment = Alignment(horizontal='center', vertical='center')
        ws.row_dimensions[1].height = 25
        
        row = 3
        
        ws.merge_cells(f'A{row}:D{row}')
        ws[f'A{row}'].value = "📊 GENEL İSTATİSTİKLER"
        ws[f'A{row}'].font = Font(size=12, bold=True, color="FFFFFF")
        ws[f'A{row}'].fill = PatternFill(start_color=self.SUBHEADER_COLOR, end_color=self.SUBHEADER_COLOR, fill_type="solid")
        ws[f'A{row}'].alignment = Alignment(horizontal='center', vertical='center')
        row += 1
        
        istatistikler = [
            ("Toplam Sınav Sayısı", len(self.program)),
            ("Toplam Öğrenci Sayısı", sum(s['ogrenci_sayisi'] for s in self.program)),
            ("Sınav Günü Sayısı", len(set(s['tarih'] for s in self.program))),
            ("Ortalama Günlük Sınav", f"{len(self.program) / len(set(s['tarih'] for s in self.program)):.1f}"),
            ("En Erken Sınav", min(s['baslangic_saat'] for s in self.program)),
            ("En Geç Sınav", max(s['bitis_saat'] for s in self.program)),
        ]
        
        for baslik, deger in istatistikler:
            ws.cell(row=row, column=1).value = baslik
            ws.cell(row=row, column=2).value = str(deger)
            
            for col in [1, 2]:
                cell = ws.cell(row=row, column=col)
                cell.border = self.thin_border
                cell.alignment = Alignment(horizontal='left' if col == 1 else 'center', vertical='center')
            
            row += 1
        
        row += 2
        
        ws.merge_cells(f'A{row}:D{row}')
        ws[f'A{row}'].value = "📅 GÜNLÜK DAĞILIM"
        ws[f'A{row}'].font = Font(size=12, bold=True, color="FFFFFF")
        ws[f'A{row}'].fill = PatternFill(start_color=self.SUBHEADER_COLOR, end_color=self.SUBHEADER_COLOR, fill_type="solid")
        ws[f'A{row}'].alignment = Alignment(horizontal='center', vertical='center')
        row += 1
        
        ws.cell(row=row, column=1).value = "TARİH"
        ws.cell(row=row, column=2).value = "GÜN"
        ws.cell(row=row, column=3).value = "SINAV SAYISI"
        ws.cell(row=row, column=4).value = "ÖĞRENCİ SAYISI"
        
        for col in range(1, 5):
            cell = ws.cell(row=row, column=col)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="E7E6E6", end_color="E7E6E6", fill_type="solid")
            cell.border = self.thin_border
            cell.alignment = Alignment(horizontal='center', vertical='center')
        
        row += 1
        
        gunluk_istatistik = {}
        for sinav in self.program:
            tarih = sinav['tarih']
            if tarih not in gunluk_istatistik:
                gunluk_istatistik[tarih] = {'sinav_sayisi': 0, 'ogrenci_sayisi': 0}
            gunluk_istatistik[tarih]['sinav_sayisi'] += 1
            gunluk_istatistik[tarih]['ogrenci_sayisi'] += sinav['ogrenci_sayisi']
        
        for tarih in sorted(gunluk_istatistik.keys()):
            tarih_dt = datetime.strptime(tarih, '%Y-%m-%d')
            gun_adi = ['Pazartesi', 'Salı', 'Çarşamba', 'Perşembe', 'Cuma', 'Cumartesi', 'Pazar'][tarih_dt.weekday()]
            
            ws.cell(row=row, column=1).value = tarih
            ws.cell(row=row, column=2).value = gun_adi
            ws.cell(row=row, column=3).value = gunluk_istatistik[tarih]['sinav_sayisi']
            ws.cell(row=row, column=4).value = gunluk_istatistik[tarih]['ogrenci_sayisi']
            
            for col in range(1, 5):
                cell = ws.cell(row=row, column=col)
                cell.border = self.thin_border
                cell.alignment = Alignment(horizontal='center', vertical='center')
            
            row += 1
        
        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 15
        ws.column_dimensions['C'].width = 15
        ws.column_dimensions['D'].width = 15