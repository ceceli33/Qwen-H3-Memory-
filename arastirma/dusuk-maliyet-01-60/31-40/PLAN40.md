# 31–40 • Doğrulama öncesi plan

28 Aralık 2026. Bu belge geliştirme sonuçları görüldükten sonra, aşağıdaki son kümelerden önce yazıldı. Dış kayıt değildir. WIRE ve WEAVE geliştirmesi 65013'ten 32 kök, kopya denetimi 470144, uyum 21301 ve süre 80011001 başlangıçlı pilotlardan yararlandı. Pilotlar sonuca katılmayacak.

## Uzak bağlantılar

İki ayrı küme, başlangıçlar 11311001 ve 12311001. Her birinde 192 bağımsız başlangıç. Her yaşamda 12.288 seçim, tam 1.229 ortak rastgele keşif. Bir başlangıca bağlı durumlar ve kollar ayrı bağımsız örnek sayılmaz. Her seçenekte 16 grubun dörder işareti vardır. Eğitim yalnız seçilen işaretlerle ±1 ödülü görür. Gizli hedef iki işaretin yönlü çarpımıdır. Doğru işaretin ödülle uyumu %78, zayıf koşulda %64. Başlangıçta bağ yok. Değişim zamanı, ödül kuralı ve hedef kimliği hiçbir öğrenciye verilmez. Tüm ikililerin olası aday olması, tarama sırası ve benzerlik puanları tasarımcı tarafından belirlenir.

Üç evre A, B, A. İlk sınır 3872–4320, ikinci 7968–8416. Faz 0, 1, 2 sonu kodda güncellemeden hemen sonradır. Hedef doğruluğu bağlantının iki ucu ve yönünün tam eşliğini ister. Her fazın son 1.024 seçiminde denetçi ilişkiyi o an susturur ve aynı kura ile farkı sayar. Alternatif ödül eğitimde kullanılmaz. Bu müdahale kalıcı silmeye eşdeğer değildir. Hedefe hiç erişilmediyse gecikme için tüm faz uzunluğu sayılır.

- WIRE, bir uç 0 numaralı gruptayken öteki uç serbest. rewire 0, 1 ve 2 sonunda ayrı ayrı ≥180/192 doğru, faz 1 son ödülü ≥%60, bağlantı kesildiğinde ≥8 puan fark. Son faz gecikmesi iki eski adresi silen RESET'ten düşük olmalı. home son yerel beceri ≥180/192. noise boyunca yeni bağ kuran en çok 8/192 dünya.
- WEAVE iki serbest uçlu ana sınama. move görevinde iki uç da uzak, yeni grup çifti ilkinden tamamen farklı. Her faz sonunda ≥180/192 doğru. Faz 1 son 1.024 ödülü ≥%60, müdahale farkı ≥8 puan, WIRE'a karşı ≥8 puan ve ALLPAIRS'a karşı en çok 2 puan açık. Son evrede ortalama gecikme ikinci evreden daha küçük olmalı. noise boyunca herhangi bir bağlantı kuran en çok 8/192. Burada 20 dörtlünün sırası sabit. Aday doğrulaması sürerken aramanın durduğu COVER ayrı kol.
- Ekonomi hedefleri ayrı. WIRE FULL'dan, WEAVE ALLPAIRS'tan daha küçük değişken durum ve hem yedi koşul karmasında hem salt move akışında daha düşük ortanca işlem süresi. Süreler koşullara bağlıdır. İki küme ayrı geçmeli. Kuyrukta tutulan kontrol sayısını saklama maliyetine dahil et. Gerçek sistemdeki veri aktarımı ayrıca ölçülmedi. Zayıf sinyal ve erkendeki ödülü başarı olsun olmasın açıkla.
- Denetçi 20 taramada her grup çiftinin bir kez yer aldığını ve 2.016 işaret çiftinin sınandığını doğrular. Her çiftin iki yönü için aynı girdi dizisinde 800. ve 1600. adım sonu denetlenir. Pilotta 800. adımda dört eksiği görünce 1600. adım eklendi. İlk sonuç saklanır. Bağımsız seçim, ayna, karşı ödül, kopyalama ve API eşitliği denetlenir.

## Diğer üç soru

- 13311001 ve 14311001 ile CLOCK hız sınaması. MALIYET40.md ölçütleri. Her kümede 3.145.728 eş karar ve durum, 56 B, toplam QUICK/CLOCK ≤0,50, yanıltıcı 7/8 ve 15/16 koşullarında en fazla 4/96 yanlış etkinlik, gerçek koşullarda ≥90/96 doğru son etkinlik. GCC -O3 ana, ayrıca -march=native duyarlılığı.
- 15311001 ve 16311001 ile uyum. UYUM40.md içindeki sekiz eşik. Dört sahne eşit. Net puan karar başına varsayımsal 1/16 maliyetli. Ham ödül ve en güçlü sabit ayrıca sunulacak.
- 17311001 ve 18311001 ile kırmızı takım. 64 kök, koşul başına 16.384 adım. KIRMIZI40.md tasarımına üçüncü COMPARE kolu eklendi. Tam kopya süresinde rastgele bir kimliği kesinleştirmemeli. Nadir değişim ve nadir kararlılık ile üçlü kopyada sonda ≥60/64 doğru, tam kopya ve bağımsız sık ödülde en fazla 4/64 nihai temelsiz iddia. Kopya kimliğini vermemek, saklanmış iç adresi silmek değildir. Üçüncü kol pilotta ilk iki yöntemle aynı örnekler üzerinde geliştirildi.
