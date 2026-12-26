# TEST010 REV1

## Araştırma planı
Her biri üç köken ve iki dünya içeren üç panel var. Aynı kökenden gelen A ve B bağımsız köken sayılmaz. Kollar aynı başlangıç ağı, olaylar, keşif sayıları ve teslim şanslarını paylaşır. Eylemden sonraki yaşam öyküsü değişebilir. 18 birimde toplam 198 kol koşusu yapılır. O eski, N yeni görevdir. Üç kararın ardından tek bir stok değişimi alınır. Ağ tekil doğru eylemleri, evre kimliğini ve puanları görmez.

- ILK, TEST005 S1/Y1 C ağlarından başlar. O → N → O → N sıralaması ilk öğrenmeyi ölçer.
- UYUM, TEST009 D2 KAPI kolunun O2 sonunda kaydedilmiş ağlarından başlar. Gözlemler korunur, N görevinde zemin işareti artık doğru kararı belirlemez. Bağlamların yarısında hedef değişir.
- SES, aynı TEST009 ağlarında yalnız O göreviyle sürer. İkinci ve dördüncü bölümün teslim olasılıkları 0,80/0,20'den 0,55/0,45'e çekilir. Gürültüde açık kalma ve ek bağlantı sayısı incelenir. Bu panelde N puanları başarı ölçütü değildir.

Takvimler 431 için 96/528/352/160, 719 için 144/640/384/160, 1013 için 192/752/416/160 turdur. Takvim kökenle birlikte değiştiğinden takvim etkisi gruplar arasında ayrı tahmin edilemez. Her kopyada kollar eşlidir. Ölçüm önekleri eğitimden ayrıdır. Her saklı önekten TEST009 N ve O altı ara işaret panelinde kullanılmayan bir devam seçilir. Daha eski testlerle tam bağımsızlık varsayılmaz.

## Yeni ağ
Donmuş GRU kopyasının son 48 bileşenini, 2, 3 ve 4. işaretteki iç durumlarla birleştiriyoruz. Erken durumları donmuş kararın yönü ve gücüyle çarpıyoruz. Ayrı, etiketsiz O ve N eğitim dizileri bütün kollarda aynı sabit merkezleme ve beyazlatma dönüşümünü verir. N türünden örnekler sonuçsuz olarak önceden görülür. Yeni yol 192 öğrenebilir çıkış ağırlığı ve en çok 12 ek çarpım bağlantısı içerir. Sabit dönüşümün, GRU'nun ve mekanizma durumlarının belleği bu sayıya dahil değildir. Karar, donmuş karar farkının ölçeklenmiş hali ile yeni yolun toplamından çıkar. Sadece üç seçimin birlikte getirdiği sonuç ve gecikmeye göre sönen iz kullanılır.

- DONUK hiç güncellemez. ACIK her 16 turda bir günceller.
- SABIT, TEST009'daki çelişki ölçüsünü, 0,85 eşiğini ve 768 tur açık tutma süresini yeni yolda kullanır. UYAR geçmiş kanıtların üstel ortalaması ile sapmasından eşik öğrenir. GEC32 yalnız SABIT açılma kaydını iki devre geciktiren dış kontroldür. Sondaki güncellemelerin bir bölümü düşebilir.
- IZ geçici ağırlıklarını her devrede 0,65 ile söndürür ve son değişimin 0,65'ini ekler. Aynı ağı geçici iz açık ve kapalıyken ayrı okuruz.
- KORU olumlu sonuç sırasındaki etkinlik karesinden bağlantı önemi tahmin eder ve güncellemeyi frenler. KARISIK aynı tür frenleri sabit rastgele sıraya dağıtır. Her biri kendi ham adımının normunu korur. Bu bir önem tahminidir.
- BUYU 96 olası çarpım bağından önceki devrede artık hatayla en çok ilişkili adayı seçer. Sonraki güncellemede aynı yöndeki normalize desteğin 0,15'i aşması halinde ağırlığı sıfır olan yeni bağlantı ekler. RAST aynı ekleme anlarında rastgele aday seçer. Etkin bağlantı sayısı eşittir. Aday taraması ek hesap gerektirir.
- BIRLIKTE dört mekanizmayı birleştirir. Her tekil sonuç ayrıca raporlanır.

## Yorum sınırları
Erken doğruluk dört kontrol noktasında canlı okumanın ortalamasıdır. N1, O2 ve N2 kalıcı okumadır. İlk öğrenme, kalıcı hatırlama, eski görev, gürültü, ölüm, ödül ve adım sayısı birlikte değerlendirilir. Üç kökenli tarama keşif amaçlıdır. Otomatik terfi, anlamlılık hükmü veya yeni mimari keşfi iddiası yoktur. Geliştirme denemelerinden sonra özellik ölçekleme, büyüme ve kontroller düzenlendi. Yerel prova ve Colab aynı tasarımı tekrarlar. Bunları iki bağımsız deney saymayın. TEST009'un kalan 30 aşaması bu deneyde koşulmaz.

