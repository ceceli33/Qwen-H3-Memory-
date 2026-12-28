# Uzak iki grup buluştuktan sonra zayıf kanıtı değerlendirme

**Bağımsız tanı deneyi.** Burada doğru iki grup zaten birbirine ulaşmış durumda. Yalnızca bir kez aday üretiyorlar. Birden fazla bağlantıya veya ağın diğer gruplarına erişimleri yok. Deney eş bulma, davranışsal ödül, tekrarlanan arama ve ağ hızı hakkında sonuç vermez.

Her tarafta bağımsız dört ikili işaret var. Her adımda tek gözlem ve ±1 sonuç üretiliyor. Doğru işaretler ve çarpımlarının yönü rastgele. Her denemede taraflar 64 gözlemden sonra 16 ikiliden en yüksek mutlak uyuma sahip olanı, uyumun işaretiyle birlikte aday gösteriyor. Başa baş durumda düşük adres, sıfırda artı yön seçiliyor. Bu sıralama koşulsuz bir aday üretiyor. Doğrulamaya yalnız sonraki gözlemler giriyor. Çevre, hedeften %60, %64, %71 veya %78 olasılıkla gelen sonuçları, saf gürültüyü ve dört geçici %78 ilişkisini ayrı ayrı üretiyor. Geçici ilişkide belirtilen adım sayısı bittikten sonra sonuçlar adil kura.

## Beş doğrulama kuralı

A, B, C ve D aday belirlendikten sonraki ardışık, kesişmeyen 64'lük bloklar. Her bloğun puanı doğru sayısından yanlış sayısı çıkarılarak hesaplanır. Bir denemede doğrulama en çok bir açılma üretir.

| Yöntem | Kabul koşulu | En erken açılma, gözlem sayısı |
|---|---|---:|
| short | A ≥ 28 | 128 |
| long | A+B+C+D ≥ 56 | 320 |
| recent | long geçer, A > 0 ve C+D ≥ 16 | 320 |
| tail | recent geçer, D ≥ 12 | 320 |
| both_tail | tail geçer, C ≥ 12 | 320 |

Kısa ve uzun toplam eşikleri adil kura altındaki standart sapmanın 3,5 katı. Ayrık sayım nedeniyle tam yanlış kabul olasılıkları eşit olmak zorunda değil. Son blok denetimi eski kanıtın tek başına güncel geçerliliği belirlemesini sınırlar. Eşikler birer tasarım seçimi. Genel en iyi oldukları gösterilmedi.

## Sonuçlar

İki başlangıç kümesi 50.410.001 ve 51.410.001'den başlar. Her kümede 32.768 farklı başlangıç var. Aynı deney numarası bütün koşullarda aynı gizli kimliği, işaretleri ve sonuç kuralarını kullanıyor. Her sütunun paydası 65.536. Sütunlar birbirinden bağımsız örnekler olarak toplanmaz.

| Yöntem | %64 sürekli, doğru açılma | Saf gürültüde açılma sayısı | 128 adım geçici, açılma | 192 adım geçici, açılma | 256 adım geçici, açılma |
|---|---:|---:|---:|---:|---:|
| short | %6,89 | 21 | %89,87 | %89,87 | %89,87 |
| long | %49,66 | 24 | %10,39 | %86,44 | %99,13 |
| recent | %48,94 | 22 | %4,88 | %9,08 | %96,87 |
| tail | %42,47 | 14 | %2,33 | %3,94 | %8,36 |
| both_tail | %36,34 | 10 | %0,58 | %0,69 | %8,36 |

%64 koşulunda 37.806 adayın kimliği ve yönü doğru seçildi. Doğru adaylardan 4.513'ü kısa doğrulamada, 32.542'si uzun doğrulamada, 27.832'si son bloğu denetleyen tail yönteminde kabul edildi. Tanışmanın ilk 64 örneğindeki yanlış aday seçimi, tek adayla çalışan bütün yöntemler için üst sınır getiriyor. Kısa yöntem 192 gözlem daha erken cevap veriyor. Yalnızca ilk 128 örneği gören bir yöntem bu süre boyunca aynı sonuçları veren sürekli ve geçici ilişkiyi ayıramaz. Kısa yöntemin geçici koşuldaki açılması o anda yararlı olabilir. Burada kalıcı kimlik olarak kabul etme riski ölçülüyor. Sonradan bırakma yok.

**Yorum.** Uzun birikim zayıf kanıtı görünür kıldı. Yakın geçmiş denetimi geçici ilişkilerdeki açılmayı azalttı, zayıf sürekli ilişkiyi de daha sık reddetti. Çok sayıdaki tekrarlı görüşmede tek denemelik düşük yanlış açılma oranı birikebilir. Ağ düzeyinde ayrıca ölçülmeli.

## Yeniden üretim

```sh
gcc -std=c11 -Wall -Wextra -Werror -O3 evidence50.c -o evidence50
./evidence50 > evidence50.csv
```

CSV'de check_after_contact aday seçildikten sonraki doğrulama uzunluğu, first_possible_open ilk gözlemden itibaren kabul için gereken toplam örnek sayısı. Reddedilen aday açılmıyor. correct_nomination ve correct_persistent kalıcı koşuldaki doğru yönlü kimlik sayıları. other_opens kalıcı doğru kimlik dışında bütün açılmalar. conditional_accept_pct doğru adayların kabul yüzdesi. opened_pulse_identity geçici kimlikle aynı yöndeki açılmalar. Tanımsız oran veya geçici koşula özgü olmayan kimlik sayısı −1 ile gösterilir. Derleyici optimizasyonundan bağımsızlık kontrolü için aynı kaynak yerel olarak tanımsız davranış denetimiyle de çalıştırıldı.
