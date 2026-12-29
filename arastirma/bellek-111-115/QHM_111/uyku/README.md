# QHM 111 · Uyuyan gruplar ve uzak yol

**Bağımsız CPU alt deneyi.** Üç beceride iki yedek eski beceriye dönüşü kolaylaştırdı. Dört beceri sırayla tekrarlandığında iki yedek, yedeksiz yöntemin gerisinde kaldı. Seyrek akışta uyku işlem süresini kısalttı. Bütün girişler değiştiğinde belirgin hız kazancı görülmedi.

QHM 100’deki seçici hesaplama ve iki yedek fikriyle sıfırdan kurulmuş küçük bir benzetimdir. QHM 100’ün özgün koşusunu yeniden üretmez. Bu ölçüler QHM 111’in diğer deney kollarına eklenmemelidir.

## Ne yapıyor?

- Çevrimli 4 × 4 × 4 ağda her grubun altı eksen komşusu ve iki uzak hedefi vardır. Uzak hedefler, koordinatlara mod 4 altında (2, 2, 2) veya (2, 2, 0) eklenerek hesaplanır. Güncel giriş oradan doğrudan okunur. Ara düğüm çalıştırılmaz.
- Bir karar için tek kaynak okunur. Kaynağın beş adet 32 bitlik girdi sözcüğünden bir çoğunluk nöronu 32 ayrı ikili karar üretir. **32 bitin tamamı doğruysa** paket doğru sayılır. Bir grubun doğru kaynağı gizlidir. Her grup önce bir yola sahiptir. Bütün tahminler sabitlendikten sonra doğru çıktı paketi görünür olur. Hatalı grupta bir ek aday denenebilir. Önceki iki yol aday sırasının başındadır. Adayın bütün bitleri tutarsa bir sonraki karede kullanılır. Yol seçimi deneyimle değişir. Aday sırası ve nöron eşiği önceden tanımlıdır.
- Kaynak değişince ters listedeki alıcılar uyanır. Yeni bir sonuç, uyuyan grubun önceki tahminine itiraz edebilir. İlk uyandırma ve öğrenme ayrı çalışır. Hatalı grup sonraki karede yeniden denenir. Aynı karede yinelenen bildirimler bit maskesiyle birleştirilir. Bir grupta bir karar ve en çok bir sonuç sonrası deneme vardır.
- Olay kimliği bu eşzamanlı testte kare sırasıdır. Her karenin kuyrukları ayrıdır. İki karşılıklı uzak yolun aynı olayı tekrar ilettiği bağımsız kontrolde iki halkadaki sekiz gruba birer kez ulaşıldığı doğrulanır. Ana görevde kaynaklar dışarıdan gelir. Özyinelemeli sinyal yayılımı, gecikmiş veya kopyalanmış yanlış sonuçlar sınanmadı.

## Ölçülen sonuçlar

24 başlangıçta 12 × 128 kare ve kare başına 64 grup kullanıldı. Başlangıçlar 111000–111023. Her satırda aynı hesapla tam ve uyuyan iki yürütme var. Ana kolda üç beceri ve iki yedek kullanıldı. 2.359.296 kararın 2.305.543’ü doğruydu (%97,72).

| Değişen grup | Tam tahmin | Uyanarak tahmin | Tam CPU | Uyku CPU | Süre oranı |
|---|---:|---:|---:|---:|---:|
| 4/64 | 2.359.296 | 199.311 | 32,544 ms | 16,132 ms | 2,017 |
| 64/64 | 2.359.296 | 2.359.296 | 23,798 ms | 23,969 ms | 0,993 |

Seyrek akışta 126.600 tahmin uzak yoldan yapıldı. 15.815 kez yalnızca sonuç değişimi uyandırdı. 148.925 bildirim mevcut iş ile birleşti. İlk tahmin çağrıları %91,55 azaldı. İki sürümün de yaptığı 53.753 ek aday denemesi sayılınca düşüş %89,51 oldu.

| Beceri | Yedek | Uzak yol | Tüm kararlar | Dönüşte ilk 64 kare |
|---:|---:|---|---:|---:|
| 3 | 2 | Açık | %97,72 | %96,88 |
| 3 | 0 | Açık | %95,61 | %91,16 |
| 4 | 2 | Açık | %95,49 | %90,59 |
| 4 | 0 | Açık | %96,11 | %92,16 |
| 3 | 2 | Kaldırıldı | %33,17 | %33,33 |
| 3 | 2 | İki farklı uzak hedef | %33,13 | %33,33 |

Tam paket doğrulukları iki yoğunlukta da aynı çıktı. Beceri, doğru kaynak adresinin değişmesidir. Üç becerinin biri yakın ve ikisi uzak, dördüncü beceri yakındır. Her grup kendine ait sabit bir sırayla becerilerini döndürür. Dönüş ölçümü ilk çevrim bittikten sonra her dönemin ilk 64 karesini içerir. Üç beceride 884.736, dört beceride 786.432 karar puanlanır. Dördüncü beceriye gelindiğinde etkin yol ve iki yedek her beceriyi barındıramaz. Eski iki yolun öncelik alması aramayı uzatabilir.

**Yorum sınırı.** Uzak kaynağa erişim görevin içine yerleştirildi. Kaynak kaldırıldığında veya iki uzak aday başka bağımsız kaynaklara yöneltildiğinde aranan bilgi erişilemez. Bu kontrol doğrudan erişimin kullanıldığını gösterir. Üç boyutun başka yerleşimlerden üstünlüğü, çok adımlı yönlendirmenin yararı ve güvenilmez ödülde anı koruma için ayrı deney gerekir.

## Denetim, bellek ve süre kapsamı

12 eşlenmiş koşulda 28.311.552 karar ve 442.368 kare sonrası durumun tamamı iki yürütmede eşleşti. Her karenin sonunda 2.576 baytlık durumun tüm baytları karşılaştırıldı. Her koşul ve başlangıçta 513. kareden sonra uyuyan ağın durumu RAM’de bir kopyaya aktarıldı, nesne sıfırlandı ve kopya geri açıldı. Toplam 288 geri yükleme yapıldı. Veri akışı dışarıda korunur. Diske öğrenci kaydedilmez.

- Ağ durumu 2.576 bayt. Bunun 512 baytı ters listedir. Salt okunur bağlantı tablosu 512 bayt. İki geçici kuyruğa 32 bayt ayrılır. Bu üç kalemin toplamı 3.120 bayt.
- Sayaçlar 104 bayt ve dış girdi ile hedefleri taşıyan kare 1.536 bayttır. Zaman ölçümü için oluşturulan akışlar, işlem yığını, program ve işletim sistemi bu toplama dahil değildir. Ölçüler C++ nesnelerinin bu derlemedeki boyutlarıdır.
- Tek iş parçacığında yedi ölçümün ortancası verildi. Çalıştırma sırası dönüşümlüdür. Oran tam süre bölü uyuyan süredir. Eşlenmiş oranlar seyrek akışta 1,844–2,599, yoğun akışta 0,927–1,204 arasındaydı. Bunlar en küçük ve en büyük ölçümlerdir.
- Zamanlama ağın başlatılmasını, girdi değişimi taramasını, yönlendirmeyi, kuyrukları, tahminleri, puanlamayı ve sonuç sonrası öğrenmeyi kapsar. Akış üretimi, durum karşılaştırması, RAM geri yükleme denetimi ve dosya çıktısı zamanlamanın dışındadır. Her iki yürütme de her karede girdileri ve sonuçları tarar. Sadece uyanan gruplarda tahmin hesaplanır.

## Tekrar

Linux ve GNU C++ 14.2.0 ile sınandı. Bu dizinde çalıştırın. Harici veri veya çevrimiçi erişim gerekmez. Denetimler açık kalmalıdır.

```sh
g++ -std=c++17 -O3 -Wall -Wextra -pedantic uyku.cpp -o uyku
./uyku > tekrar.json
```

[Ölçümler](ozet.json) içinde her satır bir karşılaştırmadır. CPU ve duvar saati süreleri yükle değişebilir. Farklı standart kitaplıklar karıştırma sırasını değiştirebilir.
