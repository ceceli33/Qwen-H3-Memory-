# QHM 114 · Yeni dünyalar ve başka ağırlık başlangıçları

Ana deneydeki tek başlangıçta ölçülen farkı [ek ön plan](PLAN.md) uyarınca sınadık. Önceki A ve B gruplarının sonuçları bu tabloya alınmadı. Aynı 64 A2 ve 64 B2 dünyası dört başlatmada tekrar kullanıldı. Her satır ve grup 368.640 eylemdir. Aralıklar dünyaları eşlenmiş biçimde yeniden örnekler. Yalnız dört ilklemeyle bütün olası ağırlık başlangıçları için güvence verilemez.

## Tekrar

[Kaynak](ek.py) ana C++ dosyası ve yerel planın özetini denetler. Geçici bir derlemeyle dört ağırlık tohumu aynı eğitim ve geliştirme verisinde ayrı ayrı çalışır. İki süreç eşzamanlı yürütülebilir. Python 3 ve GNU C++ 14.2.0 kullanıldı. Bu dizinden çalıştırın.

```sh
python3 -B ek.py > tekrar.json
python3 -B -c 'import json; assert json.load(open("tekrar.json")) == json.load(open("ozet.json"))'
```

## Karşılaştırma

Değerler dört devre eksi ortak çift devre farkıdır. Fark ve %95 aralık yüzde puanla gösterilir.

| Ağırlık tohumu | A2 farkı (%95 aralık) | B2 farkı (%95 aralık) |
|---|---:|---:|
| 7100 | +0,303 (+0,236 ile +0,371) | +0,189 (+0,076 ile +0,301) |
| 7101 | +0,410 (+0,345 ile +0,477) | +0,738 (+0,602 ile +0,872) |
| 7102 | +0,352 (+0,292 ile +0,412) | +1,040 (+0,908 ile +1,174) |
| 7103 | +0,632 (+0,562 ile +0,703) | +0,819 (+0,697 ile +0,941) |

**Üç yeni ilklemeye de genel isabet kazanımı taşındı.** Sabit adres ve değişim uyumundaki kazanımlar bütün hücrelerde korunmadı. Aşağıdaki farkların her biri ilgili başlangıç ve grup içindeki doğru sayısı değişimidir.

| Tohum ve grup | Sabit adres | Ters kural sırasında | Değişim ve dönüş birlikte |
|---|---:|---:|---:|
| 7100 A2 | −336 | +978 | +16 |
| 7100 B2 | +207 | −404 | +12 |
| 7101 A2 | +281 | +1.333 | +25 |
| 7101 B2 | +1.776 | +344 | +22 |
| 7102 A2 | +561 | +577 | +7 |
| 7102 B2 | +2.240 | +737 | +9 |
| 7103 A2 | +432 | +1.280 | +6 |
| 7103 B2 | +487 | +1.620 | −7 |

**Sayısal denetim.** İlk ek çalıştırmada 7103 tohumunda tam kopya ortamları için önem katsayılarının bit düzeyinde aynı kalmasını bekleyen denetim durdu. Yalnız ek kontrolde bunun yerine başlangıç ile son değer arasındaki en büyük mutlak fark ölçüldü ve 10⁻¹² üst sınırı kullanıldı. Dört başlatma da tekrar çalıştırıldı. İlk üçünde aynı genel farklar elde edildi. 7103 için en büyük artık A2’de 2,78 × 10⁻¹⁷, B2’de 3,47 × 10⁻¹⁸ oldu. Bu küçük farkları öğrenme kanıtı olarak yorumlamıyoruz. Özetin changed_worlds alanı bit düzeyindeki ham değişiklikleri de sayar. Diğer devreler, öğrenme denklemleri ve puanlama değişmedi.

[Ek sonuçlar](ozet.json) ana koşunun sonuçlarıyla toplanmamalıdır. Her seçimde geliştirme verisi üçüncü geçişi seçti.
