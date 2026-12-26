# QHM TEST008 mimari gerekçeler

Karar: ağ değişmedi (GRU, 48 durum, 9.780 öğrenen sayı). Değişen, 96 kaydın 64'ünün nasıl doldurulduğu ve adım büyüklüğüdür. Teşhis yeni bir ağ gerektirmedi: N1 ile O2 ağırlıklarının ortası iki beceriyi birlikte taşıyor ve O ile N gözlemden ayrılıyor.

Bütün seçimler 12 tasarım kökeninin 24 ağında yapıldı (11, 53, 101, 104, 105, 106, 109, 110, 111, 114, 115, 116; iki akış). Aşağıdaki sayılar N 6 ara yüzdesidir ve tek başına başarı kanıtı değildir. Son hüküm resmî koşunundur.

## 1. Ölçülen yetersizlik

Aynı N1 durumundan O2'nin sonuna (12 ağ; N1 = 75,3):

| Müdahale | O2 sonu |
|---|---|
| HEPSI | 67,3 |
| yalnız taze O | 55,5 |
| yalnız eski tekrar | 72,5 |
| hız üçte bir | 71,4 |
| sıfır gradyan, moment sürer | 68,6 |
| moment sıfır | 67,0 |
| banka boş | 68,5 |
| N1 ile O2'nin ortası (eğitim yok) | 73,9 |

Okuma: O zaten öğrenilmiş olduğu için taze gradyanın büyük bölümü ödül gürültüsüdür. Kırpma ve Adam bu küçük, tutarsız türevi tam boy adıma çevirir. Eski tekrar O'yu tutar; N'yi temsil eden kayıt olmadığı için N boşlukta sürüklenir.

## 2. Rakip açıklamalar

1. Bellekte N yok. Öngörü: N kayıtları girince kayıp azalır. Çürüten: kayıp değişmez.
2. Gürültü ve sabit hız. Öngörü: hata düşükken hızı kısmak kaybı azaltır. Çürüten: sabit yarım hız aynı işi görür (SAB).
3. Gözlem çelişkisi. Çürütüldü: üçüncü işaret O'da hep X/Y, N'de hep zemin işaretidir.
4. Kapasite. Ara ağın iki beceriyi taşıması buna karşıdır.

## 3. Denklemler

Güncelleme (bütün kollar): `g = Σ_taze ∂L/16 + Σ_eski ∂L/16`, `g ← g·min(1, 1/‖g‖)`, Adam, `θ_temiz ← 0,99 θ_temiz + 0,01 θ`. Eski kayıtta `L = 8·(m - m*)²/72`, m karar farkı (±12'de kırpık), m* saklanan hedef.

**RES.** Yaşanan k. tur (k 64'ten sayılır) `j = ⌊u·k⌋`; j < 64 ise j. yere yazılır ve `m* = m_temiz(kayıt)` olur, bir daha değişmez.

**OLG (aday 1).** Aynı örnekleme, yalnız sonucu artı olan turlara. Yazıldıktan sonraki 512 tur boyunca her devrede `m* ← m_temiz(kayıt)`; sonra donar.
- Neden artı sonuç: üç kararın çoğu doğruysa sonuç 0,8 dolayında artı gelir; kendi kararını hedef alan kayıtta doğru kararların payı artar.
- Neden olgunlaşma: N1'in başında yazılan hedef yarım öğrenilmiş karardır; erken donarsa öğrenmeyi geri çeker.
- Sıfırlama: bütün bankalar silinince yalnız θ_temiz kalır; hüküm onunla verilir.
- Olası çöküş: hiç hata düzeltmeyen kayıt kendi yanlışını pekiştirir. Olgunlaşma sırasında taze sonuçlar onu düzeltebilir, donduktan sonra düzeltemez.
- Ek durum: 64 sayaç, bir tur sayacı (536 bayt). Kayıt sayısı, kapasite ve sunum aynı.

**OLGP (aday 2).** OLG + `hız ← hız·kırp((h - 0,6)/0,4; 0,1; 1)`, `h ← 0,9h + 0,1·(taze turların eğitim öncesi hata²'si)`. Ek durum: iki sayı. Çöküş: gürültülü dünyada h düşmez, hız kısılmaz; o zaman OLG'ye döner.

Büyüme veya silme yoktur; etkin birim iki kalır.

## 4. Tasarım sonuçları (24 ağ, O2'de unutma = O2 - N1)

| Kural | N1 | O2 | N2 | unutma | O 6 ara, O2 |
|---|---|---|---|---|---|
| HEPSI | 77,5 | 69,7 | 79,1 | -7,8 | 83,8 |
| yalnız hataya bağlı hız | 77,2 | 71,5 | 81,6 | -5,6 | 84,6 |
| RES | 71,6 | 69,0 | 78,1 | -2,6 | 86,3 |
| **OLG** | 79,4 | 75,9 | 82,4 | -3,5 | 86,8 |
| **OLGP** | 79,1 | 78,0 | 83,6 | -1,1 | 87,7 |
| OLG, sabit yarım hız | 76,6 | 75,9 | 83,0 | -0,7 | 87,8 |
| OLGP, olgunluk 256 | 77,5 | 76,1 | 82,9 | -1,4 | 88,4 |
| OLGP, olgunluk 1024 | 79,0 | 77,7 | 83,0 | -1,4 | 89,0 |
| OLGP, bütün sonuçlar | 75,7 | 74,9 | 80,9 | -0,8 | 87,9 |
| RES + hataya bağlı hız | 71,3 | 69,7 | 78,5 | -1,6 | 87,2 |
| OLG + uyku (256 turda 128 ek güncelleme) | 78,4 | 75,8 | 81,9 | -2,7 | 87,1 |
| OLG + aynı ek, dağıtılmış | 77,7 | 75,0 | 80,4 | -2,7 | 86,0 |

- RES az unutuyor ama N'yi zayıf öğreniyor. Bu yüzden küçük düşüş tek başına başarı sayılmaz.
- Hata sınırları 0,1 kaydırılınca ve hız tabanı 0,03 ile 0,3 arasında değişince unutma -0,3 ile -1,3 arasında kaldı; N1 en çok 2,2 puan oynadı.
- En yakın rakip sabit yarım hızdır. OLGP'nin farkı daha iyi ilk öğrenmedir (79,1'e karşı 76,6).

Tasarımda kullanılmamış üç kökenle (102, 107, 113) yapılan tam ölçekli provada O2 farkı aday 1 için +6,5, +6,2 ve +2,1 puandı; unutma -3,8, -2,6 ve -2,5. Etki yönü tekrarlandı ama -3 kapısı sınırda. Prova hükmü geçmedi. Bunun üzerine tek değişiklik yapıldı: HEPSI'ye göre O'da geri kalmak kapı olarak kaldı, "ağır zarar" listesinden çıktı; ağır zarar artık başlangıca göre gerçek kayıptır. Sayısal eşikler ve adaylar değişmedi.

## 5. Dört yön

| Yön | Durum | Belirleyen gözlem |
|---|---|---|
| Dinamik hafıza | uygulandı | rastgele örnekleme unutmayı -7,8'den -2,6'ya indirdi |
| Uyku | ertelendi | ek güncellemeler O2'de katkı vermedi |
| Bağlam ayrımı | ertelendi | gözlem çelişkisi yok; ara ağ iki beceriyi taşıyor. Hedefin yalnız benzer deneyim yaşanırken olgunlaşması denendi; sabit 512 turdan tutarlı biçimde iyi çıkmadı (O2: 77,1 ve 74,1'e karşı 76,9 ve 74,9) |
| Gecikmeli budama | ertelendi | ana koruma deneyi henüz kararlı değil; TEST007'nin 33 silme ve 10 geri alması yalnız kayıttan incelendi |

## 6. Katkı kaydı

- Bilinen: rezervuar örnekleme, eski çıktıya bağlı tekrar (2004.07211), hataya bağlı öğrenme hızı, ağırlık ortalaması.
- Projeye özgü bileşim: olumlu sonuç süzgeci ile süreli olgunlaşan ve sonra donan kendi hedefi.
- Geniş literatür taraması yapılmadı; ilk olma iddiası yoktur.

## 7. TEST007 kapasite hatası

4 etkin birim ve 2 birimlik gölge varken arşivden bir birim dönünce REV1 7 birim açabiliyordu. REV2'de 431-B, 2672. turda gölge bırakıldı ve 5 etkin birim kaldı. Bu kol gerçek kopyada yeniden koşuldu: bütün kararlar ve günlük arşivle aynı; 216 yapı denetiminin hepsi geçti. 2832. turdaki geri dönüş B kümesindedir (431-B B) ve bekleyen gölge yoktu. Sınama, 7 birimli hâlin denetleyici tarafından hâlâ reddedildiğini de doğrular.
