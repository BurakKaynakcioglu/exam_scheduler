from datetime import datetime, timedelta
from collections import defaultdict, deque
import random
from typing import Dict, Tuple
from DB.database import get_dersler, get_ogrenciler, get_derslikler

class SinavProgramiHatasi(Exception):
    pass

def parse_time(time_str: str) -> datetime:
    return datetime.strptime(time_str, "%H:%M")

def parse_date(date_str: str) -> datetime:
    return datetime.strptime(date_str, "%Y-%m-%d")

def format_time(dt: datetime) -> str:
    return dt.strftime("%H:%M")

def gun_adi_al(tarih: datetime) -> str:
    gunler = {
        0: "Pazartesi",
        1: "Salı", 
        2: "Çarşamba",
        3: "Perşembe",
        4: "Cuma",
        5: "Cumartesi",
        6: "Pazar"
    }
    return gunler[tarih.weekday()]

def ayni_sinif_yan_yana_gelmesin(program: list, bekleme_suresi: int) -> list:
    gun_bazli_sinavlar = {}
    for sinav in program:
        gun_bazli_sinavlar.setdefault(sinav['tarih'], []).append(sinav)

    optimize_edilmis_program = []

    for _, gun_sinavlari in gun_bazli_sinavlar.items():
        gun_sinavlari = sorted(gun_sinavlari, key=lambda x: x['baslangic_saat'])
        if len(gun_sinavlari) <= 1:
            optimize_edilmis_program.extend(gun_sinavlari)
            continue

        en_erken_baslangic_saat = min(parse_time(s['baslangic_saat']) for s in gun_sinavlari)

        sinif_kuyruklari = {}
        sinif_sayilari = {}
        for sinav in gun_sinavlari:
            sinif = sinav['sinif']
            sinif_kuyruklari.setdefault(sinif, deque()).append(sinav)
            sinif_sayilari[sinif] = sinif_sayilari.get(sinif, 0) + 1

        sinif_kalan_listesi = sorted(sinif_sayilari.items(), key=lambda x: -x[1])

        def listeyi_yeniden_sirala():
            sinif_kalan_listesi.sort(key=lambda x: -x[1])

        yeni_gun_sirasi = []
        son_eklenen_sinif = None
        gun_toplam_sinav = len(gun_sinavlari)

        while len(yeni_gun_sirasi) < gun_toplam_sinav:
            secilecek_indeks = None            
            for i, (aday_sinif, kalan_adet) in enumerate(sinif_kalan_listesi):
                if kalan_adet > 0 and aday_sinif != son_eklenen_sinif:
                    secilecek_indeks = i
                    break
                
            if secilecek_indeks is None:
                secilecek_indeks = 0

            secili_sinif, kalan_adet = sinif_kalan_listesi[secilecek_indeks]
            alinan_sinav = sinif_kuyruklari[secili_sinif].popleft()
            yeni_gun_sirasi.append(alinan_sinav)
            son_eklenen_sinif = secili_sinif
            sinif_kalan_listesi[secilecek_indeks] = (secili_sinif, kalan_adet - 1)

            listeyi_yeniden_sirala()

        mevcut_baslangic_saat = en_erken_baslangic_saat
        for sinav in yeni_gun_sirasi:
            sinav_suresi = sinav['sure']
            sinav_bitis_saati = mevcut_baslangic_saat + timedelta(minutes=sinav_suresi)
            sinav['baslangic_saat'] = mevcut_baslangic_saat.strftime('%H:%M')
            sinav['bitis_saat'] = sinav_bitis_saati.strftime('%H:%M')
            mevcut_baslangic_saat = sinav_bitis_saati + timedelta(minutes=bekleme_suresi)

        optimize_edilmis_program.extend(yeni_gun_sirasi)

    return optimize_edilmis_program


def sinav_gunlerini_yeniden_dagit(program: list) -> list: 
    if len(program) == 0:
        return program
    
    sinav_gunleri = sorted(set(s['tarih'] for s in program))
    if len(sinav_gunleri) < 2:
        return program
    
    ikinci_yarim_baslangic = len(sinav_gunleri) // 2
    ilk_yarim_gunler = sinav_gunleri[:ikinci_yarim_baslangic]
    ikinci_yarim_gunler = sinav_gunleri[ikinci_yarim_baslangic:]
    
    ikinci_yarim_gunler = list(reversed(ikinci_yarim_gunler))

    yeni_gun_sirasi = []
    for i in range(max(len(ilk_yarim_gunler), len(ikinci_yarim_gunler))):
        if i < len(ikinci_yarim_gunler):
            yeni_gun_sirasi.append(ikinci_yarim_gunler[i])
        if i < len(ilk_yarim_gunler):
            yeni_gun_sirasi.append(ilk_yarim_gunler[i])
        
    gun_sinavlari = {}
    for sinav in program:
        tarih = sinav['tarih']
        if tarih not in gun_sinavlari:
            gun_sinavlari[tarih] = []
        gun_sinavlari[tarih].append(sinav)
    
    yeni_program = []
    for i in range(len(sinav_gunleri)):
        kaynak_tarih = yeni_gun_sirasi[i]
        hedef_tarih = sinav_gunleri[i]
        
        if kaynak_tarih in gun_sinavlari:
            for sinav in gun_sinavlari[kaynak_tarih]:
                hedef_tarih_obj = parse_date(hedef_tarih)
                sinav['tarih'] = hedef_tarih
                sinav['gun'] = gun_adi_al(hedef_tarih_obj)
                yeni_program.append(sinav)
    
    program = sorted(yeni_program, key=lambda x: (x['tarih'], x['baslangic_saat']))
    
    return program


def dersler_hazirla(kisitlar: dict, bolum_adi: str) -> list:
    ders_kodlari = kisitlar['dersler']
    tum_dersler = get_dersler(bolum_adi=bolum_adi)
    dersler = [d for d in tum_dersler if d['ders_kodu'] in ders_kodlari]
    
    if not dersler:
        raise SinavProgramiHatasi("Seçili ders bulunamadı!")
    
    return dersler


def musait_gunleri_hesapla(kisitlar: dict) -> list:
    baslangic = parse_date(kisitlar['baslangic_tarih'])
    bitis = parse_date(kisitlar['bitis_tarih'])
    hariç_gunler = kisitlar['hariç_gunler']
    
    musait_gunler = []
    current = baslangic
    while current <= bitis:
        gun_adi = gun_adi_al(current)
        if gun_adi not in hariç_gunler:
            musait_gunler.append(current)
        current += timedelta(days=1)
    
    if not musait_gunler:
        raise SinavProgramiHatasi(
            "Seçilen tarih aralığı sınavları barındırmıyor!\n"
            "Tüm günler hariç tutulmuş."
        )
    
    return musait_gunler


def derslikleri_hazirla(bolum_adi: str) -> list:
    derslikler = get_derslikler(bolum_adi=bolum_adi)
    if not derslikler:
        raise SinavProgramiHatasi(f"'{bolum_adi}' bölümü için derslik bulunamadı!")
    
    return sorted(derslikler, key=lambda x: x['kapasite'], reverse=True)


def ogrenci_bilgilerini_hesapla(dersler: list, bolum_adi: str) -> Tuple[Dict, Dict]:
    ders_ogrenci_sayilari = {}
    ders_ogrenci_listesi = {}
    
    for ders in dersler:
        ders_kodu = ders['ders_kodu']
        ogrenciler = get_ogrenciler(bolum_adi=bolum_adi, ders_kodu=ders_kodu)
        ders_ogrenci_sayilari[ders_kodu] = len(ogrenciler)
        ders_ogrenci_listesi[ders_kodu] = {ogr['ogrenci_no'] for ogr in ogrenciler}
        
        if len(ogrenciler) == 0:
            raise SinavProgramiHatasi(
                f"Ders '{ders_kodu}' için öğrenci kaydı bulunamadı!\n"
                "Sınav programı oluşturulamaz."
            )
    
    return ders_ogrenci_sayilari, ders_ogrenci_listesi


def ders_derslik_eslestir(dersler: list, derslikler: list, ders_ogrenci_sayilari: dict) -> dict:
    ders_derslik_eslesmesi = {}
    
    for ders in dersler:
        ders_kodu = ders['ders_kodu']
        ogrenci_sayisi = ders_ogrenci_sayilari[ders_kodu]
        
        gerekli_derslikler = []
        kalan_ogrenci = ogrenci_sayisi
        
        for derslik in derslikler:
            if kalan_ogrenci <= 0:
                break
            
            if derslik['kapasite'] > 0:
                gerekli_derslikler.append(derslik)
                kalan_ogrenci -= derslik['kapasite']
        
        if kalan_ogrenci > 0:
            toplam_kapasite = sum(d['kapasite'] for d in derslikler)
            raise SinavProgramiHatasi(
                f"Ders '{ders_kodu}' için yeterli derslik bulunamadı!\n"
                f"Öğrenci sayısı: {ogrenci_sayisi}\n"
                f"Toplam derslik kapasitesi: {toplam_kapasite}\n"
                f"Eksik kapasite: {kalan_ogrenci}"
            )
        
        if not gerekli_derslikler:
            raise SinavProgramiHatasi(
                f"Ders '{ders_kodu}' için uygun derslik bulunamadı!\n"
                f"Öğrenci sayısı: {ogrenci_sayisi}"
            )
        
        ders_derslik_eslesmesi[ders_kodu] = gerekli_derslikler
    
    return ders_derslik_eslesmesi


def derslik_bilgilerini_birlestir(derslikler_listesi: list) -> Tuple[str, str]:
    if len(derslikler_listesi) > 1:
        derslik_kodlari = [d['derslik_kodu'] for d in derslikler_listesi]
        derslik_adlari = [d['derslik_adi'] for d in derslikler_listesi]
        return ", ".join(derslik_kodlari), ", ".join(derslik_adlari)
    else:
        return derslikler_listesi[0]['derslik_kodu'], derslikler_listesi[0]['derslik_adi']


def sinav_kaydi_olustur(ders: dict, gun: datetime, current_time: datetime, sinav_suresi: int,
                        ders_ogrenci_sayilari: dict, ders_derslik_eslesmesi: dict) -> dict:
    ders_kodu = ders['ders_kodu']
    sinav_bitis = current_time + timedelta(minutes=sinav_suresi)
    derslikler_listesi = ders_derslik_eslesmesi[ders_kodu]
    derslik_bilgi, derslik_adi_bilgi = derslik_bilgilerini_birlestir(derslikler_listesi)
    
    return {
        'ders_kodu': ders_kodu,
        'ders_adi': ders['ders_adi'],
        'sinif': ders['sinif'],
        'ogretim_elemani': ders['ogretim_elemani'],
        'tarih': gun.strftime("%Y-%m-%d"),
        'gun': gun_adi_al(gun),
        'baslangic_saat': current_time.strftime("%H:%M"),
        'bitis_saat': sinav_bitis.strftime("%H:%M"),
        'sure': sinav_suresi,
        'derslik_kodu': derslik_bilgi,
        'derslik_adi': derslik_adi_bilgi,
        'ogrenci_sayisi': ders_ogrenci_sayilari[ders_kodu],
        'derslik_kapasitesi': sum(d['kapasite'] for d in derslikler_listesi),
        'derslik_sayisi': len(derslikler_listesi)
    }

def dersi_programa_yerlestir(ders: dict, musait_gunler: list, kisitlar: dict,
                             ders_ogrenci_sayilari: dict, ders_derslik_eslesmesi: dict,
                             kullanilan_zaman_dilimleri: set, gun_sinav_sayilari: dict,
                             sinif_gun_kullanimi: dict) -> Tuple[bool, dict]:
    ders_kodu = ders['ders_kodu']
    sinif = ders['sinif']
    
    varsayilan_sure = kisitlar['varsayilan_sure']
    istisna_sureler = kisitlar['istisna_sureler']
    sinav_suresi = istisna_sureler.get(ders_kodu, varsayilan_sure)
    
    baslangic_saat = parse_time(kisitlar['baslangic_saat'])
    bitis_saat = parse_time(kisitlar['bitis_saat'])
    bekleme_suresi = kisitlar['bekleme_suresi']
    
    gunler_siralanmis = sorted(
        musait_gunler,
        key=lambda g: (
            len(sinif_gun_kullanimi.get((sinif, g.strftime("%Y-%m-%d")), [])),
            gun_sinav_sayilari[g.strftime("%Y-%m-%d")]
        )
    )
    
    for gun in gunler_siralanmis:
        gun_str = gun.strftime("%Y-%m-%d")
        current_time = baslangic_saat
        
        while current_time < bitis_saat:
            sinav_bitis = current_time + timedelta(minutes=sinav_suresi)
            
            if sinav_bitis.time() > bitis_saat.time():
                break
            
            zaman_anahtari = (gun.strftime("%Y-%m-%d"), current_time.strftime("%H:%M"))
            
            if zaman_anahtari in kullanilan_zaman_dilimleri:
                current_time = sinav_bitis + timedelta(minutes=bekleme_suresi)
                continue
            
            sinav_kaydi = sinav_kaydi_olustur(
                ders, gun, current_time, sinav_suresi,
                ders_ogrenci_sayilari, ders_derslik_eslesmesi
            )
            
            kullanilan_zaman_dilimleri.add(zaman_anahtari)
            gun_sinav_sayilari[gun_str] += 1
            
            sinif_gun_key = (sinif, gun_str)
            if sinif_gun_key not in sinif_gun_kullanimi:
                sinif_gun_kullanimi[sinif_gun_key] = []
            sinif_gun_kullanimi[sinif_gun_key].append(ders_kodu)
            
            return True, sinav_kaydi
    
    return False, None

def programi_optimize_et(program: list, bekleme_suresi: int, ciftli_program: bool = False) -> list:
    if not ciftli_program:
        program = sorted(program, key=lambda x: (x['tarih'], x['baslangic_saat']))
        program = sinav_gunlerini_yeniden_dagit(program)
    
    program = sirala_slot_bloklar(program, bekleme_suresi)
    
    return program

def ortak_ogrencisi_olmayan_ders_ciftlerini_bul(
    yerlestirilemeyen_dersler: list,
    ders_ogrenci_listesi: dict,
    kisitlar: dict
) -> list:
    uygun_ciftler = []
    
    varsayilan_sure = kisitlar['varsayilan_sure']
    istisna_sureler = kisitlar['istisna_sureler']
    
    ders_sureleri = {}
    for ders in yerlestirilemeyen_dersler:
        ders_kodu = ders['ders_kodu']
        ders_sureleri[ders_kodu] = istisna_sureler.get(ders_kodu, varsayilan_sure)
    
    for i in range(len(yerlestirilemeyen_dersler)):
        for j in range(i + 1, len(yerlestirilemeyen_dersler)):
            ders1 = yerlestirilemeyen_dersler[i]
            ders2 = yerlestirilemeyen_dersler[j]
            
            ders_kodu1 = ders1['ders_kodu']
            ders_kodu2 = ders2['ders_kodu']
            
            if ders_sureleri[ders_kodu1] != ders_sureleri[ders_kodu2]:
                continue
            
            ogrenciler1 = ders_ogrenci_listesi[ders_kodu1]
            ogrenciler2 = ders_ogrenci_listesi[ders_kodu2]
            
            ortak_ogrenciler = ogrenciler1.intersection(ogrenciler2)
            
            if len(ortak_ogrenciler) == 0:
                uygun_ciftler.append((ders1, ders2, ders_sureleri[ders_kodu1]))
    
    return uygun_ciftler


def ciftleri_yerlestir(
    uygun_ciftler: list,
    musait_gunler: list,
    kisitlar: dict,
    ders_ogrenci_sayilari: dict,
    ders_derslik_eslesmesi: dict,
    derslikler: list,
    dersler: list
) -> tuple:
    program = []

    gun_sayisi = len(musait_gunler)

    random.shuffle(uygun_ciftler)
    kullanilan_dersler = set()
    yerlestirilecek_ciftler = []
    for ders1, ders2, sure in uygun_ciftler:
        d1 = ders1['ders_kodu']
        d2 = ders2['ders_kodu']
        if d1 not in kullanilan_dersler and d2 not in kullanilan_dersler:
            yerlestirilecek_ciftler.append((ders1, ders2, sure))
            kullanilan_dersler.add(d1)
            kullanilan_dersler.add(d2)

    baslangic_saat_dt = parse_time(kisitlar['baslangic_saat'])
    
    def odalari_tahsis_et(ogrenci_sayisi: int, uygun_derslikler: list) -> tuple:
        secilenler = []
        kalan = ogrenci_sayisi
        for d in uygun_derslikler:
            if kalan <= 0:
                break
            if d['kapasite'] > 0:
                secilenler.append(d)
                kalan -= d['kapasite']
        basarili = kalan <= 0
        return basarili, secilenler

    gun_saatleri = {gun: baslangic_saat_dt for gun in musait_gunler}
    bekleme_suresi = kisitlar['bekleme_suresi']
    bitis_saat_dt = parse_time(kisitlar['bitis_saat'])

    yerlestirilen_ders_kodlari = set()

    gun_index = 0
    for ders1, ders2, sure in yerlestirilecek_ciftler:
        gun = musait_gunler[gun_index]
        current_time = gun_saatleri[gun]

        sinav_bitis = current_time + timedelta(minutes=sure)
        if bitis_saat_dt and sinav_bitis.time() > bitis_saat_dt.time():
            raise SinavProgramiHatasi(f"{gun.strftime('%Y-%m-%d')} günü için yeterli saat yok!")

        ogr1 = ders_ogrenci_sayilari[ders1['ders_kodu']]
        ogr2 = ders_ogrenci_sayilari[ders2['ders_kodu']]
        ilk, ikinci = (ders1, ders2) if ogr1 >= ogr2 else (ders2, ders1)
        ilk_ogr = ders_ogrenci_sayilari[ilk['ders_kodu']]
        ikinci_ogr = ders_ogrenci_sayilari[ikinci['ders_kodu']]

        basarili_ilk, ilk_derslikler = odalari_tahsis_et(ilk_ogr, derslikler)
        if not basarili_ilk:
            raise SinavProgramiHatasi(f"{gun.strftime('%Y-%m-%d')} günü için '{ilk['ders_kodu']}' dersi için yeterli derslik yok!")
        ilk_kod_set = {d['derslik_kodu'] for d in ilk_derslikler}
        kalan_derslikler = [d for d in derslikler if d['derslik_kodu'] not in ilk_kod_set]
        basarili_ikinci, ikinci_derslikler = odalari_tahsis_et(ikinci_ogr, kalan_derslikler)
        if not basarili_ikinci:
            raise SinavProgramiHatasi(f"{gun.strftime('%Y-%m-%d')} günü için '{ikinci['ders_kodu']}' dersi için yeterli derslik yok!")
        gecici_eslesme = dict(ders_derslik_eslesmesi)
        gecici_eslesme[ilk['ders_kodu']] = ilk_derslikler
        gecici_eslesme[ikinci['ders_kodu']] = ikinci_derslikler

        sinav_ilk = sinav_kaydi_olustur(
            ilk, gun, current_time, sure,
            ders_ogrenci_sayilari, gecici_eslesme
        )
        sinav_ikinci = sinav_kaydi_olustur(
            ikinci, gun, current_time, sure,
            ders_ogrenci_sayilari, gecici_eslesme
        )

        program.append(sinav_ilk)
        program.append(sinav_ikinci)

        yerlestirilen_ders_kodlari.add(ilk['ders_kodu'])
        yerlestirilen_ders_kodlari.add(ikinci['ders_kodu'])

        gun_saatleri[gun] = sinav_bitis + timedelta(minutes=bekleme_suresi)
        gun_index = (gun_index + 1) % gun_sayisi

    program = sorted(program, key=lambda x: (x['tarih'], x['baslangic_saat']))

    kalan_dersler = [d for d in dersler if d['ders_kodu'] not in yerlestirilen_ders_kodlari]

    return program, kalan_dersler


def istatistikleri_hesapla(program: list, kisitlar: dict) -> dict:
    kullanilan_derslikler = set()
    for sinav in program:
        derslik_kodlari = sinav['derslik_kodu'].split(', ')
        kullanilan_derslikler.update(derslik_kodlari)
    
    return {
        'toplam_ders': len(program),
        'toplam_gun': len(set(p['tarih'] for p in program)),
        'kullanilan_derslik_sayisi': len(kullanilan_derslikler),
        'sinav_turu': kisitlar['sinav_turu']
    }


def ciftli_sinav_programi_olustur(
    dersler,
    ders_ogrenci_listesi,
    musait_gunler,
    kisitlar,
    ders_ogrenci_sayilari,
    ders_derslik_eslesmesi,
    derslikler
) -> dict:
    program = []
    kullanilan_zaman_dilimleri = set()
    gun_sinav_sayilari = {gun.strftime("%Y-%m-%d"): 0 for gun in musait_gunler}
    sinif_gun_kullanimi = {}

    uygun_ciftler = ortak_ogrencisi_olmayan_ders_ciftlerini_bul(
        dersler,
        ders_ogrenci_listesi,
        kisitlar
    )
    
    if not uygun_ciftler:
        raise SinavProgramiHatasi(
            "Hiçbir uygun ders çifti bulunamadı!\n"
            "Tüm ders çiftlerinin ya ortak öğrencisi var ya da sınav süreleri farklı.\n"
            )

    yerlestirilen_program, kalan_dersler = ciftleri_yerlestir(
        uygun_ciftler,
        musait_gunler,
        kisitlar,
        ders_ogrenci_sayilari,
        ders_derslik_eslesmesi,
        derslikler,
        dersler
    )

    gun_ciftli_sinav_sayilari = {gun.strftime("%Y-%m-%d"): 0 for gun in musait_gunler}
    for sinav in yerlestirilen_program:
        program.append(sinav)
        gun_str = sinav['tarih']
        zaman_anahtari = (gun_str, sinav['baslangic_saat'])
        kullanilan_zaman_dilimleri.add(zaman_anahtari)
        if gun_ciftli_sinav_sayilari[gun_str] == 0 or all(s['baslangic_saat'] != sinav['baslangic_saat'] for s in program[:-1] if s['tarih'] == gun_str):
            gun_sinav_sayilari[gun_str] += 1
            gun_ciftli_sinav_sayilari[gun_str] += 1
        sinif_gun_key = (sinav['sinif'], gun_str)
        if sinif_gun_key not in sinif_gun_kullanimi:
            sinif_gun_kullanimi[sinif_gun_key] = []
        sinif_gun_kullanimi[sinif_gun_key].append(sinav['ders_kodu'])
        
    if kalan_dersler:
        bitis_saat_limit = parse_time(kisitlar['bitis_saat'])
        for ders in kalan_dersler:
            min_gun_str = min(gun_sinav_sayilari, key=lambda g: gun_sinav_sayilari[g])
            gun = parse_date(min_gun_str)
            sinav_suresi = kisitlar['istisna_sureler'].get(ders['ders_kodu'], kisitlar['varsayilan_sure'])
            mevcut_sinavlar = [s for s in program if s['tarih'] == min_gun_str]
            if mevcut_sinavlar:
                son_bitis = max(parse_time(s['bitis_saat']) for s in mevcut_sinavlar)
                baslangic_saat = son_bitis + timedelta(minutes=kisitlar['bekleme_suresi'])
            else:
                baslangic_saat = parse_time(kisitlar['baslangic_saat'])
            bitis_saat = baslangic_saat + timedelta(minutes=sinav_suresi)
            if bitis_saat.time() > bitis_saat_limit.time():
                raise SinavProgramiHatasi(
                    f"Ders '{ders['ders_kodu']}' için uygun zaman dilimi bulunamadı!\n\n"
                    f"ÖNERİLER:\n"
                    f"• Tarih aralığını genişletin\n"
                    f"• Sınav saatlerini genişletin\n"
                    f"• Sınav süresini kısaltın\n"
                )
            sinav_kaydi = sinav_kaydi_olustur(
                ders, gun, baslangic_saat, sinav_suresi,
                ders_ogrenci_sayilari, ders_derslik_eslesmesi
            )
            program.append(sinav_kaydi)
            zaman_anahtari = (min_gun_str, sinav_kaydi['baslangic_saat'])
            kullanilan_zaman_dilimleri.add(zaman_anahtari)
            gun_sinav_sayilari[min_gun_str] += 1
            sinif_gun_key = (sinav_kaydi['sinif'], min_gun_str)
            if sinif_gun_key not in sinif_gun_kullanimi:
                sinif_gun_kullanimi[sinif_gun_key] = []
            sinif_gun_kullanimi[sinif_gun_key].append(sinav_kaydi['ders_kodu'])
    
    program = sorted(program, key=lambda x: (x['tarih'], x['baslangic_saat']))
    
    program = programi_optimize_et(program, kisitlar['bekleme_suresi'], ciftli_program=True)

    istatistikler = istatistikleri_hesapla(program, kisitlar)
    return {
        'success': True,
        'program': program,
        'istatistikler': istatistikler
    }


def sinav_programi_olustur(kisitlar: dict, bolum_adi: str) -> dict:
    try:
        dersler = dersler_hazirla(kisitlar, bolum_adi)
        musait_gunler = musait_gunleri_hesapla(kisitlar)
        derslikler = derslikleri_hazirla(bolum_adi)
        
        ders_ogrenci_sayilari, ders_ogrenci_listesi = ogrenci_bilgilerini_hesapla(dersler, bolum_adi)
        
        ders_derslik_eslesmesi = ders_derslik_eslestir(dersler, derslikler, ders_ogrenci_sayilari)
        
        program = []
        kullanilan_zaman_dilimleri = set()
        gun_sinav_sayilari = {gun.strftime("%Y-%m-%d"): 0 for gun in musait_gunler}
        sinif_gun_kullanimi = {}
        
        dersler_siralanmis = sorted(
            dersler,
            key=lambda d: (-ders_ogrenci_sayilari[d['ders_kodu']], d['sinif'])
        )
                
        for ders in dersler_siralanmis:
            yerlestirildi, sinav_kaydi = dersi_programa_yerlestir(
                ders, musait_gunler, kisitlar, ders_ogrenci_sayilari,
                ders_derslik_eslesmesi, kullanilan_zaman_dilimleri,
                gun_sinav_sayilari, sinif_gun_kullanimi
            )
            
            if yerlestirildi:
                program.append(sinav_kaydi)
            else:
                if kisitlar['ayni_zaman_kisiti']:
                    raise SinavProgramiHatasi(
                        f"Ders '{ders['ders_kodu']}' için uygun zaman dilimi bulunamadı!\n\n"
                        f"ÖNERİLER:\n"
                        f"• Tarih aralığını genişletin\n"
                        f"• Sınav saatlerini genişletin\n"
                        f"• Sınav süresini kısaltın\n"
                        f"• 'Sınavların aynı zamana denk gelmemesi' kısıtını kapatın\n"                    
                    )
                else:
                    return ciftli_sinav_programi_olustur(
                        dersler,
                        ders_ogrenci_listesi,
                        musait_gunler,
                        kisitlar,
                        ders_ogrenci_sayilari,
                        ders_derslik_eslesmesi,
                        derslikler
                    )

        program = programi_optimize_et(program, kisitlar['bekleme_suresi'])

        istatistikler = istatistikleri_hesapla(program, kisitlar)
        
        return {
            'success': True,
            'program': program,
            'istatistikler': istatistikler
        }
        
    except SinavProgramiHatasi as e:
        return {
            'success': False,
            'message': str(e)
        }
    except Exception as e:
        return {
            'success': False,
            'message': f'Beklenmeyen hata oluştu: {str(e)}'
        }

def yeniden_sirala_slotlar(slots):
    n = len(slots)
    if n <= 1:
        return list(range(n))

    best_solution = None
    best_conflicts = float("inf")

    used = [False] * n
    path = []
    order_indices = list(range(n))
    order_indices.sort(key=lambda i: -len(slots[i]['sinif_kumesi']))

    def backtrack(depth, prev_index, conflicts_so_far):
        nonlocal best_solution, best_conflicts
        if conflicts_so_far >= best_conflicts:
            return
        if depth == n:
            best_solution = path.copy()
            best_conflicts = conflicts_so_far
            return
        candidates = []
        for i in order_indices:
            if not used[i]:
                add_conflict = 1 if prev_index is not None and slots[i]['sinif_kumesi'] & slots[prev_index]['sinif_kumesi'] else 0
                candidates.append((add_conflict, i))
        candidates.sort(key=lambda x: (x[0], len(slots[x[1]]['sinif_kumesi'])))
        for add_conflict, i in candidates:
            used[i] = True
            path.append(i)
            backtrack(depth + 1, i, conflicts_so_far + add_conflict)
            path.pop()
            used[i] = False

    backtrack(0, None, 0)
    return best_solution or list(range(n))


def sirala_slot_bloklar(program: list, bekleme_suresi: int) -> list:
    gun_bazli = defaultdict(list)
    for s in program:
        gun_bazli[s['tarih']].append(s)

    sonuc = []

    for sinav_list in gun_bazli.values():
        slot_map = defaultdict(list)
        for s in sinav_list:
            key = (s['baslangic_saat'], s['bitis_saat'])
            slot_map[key].append(s)

        slot_keys = sorted(slot_map.keys(), key=lambda x: x[0])
        slots = []
        for key in slot_keys:
            sinavlar = slot_map[key]
            sinif_kumesi = set(s['sinif'] for s in sinavlar)
            baslangic, bitis = key
            slot_sure = (parse_time(bitis) - parse_time(baslangic)).seconds // 60
            slots.append({
                'sinavlar': sinavlar,
                'sinif_kumesi': sinif_kumesi,
                'sure': slot_sure
            })

        order_indices = yeniden_sirala_slotlar(slots)

        en_erken = min(parse_time(s['baslangic_saat']) for s in sinav_list)
        mevcut_baslangic = en_erken

        for slot_idx in order_indices:
            slot = slots[slot_idx]
            bitis_saati = mevcut_baslangic + timedelta(minutes=slot['sure'])
            for sinav in slot['sinavlar']:
                sinav['baslangic_saat'] = format_time(mevcut_baslangic)
                sinav['bitis_saat'] = format_time(bitis_saati)
                sonuc.append(sinav)
            mevcut_baslangic = bitis_saati + timedelta(minutes=bekleme_suresi)

    return sonuc