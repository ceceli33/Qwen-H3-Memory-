# QHM 21–30 • Çalıştırma

Önce SONUC.md dosyasını okuyun. Linux üzerinde bu dizinde tek komut yeterlidir.

```sh
sh chain.sh yeni_sonuclar
```

Yeni ve henüz var olmayan bir çıktı dizini kullanın. Önceki klasöre yazılmaz. Zincir her başarılı aşamanın hemen ardından sıradakini yürütür. Teknik hata durdurur. Bilimsel bir ölçütün kaçması sonuç olarak kaydedilir. Her adım flow.log'a işlenir. Dışarıdan indirilecek veri, özel ağırlık ve GPU gerekmez. GCC, Linux, standart kabuk, awk, sed, binutils, coreutils ve GCC'nin tanımsız davranış denetim desteği gerekir. Öğrenci algoritmaları C ile yazıldı. Süre ve dosya araçları sistem kütüphanelerini kullanır. core30.c standart başlıksız ve freestanding derlenir, nm çıktısında tanımsız dış simge olmaması aranır.

QHM_30_CPU.ipynb aynı kaynakları içerir. Tek kod hücresinde E kişisel Drive'a yeni bir sonuç klasörü açar, H yalnız oturumda arşiv bırakır. Google'ın kendi bağlantı izni gerekebilir. Python başlatma ve dosya işlemleri içindir. Deney kodunun dış depoya bağımlılığı yoktur. Klasörün adı QHM_Dusuk_Maliyet_21_30_Raporlar altında her çalıştırmada benzersiz üretilir.

## Roller ve belgeler

Yürütücü ana öğrenci, deney tasarımı, LOCAL ve CLOCK, zincir ve değerlendirmeyi hazırladı. Kırmızı takım alternatif simülatörü, karşı örnekleri ve merkezleme çözümünü geliştirdi. Ölçek mühendisi yerel adres havuzunu ve gruplar arası ilişkiyi sınadı. Yöntem denetçisi kör karşılaştırmaları ve ulaşılabilir bilgi sınırını inceledi. Bu dört araştırma görevi bitti. Tekrar komutu on hesaplama aşamasını yürütür. Sürekli çalışan sohbet ajanı veya zamanlayıcı yoktur.

PLAN30.md ana koşulların geliştirme pilotundan sonra, doğrulama öncesinde seçilen ölçütlerini verir. EK30.md ilk sonuçlardan sonra eklenen sınamayı tanımlar. KIRMIZI30.md ilk geliştirme kümelerine aittir. YONTEM30.md matematiksel varsayımları, OLCEK30.md kaynak sınırını açıklar. plan.sha256 ve code.sha256 yerel bütünlük kontrolüdür. Harici zaman damgası oluşturulmadı.

| Aşama | Sonuç dosyaları |
|---|---|
| 21 | source.log, compiler.txt, imports.txt, size.txt |
| 22 | unit.csv, replay.csv |
| 23–24 | raw1.csv, raw2.csv |
| 25 | summary1.csv, summary2.csv, diff1.csv, diff2.csv |
| 26 | red_dev.csv, red.csv, stress.csv, evidence.csv |
| 27 | ubsan.txt |
| 28 | scale.csv |
| 29 | clock1.csv, clock2.csv, cpu1.csv, cpu2.csv |
| 30 | verdict1.csv, verdict2.csv, extra_verdict1.csv, extra_verdict2.csv, results.sha256 |

final01 nihai tam çalışma, final02 defterden yerel tekrardır. Her birinin içinde `sha256sum -c results.sha256` komutuyla CSV'ler kontrol edilebilir. Derlenen ikililer arşive alınmadı. Yeni çalıştırmada tekrar üretilirler. İlk sürüme sonradan CLOCK eklendi. İlk 12 kolun iki ana ham dosyası CLOCK satırları çıkarıldığında ilk ölçümle birebir eşleşti. CLOCK için ana görevlerin tekrarı bağımsız keşif doğrulaması sayılmaz. evidence.csv ayrı kökleri içerir.

## Kod ve veri sözlüğü

- gate.h ana öğrenme, center.h düzeltmeler, evidence.h kanıt miktarına bağlı unutma. Girdi 0–15, seçilen sonuç ±1, durum başlangıçta sıfır. core30.c içinde pick30 sonucu seçtikten sonra train30 yalnız seçilen girdiyi ve sonucu alır. Düzeltme seçeneği 0 LEARN, 1 CENTER, 2 LOCAL, 3 CLOCK. Yaşam boyunca sabit tutun.
- arena.c, fast.h, edge.h ve return.c önceki araştırmadan. study.c ilk yedi senaryoyu aynı üreticiden alır. long ve dual uzun dönüş, never ve dualnever dönüşsüz eşler, flip tam terslenme, short ve dualshort kısa kesinti. Ek trap ve dualtrap koşullarında R'nin etkisi −12 puan, burst koşulunda yalnız iki 32 adımlık dönemde +22 puandır. Ek koşulların son evre ödül kuraları yeniden üretilir. Eşli önek denetimi long/never ve dual/dualnever içindir.
- raw kök başına, summary kökler üzerinden özet. reward tüm yaşam, early gizli ikinci sınırdan sonraki ilk 128, post bu ilk 128 dahil sınır sonrası ödül yüzdesi. opp geçici oy kapatılırsa seçimin değişebileceği fırsat, changes gerçekten değişen karar sayısı. 128 eki ilk 128 adım, gapchange kesinti aralığıdır. permit128_pct toplam müdahale / toplam fırsat yüzdesi. allowed, keşif dahil geçici oyu açık tutan adımları sayar. oldchanges eski yöndeki R'nin değiştirdiği kararlardır.
- cycle, kesinti başında etkin, değerlendirme başında uykuda, yönü korunmuş R'nin geri dönüp sonda hâlâ etkin olması ve arada yeniden düşmemesi. qkeep Q'nun kesinti başından sonuna korunması. both ikisinin birleşimi. anylive sınır sonrası herhangi bir kalıcı etkinlik, reverse ters yönün görünmesi. delay ilk etkinlik gecikmesi. Görülmemişse −1. delay_if_seen yalnız görenlerin ortalamasıdır. explore keşif, horizon sınır sonrası adım sayısı, learned kesinti başlangıcında R'nin doğru etkin olduğu kök sayısıdır. Başka görevler için anlamsız alanlardan sonuç çıkarmayın.
- instant, help ve harm aynı anda geçici oy kapatıldığında simülatördeki ödülün değişimidir. Öğrenci bunu görmez. İki ayrı yaşamın ödülü post ile karşılaştırılır. diff dosyalarında LEARN eksi adı verilen kolun eşli farkı ve ortalama ±1,96 standart hata bulunur. Düzeltmesiz yaklaşık %95 aralıktır. 192 kök analiz birimidir. Ham adımlar bağımsız gözlem sayılmaz.
- red.csv iki yeni küme, stress.csv beş ek kontrolün kısa sonucu, red_dev.csv geliştirme verisidir. evidence.csv içindeki ever herhangi bir kalıcı yön, final_same sonda doğru eski yön, qkeep kesintisiz ikinci yol. CLOCK ve LOCAL aynı girdilerle karşılaştırılır. Ek 15/16 koşulunda R ve Q'nun ayrıldığı tekliflerin yarısı yeniden örneklenip eşitlenir. Bu koşul 7/8 ile aynı kök ailesini kullanır. extra_verdict ayrı CLOCK ölçümüdür ve asıl hükmü değiştirmez.
- unit.csv içindeki first_open satırı 5.120 durumdan 180'inde açılmanın beklendiğini gösterir. Her aday ve yön için 256 diziden dokuzu izin verir. 270.416 eşli kararda ilk yeni güncellemeye kadar seçimler aynıdır. Önceki sürümle 168 ödül satırı karşılaştırılır. UBSan testleri red30, evidence ve 12 köklü study kontrolünü kapsar.
