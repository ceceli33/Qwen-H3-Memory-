# QHM · 11–20 · Bağımsız CPU kolu

Önce SONUC.md dosyasını okuyun. Sonra Linux'ta bu dizinde aşağıdaki komutu çalıştırın.

```sh
sh chain.sh yeni_kosu
```

Klasör yeni olmalı. Çalışma dizininde eski kayıtların üzerine yazılmaz. Linux, GCC, POSIX kabuğu, awk, binutils, sed ve coreutils yeterlidir. Ağ, GPU, Python veya makine öğrenmesi paketi gerekmez. Alternatif olarak QHM_20_CPU.ipynb içindeki tek kod hücresini çalıştırın. Bu yol Python'u başlatma ve kayıt için kullanır. E seçeneği kişisel Drive'a ayrı bir sonuç dizini açar, H ise oturumda arşiv bırakır. Defterdeki kod arşiv ile birlikte gelir. Başka bir depodan kod çekilmez.

## İş bölümü ve sıra

Dört görevli çalıştı. Yürütücü ana algoritmayı, eşli dünyaları, hızlandırılmış sürümü, silme deneyini, zinciri ve raporu hazırladı. Dönüş mühendisi eski becerinin geri çağrılmasını, kırmızı takım bağımsız karşı örnekler ve düzeltmeyi, araştırmacı tarihsel kaynaklar ve deney tasarımını üstlendi. Bu araştırma tamamlandı. Zincir tekrar çalıştırıldığında on hesap aşaması yürür. Yeni sohbet ajanı başlatmaz. Her aşamanın çıkışı başarılıysa sonraki hemen çağrılır. Teknik hata akışı durdurur. Bilimsel hipotezin reddi çıktıya kaydedilir.

| Aşama | İş | Öncelikli dosya |
|---|---|---|
| 11 | Kaynak denetimi, bağımsız çekirdek ve derleme | source.log, imports.txt |
| 12 | Tam 16.777.216 karar eşliği | equality.csv |
| 13–14 | 11 senaryo × 6 kol × 192 kök, iki küme | c1.csv, c2.csv, choice1.csv, choice2.csv |
| 15 | Kırmızı takım, sabit yön ve bağımlı ipuçları | red.csv |
| 16 | 8 senaryo × 6 kol × 96 kök, iki küme | r1.csv, r2.csv, return1.csv, return2.csv |
| 17 | Sadece yön kaydı silinen ve izi de temizlenen kopyalar | drop, extra, latency |
| 18 | Isınma sonrası işlemci süreleri | cpu, ct, rt |
| 19 | Kök başına fark ve yaklaşık %95 aralık | diff |
| 20 | Ayrı araştırma kararları ve dosya denetimi | verdict, results.sha256 |

Her numaralı çiftte 1 ve 2 farklı kök kümeleridir. run01 tam yerel çalışmadır. run02 aynı kaynakların defter hücresinden tekrarıdır. run02 ayrı doğrulama kökleri sağlamaz. Sonuçların bütünlüğü ilgili dizinde `sha256sum -c results.sha256` ile doğrulanır. Çalıştırılabilir ikililer pakete dahil edilmez. `core.c` gerçek çekirdeği freestanding seçenekleriyle derler. `imports.txt` boş olmalıdır. Bu işlem bütün deney araçlarının işletim sisteminden bağımsız olduğu anlamına gelmez.

## Veriyi okuma

- PLAN20.md ilk kararları, DONUS.md dönüş kodunu ve alanlarını, KIRMIZI20.md ek denetimi, TARIH20.md kaynakları açıklar. plan.sha256 ilk plan ve temel dosyalar, code.sha256 tamamlanan kaynakların denetimidir. Özetler yerel bütünlük içindir.
- choice.c içindeki 1 tekli, 2 çift hedefi belirtir. locked, rare, bias ve fair sırasıyla 0, 1/64, 1/8 ve 1/2 ayırıcı olasılığı kullanır. weak için 1/8 ve %60 güvenilirlik vardır. noise bağımsız adil sonuçtur. Dört girişin her biri ±1, adaylar dört tekli ve altı ikilidir. Tohumlar yönü, çifti, işaretlerden hangisinin seyrek taraf olduğunu dengeler. Deneyci gerçek kimliği bilir, öğrenciye vermez.
- choice özetinde offered ve taken, keşifte sunulan ve seçilen ayırıcı örnek ortalamasıdır. changed rastgele kuradan ayrılan seçimlerdir. allrare normal kararları da kapsar. first_n en az bir kez doğru bağı kuran kökler, first_mean yalnız bunların ortalaması, penalty ise hiç bulmayanlara 1056 veren ortalamadır. final son doğru işaretli bağ, everpair herhangi bir anda etkin çift, wrong herhangi bir yanlış onay, any herhangi bir onay, focus sonda belirlenen çiftin yönsüz etkinliği için kök sayısıdır. Çoklu PACK aynı dünyada hem doğru hem yanlış bağ tutabilir. Yeni yöntem tek bağa onay verir.
- reward ve early toplam ve ilk 128 ödül yüzdeleri, expwins ve restwins 102 ve 922 adımda kazanılan ortalama ödül sayılarıdır. test, 16 girdiye eşit ağırlık vererek son tahminin gizli kurala uygunluğunu ölçer. Eşitlik yarım doğrudur. Ham test2 iki kat isabet sayısıdır. −1 uygulanamaz değerdir. Ölçümün geri bildirimi öğrenciye gitmez.
- diff dosyaları aynı kökü karşılaştırır. Sütun adında önce yazılan kol eksi ikinci kol kullanılır. pp yüzde puanıdır. Yaklaşık aralık eşli dünya farkının ortalaması ± 1,96 standart hatadır. Çoklu sınama düzeltmesi yoktur. Sıfır hatada sıfır genişliği güvence saymayın.
- latency.c ek araştırmadır. Arşiv işareti silinen kopya ile arşiv işareti ve ilgili birikmiş izin silindiği kopyayı ayırır. İlk 128 içinde kalıcı erişim yoksa süre 128'dir. Başlangıç anında etkin olanın süresi 0'dır. İlgili bağ uyumuyorsa müdahale yapılmaz. Ortalamalar her zaman 96 köktür. Eski yönün dönmediği görevlerde süreyi başarılı dönüş olarak okumayın.
- 1.024 adımlık Active yapısı sıfırlanarak başlatılır ve 1.024 adımda durdurulur. Süresiz akış için birikimli kısa sayaç taşmasına karşı yeni protokol gerekir. Fast ondan ayrı, sınırlı izli bir çekirdektir. Her iki arayüz 0–15 arası geçerli girdi ve ±1 sonuç bekler. Model dosyası yüklenmez.
