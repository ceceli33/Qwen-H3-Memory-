# QHM 120 · Dosyalarımı kaybettim, nereden devam ederim?

Bu sayfa sizi **240. adımda kaydedilen ağa** geri götürür. Kodu, ölçümleri ve ağın 20 ara kaydını içeren deney paketi yeniden oluşturulur. Elinizde eski bir dosya bulunması gerekmez.

## Telefon veya tablet

1. [Kurtarma defterini Colab’da açın](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/QHM_120_Kurtar.ipynb). Gerekirse Google hesabınızla oturum açın. GPU seçmeniz gerekmez.
2. **Çalışma zamanı → Tümünü çalıştır** seçin. Defter sabit GitHub sürümünü okur ve gerekirse NumPy’yi geçici çalışma alanına kurar. Drive bağlamaz.
3. Sonuçta **82/82 dosya, 20/20 ağ kaydı, 240 adım ve 57 ek bağlantı** yazdığını kontrol edin. İndirme başlamazsa Colab dosyalar panelinde defterin son çıktısındaki klasörü bulun ve `QHM_120_Deneyler.zip` dosyasını indirin.
4. ZIP’i oturum kapanmadan saklayın. İçindeki `QHM_120/sonuclar/20.q120` son kayıttır. [Nasıl açılır?](arastirma/bellek-120/README.md#kurtarma)

[Defterin kaynak kodu](QHM_120_Kurtar.ipynb) · [Rapor](arastirma/bellek-120/QHM_120_Rapor.pdf)

## Bilgisayar veya çevrimdışı yedek

[Deneyin sabit GitHub sürümünü ZIP olarak indirin](https://github.com/ceceli33/Qwen-H3-Memory-/archive/15ff2f580bde74e02dd69791741ae8f3a9ecf8b3.zip). Bu kaynak ZIP’idir. Açtıktan sonra içindeki `arastirma/bellek-120` klasörüne gidin. [Kurulum kılavuzu](arastirma/bellek-120/README.md#kurtarma) Python ve NumPy adımlarını gösterir. Uyumlu ortam zaten kuruluysa tek komut yeterlidir.

~~~sh
python3 -B kurtar.py
~~~

Çıktı klasörü `kurtarilan`. Mevcut dosyalar değiştirilmez. ZIP içindeki 82 dosyanın her biri, her ara kayıt ve her adım özgün değerlerle denetlenir. Eşleşmeyen bir ağın üzerine çalışmaya devam etmeyin. Çözüm için [ortam koşullarına](arastirma/bellek-120/README.md#kurtarma) bakın.

## Neler geri gelir?

| Kapsam | Durum |
|---|---|
| QHM 120’nin kodu, planı, ölçümleri, 20 ara kaydı ve son ağı | Kaynak sürümünden 82 dosyanın tamamı yeniden kurulabilir. |
| QHM 120 sonuç raporu | [PDF doğrudan açılır](arastirma/bellek-120/QHM_120_Rapor.pdf). |
| QHM 116–119 ve ayrı 117 Bağlarca 3B deneyi | [Kendi geri üretim komutları](arastirma/bellek-116-119/README.md) var. |
| Daha eski çalışmalar | [111–115 kaynak koşulları](arastirma/bellek-111-115/README.md) ve [önceki bölüm](BOLUM_1.md) ayrı açıklanır. Bazı tekrarlar yerel başlangıç dosyaları gerektirir. |
| Kişisel dosyalar, özel ağırlıklar, diğer projeler ve sonradan yaptığınız değişiklikler | Bu paket kapsamına girmez. |

**Gizlilik.** Deneyin açık yapay verileri ve üretim kodu sayesinde herkes aynı sentetik ağı yeniden oluşturabilir. GitHub’a hazır öğrenme kayıtları, kişisel bağlantılar, hesap anahtarları veya özel depolama içerikleri eklenmez. Yeni kişisel verilerle eğittiğiniz ağları açık depoya yüklemeyin.

**Bağımsız yedek.** GitHub’a erişimi de kaybetme ihtimaline karşı kaynak ZIP’ini ve geri kurulan deney paketini iki ayrı yerde saklayın. Gelecekte aynı çalışmaya dönerken [bu sabit sürümü](https://github.com/ceceli33/Qwen-H3-Memory-/tree/15ff2f580bde74e02dd69791741ae8f3a9ecf8b3/arastirma/bellek-120) kullanabilirsiniz.
