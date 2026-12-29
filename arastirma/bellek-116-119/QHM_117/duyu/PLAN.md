# QHM 117 · Bağlarca ve geçici yan ağ

## Önden belirlenen sınama

4. oturumda pilot 117490–509, 8. oturumda A 117510–539 ve B 117540–569 kullanılır. İlk ağı her çağrıda aynı 117450–479 dünyalarının eski bölümüyle eğit. 117480–489 yalnız geliştirme için ayrılmıştır. Çalışma kökünden `python3 -B q117/duyu/deney.py 4` veya son argüman olarak `8` kullanılır. Python 3, NumPy ve yerel Bağlarca kaynak kodu yeterlidir. Çıktı tek JSON nesnesidir.

Önce 16 eski olay öğrenilir. Ayrı bir bölümde 16 yeni olay vardır. Ek kapasite sınamasında eskilerin sayısı 24 olur. Her olay sentetik 320 × 400 RGB ve 8.000 PCM16 ölçümünden üretilir. Görüntüde yatay parlaklık farkı, seste alçak ve yüksek frekansların güç farkı bir işaret hakkında kısmi ipucu verir. Yeni görevde yön tersine döner. Her iki bölüm ayrı DKA1 v2 dosya yazımıyla kodlanır, 4 bitlik izler dosyadan çözülür ve dosya silinir. Ağ yalnız 56 özelliği görür.

Ana ağ 56 → 32 → 1. Başta tüm ağırlıklar görünür eylem sonuçlarıyla eğitilir. Sonra kodlayıcı sabitlenir. Eski olayların okunması için son katman küçük cezalı en küçük kareler çözümüyle güncellenir. Eski 32 boyutlu etkinliklerin gerdiği uzaya dik izdüşüm matrisi hazırlanır. Bu toplu istatistik eski olaylardan bilgi taşır ve maliyete dahildir. Yeni öğrenme sırasında eski örnek, hedef ve tahminlere erişim yoktur.

Yeni olayların 4/16’sında ilk sonuç yanlıştır. Geçici 56 → 4 → 1 ağ ilk raporları 24 gradyan adımında öğrenir. Her altı adımda 16 raporun 15’inden azıyla uyuşuyorsa dört gizli birim eklenir, üst sınır 16’dır. Bu genişleme ölçütü programlanmıştır. Önceki birimler güncellenmeye devam eder. Ağların parametreleri gerçekten öğrenilir. Sonuçlar ikili işaretlidir. Eylem ile sonucu çarpmak görünen yanıtı verir ve güvenilir tanıkta hedefi tam olarak belirler.

Uyku sırasında yan ağ ve gecikmiş tanık ana karara karşı birleştiğinde aktarım yapılır. Yan ağın yumuşak çıktısı yeni olaylarda ana çıkışın hedefidir. Diğer yeni olaylarda ana çıkış korunmaya çalışılır. Aktarım eski etkinliklere dik yönde yapılır. Kapı ve izdüşüm kuralları programlanmıştır. Gecikmiş tanığın doğruluğu ağa söylenmez. Tanık yoksa yazım durur. Yanıltıcı tanık ilk hatayı aynen tekrarlar.

Aynı 24 adımda sabit 4 ve 16 gizli birimle karşılaştır. Ek olarak aynı sayıda öneri ve aynı boyutlu matris çözümüyle basit kontrol kur. Bu kontrol tanıkla çelişenler arasından ana çıkışı sıfıra en yakın olanları seçer ve doğrudan tanığın işaretini kullanır. Öneri sayısını eşlemek için yan ağ aynı maliyetle bir kez çalıştırılır. Basit kontrol onun yalnız sayısını alır. Yan ağ ayrı çalıştırılmadığında bu kuralın daha ucuz olabileceği unutulmamalıdır. İzdüşümsüz kolda aynı yan ağ ve aynı önerilerle eski bilgi kaybı sınanır.

Son okuma, yalnız ana ağın float32 katsayılarından geri açılmış kopyayla yapılır. Değerlendirici aynı duyusal ipuçlarını o anda ilk kez yeniden verir. Geçici ağ, matris ve gözlem tamponları bu okumaya katılmaz. İlk doğru eski kararların kaybını, yanlışlardan düzeleni, yeni doğru sayısını, yazılan önerilerin doğru ve yanlışlarını ayrı say. Her grupta güvenilir tanıkla eski bozulması sıfır, yeni doğru sayısı başlangıçtan büyük ve aynı bütçeli basit yöntemden yüksekse ek yarar sayılır. A ve B ayrı değerlendirilir. Bunlar mühendislik ölçütleridir. Gerçek dünyada açık uçlu tanıma veya istatistiksel anlamlılık göstermez.

Kaynak `ceceli33/Ba-larca`, commit `8a01d3631db1eb71b6342ba522337463574c8ac9`, `kayitlar/0001-0100/BAG-0001/bellek.py` ve depo kökündeki `LICENSE.md` QHM 116’dan aynen alınmıştır.

Ek kontrol `tum_tanik` güvenilir tanığın ana ağla çelişen tüm önerilerini doğrudan aktarır. Bu kolda öneri sayısı serbesttir. `yan_dogru` ilk raporlarla eğitilen geçici ağın yeni olaylardaki doğru sayısı, `yan_rapor_uyumu` aynı ağın ilk rapora uyma sayısıdır. `yazim` ana çıkışı değiştirmesi istenen olay sayısıdır. Ortak ağırlık değişimi diğer yeni olayları da etkileyebilir. `birim_adim` her gradyan adımında etkin geçici gizli birim sayılarının toplamıdır ve süre değildir.

Kalıcı ana ağın 1.857 float32 katsayısı 7.428 bayttır. Geçici yan ağ kendi başına 932–3.716 bayt, koruma matrisi 4.096 bayt, DKA1 dosyası 4.096 bayt tutar. Bunlar bileşen boyutlarıdır. Geçici işlemlerin tepe belleği, çözücü çalışma alanı ve Python süreci dahil değildir.

Kilit öncesinde eklenen `ayni_maske` kontrolü, esnek yan ağın seçtiği aynı adreslere aynı izdüşümle tanığın ±1 işaretini doğrudan yazar. `esnek` ile karşılaştırıldığında yalnız hedef büyüklüğü değişir. `denk` ile karşılaştırıldığında hedef ve öneri sayısı aynı kalırken adres seçimi değişebilir. Bu tanı, `ek_yarar` ölçütünü ve oturum kararını etkilemez.
