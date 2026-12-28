# QHM · Düşük maliyetli öğrenme araştırması 01–60

**Bir sinir grubu hangi uzaktaki eşi çağıracağını deneyiminden öğrenebilir mi?** 51–60'ta tekrar eden ve gözlenebilir bir ihtiyaç ipucuyla ilk isabet %76,72 oldu. Rastgele seçim %6,23 aldı. Hedef her tur bağımsız değişince öğrenen yöntemin isabeti %6,30’a indi. Bu sonuç, adresleri önceden tanımlı küçük bir sistemde elde edildi.

[Sonuç ve sınırlar](51-60/SONUC.md) · [01–50 aşama günlüğü](GECMIS.md) · [51–60 aşama günlüğü](51-60/README.md) · [Veri ve yeniden üretim](REPRODUCE.md) · [Makinece okunur dizin](experiments.json) · [Lisans](../../LICENSE.md)

Altı bağımsız CPU araştırma paketi. 60 numara yürütme aşamalarını sayar. Bir modelin ardışık 60 eğitim dönemi veya 60 bağımsız doğrulama iddiası yok. Her paket kendi kaynaklarını, planlarını, kırmızı takım notlarını, çalıştırma günlüğünü, iki koşunun verilerini ve defterini içerir. Kişisel veri, ağırlık veya dış hizmet gerekmez. Ana QHM deneylerinden ayrı tutuldu.

## Deney haritası

| Aşamalar | Bulgular ve açık sorun | Tekrar |
|---|---|---|
| [01–10](01-10/SONUC.md) | Bitler halinde biriktirme, tek tek sayımın sonucunu korudu. Uyuyan bağın yeniden etkinleşmesi gecikti. | [Colab 10](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/01-10/QHM_10_CPU.ipynb) |
| [11–20](11-20/SONUC.md) | FAST geçici eski bilgiyi kullandı. ACTIVE hız hedefini kaçırdı. | [Colab 20](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/11-20/QHM_20_CPU.ipynb) |
| [21–30](21-30/SONUC.md) | Eski bilgi artık geçersizken karar üzerindeki etkisi yaklaşık %92 azaldı. Gerçek dönüşün erken kazancının %76–78'i korundu. | [Colab 30](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/21-30/QHM_30_CPU.ipynb) |
| [31–40](31-40/SONUC.md) | WEAVE güçlü iki ucu üç evrede 381/384 dünyada buldu. Zayıf ilişkide üç evre başarısı 0/384. | [Colab 40](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/31-40/QHM_40_CPU.ipynb) |
| [41–50](41-50/SONUC.md) | LOCAL iki komşudan yola çıkarak uzak eşleri keşfetti. İlk evrede olası 120 çiftin ortalama 118,76'sına temas edildi. | [Colab 50](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/41-50/QHM_50_CPU.ipynb) |
| [51–60](51-60/SONUC.md) | Tek öğrenilen istekle %72,31 erişim. Dört rastgele istekle %24,95. Kural değişiminde eski rota ilk 16 turda zarar verdi. | [Colab 60](https://colab.research.google.com/github/ceceli33/Qwen-H3-Memory-/blob/main/arastirma/dusuk-maliyet-01-60/51-60/QHM_60_CPU.ipynb) |

## Yerel çalıştırma

Linux ortamında GCC, binutils, UBSan, sh, awk ve GNU coreutils gerekir. Proje kökünden şu komut ilk olarak mevcut kayıtların bütünlüğünü doğrular ve 51–60'ı başlatır.

```sh
cd arastirma/dusuk-maliyet-01-60
sh run_all.sh 51-60
```

Tüm 60 aşamayı sırayla tekrarlamak için aynı dizinde `sh run_all.sh` çalıştırın. Yalnız mevcut teslimi doğrulamak için `sh verify_all.sh` kullanın. Sonuçlar yeni bir replay dizinine gider. Ana akış kayıtlı ham dosyaları değiştirmez. Bilimsel FAIL satırları korunur. Derleme ve bütünlük hataları çalışmayı durdurur.

## Bir sonraki araştırma sorusu

41–50'nin kendiliğinden edindiği adresler ile 51–60'ın öğrenilen tercihleri tek ağda birlikte çalışmadı. Öncelik, hazır ihtiyaç ipucu olmadan yerel tahmin hatasının işe yarayıp yaramadığını sınamak. Aynı iletişim bütçesinde yeni adrese ilk erişim, kural değişiminden sonraki ilk 16 tur, zayıf kanıt ve toplam durum boyutu birlikte ölçülmeli. Bu devir kaydı yeni bir koşu sonucu değildir.
