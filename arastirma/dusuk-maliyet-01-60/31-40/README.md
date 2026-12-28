# QHM 31–40 araştırma paketi

`SONUC.md` bulguları ve sınırları, `PLAN40.md` pilot sonrası sabitlenen ölçütleri veriyor. Kırmızı takımın tasarımı `KIRMIZI40.md`, iki bağımsız deneyin ayrıntıları `UYUM40.md` ve `MALIYET40.md` içinde. Kırmızı takımın iki ilk koluna eklenen COMPARE için `compare40.h` ve sonuç raporuna bakın.

## Başlatma

Linux üzerinde GCC, binutils, POSIX kabuk araçları, awk, sha256sum ve GCC’nin tanımsız davranış denetleyicisi gerekir. Ağırlık, ağ bağlantısı, GPU veya öğrenme kütüphanesi gerekmez. Paketi açıp dizininde çalıştırın.

```sh
sh execute.sh
sh ek.sh
```

İlk komut 31–40'ı sırayla otomatik başlatır. Bir aşama bitmeden sonraki başlamaz. Kaynak veya yürütme hatasında zincir durur. Bilimsel FAIL sonuçları korunur. İkinci komut sonradan eklenen iki uzak uçlu sinyal gücü sınamasını ayrı dizinde üretir. İki komut da isteğe bağlı olarak yeni bir dizin adını ilk argüman olarak kabul eder. Aynı dizine yeniden yazmaz.

`QHM_40_CPU.ipynb` ana on aşamayı tek kod hücresinde içerir. H oturum dizininde, E ayrıca kendi Drive alanınızda yeni bir dizinde sonuç bırakır. Google erişim izni gerekebilir. Ek güç taraması ZIP içindeki ayrı kabuk betiğindedir.

## Deney kayıtları

- `final01` doğrudan koşu, `final02` aynı defterin yerel H tekrarı. `extra` ek sinyal taramasıdır. Bu dizinlerde `sha256sum -c results.sha256` çalışır. İkili derleme çıktıları pakete konmadı.
- `flow.log` otomatik aşamalar, `unit.csv` eşlik kontrolleri, `raw1/2.csv` ana dünyanın kayıtları. `bridge1/2.csv` özetler, `effects1/2.csv` aynı başlangıçlardaki farklar ve normal yaklaşımla yaklaşık %95 aralıklar. Çoklu karşılaştırma düzeltmesi yoktur. `all_three` ve `ever_opened` her evrede tekrarlanır, üç kez toplanmaz.
- `red` kopyalar, `adapt` ve `learn` güven ve unutma, `clock` ve `native` hesap eşliği, `time` ve `moving` süreler, `cpu` ortanca süreler, `verdict` önceden seçilmiş koşullar. 1 ve 2 son ekleri farklı başlangıç kümeleridir.
- `plan.sha256` zamanlama düzeltmesinden önceki kayıt. Başlatıcı eski worlds.c özetini worlds.pre üzerinden okur, güncel sürümü scripts.sha256 ile denetler. Bu dosyalar dış zaman damgası veya bağımsız kayıt sayılmaz.
- Çalışma dağılımı dört görevden oluştu. Ana yürütücü bağlantı mimarisini, üçüncü kopya çözümünü, deney ve otomasyonu üstlendi. Üç uzman sırasıyla kırmızı takım ve ilk düzeltmeyi, CLOCK optimizasyonunu, unutma ve güven seçimini geliştirdi.
