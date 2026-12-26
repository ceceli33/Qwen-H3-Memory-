# TEST009 REV2 · Öğrenmeye ne zaman izin vermeli?

[Ara sonuç](SONUC.md) · [Sayılar](sonuc.json) · [Colab’da sonuçları denetle](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/deneyler/TEST009/REV2/QHM_TEST009_REV2_CPU.ipynb)

Ağ, benzer durumlarda kararlarıyla çelişen sonuçlar birikince kalıcı ağırlıklarını güncellemeye başlıyor. Bu seçimin unutmayı azaltıp ilk öğrenmeyi nasıl etkilediğini inceledik. Qwen ve GPU kullanılmadı.

**42 aşamalık planın ilk 12 doğrulaması tamamlandı.** REV2, önceki dokuz kaydı doğruladı ve üç eksik birimi hesapladı. Öğrenme kuralı ve karar eşikleri korundu. KAPI, D1 ve D2’de dokuzar ölçütün sekizini geçti. İki grupta da birer hedef kaçtı.

## Bağımsız denetim

Colab’daki tek hücre doğrudan çalışır. Yerel denetim için bu klasörde Python 3 ile aşağıdaki komutu çalıştırın. Bu adım için özel veri, model veya ek paket gerekmez.

```bash
python dogrula.py
```

Defter ve betik, yayımlanan eşleştirilmiş ölçümlerden KAPI ve HEPSI ortalamalarını hesaplar, diğer ölçütler için toplu sayıları kullanır ve eşik kararlarını denetler. Sonuçların aritmetiği kontrol edilir. Özgün eğitim ve ölçümün yeniden üretilmesi önceki özel arşivleri gerektirir.

## Kaynak ve testler

```bash
python -m pip install -r requirements.txt
python -m pytest -q
sha256sum -c SHA256SUMS.txt
```

- [REV2 çalıştırıcısı](rev2.py) önceki arşivlerin ve REV1 koşusunun dizinlerini yerel argüman olarak alır. Ayrıntılar için `python rev2.py --help` komutunu kullanın. Çıktıları depo dışında tutun. Özgün ortam Python 3.13, NumPy 2.4.6 ve x86_64 kullandı.
- [Öğrenme ve değerlendirme kodu](QHM_TEST009_CPU.py) REV1’den korundu. Testler yapay ağlar ve geçici arşivler kullanır. REV1’in büyük gömülü defterini sınama sırasında geçici klasörde üretiriz.
- [Özgün plan](DENEY_PLANI.md), [karar sözleşmesi](KARAR_SOZLESMESI.md), [denklemler](MIMARI_DENKLEMLER.md), [kontroller](KONTROL_MATRISI.md) ve [kaynaklar](KAYNAKLAR.md) uzun planı da kapsar. REV2’nin kısa koşusunda prototipler, yeni kökenler, eş dünyalar ve diğer ek çalışmalar yürütülmedi.
