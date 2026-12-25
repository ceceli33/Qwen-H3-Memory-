# QHM TEST001

Soru: sıfırdan başlayan küçük bir ağ, zaman içindeki bağı kendi ağırlıklarında öğrenebiliyor mu? Qwen'in yalnız sonuç olayına verdiği kısa tepki, hangi anının pekiştirileceğini seçmeye yardım ediyor mu?

## Colab'da çalıştırma

1. `QHM_TEST001_T4.ipynb` dosyasını Colab'da açın ve T4 GPU seçin.
2. Tek hücreyi çalıştırın. Drive sorusuna E veya H yazın. H seçilirse kayıt yereldir ve ZIP olarak indirilir.
3. Sonunda açık depoya gidecek dosyalar listelenir. E yazmazsanız hiçbir şey yayımlanmaz.

Drive, GitHub hesabı veya erişim anahtarı olmadan deney tamamlanır. Yayın için Colab Secrets içine yalnız bu depoda Contents okuma/yazma izni olan `QHM_GITHUB_TOKEN` eklenir.

| Ayar | Varsayılan | Anlamı |
|---|---|---|
| KIP | GERCEK_T4 | PROVA_CPU yalnız yazılım denetimidir; kilitli tohumları açmaz |
| DRIVE | SOR | E ise Drive bağlanır; bağlanamazsa deney durur |
| GITHUB_YAYIN | SOR | Dosya listesi gösterildikten sonra sorulur |
| SADECE_GITHUB | H | E ise bitmiş kaydı yayımlar; GPU gerekmez |
| DEVAM | E | Yarım koşunun yalnız eksik parçalarını yapar |
| YENI_DENEY | H | E ise ayrı koşu açar, eskiler kalır |
| TEMIZ_AG_YAYIN | H | E ise eğitilen küçük ağların temiz ağırlıkları da yayımlanır |

## Komut satırı

    python QHM_TEST001_T4.py --kip PROVA_CPU
    python QHM_TEST001_T4.py --kip GERCEK_T4 --drive H --github H
    python -m pytest -q test_qhm_001.py

Gerçek koşu için CUDA uyumlu bir PyTorch kurulu olmalıdır. Küçük ağ yalnız NumPy kullanır; prova için PyTorch veya Transformers gerekmez.

## Yeniden üretim

Panel, tohumlar, olay metinleri ve bütün ayarlar kaynak kodun içindedir. Aynı NumPy sürümünde sonuçlar aynı çıkar. Başka işlemci veya NumPy sürümünde son basamaklar, seyrek olarak da sınırdaki bir karar değişebilir.

## Paket notu

PyPI, Transformers 4.57.6 sayfasında bu sürümün köken bilgisinin eksik olduğunu yazıyor. Sürüm görev belgesinde sabitlendiği için korundu; Hugging Face anahtarı bu sürece hiç verilmez.

## Dosyalar

- `QHM_TEST001_T4.py`: tek kanonik kaynak. Defter bundan üretilir.
- `test_qhm_001.py`: kabul testleri.
- `DENEY_PLANI.md`: ölçümden önce sabitlenen plan. Metni kaynak kodun içindedir.
