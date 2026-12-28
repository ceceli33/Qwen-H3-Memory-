# 51–60 · İhtiyaca bağlı eş seçimi

[Deney planı](PLAN60.md) · [Sonuçlar](SONUC.md) · [Kırmızı takım](RED60.md) · [Uyku deneyi](UYKU60.md)

Linux, GCC, binutils, UBSan, awk, sha256sum ve standart kabuk araçları yeterli. Hazır makine öğrenmesi paketi veya ağırlık gerekmez. Bu dizinde çalıştırın.

```sh
sh verify.sh
sh execute.sh yeni_kosu
```

İlk komut teslim edilmiş kayıtları denetler. İkinci komut boş ve yeni bir dizin oluşturur. Çalıştırma hatası zinciri durdurur. Bilimsel FAIL kaydedilir, sonraki aşama başlar. Tek hücreli QHM_60_CPU.ipynb aynı kaynakları taşır. H ile oturum içi arşiv oluşturulur. E ayrıca Google yetkilendirmesiyle kullanıcıya ait yeni bir dizine yazar. H seçeneği yerel Python ile sınandı. Google Colab sunucusu ve E akışı canlı sınanmadı.

| Aşama | İşlem | Kanıt |
|---|---|---|
| 51 | Kaynak ve harici simge denetimi | source.log, imports.txt |
| 52 | Maskeler, tekrar seçimi, çağrılmayan girdiler, farklı derlemeler | checks.csv, ubsan.txt |
| 53 | 256 dünya | raw1.csv |
| 54 | Yeni 256 dünya | raw2.csv |
| 55 | İsteyen ve aracı katkısı | summary1.csv, summary2.csv |
| 56 | Kural değişimi ve eski inancın zararı | red.csv |
| 57 | Yerel uyanma ve ölçek | sleep.csv |
| 58 | CPU süreleri ve bellek | time ve cpu tabloları |
| 59 | Eşleştirilmiş farklar | diff tabloları |
| 60 | Kabul ölçütleri ve arşiv bütünlüğü | verdict tabloları, results.sha256 |

route.h çekirdeği, main60.c ana deney ve zamanlamayı, check60.c bağımsız eşlik denetimini içerir. red60.c ve sleep60.c bağımsız tanılardır. final01 doğrudan koşu, final02 aynı tohumlarla defter tekrarıdır. İki dizindeki süreler bağımsız davranış örnekleri sayılmaz.

**Veri sözlüğü** raw tablosu her başlangıç, koşul, yöntem ve bütçe için bir satırdır. first ilk istekte doğru eş, hit en az bir istekte doğru eş, relay ilk aracının doğruluğu, pick doğru kabul, open herhangi bir kabul, next_reward yeni örnekte ödül sayısıdır. Paydalar 128, first16 ve last32 için 16 ve 32’dir. distinct 128 turdaki farklı eş sayısı. summary tablosunda oranlar yüzdeye çevrilir. noise için doğru hedef tanımlı olmadığı için isabet sütunları sıfırdır. diff, both eksi karşılaştırma kolu olarak ilk isabet farklarını verir.

**Yöntemler** random iki düzeyde kura, relay yalnız isteyen, peer yalnız aracı, both ikisi, global tek bağlam, reset ölçüm başında sıfırlama, sham sahte geri bildirim, reopen hızlı vazgeçme. Gerçek puanla hangi adayın kabul edildiği tüm yöntemlerde ortak. blind bağımsız ipucu, fresh bağımsız hedef, wrong daha önce güvenilir ipucunun yanlış hale gelmesi, shift aracı eşleşmesinin dönmesi, new doğru aracının içinde her tur yeniden kura.
