# QHM TEST013 · Mimari

[Sonuç raporu](SONUC.md) resmî REV2 ölçümlerini ve ek kapı denetimini ayırır. Bu sayfadaki geliştirme örnekleri ilk tasarıma aittir.

Tek öğrenci, dört parça. Hepsi yalnız karar anındaki donmuş işaretleri (m, z, x), kendi eylemini (e) ve 16 yaşamın tek toplu sonucunu (y) görür.

## Örgü (temel)
`v = m + z·w_s + Σ_k w_k exp(−a_k(1−x₁₆·c_k) − b_k(1−x₈·c_k))`. Öğrenme kesin Bayes güncellemesidir (w, P); üç kararın toplamı tek sonuca bağlanır: `y ≈ 0,3 Σ_j e_j v_j + gürültü`. Yeni olan, her hücrenin kendi alanını (a_k, b_k) taşımasıdır; TEST012'de hepsi 4/4 idi.

## Önce başarısızlık: TEST012 düzeneği neden eskiye dönüyor?
Prova öğrencisi 431_B, zamanlama 0. Gürültü 5. devrede başladı, kural 10. devrede değişti. Sayılar yeni kuraldaki doğruluktur (dış denetim).

|Devre|TEST012 düzeneği (GÜVEN)|
|---:|---|
|9|gürültü yüzünden alarm; eski ağ yedeğe alınır, öğrenme açılır (%52)|
|10–18|yeni kural gerçekten öğreniliyor: %55 → %64,6|
|19|yeniden çalan alarm açık süreyi uzatmıştı; pencere kapanıyor|
|20|birikimli puan eski ağı önde gösterir, eski ağ geri yüklenir: **%52,0**|
|26|ikinci alarm; öğrenme sıfırdan başlar, 320. turda %52,4|

Yani yeni bilgi öğrenilmişti, silindi. Sebep karşılaştırma ölçüsüdür: yeni ağın acemilik dönemi de puana yazılır, son devrelerde daha iyi olması bunu kapatmaya yetmez. Geri alma sabit kuralda yararlı, değişen kuralda zararlıdır; rapor iki sayıyı ayrı verir.

## A · Yön kapısı ve tanık ağ
**Kapı.** Eski ağı silmeden kararını bağlama göre çarpar: `γ(x) = g₀ + g·x₁₆`.
- Dört açıklama yan yana yaşar. H0: kural aynı, sonuç gürültülü (tek pay c, 0,05–1,5). H1–H3: yön bağlama göre değişmiş, üç ön genişlik.
- Her devrede önce `L_i = log p(y | açıklama i)` hesaplanır, sonra her açıklama kesin Bayes ile öğrenir. `π ← (1−α)·norm(π·e^L) + α/4`, α = 0,1.
- Karar `v·[π₀c + Σπ_i γ_i(x)]`. Belirsizken karar ortadadır (erteleme); kesin geri alma yoktur, yeni kanıt hükmü değiştirir.
- Her tanınan bağlamın kendi kapısı vardır (en çok 4). Hiç yaşanmamış bağlamda kapı susar.
- Ağırlıklar yön düzeltilmiş satırla öğrenmeyi sürdürür.

**Tanık ağ.** Doğrusal kapının ifade edemediği değişim içindir.
- Kuşku: `S± ← max(0, S± + log p(y | bilgi yok) − log p(y | pay ±1/3))`. İkisi birden 1,5'i aşarsa eski bilgi hiçbir yönde işe yaramıyordur.
- O bağlamdaki eski yaşantının ağırlığı 0,03'e indirilmiş bir kopya yanda öğrenmeye başlar. **Karar vermez.**
- `T ← max(0, T + log p_tanık(y) − log p_asıl(y))`. T > 5 olursa indirim asıl ağa uygulanır; 32 devrede olmazsa tanık silinir.
- İndirim kesindir: ağ, o turlar baştan bu ağırlıkla öğrenilseydi oluşacak ağa eşittir. Başka bağlamın yaşantısı tam ağırlıkta kalır.

*Ne zaman susar:* değişim yokken π₀ baskındır, tanık doğmaz. *Kaldırılınca:* KAPI_TANIKSIZ (tanık), A_KAPALI (ikisi).
*Yanlışlanma:* kapı, gürültü önce akışında üç basit rakipten birini +2 geçemezse veya sabit gürültüde GÜVEN'den 1 puandan çok kaybederse. Tanık, `capraz` akışında KAPI_TANIKSIZ'dan iyi değilse veya geçici terslenmede eski bilgiyi silerse.

**Denenen ikinci mekanizma: ANAHTAR.** Alarmda eski ağ dondurulur, yeni ağ öğrenir; ikisi sabit paylaşımlı olasılıkla karıştırılır, en çok 24 devre. Geri alma hatasını azalttı ama kapıdan geride kaldı (geliştirmede 54,3'e 55–57; temiz değişimde 65'e 70). Karar yetkisi verildiğinde acemilik bedeli yine ödeniyordu. Kapı seçildi. Bu mekanizmanın öğrettiği, tanığa karar yetkisi vermemektir.

## B · Kanıtla, geri alınabilir bağlantı değişimi
Uyku her 8 devrede bir. En çok 32 hücrelik değişim.
1. **Yer aç.** Aday sayısı kadar yer gerekirse bütün geçmişe katkısı en küçük hücreler. Ölçü `½w²/P + ½ log(P/P₀)`; blok blok, kalanlar yeniden hesaplanarak.
2. **Öner.** yaşanmış olaylardan 384 aday, 12 alan türü. Aday puanı, hücre eklenseydi bütün geçmişin kaç log birim daha olası olacağıdır, bedeli düşülmüş. Tek tük hata bu bedeli ödeyemez, yinelenen hata öder.
3. **Sına.** önerilmiş ağ ile eski ağ, öneride kullanılmamış en az 4 yeni devreyi görmeden önce öngörür. Yeni ağ geride kalırsa eski ağ döner; aradaki öğrenme ona da işlenmiştir.

Yeni hücre eğitilmeden önce hiçbir kararı değiştirmez. Uzun süre sessiz kalan nadir bağlantı, kanıtı geçmişte durduğu için korunur.
*Kaldırılınca:* DEGISIMSIZ. *Yanlışlanma:* RAST_ESIT, KUCUK veya DEGISIMSIZ'e +2 yoksa. TUR_ESIT kazancın türden mi yerden mi geldiğini ayırır. DOGRULAMASIZ üçüncü adımın değerini ölçer; geliştirmede bu adımın katkısı sıfıra yakındı, güvenlik için bırakıldı ve raporda böyle yazılır.

## C · Geriye bakarak kalıcılaştırma
Uykuda çevreden bilgi gelmez. Bekleyen devrelerin `kural aynı / yön değişmiş` olasılığı, o devreden **sonra** yaşananlarla ileri-geri süzülür.
- p < 0,5: olduğu gibi yaz. 0,5–0,9: beklet (o bağlam yeniden yaşandıkça en çok 3 uyku). p > 0,9: dönem sonunda öğrenilmiş kapıyla yön düzelterek yaz; geçici terslenme bilgi olur, ağırlığı bozmaz.
- Kapının kendisi ancak en az 8 devre kesintisiz kanıt ve bu sürenin ikinci yarısı tek başına yeterliyse kalıcı olur.
- Bir devre bir kez yazılır.

*Kaldırılınca:* C_KAPALI, KAPI_DOGRUDAN. *Yanlışlanma:* geçici terslenmede ODUL veya SECILMIS'i +2 geçemezse birincil soru olumsuzdur. Geliştirmede basit ödül kuralı zaten tavana yarım puan yakındı, bu hedefin tutması beklenmiyor.

## Tasarımın en zayıf noktası
Kapı doğrusaldır. İki ipucunun **farklı** olduğu bağlamlarda yönün dönmesi (`capraz`) onun ifade edemediği en basit değişimdir. Bu akış tasarımı çürütmek için eklendi ve çürüttü: tanıksız kapı GÜVEN'in yaklaşık 15 puan gerisinde kaldı. Tanık ağ bunun üzerine tasarlandı. Aynı değişim gürültü içinde gelince (`capraz_60`) zayıflık sürüyor.

## Maliyet
Kalıcı ve geçici ağ, değişim sınanırken yedek ağ, kuşku sürerken tanık ağ. Hepsi rapordaki CPU ve bellek satırlarına dahildir.
