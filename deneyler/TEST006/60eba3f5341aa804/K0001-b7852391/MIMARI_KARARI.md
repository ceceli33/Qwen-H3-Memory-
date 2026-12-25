# QHM TEST006 mimari ve kural kararı

Bütün seçimler 12 tasarım kökeninin 24 ağında (11, 53, 101, 104, 105, 106, 109, 110, 111, 114, 115, 116; A ve B) yapıldı. Prova ağları (102, 107, 113) seçimlerde kullanılmadı. 431, 719 ve 1013 ağlarında yeni çevre hiç denenmedi. Aşağıdaki sayılar tasarım sayılarıdır; gerçek sonuç değildir.

## Yeni çevre

Donmuş tasarım ağları iki zeminin dört birleşiminde ayrı ayrı ölçüldü (00, 01, 10, 11). "Zemin değiştiyse kapılar yer değiştirir" kuralı seçildi: donmuş ağ %53-56 verir, tek ipucu ve eski kural tam %50, 1024 turda öğrenilebilir, tam bankayla %80 dolayında kalır. Yani ne tabanda ne tavandadır. Yalnız sıranın sayıldığı kural (01 ve 10) elendi: ilk zemine bakan eski kural onu tek başına çözerdi.

## Ortak taban

| Karar | Görülen | Sonuç |
|---|---|---|
| Eski kaydın hedefi yazılı sonuç | O 6 ara %78'den %64-68'e düştü | öğrencinin kendi eski karar farkı seçildi |
| Hedef kendi karar farkı | O 6 ara %80-83, N kazancı azalmadı | seçildi |
| Bağlama ağırlığı 4 / 8 | TEST001 en düşük 58-63 / 64 (12 ağ) | 8 |
| Bütün ağ hızı 0,001 / 0,002 | N'de %76 / %79; TEST004 korunması zayıfladı | 0,0015 |

## I. Anı seçimi

12 ağda, 64 tur kapasite, 6 ara: R %66, M0 %75, FIFO %77, M %79, P %82; 1024 turluk banka %81; bankasız tek sunum %80. Rezervuar az sayıda gürültülü kaydı 100 kereden çok sunduğu için geride kaldı.

M'nin denenen biçimleri:

1. Faydayı gelecekteki tahmin hatasının azalması olarak ölçmek (türev uyumu): seçici büyük hatalı kayıtları tuttu, %61-66. Gürültülü sonuç da büyük hata verdiği için bu ölçü yanıltıcıydı. Elendi.
2. Aynı uyumu yalnız yön olarak ölçmek: %61-65. Elendi.
3. Faydayı sonraki turların eylem-sonuç kanıtıyla ölçmek: %66-75. Tek başına kayıtları eskitmedi.
4. 3 + taze hata ile banka hatası arasındaki farktan öğrenilen unutma basıncı: %76-80. **Seçildi.**

Sabit kural P'nin denenen eşleri: en büyük hatayı tutmak %60, en küçük hatayı tutmak %68, en çok sunulmuşu çıkarmak %75, bağlam dengeli FIFO %73, `sunum/15 + 0,5·|hata|` %80-82 (seçildi), hata katsayısı 1 ve 2 ile %78 ve %71.

P tasarımda M'den iyi çıktı. M'nin ölçütü geçmesi beklenmiyordu; en güçlü sabit kural bilerek rakip bırakıldı.

## II. Bağlantı

Sorun: 194 sayılık yol C kopyasında N'yi zayıf öğreniyor (%65-67). Dört ek birim %74-75, sekiz ve on altı birim %73-76, bütün ağ %76-77 verdi. Dört birim yeterli görüldü. Daha basit seçenek, sabit küçük ağda daha uzun bankaydı: %67, yetmedi.

- Tetik: 128-256 turluk ortalama hata ve ilerleme koşulu ile birikimli fazlalık karşılaştırıldı. 0,9 üstündeki fazlalık 1,5'i aşınca açma: N'de 24/24 ağ, ilk açılma ortanca 160. tur; değişmeyen O'da 3/24 gereksiz. **Seçildi.**
- Yeni birimin girişini geri gelen hatanın ana yönüne kurmak %70, küçük rastgele giriş %69: fark yok, basit olan seçildi.
- G tasarımda baştan açık eşten geriydi; geç açılmanın bedeli vardır. Zamanlamanın ek değeri bu yüzden ayrı hükümdür.
- Yeni birim gerçekten ayrılan ağırlıktır; önceden ayrılmış maske değildir. Eşik elle konmuştur.

## III. Uyum

Aynı 160 yerlik bellekte: eski tekrar kapalı O 6 ara %57, rastgele tek banka %65, öğrenen tek banka %58, sabit pay %82. Öğrenen seçici eski kayıtları koruması gerektiğini kendiliğinden bulmadı: unutma basıncı çok sunulan eski kayıtları çıkardı. Kol yine de koşar; soru tam olarak budur.

## IV. Qwen

Seçici, boyut ve bütçe aynıdır; yalnız 8 sayılık olay kodu değişir. Kurulumun çalıştığı tasarım ağlarında denendi, hiçbir ayar Q sonucuna göre seçilmedi.

## Hesap

Ortak önekleri bir kez hesaplayan ileri/geri geçiş kullanılır; TEST005'in hesabıyla farkı float32 yuvarlaması düzeyindedir ve sınanır. Eski işlemci benzetiminde bütün ağ öğrenmesini yaklaşık dörtte bir hızlandırdı.

Tek koşular oynaktır: yuvarlama düzeyindeki bir değişiklik, tek bir ağın 6 ara sonucunu 10 puandan fazla değiştirebildi. Hükümler bu yüzden eşlenmiş ortalamaya ve köken tutarlılığına bakar.
