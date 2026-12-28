# Kırmızı takım • AVUL 5A’dan QHM’ye

**28 Aralık 2026.** İlk araştırma sorusu, seyrek karar veren bir ağın arşiv ve denetim işini de seyrekleştirip seyrekleştiremeyeceği. Bağın hesap yükü, öğrenme maliyeti, eski beceriye geri erişim ve yanlış uyanma ayrı ölçülmeli.

## Üç farklı başarısızlık

| Gözlem | Neden önemli | Ayırıcı sınama |
|---|---|---|
| T40 ana dönüşte %13,34 daha az yeni ilişki terimi, buna rağmen 2,769 → 3,522 saniye CPU | Bir bağı değerlendirme dışında tutmanın da bedeli var. Bu süre, denetim için alınan kopyalar dahil tam sürecindir. Farkın ne kadarını arşiv taramasının doğurduğu tek başına bu ölçümden çıkarılamaz. | Tam süreç, yalnız öğrenci ve denetim ek yükünü ayrı raporla. |
| T39, T40 ek denetiminde uzun tek ilişkide 1/8 tam döngü, uzun ikilide 8/8 | Tek ilişkide yedi kopya bağlantıyı hiç uyutmadı. İkilide sürekli etkin kalması gereken ikinci ilişki Q da korununca başarı 3/8'e düşüyor. Q'yu geç öğrenme de bu sayıya yansıyor. T37 ve T38 aynı birleşik ölçütte 8/8. | Kaybolan R'nin yeniden erişimi, Q'nun önceden kazanımı ve korunumu ile birlikte ölçülsün. |
| T38 uzun ikilide ilk erişim ortancası 13 adım. R'nin geri gelmediği eşte 259 geçici okuma 38 kararı değiştiriyor. | Kalıcı yanlış uyanış sayısı sıfır olsa bile zayıf kanıta dayalı kararlar kullanıcıya zarar verebilir. | Aynı anda geçici yolu kapatınca değişen seçimleri ve ayrıca bu farklı seçimleri izleyen iki ayrı yaşamın ödülünü ölç. |

T40 ana tekrarında eski bağlamda T28'e göre −1,465 puan, ayrı ölçümde en güçlü sabit rakibe göre −0,897 puan kayıp var. Dönüşte ilk 128 seçimde −4,98 puan, tüm dönüşte −0,248 puan. Dolayısıyla geç gelen kazanç ilk kaybı gizleyebilir. Önceki araştırmanın son kabulü T28. Bu sayılar yeni QHM deneyinin performansı değildir.

## Kodda iki ayrı çözüm fırsatı

**1. Aynı kararın gereksiz hesaplarını azalt.** `t40.py` kilitlenmiş `t39.py` motorunu çağırıyor. `previsible` seçime temel olan karışımı hesaplıyor. `dormancy` uyuyan bağlantıları tek tek yokluyor ve etkin her grup için `leave_one_out` çağrısı yapıyor. Bu son işlem kalan bütün katkıları tekrar topluyor. `rollout` geçici yol açıkken ikinci seçimi denetlemek üzere kopya çıkarıyor. Sadece etkin bağlantıları saymak bu üç bedeli kaçırır.

Çıkarma işleminin doğrusal bir alternatifi var. Geçici karışım öncesindeki olasılık q, j grubunun yerel ağırlık toplamı m ve yerel ağırlıklı tahmin toplamı u olsun. Ortak yolun ağırlığı g, olasılığı p, j'nin ortak girdisi çıkarıldığındaki olasılığı p' ise kalan grubun yeniden ölçeklenmiş puanı

`(q - u + g × (p' - p)) / (1 - m)`

olur. Ortak girdiyi de toplamdan tek fark çıkararak hesapla. Yalnız bir etkin grup varsa özgün algoritmadaki gibi temel puanı döndür. Tüm grupların birlikte hesaplanması, yerel yol sayısı sınırlıyken ikinci dereceden doğrusal toplama maliyetine iner. Çok küçük payda, yuvarlama, eşit puanda karar ve bir grubun birden çok yolu ayrıca denetlenmeli. Yeni bellek gereksinimi, karar başına geçici birkaç sayı ile sınırlandırılabilir. Uçtan uca hız kazancı ayrıca ölçülmelidir.

Bu eşitliğin aritmetik denemesinde 20.000 yapay karışım, 2–6 grup ve grup başına 1 veya 2 yol kullanıldı. 80.000 grup çıkarımında doğrudan toplam ile en büyük mutlak fark 4,44 × 10⁻¹⁶, 0,5 eşiğinde değişen ikili karar 0. Bu deneme yalnız ağırlıklı toplam özdeşliğini sınadı. Aşağıdaki bağımsız JavaScript parçası dış paket gerektirmiyor.

```js
let seed=1, count=0, different=0, worst=0
function next(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296}
for(let i=0;i<20000;i++){
  let n=2+i%5, d=1+i%2, L=2+d*n+1
  let a=Array.from({length:L},()=>0.05+next()), total=a.reduce((x,y)=>x+y)
  let w=a.map(x=>x/total), p=a.map(()=>next()), q=p.reduce((x,v,j)=>x+w[j]*v,0)
  for(let k=0;k<n;k++){
    let joint=next(),m=0,u=0,rest=0
    for(let j=0;j<L-1;j++){
      if(j>=2+d*k && j<2+d*(k+1)){m+=w[j];u+=w[j]*p[j]}
      else rest+=w[j]*p[j]
    }
    let ref=(rest+w[L-1]*joint)/(1-m), fast=(q-u+w[L-1]*(joint-p[L-1]))/(1-m)
    worst=Math.max(worst,Math.abs(fast-ref)); different+=Number((fast>.5)!==(ref>.5));count++
  }
}
console.log({count,different,worst})
```

**2. Uyuyan yolu her adımda çalıştırmadan aday seç.** Bu, üstteki cebirsel sadeleştirmeden ayrı bir araştırma hipotezidir. Her bağlantının tek bir kimliği olsun. Etkinlikten çıkarırken ortak ve yerel katkıları birlikte kapat. Gözlenen işaretlerden küçük bir dizine git. Bir adımda en fazla bir uyuyan adayı ele al. Eylem ve sonuç görüldüğünde, o adayın öngörüsü etkin yoldan ayrılıyorsa işaretli bir tam sayı sayacını güncelle. Seçtiği eylemde daha iyi sonuç öngören sayaç yükselir. Eşitlikte değişmez. Birkaç olumlu kanıt geçici deneme açar. Daha sonraki örneklerde eski yolu ve bilgi taşımayan rakibi ayrı ayrı geçmeden kalıcı değişiklik yapma. Dizin çakışmaları ve hiç yoklanmayan adaylar için düşük sıklıkta dönüşümlü yoklama kolu kur. Dizin kurma, yoklama, tam onay ve geri alma maliyetlerini de say.

**Somut karşı örnek.** Etkin yol ve uyuyan yol seçilmiş eyleme aynı olasılığı, diğer eyleme farklı olasılığı veriyorsa seçilmiş sonucun tek başına hangi yolun doğru olduğunu göstermesi mümkün olmayabilir. Sürekli aynı eylemi seçen öğrenci bu iki dünyayı ayıramaz. Ayrı bir eşte aynı keşif bütçesiyle seçimi ara sıra değiştir. Diğer eylemin gerçekleşmeyen sonucunu öğrenciye asla açma. Toplu geri bildirimde de iki farklı iç yol aynı toplu sonucu öngörüyorsa belirsizliği kaydet. Bu karşı örnek, dizinin hızlı olsa bile doğru eski bilgiyi bulacağını varsaymayı engeller.

## Denetim kapıları

1. Aynı başlangıç, girdi ve kurayla tam tarama, uyutmasız, sabit yoğun, basit sayaç ve yeni aday karşılaştırılsın. Yalnız hesap sadeleştirmesi ile davranış değişikliğini ayrı kollarda sınayın.
2. Aynı önek ardından gerçek dönüş ABA ve dönüşsüz ABB kullanın. Tek ilişki ve ikinci bağımsız ilişkinin kesintisiz kaldığı ikili akışlar ayrı hesaplanmalı. Görev sınırı öğrenciye verilmemeli.
3. İlişki adları, işaret düzeni ve dönüş zamanı ayrı denetimde değişsin. Seçilmeyen sonuçlar ters çevrildiğinde seçim ve durum değişmemeli. Ödül gösterilmeden aynı adımdaki karar etkilenmemeli.
4. Kayıt kapatılmışsa, saklanan katsayıyı yalnız denetim kopyasında değiştirin. Erişim açılana kadar etkin seçim aracısının puanı değişmemeli. Arşivdeki yoklama skoru ve ilerideki açılma zamanı ayrı incelenmeli. Kayıttan devamda eylemler ve katsayılar karşılaştırılmalı.
5. Birincil ölçüler, karar başına toplam işlem ve bellek, tam süreç ve öğrenici CPU zamanı, ilk 128 seçim, eski göreve dönüş, kalıcı yanlış yazım ve gereksiz geçici seçimler. Her zaman aynı eylemi seçen ucuz bir kuralı elemek için ödül ve geri dönüş hedefleri de önceden sabitlensin. Aynı kuranın tekrarlarını yeni kök saymayın. Isınma sonrası sıralamayı değiştirerek aynı işlemcide tekrarlayın. CPU süresinden elektrik tasarrufu çıkarmayın.

## 32 örneği tek kelimede işleme önerisine özel kontroller

Dört ±1 işaret ve bir sonuç, 32 bitlik beş kelimede tutulursa tam blok 20 bayt ham kayıt gerektirir. Bu sayı toplam model belleğini vermez. Her işaretin +1 değeri 1, −1 değeri 0 olsun. n geçerli örnek için B, yalnız geçerli bitlerdeki 1 sayısını versin.

- Bir işaretin sonuçla çarpımları toplamı `n − 2 B(x XOR y)` olur.
- İki işaretin sonuçla üçlü çarpımları toplamı `2 B(x XOR z XOR y) − n` olur. Buradaki işaret değişimi önemlidir.
- n = 0, 1, 31 ve 32 sınırlarında geçerli maske kontrol edilmeli. 32 bitlik bir kelime 32 konum kaydırılmamalı. Sayaçların en küçük ve en büyük değerlerinde taşma ayrıca sınanmalı.
- Eşit işlem için skaler kol da aynı 32 gözlem sonunda güncellenmeli. Her tur öğrenen kol ayrıca gösterilmeli. Gecikmiş öğrenmenin etkisi ile paralel bit işleminin etkisini böyle ayırabiliriz.
- 16 girdinin tümü için puan önbelleği tutuluyorsa, güncelleme sonrası 16 puanı doğrudan hesapla karşılaştırın. Geçersizleştirme maliyeti ve kaç durumda puanın gerçekten kullanıldığı sayılsın. Dört işaretle ölçülen sonucu daha büyük girdi uzayına genellemeyin.
- C tek başına ödülü belirlediğinde, seçimin biçimi işaretler arasında bağımlılık üretebilir. En yüksek marjinal korelasyona sahip çiftin gerçek katkısını anlamak için sonraki gözlemlerde o çift kapalı ve açıkken tahmin kaybını puanlayın.

## İncelenen kaynaklar

- [AVUL 5A sonuçlar ve kabul kararları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/SONUC.md)
- [Resmî T40 tekrar kodu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/t40.py)
- [T39 hesap ve arşiv motoru](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/t39.py)
- [Ek sınama koşulları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/T40/AUDIT_PLAN.md)
- [Ek sınama ve müdahale kodu](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/T40/AUDIT_run.py)
- [Uzun, kısa, tek ve ikili sınama tabloları](https://github.com/ceceli33/Dibekgoz_0.1_-AVUL-/blob/main/deneyler/5A/T40/AUDIT_TABLOLAR.md)

## Bağımsız C denetimi • red.c

`gcc -std=c11 -O3 -Wall -Wextra -Werror red.c -o red && ./red` ile ölçüldü. Ek olarak `-O2 -fsanitize=undefined -fno-sanitize-recover=all` altında aynı bulgular elde edildi. Sınama aracı yalnız sonuçlarını yazmak için standart C çıktısı kullanır. Çekirdek koduna dokunulmadı.

| Denetim | Gözlem |
|---|---|
| Özellikler ve bit sayımı | 16 girdinin 10 özelliğinin tamamı, ayrıca 65.536 kelime eşleşti. |
| Beş kol, 8.192 adım | Seçilmeyen sonucun ters çevrilmesi, seçeneklerin ve eşitlik kurasının aynalanması, kısmi blok dahil bellek içi kopyadan devam ayrı ayrı 40.960 adımda eşleşti. |
| Paket, skaler ve ayrı hesap | 131.072 güncellemede işaretler, sayılar ve izler denetlendi. Her tam blokta 16 girdinin tümü için toplam 65.536 skor eşleşti. |
| Uyku ve dönüş | 10 kimlik ve iki yön için uyutma, aynı işaretle yeniden etkinleşme ve ters yön öğrenimi gerçekleşti. Uyku sırasında işaret ve iz değiştirildiğinde 320 puan denetiminin hiçbiri değişmedi. |
| Bozuk kayıt | Dışarıda yazılan denetleyici 100 yapısal bozulmayı yakaladı. Çekirdek `score` etkin dizine güveniyor. Maske ve dizin uyuşmazsa girdi yüklenmeden reddedilmelidir. Geçerli biçimdeki gizli işaret değişikliği bu yapısal denetimle anlaşılmaz. |

**Denetimin kapsamı.** Seçilmeyen sonuç müdahalesi ve ayna, `red.c` içindeki dinamik seçimli küçük sürücüyle yürütüldü. Ayrı deney yürütücüsünün gizli değişkenleri hiç kullanmadığına ilişkin bağımsız kaynak kodu kanıtı sağlamaz. Kopyadan devam aynı süreçtedir. Ölçüm cihazı bozuk bir dizini tahmin işlevine vermez.

### Beklenen karşı örnek gerçekleşti

Doğru işaret yalnız x₀ olsun. Seçim süreci, x₁ hep +1 olan girdileri gösterirse x₀ ve x₀×x₁ seçilmiş bütün girdilerde tamamen eşit görünür. 512 adımda paketli çekirdek ikisini de öğrendi. Dört işaretin dengeli göründüğü eşte yalnızca gerçek tekli bağ kuruldu. x₁ değeri −1 olan sekiz girdiye dönüldüğünde yanlı koldaki iki katkı birbirini sıfırladı. Bu, değiştirilmiş seçim dağılımında kararsızlık anlamına gelir. Sekiz yanlış karar anlamına gelmez. Son CSV satırındaki 8, bu kararsız girdilerin sayısıdır. Sınama bu beklenen zayıflığı gözlemezse hata verir.

**Önerilen en ucuz düzeltme.** Bir çift adayını tekli rakibinden ayıran seçilmiş gözlemler yoksa çifti geçici bırak. Tam blokta x₀×x₁ ile x₀'nın farklı olduğu örnek sayısı, x₁ sütunundaki sıfır bit sayısıdır. x₁'e göre farklılık için x₀ sütununu kullan. Ters işaretle eşleşmeyi de elemek için her iki sütundaki artı ve eksi sayılarının küçüğünü kontrol et. Sayılar tekli bit düzlemlerinden türetilebilir. Bu kapsama sınaması bağımsız güvenilirliğin kanıtı olamaz. Daha sonraki ayırt edici örneklerde çiftin ek tahmin katkısı ayrıca sınanmalıdır. Kaynak hiç çeşitlenmiyorsa aynı keşif bütçesini bu tür karşılaştırmalara ayıran bir kol kur. Mevcut deneye geriye dönük yama uygulanmadı.

## Karşı örneğe çözüm denemesi • alias.c

Aynı 32 örneklik bloktaki her ipucu çifti için iki işaretin dört birleşimine bakıldı. `PACK` özgün korelasyonu kullanır. `SUPPORT` dört hücreden biri boşsa o blokta çifte yeni kanıt vermez. `RESIDUAL` bu ilk süzgece ek olarak her hücrenin ortalama işaretli sonucunu m ve sayısını n alır. Tekli ve sabit etkileri çıkaran karşıtlığı hesaplar.

`b = (m00 − m01 − m10 + m11) / 4`

`N = 16 / (1/n00 + 1/n01 + 1/n10 + 1/n11)`

Katkı b × N’nin en yakın tam sayıya yuvarlanmış halidir. Dört hücre dengeliyse N = 32 elde edilir. Seyrek hücreler varsa kanıtın ağırlığı düşer. Bütün hesaplar pay ve paydayı aynı sayı ile genişleterek tam sayıda yapılır. Dört hücre betimleyici bir kontroldür. Başka gözlenmeyen değişkenlerden kaynaklanan yanlılığı ortadan kaldırmaz.

İki kümede ayrı ayrı 96 kök, her kökte 1.024 gözlem, altı çift kimliği ve iki yön dengelendi. Seçim dağılımı dışarıdan sabitlendi. Gözlenemeyen durumda ikinci işaret hep artı, yanlı durumda 7/8 olasılıkla artı. Dengeli durumda yarı yarıya. Sonuç doğru işareti %72, zayıf durumda %60, saf gürültüde %50 olasılıkla verir. Bu, seçim dağılımı denetimidir. Kapalı döngü ödül sınaması değildir.

| Hedef çiftin en az bir kez etkinleştiği kök sayısı | PACK | SUPPORT | RESIDUAL |
|---|---:|---:|---:|
| Tekli gerçek, ikinci işaret sabit • sahte çift | 96 / 96 | 0 / 0 | 0 / 0 |
| Çift gerçek, ikinci işaret sabit • ayırt edilemez | 96 / 96 | 0 / 0 | 0 / 0 |
| Tekli gerçek, yanlı • sahte çift | 96 / 96 | 88 / 91 | 0 / 0 |
| Çift gerçek, yanlı • doğru yön | 96 / 96 | 96 / 96 | 5 / 1 |
| Çift gerçek, dengeli güçlü • doğru yön | 96 / 96 | 96 / 96 | 96 / 96 |
| Çift gerçek, dengeli zayıf • doğru yön | 67 / 62 | 67 / 62 | 40 / 30 |
| Saf gürültü | 0 / 0 | 0 / 0 | 0 / 0 |

Her hücre ilk ve ikinci kümenin iki ayrı sayımıdır. İkinci işaret sabitken tekli ve çift görevleri gözlem düzeyinde aynıdır. Çift hakkında çekimser kalan öğrenci bu durumda hâlâ tekli yönü kullanır. Gözlenmeyen birleşimler dahil 16 girdi üzerinden son doğruluğu tekli görevde %100, çift görevinde %50 olur. Eşit puan yarım doğru sayıldı. Yanlı gerçek çiftte RESIDUAL ile son doğruluk iki kümede de %50. Güçlü ve dengeli durumda %100, ilk doğru etkinliğe ortalama 207,67 ve 221,33 örnekte ulaşıldı. PACK için bunlar 184,67 ve 188,33.

**Karar.** Gerçek çiftin kanıtını bastıran ağır bedel nedeniyle RESIDUAL, PACK’in yerini almamalı. Dört hücre için destek yokken çekimserlik bilgisini koruyun. İzleyen deneyde kısıtlı keşfi eksik hücrelere yönlendirin ve aynı keşif bütçesini kullanan rastgele eşle kıyaslayın. Derlemede her üç kolun gövdesi 56 bayt. RESIDUAL ek bit sayımı ve bölüm işlemleri, ayrıca geçici yerel alan gerektiriyor. Süre kazancı ölçülmedi. Geliştirme ve ek gözlem amacıyla hazırlanan bu deney ilk planın kör eşiklerini değiştirmez.

Tekrar için `gcc -std=c11 -O3 -Wall -Wextra -Werror alias.c -o alias && ./alias`. CSV'de focus sütunları yön gözetmeden hedef çiftin etkinliğini, correct sütunları gerçek çiftin doğru yönünü, other_pair_ever başka bir çiftin etkinliğini gösterir. first_if_correct yalnız başarılı olan köklerin ilk etkinleşme ortalamasıdır. Ölçülemeyen değerler −1 ile gösterildi.

### Sonraki deney önerisi • Eşit bütçeli keşif

Yeni, daha önce kullanılmamış iki tohum kümesinde 1.024 kararın tam 102'si keşfe ayrılsın. Konumları dış kura seçsin ve bütün kollarda aynı kalsın. Her adımda iki olası girişin yalnız işaretleri gösterilsin. Birinci kol keşif sırasında rastgele eylem seçsin. İkinci kol yalnız daha önceki gözlemlere göre tekli ve çift açıklamaların en çok karıştığı ilişkiyi belirlesin. Mevcut seçenekler içinden bu ilişkinin en az gözlenen hücresine gireni seçsin. Eşitlikte ortak kurayı kullansın. Geri kalan 922 adımda iki kolun seçim ve öğrenme kuralı aynı olsun. Her kola yalnız seçtiği eylemin sonucu verilsin. İki seçeneğin de eksik hücreyi sunmadığı üçüncü ortam, istenen kanıtın hiç edinilemediği kontrolü sağlasın. Kayıt başına ek bayt, iki seçeneği taramak için harcanan CPU, ilk doğru bağ, son doğru bağ, sahte bağ, keşifte vazgeçilen ödül ve sonraki toplam ödül ayrı ayrı raporlansın. Bu öneri yürütülmedi.
