# Çalışma kitabı · Bölüm 1
## Bir sinir grubu ne zaman yardım istemeli, ne zaman beklemeli?

**28 Aralık 2026 · Tamamlandı · 01–110**  
[İlk bölümün sabit arşivi](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma) · [Birleştirme kaydı](https://github.com/ceceli33/Qwen-H3-Memory-/pull/1) · [Güncel README](README.md)

Bir grup, elindeki ipuçlarının hangi durumda yetersiz kaldığını geçmiş hatalarından öğrenebiliyor. Uygun bir bağlantı bulduğunda onu yeniden kullanabiliyor. İlgili girişler değişmediğinde de son tahminini saklayıp bekleyebiliyor. Bu üç davranışı küçük CPU deneylerinde ayrı ayrı sınadık. Son aşamada ağın bir parçasını iki su kaynağı arasında seçim yapan AVUL öğrencisine bağladık.

## Aynı çalışmanın üç parçası

| Çalışma | Üstlendiği soru |
|---|---|
| [Dibekgöz](https://github.com/ceceli33/Dibekgoz) | Ajan hangi ihtiyacını karşılayamadığını deneyiminden nasıl anlar? Davranış, ödül ve bellek ilişkisini burada inceliyoruz. |
| [Qwen-H3-Memory](https://github.com/ceceli33/Qwen-H3-Memory-) | Küçük sinir grupları yararlı bilgiyi nasıl seçer, korur ve gerektiğinde yeniden kullanır? Bu bölümdeki düşük maliyetli öğrenme deneyleri burada yer alıyor. |
| [AVUL](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-) | Sınırlı geri bildirim altında yeni bir bağlantı ajanın kararını gerçekten iyileştiriyor mu? T40 ortamında öğrenci yalnızca seçtiği kaynağın sonucunu görüyor. |

Bu üç depo ortak bir araştırma sorusunu farklı düzeneklerde ele alıyor. Her birinin öğrencisi, deney kayıtları ve kabul kararı ayrı tutuluyor. Buradaki 110 sayılandırılmış aşama farklı düzenekleri kapsıyor. Ana QHM TEST serisi ve AVUL’un T numaraları kendi sıralarını koruyor.

## Deneylerden ne öğrendik?

| Aşama | Kazanım | Nerede zorlandı? |
|---|---|---|
| [01–20](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/GECMIS.md) | Bitlerle toplu hesap, tek tek sayımla aynı sonucu verdi. Geçici bellekten eski bilgiyi kullanabildik. | Bazı bağlantılar gerektiğinde geç uyandı. Hız hedefi her yöntemde tutmadı. |
| [21–30](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/21-30/SONUC.md) | Geçersiz eski bilginin karar üzerindeki etkisi yaklaşık %92 azaldı. | Eski kural geri geldiğinde erken kazancın %76–78’i korundu. |
| [31–50](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/41-50/SONUC.md) | İki komşudan başlayan yerel arama ilk evrede olası 120 çiftin ortalama 118,76’sına ulaştı. | Bir eşle karşılaşmak onun yararlı olduğunu öğrenmeye yetmedi. [Zayıf ilişkide](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/31-40/SONUC.md) üç evreyi birden geçen dünya olmadı. |
| [51–60](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/51-60/SONUC.md) | Tekrarlanan ihtiyaç ve %85 güvenilir ipucuyla ilk isabet %76,72 oldu. Rastgele seçimde oran %6,23’tü. | Hedef her tur bağımsız değiştiğinde öğrenilen seçim %6,30’a düştü. |
| [61–70](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/61-70/SONUC.md) | Yerel hatalardan yardım ihtiyacı çıkarıldı. Güçlü ilişkide ilk istekte doğru eşe ulaşma %90,29, dört çıkışın doğruluğu %72,87 oldu. | Yardımın mümkün olmadığı turların %24,65’inde gereksiz istek oluştu. |
| [71–80](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/71-80/SONUC.md) | İki grup hem ne soracağını hem de ne göndereceğini öğrendi. Doğruluk %75,01’den %79,08’e çıktı. | Deney iki küçük öğreniciyle ve önceden belirlenmiş seçeneklerle sınırlıydı. |
| [81–90](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/81-90/SONUC.md) | 64 grupta aynı arama bütçesiyle yerel seçimin doğruluğu %83,96’dan %88,31’e, bir yedekle %90,08’e çıktı. | Her grubu ayrıca eğitmenin ek faydası gösterilemedi. |
| [91–100](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/91-100/SONUC.md) | Seyrek girişlerde aynı karar ve öğrenme durumu korunurken tahmin çağrıları %93,66 azaldı. | Tüm girişler yenilendiğinde sürekli hesap daha hızlıydı. |
| [101–110](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/QHM_110_SONUC.md) | AVUL karma görevinde her iki dünya kümesinde de sekiz öğrencinin sekizi daha sık su buldu. | Oylamasız yardımcı benzer sonuç verdi. Yanlı gürültüde müdahale sınırı aşıldı. |

## Yeni ağın çalışma biçimi

**Bağlantı seçimi.** QHM 100’de bir grup iki adım ötedeki dört adaydan birini seçer. Beş ikili girdinin hangi yönde kullanılacağını sonuçlardan öğrenir. Beş oydan en az üçü olumluysa nöron 1 üretir. Bir etkin bağlantının yanında iki eski beceri saklanabilir. Aday yolları, kapasiteyi ve öğrenme kurallarını araştırmacı tanımladı.

**Hesabı durdurma.** Bir kaynağın girdisi değiştiğinde ona bağlı gruplar uyarılır. Sonucu değişmeyen grup önceki çıkışını korur. 256 grupta girişlerin ortalama %6,25’i yenilenirken grup ve tur çiftlerinin %83,57’sinde hesaplama, öğrenme, yanıt ve aracılık durdu. Çıkışların okunması dahil hız oranı ilk ölçümde 1,30×, aynı dünyalarla yerel tekrarda 1,44× oldu. Bu ölçümden enerji tüketimi veya biyolojik uyku sonucu çıkarılamaz.

**Eski beceriyi geri çağırma.** A, B ve C yeniden geldiğinde, değişen grupların her dönüşteki ilk 64 turunda doğruluk iki yedekle %99,21, yedeksiz %82,84 oldu. Dördüncü beceri eklendiğinde bu üstünlük kayboldu.

## AVUL’a ne aktardık?

[AVUL T40](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/SONUC.md) için son kabul edilen T28 öğrencilerinin geçici kopyalarına QHM 100’ün beş girişli nöronunu bağladık. Yardımcı, son 80 seçimi 16’şar adımlık beş grupta izler. Aynı ipucunun en az üç grupta destek görmesini arar. Toplam kanıt ve geçmiş hata koşulları da sağlanırsa T28’in puanını düzeltir. Öğrenci görmediği kaynağın sonucundan öğrenmez. QHM 100’ün tüm grup ağı, uyku ve yedek bellek sistemi bu aktarımın dışında kaldı.

| Karma görev | T28 | T28 + QHM | Oylamasız yardımcı | QHM’nin T28’e farkı |
|---|---:|---:|---:|---:|
| A kümesi | %57,32 | %61,07 | %61,11 | +3,75 puan |
| B kümesi | %58,48 | %62,18 | %62,15 | +3,70 puan |

A ve B aynı sekiz öğrencinin farklı dünyalardaki ölçümleridir. Yedi görev ve üç kol toplam 491.520 karar içerir. Yardımcının C durum alanı 128 bayt tuttu. Karma görevde karar ve öğrenme döngüsünün ortanca eşli CPU maliyeti yaklaşık %1,6 arttı. Bu sayılar tüm ağın bellek ve süre maliyetini göstermez.

**Karar.** Beş ölçütten üçü geçti. Karma görevde gelişim, sınanan eski görevlerin korunması ve maliyet hedefleri karşılandı. İki kaynak da %80 olasılıkla su verirken yardımcının puan değiştirme oranı %16,80 ve %14,65 oldu. Her ikisi de %10 sınırını geçti. Beşli oylamaya özgü ek fayda gösterilemedi. T28 korundu. Sonraki karşılaştırmada oylamasız yardımcı ve ödül sıklığını hesaba katan bir yöntem aynı koşullarda sınanabilir.

## Bölüm kaydını doğrulama

Birinci bölümün sabit sürümü [`53fcd47f9bee`](https://github.com/ceceli33/Qwen-H3-Memory-/commit/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b) kaydıdır. Bu kayıt, birleştirme anındaki üç araştırma klasörünü tanımlar. Sonradan değişen ana sayfadan bağımsız olarak aynı dosyalar açılabilir.

| Arşiv | Git dizin kimliği | Dosya özetleri |
|---|---|---|
| [01–60](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60) | `b2dc5c6c646ddf53b22d76ffb01679e73625fab0` | [SHA256SUMS](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/SHA256SUMS) |
| [61–100](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100) | `d5ecd8e1ba1feaee6f0de004413a753014f3b070` | [SHA256SUMS](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/SHA256SUMS) |
| [101–110](https://github.com/ceceli33/Qwen-H3-Memory-/tree/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110) | `8b20e28713cc25d3853f2df895812713ae9b5784` | [SHA256SUMS](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/SHA256SUMS) |

Tam Git kopyasının kökünde aşağıdaki komutlar yalnızca kayıtları okur. İlk komut üç dizin kimliğini gösterir. Sonraki komutlar, sabit sürümü geçici klasöre açıp 867 dosya özetini doğrular.

```sh
set -eu
rev=53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b
git ls-tree "$rev:arastirma"
tmp=$(mktemp -d)
git archive "$rev" arastirma > "$tmp/bolum.tar"
tar -xf "$tmp/bolum.tar" -C "$tmp"
for dir in "$tmp"/arastirma/dusuk-maliyet-*; do
  (cd "$dir" && sha256sum --quiet -c SHA256SUMS)
done
```

[01–60 tekrar kılavuzu](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-01-60/REPRODUCE.md) · [61–100 deneyleri](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-61-100/README.md) · [101–110 denetimi](https://github.com/ceceli33/Qwen-H3-Memory-/blob/53fcd47f9bee5c6f096d0bea3c8cfd983c3e594b/arastirma/dusuk-maliyet-101-110/README.md)

Kayıtları denetlemek ve bağımsız nöron sınamasını çalıştırmak için özel ağırlık gerekmez. Tam AVUL tekrarında kullanıcının kendi öğrenci durumları gerekir. Özel ağırlıklar, öğrenci kopyaları ve kişisel depolama bağlantıları bölüm arşivine alınmadı.
