import sqlite3
import pandas as pd
import re

DB_PATH = 'DB/exam_scheduler.db'

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def authenticate(username: str, password: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM users WHERE username = ? AND password = ?
    """, (username, password))
    
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def get_derslikler(bolum_adi: str = None):
    conn = get_connection()
    cursor = conn.cursor()
    
    if bolum_adi:
        cursor.execute("""
            SELECT * FROM derslikler WHERE bolum_adi = ?
        """, (bolum_adi,))
    else:
        cursor.execute("SELECT * FROM derslikler")
    
    derslikler = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return derslikler

def add_derslik(bolum_adi: str, derslik_kodu: str, derslik_adi: str, 
                kapasite: int, enine_sira: int, boyuna_sira: int, sira_yapisi: int):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO derslikler (bolum_adi, derslik_kodu, derslik_adi, 
                                   kapasite, enine_sira, boyuna_sira, sira_yapisi)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (bolum_adi, derslik_kodu, derslik_adi, kapasite, enine_sira, boyuna_sira, sira_yapisi))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def delete_derslik(derslik_kodu: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM derslikler WHERE derslik_kodu = ?", (derslik_kodu,))
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
    
    return deleted

def update_derslik(old_kod: str, bolum_adi: str, derslik_kodu: str, derslik_adi: str,
                   kapasite: int, enine_sira: int, boyuna_sira: int, sira_yapisi: int):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            UPDATE derslikler 
            SET bolum_adi = ?, derslik_kodu = ?, derslik_adi = ?,
                kapasite = ?, enine_sira = ?, boyuna_sira = ?, sira_yapisi = ?
            WHERE derslik_kodu = ?
        """, (bolum_adi, derslik_kodu, derslik_adi, kapasite, enine_sira, boyuna_sira, sira_yapisi, old_kod))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_dersler(bolum_adi: str = None, sinif: int = None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM dersler WHERE 1=1"
    params = []
    
    if bolum_adi:
        query += " AND bolum_adi = ?"
        params.append(bolum_adi)
    
    if sinif:
        query += " AND sinif = ?"
        params.append(sinif)
    
    cursor.execute(query, params)
    dersler = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return dersler

def init_db():    
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            department TEXT
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS derslikler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bolum_adi TEXT NOT NULL,
            derslik_kodu TEXT UNIQUE NOT NULL,
            derslik_adi TEXT NOT NULL,
            kapasite INTEGER NOT NULL,
            enine_sira INTEGER NOT NULL,
            boyuna_sira INTEGER NOT NULL,
            sira_yapisi INTEGER NOT NULL
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dersler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bolum_adi TEXT NOT NULL,
            sinif INTEGER NOT NULL,
            ders_kodu TEXT NOT NULL,
            ders_adi TEXT NOT NULL,
            ogretim_elemani TEXT NOT NULL,
            ders_turu TEXT NOT NULL,
            UNIQUE(ders_kodu, bolum_adi)
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS ogrenciler (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bolum_adi TEXT NOT NULL,
            ogrenci_no TEXT NOT NULL,
            ad_soyad TEXT NOT NULL,
            sinif INTEGER NOT NULL,
            ders_kodu TEXT NOT NULL,
            UNIQUE(ogrenci_no, ders_kodu, bolum_adi)
        )
    """)
    
    cursor.execute("""
        INSERT OR IGNORE INTO users (username, password, role, department)
        VALUES ('a', 'a', 'admin', NULL)
    """)
    
    departments = [
        'Bilgisayar Mühendisliği',
        'Yazılım Mühendisliği',
        'Elektrik Mühendisliği',
        'Elektronik Mühendisliği',
        'İnşaat Mühendisliği',
        'Makine Mühendisliği',
        'Endüstri Mühendisliği',
        'Çevre Mühendisliği',
        'Mekatronik Mühendisliği'
    ]
    
    for i, dept in enumerate(departments, 1):
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, password, role, department)
            VALUES (?, '1', 'Bölüm Koordinatörü', ?)
        """, (f'k{i}', dept))
    
    conn.commit()
    print("✓ Veritabanı hazır")

def get_user_by_department(department: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT * FROM users WHERE LOWER(department) = LOWER(?) LIMIT 1
    """, (department,))
    
    user = cursor.fetchone()
    conn.close()
    
    return dict(user) if user else None

def add_user(username: str, password: str, role: str, department: str = None):
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("""
            INSERT INTO users (username, password, role, department)
            VALUES (?, ?, ?, ?)
        """, (username, password, role, department))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_all_departments():
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT DISTINCT department FROM users WHERE department IS NOT NULL
        ORDER BY department
    """)
    
    departments = [row[0] for row in cursor.fetchall()]
    conn.close()
    
    return departments

def yukle_ders_listesi(excel_path: str, bolum_adi: str) -> dict:
    try:
        df = pd.read_excel(excel_path, header=None, dtype=str)
    except Exception as e:
        return {
            'success': False,
            'message': f'Excel dosyası okunamadı: {e}',
            'eklenen': 0,
            'hatalar': [str(e)]
        }

    eklenen = 0
    hatalar = []
    current_sinif = None
    current_ders_turu = "Zorunlu"

    def is_class_header(c0, c1):
        return bool(re.search(r'(\d+)\.\s*Sınıf', (str(c0 or "") + " " + str(c1 or "")), flags=re.IGNORECASE))

    def is_table_header(c0, c1):
        txt = (str(c0 or "") + " " + str(c1 or "")).upper()
        return "DERS KODU" in txt or "DERSİN ADI" in txt or "DERSIN ADI" in txt or "DERSİ VEREN" in txt
    
    def is_special_header(c0, c1, c2):
        combined = (str(c0 or "") + " " + str(c1 or "") + " " + str(c2 or "")).upper().strip()
        
        if combined.startswith("SEÇ"):
            return True
        
        return False

    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("BEGIN TRANSACTION")
        
        for index, row in df.iterrows():
            cell0 = row[0] if pd.notna(row[0]) else ""
            cell1 = row[1] if pd.notna(row[1]) else ""
            cell2 = row[2] if pd.notna(row[2]) else ""
            cell0 = str(cell0).strip()
            cell1 = str(cell1).strip()
            cell2 = str(cell2).strip()
            
            if is_class_header(cell0, cell1):
                m = re.search(r'(\d+)\.\s*Sınıf', (cell0 + " " + cell1), flags=re.IGNORECASE)
                current_sinif = int(m.group(1))
                current_ders_turu = "Zorunlu"
                continue
            
            if is_special_header(cell0, cell1, cell2):
                current_ders_turu = "Seçmeli"
                continue

            if is_table_header(cell0, cell1):
                continue

            if all([cell0, cell1, cell2]) and current_sinif:
                ders_kodu = cell0
                ders_adi = cell1
                ogretim_elemani = cell2

                cursor.execute("SELECT id FROM dersler WHERE ders_kodu = ? AND bolum_adi = ?", (ders_kodu, bolum_adi))
                existing = cursor.fetchone()
                
                if existing:
                    cursor.execute("""
                        UPDATE dersler 
                        SET bolum_adi = ?, sinif = ?, ders_adi = ?, 
                            ogretim_elemani = ?, ders_turu = ?
                        WHERE ders_kodu = ? AND bolum_adi = ?
                    """, (bolum_adi, current_sinif, ders_adi, ogretim_elemani, current_ders_turu, ders_kodu, bolum_adi))
                else:
                    cursor.execute("""
                        INSERT INTO dersler (bolum_adi, sinif, ders_kodu, ders_adi, 
                                           ogretim_elemani, ders_turu)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (bolum_adi, current_sinif, ders_kodu, ders_adi, ogretim_elemani, current_ders_turu))

                eklenen += 1

            elif current_sinif and (cell0 or cell1 or cell2):
                if not is_special_header(cell0, cell1, cell2) and not is_table_header(cell0, cell1) and not is_class_header(cell0, cell1):
                    cursor.execute("ROLLBACK")
                    conn.close()
                    return {
                        'success': False,
                        'message': f'Satır {index+1}: Eksik ders bilgisi!\nDers Kodu: "{cell0}"\nDers Adı: "{cell1}"\nÖğretim Elemanı: "{cell2}"\n\nLütfen tüm alanları doldurun veya satırı boş bırakın.\n\n⚠️ HİÇBİR DERS EKLENMEDİ!',
                        'eklenen': 0,
                        'hatalar': [f'Satır {index+1}: Eksik veri']
                    }

        if eklenen == 0:
            cursor.execute("ROLLBACK")
            conn.close()
            return {
                'success': False,
                'message': 'Geçerli ders bulunamadı!',
                'eklenen': 0,
                'hatalar': hatalar
            }

        cursor.execute("COMMIT")
        conn.close()
        
        return {
            'success': True,
            'message': f"{eklenen} ders başarıyla yüklendi.",
            'eklenen': eklenen,
            'hatalar': hatalar
        }
        
    except Exception as e:
        cursor.execute("ROLLBACK")
        conn.close()
        return {
            'success': False,
            'message': f'Hata oluştu: {str(e)}\n\n⚠️ HİÇBİR DERS EKLENMEDİ!',
            'eklenen': 0,
            'hatalar': [str(e)]
        }

def yukle_ogrenci_listesi(excel_path: str, bolum_adi: str) -> dict:
    try:
        df = pd.read_excel(excel_path, header=None, dtype=str)
    except Exception as e:
        return {
            'success': False,
            'message': f'Excel dosyası okunamadı: {e}',
            'eklenen': 0,
            'hatalar': [str(e)]
        }

    eklenen = 0
    hatalar = []
    
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("BEGIN TRANSACTION")
        
        for index, row in df.iterrows():
            if index == 0:
                cell0 = str(row[0] if pd.notna(row[0]) else "").strip().upper()
                if "ÖĞRENCİ" in cell0 or "NO" in cell0:
                    continue
            
            cell0 = row[0] if pd.notna(row[0]) else ""
            cell1 = row[1] if pd.notna(row[1]) else ""
            cell2 = row[2] if pd.notna(row[2]) else ""
            cell3 = row[3] if pd.notna(row[3]) else ""
            
            cell0 = str(cell0).strip()
            cell1 = str(cell1).strip()
            cell2 = str(cell2).strip()
            cell3 = str(cell3).strip()
            
            if not any([cell0, cell1, cell2, cell3]):
                continue
            
            if not all([cell0, cell1, cell2, cell3]):
                cursor.execute("ROLLBACK")
                conn.close()
                return {
                    'success': False,
                    'message': f'Satır {index+1}: Eksik öğrenci bilgisi!\nÖğrenci No: "{cell0}"\nAd Soyad: "{cell1}"\nSınıf: "{cell2}"\nDers: "{cell3}"\n\nLütfen tüm alanları doldurun.\n\n⚠️ HİÇBİR ÖĞRENCİ EKLENMEDİ!',
                    'eklenen': 0,
                    'hatalar': [f'Satır {index+1}: Eksik veri']
                }
            
            ogrenci_no = cell0
            ad_soyad = cell1
            
            try:
                sinif_match = re.search(r'(\d+)', cell2)
                if sinif_match:
                    sinif = int(sinif_match.group(1))
                else:
                    sinif = int(cell2)
            except (ValueError, AttributeError):
                cursor.execute("ROLLBACK")
                conn.close()
                return {
                    'success': False,
                    'message': f'Satır {index+1}: Geçersiz sınıf değeri: "{cell2}"\n\nSınıf değeri sayı olmalıdır (örn: 1, 2, 3, 4 veya "1. Sınıf").\n\n⚠️ HİÇBİR ÖĞRENCİ EKLENMEDİ!',
                    'eklenen': 0,
                    'hatalar': [f'Satır {index+1}: Geçersiz sınıf değeri']
                }
            
            ders_kodu = cell3
            
            cursor.execute("""
                SELECT id FROM ogrenciler 
                WHERE ogrenci_no = ? AND ders_kodu = ? AND bolum_adi = ?
            """, (ogrenci_no, ders_kodu, bolum_adi))
            
            existing = cursor.fetchone()
            
            if existing:
                cursor.execute("""
                    UPDATE ogrenciler 
                    SET ad_soyad = ?, sinif = ?
                    WHERE ogrenci_no = ? AND ders_kodu = ? AND bolum_adi = ?
                """, (ad_soyad, sinif, ogrenci_no, ders_kodu, bolum_adi))
            else:
                cursor.execute("""
                    INSERT INTO ogrenciler (bolum_adi, ogrenci_no, ad_soyad, sinif, ders_kodu)
                    VALUES (?, ?, ?, ?, ?)
                """, (bolum_adi, ogrenci_no, ad_soyad, sinif, ders_kodu))
            
            eklenen += 1
        
        if eklenen == 0:
            cursor.execute("ROLLBACK")
            conn.close()
            return {
                'success': False,
                'message': 'Geçerli öğrenci bulunamadı!',
                'eklenen': 0,
                'hatalar': hatalar
            }
        
        cursor.execute("COMMIT")
        conn.close()
        
        return {
            'success': True,
            'message': f"{eklenen} öğrenci kaydı başarıyla yüklendi.",
            'eklenen': eklenen,
            'hatalar': hatalar
        }
        
    except Exception as e:
        cursor.execute("ROLLBACK")
        conn.close()
        return {
            'success': False,
            'message': f'Hata oluştu: {str(e)}\n\n⚠️ HİÇBİR ÖĞRENCİ EKLENMEDİ!',
            'eklenen': 0,
            'hatalar': [str(e)]
        }

def get_ogrenciler(bolum_adi: str = None, sinif: str = None, ders_kodu: str = None, ogrenci_no: str = None):
    conn = get_connection()
    cursor = conn.cursor()
    
    query = "SELECT * FROM ogrenciler WHERE 1=1"
    params = []
    
    if bolum_adi:
        query += " AND bolum_adi = ?"
        params.append(bolum_adi)
    
    if sinif:
        query += " AND sinif = ?"
        params.append(sinif)
    
    if ders_kodu:
        query += " AND ders_kodu = ?"
        params.append(ders_kodu)
    
    if ogrenci_no:
        query += " AND ogrenci_no = ?"
        params.append(ogrenci_no)
    
    cursor.execute(query, params)
    ogrenciler = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return ogrenciler


def sil_tum_dersleri(bolum_adi: str) -> dict:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM dersler WHERE bolum_adi = ?", (bolum_adi,))
        count = cursor.fetchone()[0]
        
        cursor.execute("DELETE FROM dersler WHERE bolum_adi = ?", (bolum_adi,))
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'message': f"{count} ders kaydı silindi.",
            'silinen': count
        }
    except Exception as e:
        conn.close()
        return {
            'success': False,
            'message': f'Hata oluştu: {str(e)}',
            'silinen': 0
        }


def sil_tum_ogrencileri(bolum_adi: str) -> dict:
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM ogrenciler WHERE bolum_adi = ?", (bolum_adi,))
        count = cursor.fetchone()[0]
        
        cursor.execute("DELETE FROM ogrenciler WHERE bolum_adi = ?", (bolum_adi,))
        conn.commit()
        conn.close()
        
        return {
            'success': True,
            'message': f"{count} öğrenci kaydı silindi.",
            'silinen': count
        }
    except Exception as e:
        conn.close()
        return {
            'success': False,
            'message': f'Hata oluştu: {str(e)}',
            'silinen': 0
        }
