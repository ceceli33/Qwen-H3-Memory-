# QHM TEST002: iki kaynaklı geçit

TEST001'de öğrenmiş küçük ağ, eski kuralı korurken erken bir ihtiyaç işaretine göre karşıt davranmayı öğrenebiliyor mu? Bu bilgi yaşamı uzatıyor mu? Qwen'in yalnız sonuç olayına verdiği kısa tepki, hangi anının saklanacağını seçmeye yarıyor mu?

## Bağımsız çalıştırma

Özel kayıt, hesap veya anahtar gerekmez. `QHM_TEST002_T4.ipynb` dosyasını Colab'da açın, T4 seçin, hücreyi çalıştırın ve Drive sorusuna H yazın. TEST001 ağları kanonik kodla yeniden üretilir, eski görevde 384/384 karar doğrulanır, Qwen tepki tablosu gerçek T4'te bir kez kodlanır. Kayıt sonunda ZIP olarak iner.

    python QHM_TEST002_T4.py --kip PROVA_CPU
    python QHM_TEST002_T4.py --kip GERCEK_T4 --drive H --github H
    python -m pytest -q test_qhm_002.py

`QHM_TEST001_T4.py` aynı klasörde ve değişmemiş olmalıdır.

| Ayar | Varsayılan | Anlamı |
|---|---|---|
| KIP | GERCEK_T4 | PROVA_CPU ayrı tohum ve uydurma tepkiyle yalnız yazılım denetimidir |
| DRIVE | SOR | E: proje sahibinin doğrulanmış TEST001 arşivinden devam. H: bağımsız yerel kip |
| TEPKI_KAYNAGI | OTOMATIK | Doğrulanmış arşiv varsa o, yoksa gerçek T4 çıkarımı. ARSIV veya CIKARIM ile sabitlenir |
| GITHUB_YAYIN | SOR | Dosya listesi gösterildikten sonra sorulur |
| SADECE_GITHUB | H | E: bitmiş kaydı eğitim yapmadan yayımlar |
| DEVAM / YENI_DENEY | E / H | Yarım koşuyu sürdürür / ayrı koşu açar |
| TEMIZ_AG_YAYIN | H | E: temiz küçük ağları da ekler |

## Yeniden üretim

Paneller, tohumlar, olay metinleri ve ayarlar kaynak kodun içindedir. Başka NumPy sürümü veya işlemcide son basamaklar değişebilir; bağımsız üretim ayrı deney kimliği alır.

## Dosyalar

- `QHM_TEST002_T4.py`: kanonik kaynak. Defter bundan ve TEST001 kaynağından üretilir.
- `QHM_TEST001_T4.py`: değişmemiş TEST001 kodu; ağ, yazma kapısı, kayıt sistemi, Qwen süreci ve ebeveyn üreticisi.
- `DENEY_PLANI.md`: ölçümden önce sabitlenen plan ve hüküm kuralları.
- `test_qhm_002.py`: kabul testleri.
