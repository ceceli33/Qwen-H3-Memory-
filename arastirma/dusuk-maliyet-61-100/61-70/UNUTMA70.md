# Seçilmiş ödülden unutma hızını ayarlama

Bu bağımsız CPU tanısında bir düğüm, adreslerini bildiği iki eşten birini seçiyor. Amaç eş bulma ve iletim etkilerini ayırarak yalnızca geçmiş kanıtın hangi hızda aşındırılacağını sınamak. QHM 31–40 çalışmasındaki iki iz ilkesini burada her eş için ayrı olasılık tahminiyle uyguladık. Seçilmeyen eşin tahminleri güncellenmiyor.

## Yerel kural

Her eşin yavaş ve hızlı öngörüsü başlangıçta 512. Ölçek 0–1024. Her adımda öğrenci tek bir hız seçip o izdeki daha yüksek tahminli eşe gidiyor. Eşitlikte veya 1/8 keşif kurası çıktığında iki seçenek eşit olasılıklı. İlk adımda yavaş iz kullanılıyor.

Seçilen eşin sonucu 0 veya 1. Bunu 1024 ile çarpıp y diyelim. O eşe ait ve **ödül gelmeden önce** kaydedilmiş yavaş L ve hızlı H tahminleri aynı yeni sonuçla puanlanıyor.

1. Avantaj puanını A ← sıfıra yuvarla(15A/16) + (y − L)² − (y − H)² ile güncelle. Başlangıçta A sıfır.
2. Seçilen eşte L ← (31L + y)/32 ve H ← (3H + y)/4. İkisini de en yakın tam sayıya, yarımda yukarı yuvarla.
3. Sonraki kararda A > 1024²/4 ise hızlı, aksi durumda yavaş izi kullan. Her iki iz de korunur.

Eşik tasarım tercihidir. A düğüme ait ortak hız tercihidir. Yalnızca izlerin isabetiyle değişir. Asıl öğrenme işlevi eş kimliğini, alınan tek ödülü ve yöntem sabitini alır. Çevre etiketi, zaman, değişim noktası ve diğer eşin sonucu verilmez. Yavaş, orta ve hızlı sabitlerde yeni ödülün ağırlığı sırasıyla 1/32, 1/8 ve 1/4.

## Ortam ve ölçümler

1.024 başlangıç, her birinde aynı kuraları kullanan beş ortam. Her yaşam 2.048 seçim. Gizli başlangıç noktası 400 ile 624 arasında. O noktadan sonraki ilk 1.344 adım puanlanıyor. Başlangıç öncesi öğrenme her ortam içinde yapılıyor. Tercih edilen eşin ödül olasılığı normalde %70, diğerinin %30. Her dünyada iki olasılığa aynı −5 ile +5 puan arasında tam sayı sapması ekleniyor. Ortam eşler için ayrı kurayı önceden çekiyor. Her öğrenci yalnız kendi seçtiği sonucu alıyor.

- **weak** sürekli zayıf kural. Olasılıklar aynı ortak sapmayla %58 ve %42.
- **mislead16** doğru eş sabit, yalnız gözlenen ödül olasılıkları ilk 16 adımda yer değiştiriyor.
- **permanent** doğru eş ve ödül olasılıkları kalıcı olarak yer değiştiriyor.
- **repeat** eş her 96 adımda değişiyor. İlk değişim gizli başlangıçta.
- **stable** güçlü kural değişmiyor.

İlk 16 adım boyunca geçici yanıltma ve kalıcı değişim aynı gözlemleri veriyor. Program her iki dünyada ısınma başlangıcından bu 16 adımın sonuna kadar dört yöntemin tüm durum alanlarını eşleştiriyor. 2.148.164 durum kontrolü geçti. Uyarlanan düğüm bu 16 adımda her iki dünyada da %31,34 hızlı izi seçti. Yanıltmada %28,58 ve kalıcı değişimde %71,42 yanlış eş seçti. Aynı seçimlere ters hedefler uygulandığı için oranlar birbirini tamamlıyor. Bu zaman aralığında daha iyi bir ayrım için ek bilgi gerekir.

## Sonuç

İlk dört sonuç sütunu gizli doğru eşin seçim yüzdesini gösterir. Keşif seçimleri dahil.

| Ortam | Yavaş | Hızlı | Orta | Uyarlanan | Uyarlananın hızlı izi seçme oranı |
|---|---:|---:|---:|---:|---:|
| Zayıf sürekli | 91,46 | 74,78 | 81,42 | 89,88 | 3,16 |
| 16 adımlık yanıltma | 93,75 | 89,68 | 92,43 | 92,54 | 3,05 |
| Kalıcı değişim | 90,46 | 89,69 | 91,77 | 91,17 | 4,99 |
| Sık değişim | 57,31 | 79,87 | 76,40 | 72,22 | 22,85 |
| Güçlü sürekli | 93,77 | 90,54 | 93,10 | 92,98 | 2,36 |
| Eşit ağırlıklı ortalama | 85,35 | 84,91 | 87,02 | 87,76 | — |

Uyarlama, kalıcı değişimin 16–143. adımlarında yanlış seçim oranını yavaş izin %29,72 düzeyinden %17,78’e indirdi. Geçici yanıltmayı izleyen aynı dönemde yanlış seçim %6,39’dan %9,12’ye çıktı. Beş ortama eşit ağırlık verince alınan gerçek ödül uyarlamada %63,08, orta sabitte %63,19. Ortam bileşimi ve başarı ölçütü tercihi sıralamayı değiştirebiliyor. Hiçbir tekil ortamda uyarlanan kol en iyi sabiti geçmedi.

## Yeniden üretim

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror forget70.c -o forget70
./forget70 > forget.csv
```

İlk başlangıç 67510001, sonraki 1.023 değer ardışık. Deney bir başlık ve 20 veri satırı üretir. GCC ile O3 ve tanımsız davranış denetimli O2 sonuçları birebir eşleşti. Bu bir keşif deneyi. Ayrılmış bağımsız bir doğrulama kümesi yok.

CSV’de hit_pct gizli doğru eş, observed_win_pct alınan ödül, mse seçilmiş ödülün güncelleme öncesi karesel tahmin hatası ve fast_pct hızlı izin kullanım yüzdesi. Orta sabit her zaman kendi hızındadır. wrong ve fast pencereleri gizli başlangıca göre iki uç dahil. adaptive_minus_hit_pp uyarlanan kolun ilgili kola göre doğru eş seçme farkı. lo95 ve hi95 aynı başlangıçlardaki 1.024 eşleştirilmiş farkın ortalaması çevresinde ±1,96 standart hata. Çoklu sınama düzeltmesi yok. state_bytes tek başına kullanılabilecek kuralların gerekli alanlarını sayar. Bir sabit iz için iki adet 16 bit tahmin 4 bayt, uyarlanan kolda iki iz ve 32 bit puan toplam 12 bayt. Deney sürücüsü kolaylık için her kolda aynı geniş yapıyı ayırıyor. Durum kontrol sayısı tüm deneye aittir ve satırlarda tekrarlanır.
