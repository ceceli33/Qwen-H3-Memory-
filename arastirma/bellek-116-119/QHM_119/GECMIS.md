# QHM 119 · Önceki deneylerden geri getirilen dört fikir

**29 Aralık 2026.** En önemli ayrım, bir bağlantının az kullanılması ile hata üretmesi arasında. İlkinde bağlantıyı bekletmek, ikincisinde yerel bir düzeltme denemek düşünülebilir. Aşağıdaki sayılar geçmişteki ayrı görevlerden geliyor. QHM 119’un sonuçlarına katılmadı. Sınama önerileri, ilgili mekanizmanın bu sürümde uygulandığı anlamına gelmez.

## 1. Bir bağlantının ne kattığını yalnız ayırt edici olayda ölç

QHM 30’da iki işaret 16 olayın 15’inde aynı şeyi söylüyordu. Sabit aralıkla zayıflatılan gerçek bağlantı 192 dünyanın hiçbirinde sonda doğru kalmadı. Ayırt edici kanıt azaldığında daha yavaş söndüren CLOCK, 189 dünyada bağı korudu. Söz konusu bağın gerçekten gereksiz olduğu eşli denemede iki yöntem de 0/192 yanlış açılış yaptı. Son evrede ödül ancak %67,38’den %67,97’ye çıktı. CLOCK dört hız ölçümünün üçünde süre sınırını kaçırdı.

**Taşınabilir kontrol.** Bağ açık ve kapalıyken beklenen karar aynıysa olay o bağın katkısını ayırmıyor. Kullanılmayan bağı geçici kapatmak ile yarar geçmişini silmeyi ayır. Yeni ve bağımsız bir sonuç geldiğinde hangi kararın daha iyi olduğunu değerlendir. Hiç ayrım oluşmadığında yanlış bir bağın da gereğinden uzun korunabileceğini ayrıca sına.

Kaynaklar · QHM_30_Sonuc.md, satır 34–60 ve 64–74 · QHM_30_Kol.zip. QHM_112_Rapor.pdf, s. 2, satır 69–89, ayrı destek ve itiraz izlerinin kazancının ortama bağlı olduğunu gösteriyor.

## 2. Tek yerel yedekle neyin düzeldiğini ayır

QHM 115’in temiz kısmi değişim deneyinde X ve Y gruplarının her birinde 32 dünya, 256 sabit ve 256 değişen adres vardı. Aşağıda her hücrede **yedeksiz yerel yazımdan adrese özgü tek yedeğe** geçiş gösteriliyor. Her grupta 24 karede toplam 12.288 okuma yapıldı.

| Ölçü | X grubu | Y grubu | İki grupta önlenen |
|---|---:|---:|---:|
| Tüm yanlış okumalar | 877 → 825 | 888 → 828 | 112 |
| Sabit adreslerde yanlış okumalar | 5 → 5 | 16 → 16 | 0 |
| Değişen adreslerde yanlış okumalar | 872 → 820 | 872 → 812 | 112 |
| En az bir kez hatalı okunan sabit adres | 2 → 2 | 3 → 3 | 0 |

**Yeni arşiv denetimi.** Rapordaki dört genel hata sayısını özgün hesap işlevleriyle yeniden elde ettik. Sabit/değişen ayrımı bu incelemede ayrıca hesaplandı. Her iki grupta da yedek, değişen adreslerde yanlış okumaları azalttı. Sabit adreslere ek koruma sağlamadı. Y grubunda başlangıçta doğru olan sabit adreslerle sınırlanınca 16 yanlış okumadan 9’u kalıyor. Her iki yöntemde bu sayı aynı.

Tekrar kontrolü için QHM_115_Deneyler.zip içindeki QHM_115/red/paket klasöründe çalıştırılabilecek kısa sayım aşağıdadır. X ve Y adları özgün arşivle aynıdır.

~~~python
import red115 as r
w, _ = r.fit()
for group, start in [('X', 115616), ('Y', 115648)]:
    d = r.streams(range(start, start + 32))
    a, role = d[:2]
    target, inputs = r.environment(d, 'temiz')
    for name in ('yedeksiz', 'yerel'):
        out = r.run(a, inputs, name, w)
        wrong = r.bitdist(out['mem'], target)[24:48] > 0
        print(group, name, wrong.sum(),
              wrong[:, role < 2].sum(), wrong[:, role >= 2].sum())
~~~

**Taşınabilir kontrol.** Her değişen bölgede son geçerli bağlantı düzenini geçici sakla. Aynı bütçede yedeksiz yöntemle karşılaştır. Yeni öğrenilmiş ilişkileri de koruma ölçümüne al. AVUL T170’in ek deneyinde ilk anıyı referans alan kol sonradan öğrendiği 114 ilişkinin hiçbirini sonraki 16 tur boyunca kesintisiz koruyamadı. Güncel yavaş tahmini kullanan kol 120 ilişkinin 115’ini korudu. Tüm kaynaklar birlikte yanılınca 120 sağlam kaydın 119’u yine bozuldu.

Kaynaklar · QHM_115_Rapor.pdf, s. 4, satır 203–223 · QHM_115_Deneyler.zip, red/paket altında red115.py, SONUC.json ve README.md · AVUL_04_T161_T170_Rapor.pdf, s. 5, satır 241–271 · AVUL_04_T161_T170_Ozel.zip.

## 3. Uykuda tekrar ile ek kanıtı birbirinden ayır

BAG-0011’de yalnız şüpheli durumlarda sekiz ek eylem istenip tüm sonuçlar birlikte değerlendirildiğinde 824 hatanın 800’ü düzeldi ve 10.437 sağlam kaydın 2’si bozuldu. Aynı 100.184 eylemle iki ayrı onay aramak 102 hata, birlikte değerlendirmek 26 hata bıraktı. Buna karşılık QHM 115’te her gruba 61.440 tekrar verildiğinde çelişkili kayıtları öncelemek rastgele tekrardan iki grupta sırasıyla 6 ve 5 daha az tam başarı verdi.

**Taşınabilir kontrol.** Eski gözlemi ikinci kez oynatınca yeni oy verme. Çelişkide ek gözlem iste, aynı sayıda rastgele isteği ve aynı kanıtı uyanıkken işleyen yöntemi de ölç. Eksik kanıtla bekleyenleri doğru sayma. Düşük işlem sayısı ile yararlı bilgiyi ayırmak için QHM 90’daki gibi aynı anda aynı sayıda aramayı farklı bölgelere yönlendiren bir karşılaştırma kullan.

Kaynaklar · Baglarca_0011_Rapor.pdf, s. 1 ve 4, satır 32–47 ve 186–225 · Baglarca_0011_Deneyler.zip · QHM_115_Rapor.pdf, s. 2, satır 80–100 · QHM_90_Sonuc.md, satır 27–42 · QHM_90_Kol.zip.

## 4. Girdi ve ağırlık değişmiyorsa kararı yeniden hesaplama

QHM 100’de 256 grupta %6,25 girdi yenilenirken tahmin çağrıları %93,66 azaldı. Değişimin bulunması ve tüm sonuçların okunması dahil iki çalıştırmada hız oranı 1,30 ve 1,44 oldu. Bütün girdiler yenilendiğinde oranlar 0,92 ve 0,91’e düştü. QHM 112’de ayrı bir görevde 49.152.000 karar tam hesapla eşleşti. Seyrek akışta 1,79 kat hız vardı.

**Taşınabilir kontrol.** Girdi, ağırlık, bağlantı veya kararı etkileyen bir iz değiştiğinde ilgilenen bölgeleri yeniden hesapla. Aynı yanıtları ve aynı öğrenme durumunu tam hesapla karşılaştır. Seyrek ve yoğun veri akışında kayıt okuma, değişim tarama ve yedek maliyetini de say. İşlemci süresi ve bağlantı sayısı, elektrik tüketimini tek başına vermez.

Kaynaklar · QHM_100_Sonuc.md, satır 13–16 ve 24–44 · QHM_100_Kol.zip · QHM_111_Rapor.pdf, s. 3, satır 119–135 · QHM_112_Rapor.pdf, s. 3, satır 140–161 · QHM_111_Deneyler.zip ve QHM_112_Deneyler.zip.
