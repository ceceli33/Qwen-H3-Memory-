# QHM 115 · Dolu bellek yuvası el değiştirdiğinde

126 yuva önce A’ya, sonra B’ye, sonra yeniden A’ya verildi. **İlk A’nın gecikmiş 378 işlemi yeni A’da reddedildi.** Yalnızca yerleşim nesli karşılaştırmasını kaldırınca 378 işlem de yeni kaydın işaretini bozdu. Bu, aynı durumu özellikle yeniden kuran bir sınır testidir. Canlı bir ağda böyle bir hatanın sıklığını ölçmez.

## Tekrar

Bu dizinden Python 3.12 ve NumPy 2.3.5 ile çalıştırın. Kardeş dizindeki özgün Bağlarca `../paket/bellek.py` dosyası ve `../paket/denetle.py` kullanılır. Kaynak ve lisans bilgileri `../paket/README.md` ve `../paket/LICENSE.md` içindedir.

```sh
OPENBLAS_NUM_THREADS=1 python3 -B yuva.py > tekrar.json
cmp sonuc.json tekrar.json
```

## Deney

115700–115825 tohumlarından üretilen sentetik RGB ve PCM, özgün `extract` ve `RelativeRing.put` yoluyla 4 bitlik DKA1 v2 halkasına yazıldı. A ilk ve son turda aynı duyusal kodu, zamanı, sahibi, sürümü ve olay numaralarını aldı. B’de özelliklerin işareti çevrildi. Her yerleşimde eski yedek temizlendi. İki geçerli yazımla aynı işaret, yedek ve sürüm yeniden oluşturuldu. Üç istek bekletildi.

| İlk A’dan geciken işlem | B’de sahip denetimiyle ret | Yeni A’da nesil denetimiyle ret | Nesil denetimsiz yeni A’da yanlış yazım |
|---|---:|---:|---:|
| Geri bildirim | 126 | 126 | 126 |
| Uyku sırasında yazma | 126 | 126 | 126 |
| Yerel geri alma | 126 | 126 | 126 |

- Dört kez baytlara çevrilen durum yeniden açıldığında birebir aynıydı. Son A yeniden açılınca ilk A’nın 126 yanıtı reddedildi, güncel 126 yanıt bağımsız kopyalarda kabul edildi.
- Uyku sırasında yapılmış 126 değişiklik tek tek geri alındı. Diğer 15.750 satır karşılaştırmasında fark çıkmadı. İkinci geri alma, eski uyku, yinelenen yanıt ve yinelenen uyku istekleri reddedildi.
- Her kabul sürümü ilerletir. İşaret değişmese de önceki sürümde kalan 126 yanıt reddedildi. Bunun bir bedeli var. Yeni yanıt önce geldiğinde daha eski 126 bekleyen yanıt da kaybedildi.
- Dört sayaç sınırına doğrudan getirildi. Taşmadan önce işlemler değişiklik yapmadan durdu. Yeni döneme kendiliğinden geçiş sınanmadı.

## Maliyet ve kapsam

DKA1 4.096 bayt. Her yuvada sahip, yerleşim nesli, sürüm, işaret, tek yedek ve iki istek sayacı için 18 bayt tutulur. 126 yuva ile 16 baytlık başlık ve CRC dahil durum **6.380 bayt**. Çağıranda 8 bayt son durum numarası ve her bekleyen işlem için 14 bayt gerekir. İlk 378 isteğin belirteçleri 5.292 bayt tutar. Bunlarla birlikte 11.680 bayt gerekir. Olası ek kuyruklar, yanıt içerikleri, Python nesneleri, çalışma belleği ve ağ ağırlıkları bu sayıya dahil değildir.

Tek yazıcı ve güvenilir çağıran varsayıldı. Eski durumun reddi için çağıranın güncel sıra numarasını ayrı koruması gerekir. Aynı numarayla iki farklı geçmiş, birden çok yazıcı ve tüm durumun birlikte geriye alınması kapsanmadı. CRC kazara bozulmayı saptar. İstekler dışarıdan kimlik doğrulaması taşımıyor. Uyku burada beklemiş bir yazma isteğidir. Adresler önceden belirlenmiştir. Duyusal eşleşmenin doğruluğu, öğrenilen kapı ve sinir ağı ağırlıklarının geri alınması bu deneyin dışındadır.
