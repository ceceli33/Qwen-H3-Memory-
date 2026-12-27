# Mimari ve denklemler

## Sorun
TEST011'de HEMEN 384 hücreyle iyi öğrendi, ONAY az hücreyle zayıf kaldı. HEMEN'in kazancının kapasiteden mi, erken erişimden mi, yoksa geçmişi yeniden işlemekten mi geldiği ayrılmamıştı. Dedektör de ya gürültüde açık kalıyor ya değişimi kaçırıyordu.

## Değerlendirilen iki seçenek
1. **Bağlam ağacı**: olay anahtarı bölgelere ayrılır, her bölge kendi yanıtını tutar. Bölme ayrık olduğundan doğum anında karar özdeşliği ve geri takma ayrı kurallar ister.
2. **Kanıtıyla yaşayan hücre** (uygulanan): TEST011'in belirsizlikle öğrenen ağı korunur; doğum, olgunlaşma, eleme, geri takma aynı Bayes büyüklüğünden türetilir.

İkincisi seçildi: dört sorunun ortak dili "bu hücre olmasaydı yaşadıklarım ne kadar olası olurdu" sorusudur ve bu modelde kapalı biçimde hesaplanır.

## Donmuş kısım
Qwen çağrılmaz. TEST005 C ağı ve TEST009 KAPI O2 ağı değişmez. Her karar için `m` (donmuş karar farkı), `z ∈ R^192` ve olay anahtarı `x ∈ R^24` okunur.

## Örüntü ağı
`v = m + z·w_s + Σ_k w_k exp(−4 (2 − x·c_k))`. Üç kararın ardından tek sonuç `y ∈ {−1, +1}` gelir. Tur satırı `X = 0,3 Σ_j e_j F_j`, artık `h = y − 0,3 Σ_j e_j m_j`. Devre 16 yaşamdır:

```
S = X P Xᵀ + 0,9 I      K = P Xᵀ S⁻¹
w ← w + K (h − X w)     P ← P − K X P
```

Başlangıç `P`: sabit bağ 0,5, hücre 1,0.

## A. Doğum, olgunlaşma, eleme (`Gelisen`)
**Aday üretimi.** Yaşanmış olaylardan 256'lık havuz. Hücre eklenseydi bütün geçmişe vereceği log kanıt `½ b²/d − ½ log(d p₀)`; en iyisi seçilir, kalanlar koşullanır. Her 6 devrede en çok 32 hücre, kanıtı artıda olan kadar.

**Doğum.** Ağırlık sıfırdır, hiçbir karar değişmez. Hemen ardından yalnız yeni blok bütün geçmişle öğrenir. Blok ayrışması eski ağın kanıtını ikinci kez saymaz; sonuç, ağı baştan o hücrelerle kurmakla aynıdır (sınanır, fark < 1e-8).

**Kanıt.** `L_k = ½ w_k²/P_kk + ½ log(P_kk/p₀)`. Doğrusal Gauss modelinde hücreli ve hücresiz ağın bütün geçmişe verdiği log olasılık farkının kendisidir. İkinci terim denenmiş hücrenin ödediği bedeldir.

**Olgunlaşma.** Korunma üç biçimde sınanır: yok; doğumdan 7 devre (YAS); hücrenin doğumdan sonra karara gerçekten girdiği turların toplam etkinliği 1,5'e ulaşana dek (KULLANIM). Hiç etkinleşmeyen hücre 48 devrede korumasını yitirir.

**Eleme.** Olgun ve `L_k < 0,4` olan hücreler arşive gider: `A = P_RS P_SS⁻¹`, `w_R ← w_R − A w_S`, `P_RR ← P_RR − A P_SR`. Bu, o hücreler hiç olmasaydı öğrenilecek ağdır. Geri takma tersidir ve aradaki öğrenmeyi silmez.

## B. Rekabet (`Yasayan`)
256 hücreli ağ, bakım devrelerinde 32'ye (ikincil 16) iner. KANIT en düşük `L_k`, KUCUK en küçük |w_k|, RASTGELE rastgele seçer. Fayda puanı iki bağımsız yolla denetlenir: 12 rastgele grubun çıkarma kaybıyla sıra bağıntısı; stok eşli yaşam çiftlerinin rastgele yarısında susturmanın gerçek toplu sonuç farkı.

## C. Güven dedektörü (`Guven`)
Ağın öngörüsü `u = 0,3 Σ e_j v_j`, sonuçtaki payı c: `y ≈ c·u`. Gürültü payı küçültür ama sıfırlamaz (0,60'ta 1/3, 0,55'te 1/6). Kural değişince doğru ve yanlış bağlamlar birbirini götürür, pay yok olur.

- Yavaş izleme: c, sürüklenen tek boyutlu Bayes tahminiyle güncellenir, [1/3, 1] arasında tutulur.
- Hızlı izleme: `S ← max(0, S + Σ[(y − c u)² − y²]/1,8)`; `S > 4` ise alarm.
- Kapı 8 devre açılır, `P` ön değerin 0,25'i kadar genişler.
- Güvenli geri dönüş: açılırken eski ağ saklanır; kapanışta yeni ağın yön puanı `Σu·y/√Σu²` eskisini geçmediyse öğrenilen geri alınır.

Tasarım sınırı: payı 1/3'ten küçük gürültü değişimden ayırt edilemez. 0,55/0,45 bu sınırın dışındadır.

Basit rakip ODUL: son 8 devrenin ortalama sonucu sıfırın altındaysa aç.

## D. Uyku (`Uyuyan`)
Uyanıkken kalıcı ağ değişmez; geçici ağ öğrenir ve davranır. Her 8 devrede uyku: çevreden yeni sonuç gelmez, bankadaki devreler yeniden işlenir, seçilenler kalıcıya yazılır, geçici silinir.

SECILMIS her devre için, kalıcı ağ ve bankadaki **diğer** devrelerin öngörüsünü kurar: `ℓ_i = (u_i·y_i − ½ u_i·u_i)/0,9`. `ℓ_i < −3` ise devre kuşkulu bekler (en çok 16). Yeni devrelerin yarısı üç uyku üst üste kuşkuluysa bu artık yeni kuraldır, hepsi yazılır. Değişim etiketi kullanılmaz.

Kalıcı bilgi: w, P, hücre merkezleri; ayrıca donmuş ağ ve ölçekleme. Yeni süreçte yalnız bunlarla ölçülür. Özel dosyalarda P saklanmaz: davranış yeniden kurulabilir, eğitime devam edilemez.
