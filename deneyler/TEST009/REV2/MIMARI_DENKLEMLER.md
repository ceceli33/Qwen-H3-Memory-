# QHM TEST009 mimari denklemler ve gerekçeler (REV1)

## Kilitli aday: çelişki kanıtıyla açılan öğrenme (KAPI)

Ağ aynı GRU'dur (9.780 sayı). Değişen, ne zaman öğrenildiğidir.

- a_i = e_i (y_t - o_t) w_i. e: seçilen eylemin yönü. y: üç karardan sonra gelen tek sonuç. o: sonuçların 0,9'luk ortalaması. w: karar ile sonuç arasındaki gecikme izi.
- K_ij = exp(-10 (1 - cos(h_i, h_j))). h: ağın son iç durumu, pencere ortalaması çıkarılmış. Aynı turun kararları arasında K = 0.
- z_i = -sign(m_i) Σ_j K_ij a_j / √(Σ_j K_ij² a_j²)
- Kanıt C = ortalama_i(max(z_i, 0)²), son 8 devrenin 384 kararı.
- C ≥ 0,85: aç. Son yeterli kanıttan 768 tur sonra kapat. Kapanış: hızlı ağırlık ← kalıcı ağırlık, momentler ve sayaçlar ← 0.

Neden ham hata değil: gürültü artınca hata büyür ama benzer durumlardaki sonuçlar kararın tersini tutarlı biçimde desteklemez. Beklenen başarısızlıklar: iç durum bağlamları ayırmıyorsa değişim kaçar; seyrek hatada kanıt birikmez; uzun bilinen dönemde arada bir yanlış alarm olur ve o zaman en az 768 tur HEPSI gibi öğrenilir.

## I. Seçici adım (SEC)

Her devrede, yalnız olumlu sonuç almış kararlar için g = ∂(Σ s_i m_i)/∂θ, s_i rastgele ±1. Duyarlılık Ω ← 0,998 Ω + 0,002 g²/n. Fren f = 1/(1 + 4 Ω/ort(Ω)). Adam'ın ürettiği adım f ile çarpılır; kalıcı ortalama gerçek ağırlıktan hesaplanır. Onaylanmayan karar koruma biriktirmez; başka bağlantılar önem kazanınca eski koruma çözülür. Eşler: fren gradyana (Adam normalleştirmesi etkisini büyük ölçüde siler), aynı adım boyunda tek hız, aynı frenler rastgele bağlantıda, çekirdek hep donuk.

## II. Çift hızlı sinaps (IKI)

Okuma θ = k + f. Yazma f ← (1 - 1/2048) f + Δ_Adam. Tutarlılık s ← 0,99 s + 0,01 sign(Δ). Devir τ = (1/64) kırp(|s|/0,25; 0; 1)² f; k ← k + τ, f ← f - τ. Temiz okuma yalnız k'dir. Ek kalıcı tensör yoktur; ek geçici tensörler k, f ve s'dir (3 x 9.780 sayı). Bu, 0,99 ortalamadan farklıdır: yönü yinelenmeyen değişim devredilmez. Koşulsuz devir ve devirsiz eşleri vardır.

## IV. Yeni çekirdek

**Taslak A, bir kez yazılan mandallar (uygulandı).**
g = σ(W[x] + o A + b); o' = o + (1 - o) g; h' = h + (1 - o) g tanh(V[x] + c); l' = l + r (tanh(V₂[x] + c₂) - l); m = Yd·tanh([h, o, l] K + c_K) + b₀.
44 mandal, 24 sızan iz (hızı içerikten bağımsız), 56 okuma birimi; 9.353 sayı. Durumdan duruma ağırlık matrisi, unutma ve üzerine yazma yoktur. Beklenen başarısızlık: dolan mandal yeni kurala yer bırakmaz; doluluk 1'e yaklaştıkça gradyan söner. Maliyet: adım başına O(44²), GRU'nun üç 48² çarpımından az.

**Taslak B, işaret çeviren durum (uygulanmadı).** h' = h ⊙ (1 - 2σ(W x + b)). XOR'u doğal taşır. Beklenen başarısızlık: aradaki ilgisiz her işaret küçük çevirme hatası ekler; 8 arada hata birikir. Maliyet en düşük.

**Taslak C, bağımsız zaman ölçekleri (uygulanmadı).** l_k' = (1 - r_k) l_k + r_k V[x], sabit r_k, ardından MLP. Beklenen başarısızlık: ilk işaret ile aynı işaretin sonraki gelişi yalnız büyüklükle ayrılır; uzun arada ilk işaret söner. Maliyet düşük, okuma ağı büyür.

A seçildi çünkü ilk gelen işareti araların sayısından bağımsız saklar. Basit rakip: rastgele başlayan, aynı veriyle hazırlanan GRU.
