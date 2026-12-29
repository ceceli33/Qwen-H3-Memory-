# Görüntü ve sesten 27 merkeze yönlendirme

Her dünyada dokuz zaman diliminde 27’şer olay, toplam 243 sentetik görüntü ve ses çifti üretilir. Hangi hareketin doğru olduğuna ilişkin bir bilgi üreticiye verilmez. Her merkezin kendine özgü 4 × 4 parlaklık deseni, iki adet 2 × 2 renk farkı ve dört zaman diliminde sekiz frekans bandını etkileyen kazançları vardır. Her olayda bu desenler bağımsız değişir. RGB8 kare 320 × 400 × 3, tek kanallı PCM16 ses 8.000 örnektir. Aynı anda tek olay ham biçimdedir.

Özgün Bağlarca `temel/bellek.py` dosyasındaki `extract` her olayı 24 görsel ve 32 işitsel özelliğe dönüştürür. Görüntü ve ses, bu özütleyicinin ölçtüğü bölgelere uygun tasarlanmıştır. Bu nedenle yönlendirme sonucu yapay ve ayırt edilebilir desenler için geçerlidir. Gerçek konuşma, hareketli kamera veya bilinmeyen bir kaynağı reddetme başarısını göstermez.

## Arayüz

- `ham(seed)` 27 × 9 × 56 float32 verir. Öğrenme için önce `akis` ile yazılır ve okunur.
- `akis(ham, bits=4, flags=3)` aynı biçimde geri açılmış özellikleri ve son dosyanın baytlarını verir. Bayrak 1 yalnız görüntü, 2 yalnız ses, 3 iki duyudur. 27 × 9 bayrak matrisi de geçerlidir. Tam sıfırı temsil edemeyen nicelemeden sonra eksik duyunun alanı bayrağa göre kapatılır.
- `merkezler()` 27 × 56 sabit float32 prototip döndürür. Bunlar da ayrı RGB ve PCM örneklerinden çıkarılır, dört bitlik DKA1 dosyasından geri açılır. Görsel ve işitsel örüntüler görev hedeflerinden bağımsız seçilmiştir.
- `yon(x, merkez=None)` girdinin son boyutundaki 56 özellik için her mevcut duyunun ortalama kare uzaklığını hesaplar ve toplamı en küçük merkezin indisini döndürür. Yuva numarası, zaman damgası ve bölge etiketi bu karara girmez. Dışarıdan 27 × 56 prototip verildiğinde varsayılan sözlük kullanılmaz. İki duyu da boşsa hata verir. Eşit uzaklıkta ilk merkez seçilir.

## Bellek hesabı

Tek `RelativeRing` 126 yuva kullanır. Olaylar zaman sırasıyla 108, 108 ve 27 adetlik üç grupta yazılır. Her grubun sonunda geçici dosya tekrar okunur, CRC ve bayt eşliği denetlenir. Öğrenme girdisi o anda geri açılmış yeni satırlardan toplanır. Son dosyada 117–242 zaman adımlarına ait 126 olay kalır. Önceki 117 satırın tamamı bu dosyadan geri alınamaz. Geçici dosya otomatik silinir.

| Özellik başına bit | Olay başına bayt | 64 bayt başlıkla dosya |
|---:|---:|---:|
| 2 | 18 | 2.332 |
| 4 | 32 | 4.096 |
| 8 | 60 | 7.624 |

27 prototipin dört bitlik salt özellik yükü 756 bayt, açılmış float32 karşılığı 6.048 bayttır. Döndürülen 243 × 56 float32 akışın bellekteki boyutu 54.432 bayttır. Bunlar, işlem sırasındaki geçici diziler ve ağ ağırlıkları tabloya dahil değildir.

## Geliştirme denetimi

Yalnız 177000–177003 tohumları kullanıldı. Her sütunda toplam 972 olay vardır. Karma bayrakta bölge ve olay sırasına göre 1, 2 ve 3 dönüşümlü seçildi.

| Bit | Yalnız görüntü | Yalnız ses | İki duyu | Karma bayrak |
|---:|---:|---:|---:|---:|
| 2 | 971 | 972 | 972 | 971 |
| 4 | 972 | 972 | 972 | 972 |
| 8 | 972 | 972 | 972 | 972 |

Geri açılmış bütün diziler özgün niceleyiciyle ayrı hesaplanan bayrak maskeli değerlerle eşleşti. Dört bitlik çift duyuda özelliklerin kök ortalama kare hatası 0,03776 oldu. Her merkezde prototip çıkarılıp birim uzunluğa getirilen dokuz vektörün matris rütbesi 9’du. Aynı merkez içinde iki farklı artık vektörün en büyük kosinüs benzerliği 0,529’du. Geliştirme CPU’sunda dünya başına ortanca üretim yaklaşık 254 ms, dört bitlik üç aşamalı yazıp açma yaklaşık 9 ms sürdü. Süre, donanıma ve geçici dosya sistemine bağlıdır.

Aşağıdaki denetim `src` içinde çalışır. Beklenen bölge yalnız değerlendirmede kullanılır.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B - <<'PY'
import time
import numpy as np
import duyu
import bellek

c = duyu.merkezler()
hedef = np.broadcast_to(np.arange(27)[:, None], (27, 9))
say = np.zeros((3, 4), int)
sure, kos, hata, rutbe = [], [], [], []
for seed in range(177000, 177004):
    t = time.perf_counter()
    h = duyu.ham(seed)
    sure.append([time.perf_counter() - t])
    for i, b in enumerate((2, 4, 8)):
        for j, f in enumerate((1, 2, 3, 1 + np.arange(243).reshape(27, 9) % 3)):
            t = time.perf_counter()
            x, raw = duyu.akis(h, b, f)
            dt = time.perf_counter() - t
            r = bellek.RelativeRing.load(raw)
            assert r.dump() == raw and r.total == 243 and r.cap == 126
            assert np.array_equal(r.rows()[0], np.arange(117, 243))
            ref = bellek.dequant(bellek.quant(h, b), b)
            m = np.broadcast_to(f, hedef.shape)
            ref[m == 1, 24:] = 0
            ref[m == 2, :24] = 0
            assert np.array_equal(x, ref)
            say[i, j] += np.sum(duyu.yon(x, c) == hedef)
            if (i, j) == (1, 2):
                sure[-1].append(dt)
                e = x - c[:, None]
                e /= np.linalg.norm(e, axis=-1, keepdims=True)
                kos.append((e @ e.transpose(0, 2, 1) - np.eye(9)).max())
                rutbe.extend(np.linalg.matrix_rank(e))
                hata.append(np.mean((h - x)**2))
print(say)
print(np.median(sure, axis=0), max(kos), min(rutbe), np.sqrt(np.mean(hata)))
PY
```
