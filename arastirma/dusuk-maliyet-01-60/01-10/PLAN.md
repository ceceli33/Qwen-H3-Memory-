# QHM • Düşük maliyetli bağlantılar | 10 oturum

28 Aralık 2026. Özel yan kol, ana öğrencilere otomatik aktarım yok. Bu çalışma T40'taki bellek ve TEST016'daki geri bildirim sorunlarını küçük görevlerde ayırır. Eski ağırlıklar, gizli evre ve hedef kimliği öğrenciye verilmez. Kontrol akışı saatsizdir. Bir oturum çıkar çıkmaz bir sonraki başlar. Hipotez reddedilirse bu da geçerli sonuçtur. Eksik dosya, derleme veya doğrulama hatasında zincir durur.

1. Üç depo ve tarih taraması, hedefler ve derleme denetimi.
2. Her olayda güncellenen sayaçlar ile zaman boyunca bitlere paketlenen işaretlerin tam eşitliği.
3. 4–64 girişte eşit iş yüküyle süre ve geçici bellek. Kodlama, okuma ve tüm çiftler dahil.
4. İki seçenekli ortamda sürekli güçlü bağ ve zayıf bağ. Yalnız seçilenin sonucu verilir.
5. Uzun ve kısa kesinti sonrası tam kimlik ve aynı işaretli katsayıyla geri çağırma. İlk 128 ödülü ayrıca ölç.
6. Sürekli ikinci ilişki, dönmeyen eş ve hiçbir çiftin işe yaramadığı gürültü.
7. Kırmızı takım testleri. Seçilmeyen sonuç, ayna, kesinti, alternatif hedefler ve saklı yolu gerçekten kapatma.
8. Ayrı QHM sınaması. Üç eyleme tek sonuç, kısa yanıltma, tersleme, kısmi değişim ve rastgele kontrol.
9. İkinci tohum kümesiyle adayları ve basit rakipleri tekrar et, üçlüyü yeni dünyalarda yinele.
10. Tam öğrenme, seçim ve bakım maliyeti, denetim ve karar. Olumsuz hücreler açıkça saklanır.

## Önceden belirlenen kararlar

- İşlem eşdeğerliği için sıfır fark gerekir. 16, 32 ve 64 girişin her birinde tam blok süre ortancası ve ara durum baytı skaler birer baytlık sayaçlardan küçükse ölçek hipotezini koru. En küçük boyuttaki kaybı da yaz. Kod boyutu, yığın ve model ağırlıkları ara durum baytı değildir. Enerji çıkarımı yapılmaz.
- T40 benzeri görev 4096 adım. C ve üç işaretten 4 tekli, 6 çift. Her dünyada gizli çiftler ve yönler değişebilir. Başlangıç ve dönüş zamanları 1280±100 ve 2816±100, kısa ara 640. İkinci çift varsa kesintisiz. Yavaş değişen gizli yönün etkisi 0,06. Çift etkileri 0,22 ve 0,17. Kör kümeler ayrı ayrı 96 dünya. Seçim öncesinde yalnız iki seçenek görülür. Ödül 0 veya 1. Sonuçlar sentetik. Algı ve stok maliyeti dışarıda. Eski oda veya T28 başarısı iddiası yok.
- İki kümede ayrı ayrı uzun tek ve ikilide en az %75 tam dönüş, dönmeyen tek ve ikilide en çok %10 hatalı dönüş, ikilide en az %75 sürekli ikinci bağ, dönüşte ilk 128 ödülünde aynı güncelleme kurallı uyutmayan eşten ve yoğun rakipten en çok 1 puan kayıp, toplam ortanca CPU süresinde uyutmayan eşin altı birlikte aranır. Açık kapama kendi başına başarı sayılmaz. Kısa ara ayrıca tanıdır.
- Geliştirme girdileri ve doğrulama ayrı tutulur. Kör başlangıçlar ilk küme 481003 ve ikinci küme 782003. Sonuçlara göre eşik değişimi yeni bir deney gerektirir. Üçlüde ayrı plan geçerlidir.

### Ölçüm ayrıntısı

İlk tamponlu sınamada ortak çıktı alanını ayrı tutuyoruz. Skaler sayaçların sonuç dizisi üzerinde tutulabildiği itirazı üzerine en güçlü tek bağlantıyı seçen, girdileri geri okumayan ayrı akış deneyi eklendi. Bu deneyde ortak tam sonuç dizisi yok. Her iki yöntemde aynı satır üretimi ve aynı 8 baytlık kazanan çıktısı vardır. Ana karşılaştırma GCC -O3, ek ölçümler vektörleştirmesiz ve işlemciye özel derlemeler. Dört girişte küçük sayı dizisi daha az yer kaplar. Her adımda öğrenme, 32 gözlem sonunda öğrenmeden ayrı bir rakiptir.

Yolun kalıcı katsayısı ±1, çarpan olarak kullanılan güveni ise değişkendir. Etkinlik, kimlik ve sabit katsayının işaretiyle tanımlanır. Kesinti başında ilgili işaretle etkin, dönüşten hemen önce aynı işaretle uyuyan ve sonra yeniden etkinleşip sonuna dek aynı işaretle etkin kalan bağ döngüyü tamamlar. Uyku esnasında işareti ters çevirip sonra tekrar düzelten bir yolu tam koruma saymamak için bu aralık ayrıca denetlenir. İkinci bağın sürekliliği kesinti başından deney sonuna aranır. Dönmeyen eşte hem uyuyan ve geri döneni hem de hiç kapanmayanlar dahil herhangi bir etkinliği say. Hedef, evre ve ikinci ilişki yalnız puanlayıcıda bulunur. Öğrencinin kullanacağı tekli ve ikili terim ailesi önceden tanımlıdır.
