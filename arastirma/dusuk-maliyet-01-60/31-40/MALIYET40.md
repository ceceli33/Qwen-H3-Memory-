# CLOCK'un aynı kararlarını daha az işlemle üretme

Bu deneyde öğrenme kuralını ve eşikleri koruyoruz. Amaç aynı sonuçları elde ederken CLOCK'un seçim ve güncelleme süresini en az yarı yarıya azaltmak. Hızın hangi bölümden kaynaklandığını görebilmek için iki ek kol var.

## Beklenti ve çalıştırma

İki kümede ayrı ayrı sıfır karar ve durum farkı, en çok 56 bayt kaydedilebilir öğrenci ve toplam CPU süresinde QUICK / CLOCK ≤ 0,50 isteniyor. 7/8 ve 15/16 örtüşmelerin her birinde gerçek dönüşte son doğru etkinlik en az 90/96, yanıltıcı koşulda herhangi bir yanlış etkinlik en çok 4/96 olmalı. Davranış koşulları aynı öğrenme kuralının önceki çalışmayı sürdürüp sürdürmediğini denetliyor. Yeni hesap düzeni kötü bir öğrenme kararını da aynen taşır.

```sh
gcc -std=c11 -O3 -Wall -Wextra -Werror benchclock.c -o benchclock
./benchclock 13311001 > clock1.csv
./benchclock 14311001 > clock2.csv
```

Her başlangıçta sekiz görev, her görevde 96 kök ve 4.096 karar var. Görevler aynı kökleri paylaşır. **768 yaşam, 96 bağımsız başlangıca bağlıdır.** Öğrenici karar öncesinde iki girdi, eşitlik kurası ve keşif bilgisi görür. Sonuç yalnız seçilen girdi için verilir. Adres, gizli ilişki, değişme zamanı ve kazanma olasılıkları denetçide kalır. İlk altı görev önceki red30.c üreticisinden gelir. Son ikisi, evidence.c içinde kurulan seyrek ayrışmayı tekrarlar. Örtüşme seçeneğin üretimindeki olasılıktır. Öğrencinin seçtiği eylemlerdeki gerçekleşmiş oran farklı olabilir.

## Hesap düzeni

1. CLOCK her sekiz gözlemde güveni, her 32 gözlemde uzun izleri değiştirir. Aradaki sekiz karar aynı oy tablosunu kullanabilir. Gelecekteki bir girdiyi veya ödülü beklemek gerekmez. 16 yüksek öncelikli bit ve 16 düşük öncelikli bit, tek bir 32 bit sözcüğe yerleşir. Bir girdi için ilgili iki bit 65.536 ve 1 değerlerini temsil eder. Başat bit küçük oyu geçer. İkinci seçeneğin puanına eşitlik kurası eklenerek sıkı büyüklük karşılaştırması yapılır. 1 puan gerideki ikinci seçenek eşitleşse bile sıkı karşılaştırmada kazanamaz.
2. Seçilen girdinin dört biti, birer bayta bir bit gelecek şekilde sözcüğe açılır. Sekiz adımda her bayt kendi işaretinin zaman dizisi olur. İkinci geçici sözcük seçilmiş ödülleri biriktirir. Her sekizlinin sonunda beş düzlem birden kaydırılır. Bir sonraki karar öncesinde güven ve gerekiyorsa uzun izler güncellenir.
3. Bir alt grupta n örnek, a pozitif aday işareti, b pozitif ödül ve c birlikte pozitif gözlem olsun. Merkezlenmiş oyun payı `4 × (n × c − a × b)`, değişkenliğin payı `4 × a × (n − a)` olur. İkisi aynı sayımları paylaşır. Her birini n'ye bölüp önceki işaretli yuvarlamayı koruruz. n sıfır veya bir ise ikisi de sıfırdır. Sekizli sayımda her dört bitin 1 sayısı sabit bir sözcükten okunur.

**CLOCK** eski seçim ve öğrenme hesabıdır. **WORD** sekiz seçim için tek karar sözcüğü kullanır, özgün öğrenme hesabını her adımda çağırır. **ONLINE** aynı yeni merkezleme hesabını kullanır, her adımda tabloyu yeniden okur ve seçilen bitleri doğrudan durumuna yazar. **QUICK** hem sözcüğü hem sekizli birikimi kullanır. Her kol için aynı seçim sağlama toplamı hesaplanır. Kolların süre farkları birden çok işlem ve derleyici davranışına bağlıdır. Farklar doğrudan toplanamaz.

## Durum ve süre neyi kapsıyor?

QUICK, her sekizli ortasında bile `fc_append` ile bekleyen 1–7 sonucu ekleyerek 56 baytlık standart Gate durumuna dönüştürülebilir. `fc_online` bu durumdan hemen devam edebilir. Sekizli dolduğunda `fc_finish8` doğrudan kullanılır. Denetçi her ara kopyanın tüm anlamlı alanlarını özgün CLOCK ile karşılaştırır ve sonraki adımı o kopyadan da çalıştırır. Her kümede 3.145.728 seçim ile aynı sayıda durum karşılaştırması vardır. Bir ayrışma olursa program hata vererek durur.

56 bayt kaydedilebilir durumun boyutudur. QUICK yürütme döngüsü ayrıca iki geçici 32 bit birikim ve bir 32 bit karar sözcüğü, indisler ile ara hesaplar kullanır. Girdi açma tablosu 64 bayttır ve öğrencilerce paylaşılabilir. Kodun, tabloların, yığının ve işletim ortamının toplam belleği bu 56 bayta dahil değil. Arada sık sık öğrenci değiştirilecekse her seferinde ara durum yazma maliyeti doğabilir. ONLINE kolu bu ihtiyaca karşı bir seçenektir.

CPU ölçümünde her görevden ilk 16 eşlenik yaşam kullanılır. Bir ısınma ve 16 zamanlı geçiş vardır. Dört yürütme kolu her görevde, her sıra konumuna dört kez gelir. Görev sırası ve kök sırası da kayar. Son satırdaki süre her geçişte sekiz görev süresinin eşit ağırlıklı ortalaması alındıktan sonra hesaplanan 16 geçiş ortancasıdır. `ratio` iki ortancanın oranıdır. `clock()` süreç zamanı, giriş okuma, seçim, güncelleme ve sağlama toplamını kapsar. Akış üretimi ve eşdeğerlik denetimi dışarıdadır. CPU süresi güç veya elektrik ölçümü sağlamaz.

`ever` ikinci sınırdan sonra R'nin herhangi bir yönde etkin görüldüğü kök sayısı, `final_same` son güncelleme dahil başlangıç yönünde etkin kaldığı kök sayısıdır. Son güncellemede ilk kez açılabilen bir aday nedeniyle ikincisi ilkini aşabilir. Terslenmede eski yönün korunması doğal hedef değildir. `qkeep` ikinci sınırdan itibaren kesintisiz ikinci ilişkiyi, `post_reward_pct` bu dönemdeki toplam ödül yüzdesini, `changes` ise aynı anda geçici kullanım engellense farklılaşacak seçim sayısını verir. `total` satırında farklı görevlerin davranış sayıları toplanmaz. Oradaki karar sayısı toplam denetim yükünü gösterir.

## Derleyici duyarlılığı ve aritmetik denetim

Geliştirme tohumu 80011001. Yerel işlemci /proc/cpuinfo içinde AMD EPYC 9V74, GCC 14.2.0. Bir pilotta -O3 ile CLOCK 14,75 ns ve QUICK 6,18 ns ölçüldü. Aynı kod ve tohumda -O3 -march=native ile 11,76 ve 6,63 ns görüldü. İkinci derlemede yarı süre hedefi kaçtı. İşlemcinin özel komutları açıkken özgün kod da hızlanabiliyor. Başka sistemlerde aynı oran garanti edilemez. -O2 ve tanımsız davranış denetimiyle zaman haricindeki pilot sütunları eşleşti.

Ek geliştirme kontrolünde 256³ olası sekizli işaret, ödül ve alt grup maskesinde eski ve yeni merkezlenmiş oy eşleşti. 32 veya daha az gözlemdeki 58.905 mümkün ortak sayım düzeninin tamamında hem oy hem değişkenlik eşleşti. Bu denetimi yeniden üretmek için aşağıdaki kodu aynı dizinde ayrı bir C dosyası olarak derleyebilirsiniz.

```c
#define main testred
#include "red30.c"
#undef main
#include "evidence.h"
#include "fastclock.h"
static unsigned low(int n){return n==32?~0u:(1u<<n)-1u;}
int main(void){
 int count=0;
 Gate g={0};evidence_step(&g,1,1);
 for(int n=0;n<=32;n++)for(int a=0;a<=n;a++)for(int b=0;b<=n;b++)for(int c=0;c<=b&&c<=a;c++){
  if(a+b-c>n)continue;
  unsigned x=low(a),y=low(c)|(low(a+b-c)^low(a));
  int mass=0,m=fc_part(x,y,low(n),&mass);
  if(mass!=information(x,low(n))||m!=residual(x,y,low(n)))return 2;
  count++;
 }
 for(unsigned x=0;x<256;x++)for(unsigned y=0;y<256;y++)for(unsigned mask=0;mask<256;mask++)
  if(fc_part8(x,y,mask)!=residual(x,y,mask))return 3;
 return count!=58905;
}
```
