# QHM 101–110 · AVUL T40 için küçük CPU prototipi

[Sonuç](QHM_110_SONUC.md) · [Ölçüm planı](PLAN110.md) · [Koşu özeti](results/summary.csv) · [Öğrenci bazında ölçümler](results/roots.csv) · [Karar](results/110.json) · [CPU defteri](QHM_101_110_CPU.ipynb)

## Hangi parçalar gerekiyor?

Linux, Python 3, GCC. Tam koşuda ayrıca AVUL 5A ortamı, NumPy ve SciPy gereklidir. Pilot Python 3.12.16, NumPy 2.3.5 ve SciPy 1.17.0 ile yapıldı. İki CPU süreci kullanılır. Defter, bu dizindeki deney kaynaklarını içerir. GPU, ağ ve yeni eğitim gerekmiyor.

Önce dizine geçin. Sadece C eklentisini ve beş girişli nöronu sınamak için aşağıdaki komut yeterli.

```sh
python3 -B run.py --selftest
```

Kendi güvenilir, özgün AVUL5A_T40.zip arşivini kullanarak 101–110 sırasını yeniden çalıştırın. Çıktı yolu yeni bir dizin olmalı. Arşivden yalnız kaynak özetleri doğrulanan Python dosyaları, 24 kabul durumu ve varsa 8 ölçüm kaydı geçici alana açılır. İş bitince geçici kopya silinir.

```sh
python3 -B from_zip.py /path/to/AVUL5A_T40.zip ../qhm110_yeni
```

Alternatif olarak kendi güvenilir AVUL çalışma dizininizde t40.py ve gereken önceki durumlar aynı kökte bulunuyorsa aşağıdaki komutu kullanın. Bu yol yerel Python kodunu çalıştırır. Tam deney T28, T32 ve T39 öğrenci durumlarını gerektirir. Bu durumları kendi çalıştırmanızla üretebilirsiniz. AVUL'un [bağımsız tekrar kılavuzuna](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/TEKRAR.md) bakın. Tarihsel T40/row dosyaları yoksa 103 özgün rollout ile denetler ve recorded alanına false yazar.

```sh
python3 -B run.py /path/to/trusted/5A ../qhm110_yeni
```

Defterde CPU seçin. Kendi özel çalışma alanınızda AVUL5A_T40.zip dosyasını defterin çalıştığı klasöre koyun. Olmazsa defter yalnız 102'yi çalıştırır. Herkese açık defter yerel çıktı üretir ve Drive izni istemez. Paylaşmadan önce defter çıktılarını temizleyin. Bu pakette kişisel bir depolama konumu veya eğitilmiş ağırlık bulunmaz.

## Bağlantı noktası

[AVUL t40.py](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/effcac465f4471be2ae4c99c35ffe1689d971c8d/deneyler/5A/t40.py) dosyasında direct_modes ile accepted_adaptive geçici kopyası açılır. T28'in çağrı yolu t32.Agent üzerinden geçer. run.py içindeki play, score çıktısını seçimin öncesinde bir defa düzeltir. choose28 ve observe karar ve gözlem düzenini korur. Gözleme yalnız seçilen su biti girer. update32 mevcut T28 yolunu, learn ayrı C durumunu günceller. AVUL kaydına geçici işlev yazılmaz. T40'ın reddedilmiş T39 adayına veya asıl öğrenci dosyalarına güncelleme yapılmaz.

[QHM 100 engine.h](https://github.com/ceceli33/Qwen-H3-Memory-/blob/2610ff29b017cedb3f511d6fb25fbe9799e8244c/arastirma/dusuk-maliyet-61-100/91-100/engine.h) olduğu gibi alındı. Kullanılan işlev neuron. Özel T40 kökleri, model ve ham dünyalar bu pakete alınmadı.

## Yeniden denetim

```sh
sha256sum -c SHA256SUMS
python3 -B verify.py results
```

105–109 kayıtları ile roots.csv kök ve yöntem düzeyinde aynı ölçümlerdir. summary.csv su oranlarını yüzde, pp ve vs_sum farklarını yüzde puan, brier_delta farkını doğal ölçekte verir. active_pct puan değişen adımların, changed_pct ise T28'den farklı eylemlerin payıdır. cost yardımcı işlemci süresi / T28 işlemci süresidir. 1'in üstü yavaşlamadır. İki küme aynı başlangıç kopyalarına dayanır. Süreler donanıma göre değişir.

## Grafikleri yeniden üretme

Üç grafik de [özet tablodan](results/summary.csv) üretilir. Python 3 standart kitaplığı yeterlidir. İlk grafik karma görevde her kolun su bulma oranını, ikincisi yedi görevde T28’e göre farkı, üçüncüsü gürültüde en az bir puanın değiştiği adımların oranını gösterir. A ve B aynı sekiz öğrencinin iki farklı dünya kümesindeki ölçümleridir.

```sh
python3 -B verify.py results
python3 -B grafikler/uret.py
sha256sum -c SHA256SUMS
```

[Üç yöntem](grafikler/karma.svg) · [Yedi görev](grafikler/gorevler.svg) · [Gürültü](grafikler/gurultu.svg) · [Ana sayfa](../../README.md)
