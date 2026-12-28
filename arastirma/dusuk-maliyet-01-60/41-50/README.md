# QHM 41–50 · Çalıştırma ve devir

Önce SONUC.md ve PLAN50.md dosyalarına bakın. Bu bağımsız araştırma kolunda ağırlık veya dış veri yok. 31–40 paketinin bridge.h, cover.h ve weave.h dosyaları WEAVE karşılaştırmasını sağlar. Ana öğrenci node.h ve net.h içinde, bağımsız çekirdek derleme kontrolü core.c içinde. Öğrenme C11, yardımcı çalıştırma ve raporlama bash uyumlu POSIX kabuk ve awk. Python yalnız defteri başlatmak ve dosya işlemleri için kullanılır.

## Tek komut

Linux üzerinde GCC, binutils, standart kabuk araçları, sha256sum ve GCC tanımsız davranış denetimi gerekir. Arşivi açın. Dizin içinde şu komut tüm ana hattı yürütür.

```sh
sh execute.sh
```

Aşamalar bağımlı olarak ilerler. Her aşamanın başarıyla çalışması sonrakini tetikler. Teknik hata zinciri durdurur. Araştırma hedeflerini kaçırmak FAIL olarak yazılır ve kayıt korunur. Yürütme yeni bir dizin oluşturur. İsteğe bağlı ilk argüman yeni dizinin adıdır.

| Aşama | İş |
|---|---|
| 41 | Kaynak ve harici simge denetimi, derleme |
| 42 | Kopuk bileşenler, sıra ve adres denetimi, iki derleme karşılaştırması |
| 43 | 16, 64 ve 256 düğümde ilk temas |
| 44 | Zayıf ve geçici kanıt |
| 45 | Birinci doğrulama kümesi |
| 46 | İkinci doğrulama kümesi |
| 47 | Kopyalar ve sahte bağlar |
| 48 | CPU süreleri |
| 49 | Eşleştirilmiş farklar ve özetler |
| 50 | Ölçütler, yürütme günlüğü ve sağlama toplamları |

Ek gözlem için `sh audit/run.sh` çalışır. Yeni 192 başlangıçta yalnız ilk güçlü evrenin tam bloklarında arama çağrılarını pasif olarak sayar. Sonuçlar audit/pilot içinde. Ek deney ana hattın karar ölçütlerine katılmadı. Dağıtılan sonuçlar için `sh verify.sh` özetleri ve tekrarlanabilirliği denetler.

QHM_50_CPU.ipynb içinde on aşama gömülüdür. Tek kod hücresi E/H sorar. H yalnızca oturumda arşiv oluşturur. E ayrıca Google izniyle yeni Drive klasörüne çıktı alır. Ek pasif gözlem ZIP içindedir. Defterin H seçeneği yerel ortamda denendi. E seçeneği ve Google Colab sunucusu üzerinde canlı çalışma denenmedi.

## Kanıtlar

final01 doğrudan çalıştırma, final02 defterin yerel tekrarı. Aynı başlangıçlarla doğrulama örneklem sayısını artırmaz. Denetim ve ana sonuçlar birebir eşleşti. Süreler değişebilir. flow.log geçişleri, results.sha256 CSV özetlerini saklar. Kök dizindeki özetler sürüm bütünlüğünü denetler, dış zaman damgası sayılmaz.

- raw1 ve raw2 her başlangıç × görev × yöntem × evre için bir satır içerir. summary dosyalarında exact evre sonu doğru dünya sayısı, all3 üç evresi de doğru dünya sayısı, any_life yaşamda hiç bağ kuran dünya sayısıdır. Son iki değer evrelerde tekrarlanır. Üç kez toplanmaz. Zamanlar adım, early ilk 512, tail son 1.024, cut tüm oyların geçici olarak susturulması ile yüzde puan farkıdır. first ilk tam eşleşmeye kadar gecikme, en fazla evre uzunluğu. Denetim her 32 adımda ve evre sonunda yapılır. noise ve burst için amaç evre sonunda bağ bulunmamasıdır.
- FIXED ilk komşularla sınırlı. DIRECT adres uzayını biliyor. BRIEF doğrulama süresini kısaltıyor. SHAM rastgele eğitim ödülü alıyor. SPARSE boş düğüm başına tek istekle çalışıyor. EVENT etkin oyları bir bit maskesiyle takip ediyor. DENSE boş düğüm başına tüm eşleri inceliyor. WEAVE önceki tek bağ yöntemi.
- diff dosyaları B içindeki eşleştirilmiş farkları ve örnek standart hatasıyla yaklaşık %95 aralıkları, time süre tekrarlarını, cpu ortancaları, verdict kararları içerir. Kontrol kollarının aynı görevde aldığı ödüller ayrı ayrı kendi eylemleriyle üretilir.
- Dört kişilik görev dağılımında ana yürütücü yerel ağı, karşılaştırmaları, otomasyonu ve izleme deneyini kurdu. Üç uzman ilk temas, kanıt birikimi ve kırmızı takım deneylerini geliştirdi. Bağımsız yöntemleri TEMAS50.md, KANIT50.md ve RED50.md açıklar.
