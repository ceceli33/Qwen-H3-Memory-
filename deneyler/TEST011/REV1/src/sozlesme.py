"""TEST011 REV1 kilitli karar sözleşmesi. Son sınamadan önce yazıldı; ölçüm görmez, yalnız kural içerir. Değişirse deney kimliği değişir."""
SOZLESME = {
    "surum": "TEST011 REV1",
    "amac": "keşif taraması; üç köken bağımsız birimdir, A/B dünyaları ve üç takvim aynı kökenin tekrarlarıdır",
    "tohumlar": {"son_sinama": 111971, "gelistirme": [220000, 499999], "test010": 110971, "olcekleme": 7018},
    "toplama": "eşli fark > takvim ortalaması > A/B ortalaması (köken) > üç köken ortalaması; ayrıca en kötü köken ve her köken çıkarıldığında ortalama",
    "ortak_sinir": {"eski_gorev": -2.0, "ilk_ogrenme": -2.0, "olum_artisi": 0.5, "odul": -0.02, "olumlu_koken": 2},
    "M1": {"birincil": "izsiz O2 sonunda N doğruluğu; DUZ ve BOZ akışlarının ortalaması", "aday": "ONERI", "guclu_kontroller": ["SECIMSIZ", "DOGRUDAN"], "en_az_fark": 2.0},
    "M2": {"birincil": "sabit kural + gürültü dünyasında açık kalma", "aday": "YON48", "kontrol": "SABIT48", "basit": "HATA48", "acik_azalma": 15.0, "yakalama_kaybi": 5.0, "gecikme_artisi": 32.0, "basit_yakalama_ustu": 10.0, "basit_acik_fazla": 5.0},
    "M3": {"birincil": "O2 sonunda yeni görev doğruluğu; ILK ve UYUM ortalaması", "aday": "ONAY", "kontroller": ["RAST", "SABIT"], "en_az_fark": 2.0, "gurultu_bag_orani": 0.5, "eski": "BUYU10"},
    "M4": {"birincil": "bakım başladıktan sonra etkin bağ x tur; uzun O sonunda nadir N doğruluğu", "aday": "ONERI", "kontrol": "YOK", "basit": "KUCUK", "bag_tur_orani": 0.8, "nadir_kayip": 2.0, "anlik_fark": 1e-9},
    "hukum": {"desteklendi": "bütün hedefler ve ortak sınırlar sağlandı, olumlu yön en az 2/3 köken",
              "olumsuz": "birincil hedef tutmadı ve hiçbir köken çıkarıldığında da tutmuyor",
              "belirsiz": "birincil hedef yalnız bazı köken alt kümelerinde tutuyor, başka bir hedef veya sınır tutmadı ya da payda sıfır",
              "gecersiz": "bütünlük, eşlilik veya geri alma sınaması bozuk"},
    "ustunluk": "hedefler eş maliyetli veya daha ucuz basit kontrolde de sağlanıyorsa üstünlük iddiası yok; M2'de HATA48 hedefleri tutsa bile YON48 en az 10 puan fazla yakalar ve gürültüde en çok 5 puan fazla açık kalırsa üstünlük vardır",
    "aktarim": "Hiçbir mekanizma ana öğrenciye otomatik aktarılmaz.",
}
