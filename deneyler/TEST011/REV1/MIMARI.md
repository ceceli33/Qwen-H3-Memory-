# Mimari ve denklemler

## Seçim
İki çözüm karşılaştırıldı:

1. **Çok zaman ölçekli delta kuralı** (TEST010 ailesi): her bağ sabit adımla öğrenir, yanında sönen iz taşır.
2. **Belirsizliğiyle öğrenen örüntü ağı** (uygulanan): her bağ değerinin yanında ne kadar bildiğini taşır. Bağ büyütme, susturma, geri takma ve değişim kanıtı aynı büyüklükten türetilir.

İkincisi seçildi, çünkü dört sorunun dördü de "bu bağ hakkında elimdeki kanıt ne kadar?" sorusudur. Delta kuralı bunu tutmaz. En güçlü basit rakipler: TEST010 ACIK ve IZ, aynı ağın büyümeyen hali, rastgele büyüme, baştan sabit kapasite, en küçük |ağırlık| budaması, hata sıklığı dedektörü.

## Donmuş kısım
Qwen çağrılmaz. TEST005 C ağı (ILK, budama, aktarım, dedektör) ve TEST009 KAPI O2 ağı (UYUM, SES) değişmez. Her karar için donmuş GRU'dan üç şey okunur:

- `m`: donmuş karar farkı, 0,32·tanh
- `z ∈ R^192`: son durum ve 2., 3., 4. işaretlerdeki durumlar × tanh(m); ayrı eğitim örnekleriyle beyazlatılmış (TEST010 ile sayısal olarak aynı)
- `x ∈ R^24`: olay anahtarı; 4. işaretteki durumun 16, son durumun 8 ana bileşeni, ikisi de birim boyda

## Örüntü ağı
Karar farkı: `v = m + z·w_s + Σ_k w_k · exp(−4 (2 − x·c_k))`. İlk 192 bağ sabit yapıdır, örüntü hücreleri `c_k` öğrencinin kendi yaşadığı olaylardır.

Üç kararın ardından tek sonuç `y ∈ {−1, +1}` gelir. Seçilen yönler `e_j` ile tur satırı `X = 0,3 Σ_j e_j F_j`, artık `h = y − 0,3 Σ_j e_j m_j`. Devre 16 yaşamdır:

```
S = X P Xᵀ + 0,9 I      K = P Xᵀ S⁻¹
w ← w + K (h − X w)     P ← P − K X P
```

Başlangıç `P`: sabit bağ 0,5, hücre 1,0. Yalnız gerçekten seçilen eylem ve gerçekten gelen toplu sonuç girer. Geri oynatma aynı denklemin geçmiş devrelere toplu uygulanmasıdır; devre devre öğrenmeyle aynı sonucu verdiği sınanır.

## 1. İzden kalıcıya aktarım (ONERI)
`v = m + z·(w + f)`; f hızlı iz, w kalıcı. Yeni devrede önce tahmin:
`E ← 0,9 E + [‖h − Xw‖² − ‖h − X(w+f)‖²] / 1,8`. Sınanan bileşen `Π = Xᵀ(XXᵀ + 0,05 I)⁻¹X`.
E > 0: `t = min(1, E/3)·Πf`, `w += t`, `f −= t` (w + f değişmez). E < 0: `f −= 0,5·min(1, −E/3)·Πf`. Ancak sonra devreden öğrenilir ve değişiklik f'ye yazılır. Aynı olay kendi önerisini doğrulayamaz.

## 2. Dedektör (YON)
Kapı kapalıyken iki öngörü yarışır: (a) kapalı ağın kararı × genel güven ölçeği c, (b) aynı şeye ek olarak yeni devrelerden öğrenen gölge düzeltme. `S ← max(0, S + log p_gölge(y) − log p_a(y))`, S > 3 ise alarm. c her devre güncellenir; bu yüzden yalnız rastgeleliğin artması iki tarafı birlikte küçültür, benzer bağlamlarda tekrarlanan yönlü yanlışlık yalnız gölgeye yarar. S sıfırlanınca gölge silinir. Alarmda kapı 12 veya 48 devre açılır ve bütün kollarda aynı biçimde `P` ön değerin 0,25'i kadar genişler.

## 3. Deneme bağı (ONAY)
1. **Öneri** (yalnız geçmiş): ödüle bakmadan, ağın açıklayamadığı yaşantıyı en çok kapsayan 64 olay (koşullu varyans, pivotlu ayrışma).
2. **Eğitim** (yalnız geçmiş): aday ağ bütün geçmişle geri oynatılarak kurulur.
3. **Doğrulama** (yalnız sonraki yeni devreler): iki ağ her devreyi önce tahmin eder; `L = Σ log p_aday − log p_bugünkü`. Yaşamlar stoklarına göre eşlenip çift içinde yazı tura ile adaylı ya da adaysız politikaya atanır.
4. **Karar**: `L ≥ 2,5 + log(deneme sırası)`, en az 4 devre ve gerçek ödül farkının z puanı > −1 ise kabul. `L ≤ −3` veya 24 devre dolarsa ret, bağlar ve gölge tümüyle silinir. log(deneme sırası) çoklu deneme düzeltmesidir. En çok 6 demet.

## 4. Geri alınabilir budama (ONERI)
Ölçüt `w_k² / P_kk`; her seçimden sonra kalanlar için yeniden hesaplanır. Susturulan küme S, kalan R için `A = P_RS P_SS⁻¹`:

```
w_R ← w_R − A w_S        P_RR ← P_RR − A P_SR
```

Bu, S bağları hiç olmasaydı öğrenilecek ağın kendisidir (sınanır). Arşiv `w_S, P_SS, A`, merkez, kimlik ve sırayı tutar. Geri takma aynı işlemin tersidir; aradaki öğrenmeyi silmez, arada öğrenme yoksa özdeştir. 48'lik grup, 5 yeni devrede budanmamış gölgeyle yarışır (`L ≥ −1`, ödül z > −1); her 8 devrede bir arşiv grubu geri dönüş için yoklanır (`L ≥ 1,5`).

## Dibekgöz'den değerlendirilen yöntemler
Kopya öğrenci (gölge ağ), geri oynatma ve sızıntı denetimi fikirleri uygulandı. Kod veya ağırlık alınmadı, oraya yazılmadı.
