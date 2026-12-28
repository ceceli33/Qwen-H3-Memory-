# Bir grubu adresini bilmeden bulma

Bu küçük CPU deneyi **yalnız ilk teması** ölçer. Hedef, halkanın tam karşısındaki iki gruptan birinin ötekine gerçekten istek göndermesi. Doğru adresi bir başkasından duymak başarı sayılmaz. Deneyde ödül, bağlantı öğrenme ve budama yok. Bu sayılar birleşik ağın doğruluk sonuçları olarak kullanılamaz.

## Dört yöntem

Her grubun tur başına tek istek hakkı var. Simülatör grubun adresini ve iki halka komşusunu başlangıçta sağlar. Halkadaki adresler her denemede rastgele permütasyonla dağıtılır. Sayısal adresler topolojik yakınlığı bildirmez.

- **ring** yalnız iki halka komşusundan birine istek gönderir.
- **pull** iki sabit komşuya ek olarak altı geçici adres tutabilir. Bir turda her grup yerel defterinden rastgele bir alıcı ve bağımsız olarak o turdaki tüm isteklere vereceği tek bir adres önerisi seçer. Gönderici alıcının önerisini alır. Kendisine ait veya kayıtlı adresleri atlar. Alan doluysa altı geçici adresten birini rastgele değiştirir.
- **reply** aynı işlemlere ek olarak o tur kendisine istek gönderenlerden birini hatırlamayı dener. Gelen k’ncı isteğin göndericisi 1/k olasılıkla geçici seçim olur. Tur bitiminde son seçim, yukarıdaki kayıt kuralıyla deftere girer. Alıcının bütün göndericileri listelemesi gerekmez. Gönderici kimliğinin istek üstbilgisinde bulunduğu varsayılır.
- **direct** adreslerin 0 ile N−1 arasında boşluksuz olduğunu bilir. Kendi adresi dışındaki herhangi bir adresi doğrudan seçebilir. Bu güçlü kontrolün ayrıcalığı bütün adres alanını bilmesidir.

pull ve reply seçim fonksiyonları grup sayısına, diğer defterlere veya hedef kimliklerine erişmez. Simülatör turların başında yerel çıkışları hazırlar ve istekleri doğrudan iletir. Bu, modelde bilinen bir adrese tek adımda mesaj gönderebilen bir iletişim altyapısı varsayar. Fiziksel olarak halkadan başka iletim yolu yoksa uzak bir adrese ulaşmanın çok atlamalı maliyeti burada ölçülmez. Her turdaki bütün grupların simülasyon döngüsü ve zamanlama ortaktır. Bütün grup çiftlerini değerlendiren bir eşleştirici yoktur.

## Ayrılmış ölçüm

Her ölçekte 256 başlangıç, her başlangıçta en çok 4N tur var. Aynı başlangıçtaki kollar ilk halka düzenini paylaşır. Farklı tüketim nedeniyle ilerleyen rastgele seçimler birebir eşlenmez. İlk geliştirme koşularından sonra iki değişiklik yapıldı. Ardışık kaydırılmış rastgele sayı dizilerini önlemek için her düğümün başlangıç değeri ayrıca karıştırıldı. Tek yönlü önerilerin dağılımını iyileştirmek için reply eklendi. Geliştirme koşuları tabloda yoktur. Tablonun başlangıç değerleri CSV'deki seed0 ile başlar ve birer artar.

| Grup | Tur sınırı | ring | pull | reply | direct |
|---:|---:|---:|---:|---:|---:|
| 16 | 64 | 0/256 | 244/256 | 246/256 | 256/256 |
| 64 | 256 | 0/256 | 224/256 | 234/256 | 256/256 |
| 256 | 1.024 | 0/256 | 97/256 | 234/256 | 256/256 |

**256 grupta istekte bulunanı da hatırlamak fayda sağladı.** İlk 256 turda yalnız 75/256 reply dünyası hedefe ulaştı. 234/256 sonucuna ulaşmak için daha uzun bütçe gerekti. Küçük ölçekte ek kural her zaman daha hızlı olmadı. Örneğin 16 grupta pull ortalama 29,38, reply 30,86 tur sürdü. Doğrudan rastgele adres seçimi her ölçekte daha erken sonuç verdi.

## Maliyet ve tekrarlama

256 grupta reply için ortalama 465,00 tur, 119.041 istek ve 238.082 bayt ek adres önerisi hesaplandı. direct için 126,55 tur ve 32.396 istek gerekti. Bunlar tüm ağın ilk karşılaşmaya kadar yaptığı işlemlerdir. İki baytlık adres önerisi dışında başlık, taşıma ve paket kaybı hesaba katılmadı. Öneri baytlarının sıfır olması trafiğin sıfır olduğu anlamına gelmez. pull ve reply gruplarının adres defteri 16 bayt, sayaç 2 bayt, yerel rastgele sayı durumu 4 bayt tutar. Yapı hizalaması, geçici istek alanları ve simülatör bu toplama dahil değildir.

CSV sütunlarında met, 4N tur içinde buluşanların sayısıdır. by_n ise N tur içinde buluşanları sayar. capped_mean hesabı, buluşmayanları 4N turda keser. p50 ve p90 bütün dünyalar üzerinden hesaplanır. Yeterince dünya buluşmamışsa −1 yazılır. Hedef bilmeyen yerel kodun kendi başına ne zaman duracağını ölçmüyoruz. Denetçi ilk temas kaydını alınca o dünya için ölçümü kapatıyor.

```sh
gcc -O3 -std=c11 -Wall -Wextra -Werror contact50.c -o contact50
./contact50 > contact.csv
```

Ayrı denetimde GCC -O2 ve tanımsız davranış kontrolüyle aynı CSV üretildi. Uygulama kendine gönderimi ve erişilemeyen bir halka uzaklığında erken teması hata sayar.
