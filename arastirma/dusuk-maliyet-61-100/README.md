# QHM 61–100 · İhtiyacı fark etmekten hesap atlamaya

[01–60 arşivi](../dusuk-maliyet-01-60/README.md) · [Ana sayfa](../../README.md) · [Deney dizini (JSON)](experiments.json) · [Lisans](../../LICENSE.md)

**Bir grup ne zaman yardım istemeli, ne zaman eski bir bağlantıyı çağırmalı, ne zaman beklemeli?** Dört CPU deneyinde bu soruları farklı görevlerle sınadık. Son prototip, kaynağı değişmeyen bir grubun son tahminini saklıyor. Giriş veya geri bildirim değişince gerekli hesabı yeniden yapıyor. Buradaki uyku, yazılımın bazı işlemleri atlaması anlamına geliyor.

## Araştırma boyunca ne değişti?

| Aşamalar ve sonuç | Gözlem | Plan ve bağımsız denetim | Çalıştırma |
|---|---|---|---|
| [61–70 · İhtiyaç](61-70/SONUC.md) | 16 grupta güçlü yerel ipuçlarıyla doğru adrese ilk istekte ulaşma oranı %90,29. Yardımın mümkün olmadığı turların %24,65’inde de istek oluştu. | [Plan](61-70/PLAN70.md) · [Kırmızı takım](61-70/RED70.md) | [Kılavuz](61-70/README.md) · [Defter](61-70/QHM_70_CPU.ipynb) |
| [71–80 · Karşılıklı öğrenme](71-80/SONUC.md) | İki grup soru ve yanıt seçmeyi birlikte öğrendi. Sabit ilişkide dört çıkışın doğruluğu %75,01’den %79,08’e çıktı. | [Plan](71-80/PLAN80.md) · [Kırmızı takım](71-80/RED80.md) | [Kılavuz](71-80/README.md) · [Defter](71-80/QHM_80_CPU.ipynb) |
| [81–90 · Arama ve koruma](81-90/SONUC.md) | 64 grupta aynı sayıda aramayı başka gruplara kaydırınca doğruluk %83,96, yerel seçimde %88,31, bir yedekle %90,08 oldu. | [Plan](81-90/PLAN90.md) · [Kırmızı takım](81-90/RED90.md) | [Kılavuz](81-90/README.md) · [Defter](81-90/QHM_90_CPU.ipynb) |
| [91–100 · Uyku ve birleşik ağ](91-100/SONUC.md) | 256 grupta seyrek girişle tahmin çağrıları %93,66 azaldı. Tam yoğunlukta olayları izlemek daha uzun sürdü. | [Plan](91-100/PLAN100.md) · [Kırmızı takım](91-100/RED100.md) | [Kılavuz](91-100/README.md) · [Defter](91-100/QHM_100_CPU.ipynb) |

Her satırın görevi ve karşılaştırma yöntemi farklıdır. Yüzdeleri aşamalar arası gelişim eğrisi olarak kullanmayın. Deneyler sentetiktir. Grup sayısı, bağlantı seçenekleri ve başarı ölçütü tasarımda belirlenmiştir. Doğru sonuç geri bildirim olarak sağlanır. Gerçek Qwen ağırlığı, T40, dil verisi veya enerji tüketimi sınanmadı.

## CPU üzerinde tekrar

Linux ortamında GCC ve UBSan, binutils, POSIX kabuğu, awk ve GNU coreutils kullanılır. Python 3 yalnızca grafikleri yeniden üretmek için gereklidir. Depo kökünden başlayın.

```sh
cd arastirma/dusuk-maliyet-61-100
sh verify_all.sh
sh run_all.sh 91-100
```

Dört paketi sırayla çalıştırmak için son komut yerine `sh run_all.sh` kullanın. Her çağrı yeni bir `replay.*` dizini açar. Ana aşamalar ve ek kontroller tamamlanınca çalıştırıcı iki ham tabloyu arşivle bayt bayt karşılaştırır. Derleme, bütünlük veya karşılaştırma hatası zinciri durdurur. Bilimsel hedefin tutmaması bir bulgudur ve sonuçlarda kalır. Defterlerde H ile yerel çalışılır. E seçeneği Colab’da kullanıcının kendi alanına kayıt içindir.

Her pakette `final01` doğrudan koşuyu, `final02` aynı başlangıçlarla defterin yerel tekrarını içerir. İkinci yürütme bağımsız örnek sayısını artırmaz. Süreler işlemci ve yüke göre değişir. Yayıma hazırlıkta 40 aşama temiz bir kopyada tekrar çalıştırıldı. Dört paketin `raw1.csv` ve `raw2.csv` dosyalarının sekizi de kayıtlarla eşleşti.

## Grafiklerin dayanağı

- [Tahmin sayıları](grafikler/uyku.svg) için [ham küme 1](91-100/final01/raw1.csv) ve [ham küme 2](91-100/final01/raw2.csv) kullanılır. 256 grup, cycle ortamı, ilk A evresi sonrası beş evre. Tam ve olaylı hesapta ek yoklamalar ayrı sayılır.
- [Hız oranı](grafikler/hiz.svg) için [ilk ölçüm](91-100/final01/speed.csv) ve [tekrar](91-100/final02/speed.csv) kullanılır. Altı dünyanın süre oranlarının ortancasıdır. Açılış ve çıktı okuma dahildir. Veri üretimi hariçtir.
- [Beceriye dönüş](grafikler/bellek.svg) için [özet 1](91-100/final01/summary1.csv) ve [özet 2](91-100/final01/summary2.csv) kullanılır. Noktalar, her evrede değişen grupların ilk 64 turdaki doğruluğudur. Sağda son üç evrenin ortalaması yer alır.

Grafikleri kayıtlı CSV dosyalarından yeniden üretmek için `python3 grafikler/uret.py` çalıştırın. Ardından `sh verify_all.sh` ile [dosya özetlerini](SHA256SUMS) kontrol edin. Algoritmanın ayrıntıları [uyku](91-100/UYKU100.md), [beceri](91-100/BECERI100.md) ve [akış arayüzü](91-100/extra/stream100.h) dosyalarında.
