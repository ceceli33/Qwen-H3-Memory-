# TEST013 REV2 · İki kural arasında geçiş

**Birleşik öğrenci, nadir görev döndükten 16 tur sonra yalın ağı 12,76 yüzde puan geçti.** Üç kökenin tamamında fark olumlu. Son ölçümde yeni kurala uyum artarken önceki kuralın doğruluğu düştü. Sonradan yapılan bir kontrol, kalıcı terslemedeki başarının büyük ölçüde öğrenilmiş bir kapıya bağlı olduğunu gösterdi.

[Deney planı](DENEY_PLANI.md) · [Toplu ölçümler](sonuc.json) · [Çevrimdışı doğrulama](dogrula.py)

## Aynı öğrenci zaman içinde nasıl değişti?

O eski temel görevdir. N sonradan öğrenilen görev, U ise N ile aynı gözlemlerin yarısında farklı cevap isteyen yeni kuraldır. Her iki öğrenci de aynı başlangıçtan ilerledi. Farklar, yuvarlama öncesi eşli ölçümlerden hesaplandı.

| Ölçüm | Yalın | Birleşik | Fark |
|---|---:|---:|---:|
| Nadir dönüşten 16 tur sonra U | %54,87 | %67,63 | +12,76 puan |
| Sonda U | %63,02 | %75,49 | +12,47 puan |
| Sonda N | %73,04 | %59,54 | −13,50 puan |
| Sonda O | %91,82 | %92,14 | +0,32 puan |
| Sonda N ve U’nun eşit ağırlıklı ortalaması | %68,03 | %67,51 | −0,51 puan |
| Ortalama doğal ödül | 0,373 | 0,430 | +0,057 |
| Yaşam dizisi başına ortalama ölüm | 0,83 | 0,42 | −0,42 |

Birleşik öğrenci nadir dönüşte 12 eşleşmenin 11’inde öne geçti. Üç kökenin ortalama farkları +11,11, +12,30 ve +14,86 puan oldu. Ancak bir kökende ortalama ölüm 0,25 arttı.

Uzun O evresinin sonunda, nadir görev henüz geri gelmeden U’daki fark canlı okumada +12,54 puandı. Geçici ağ ve geçici kapı kullanılmadığında fark +1,46 puana indi. İlk kuralın hâlâ erişilebilir olup olmadığını sınamak için aynı kayıt anından N ve U’ya ayrı dönüşler gerekiyor.

## Resmî deney kararları

| Soru | Sonuç | Belirleyici karşılaştırma |
|---|---|---|
| A · Gürültü gerçek değişimden önce başladığında | Olumsuz | 320. turda KAPI %52,73, GÜVEN %53,08. Fark −0,35 puan |
| B · 256 hücrede bağlantı seçimi | Desteklendi | KANIT %91,21, değişimsiz %84,72, eş sayıda rastgele %87,08, küçük ağırlıklı hücreyi değiştiren kol %85,05 |
| B ek · 288 hücreye izin verildiğinde | Desteklendi | KANIT %91,22. Aynı kapasitede rastgele seçime göre +4,04 puan |
| C · Geçici tersleme bitince | Olumsuz | İzsiz okumada GERİYE %84,44, ÖDÜL %84,73, SEÇİLMİŞ %84,75 |
| C ikincil · Kalıcı değişim | Desteklendi | İzsiz okumada tam terslemede %82,51, kısmi değişimde %66,41. Doğrudan yazım sırasıyla %22,31 ve %54,14 |
| Birleşik yaşam | Desteklendi | Nadir dönüşte +12,76 puan. Eski görev, ödül ve ölüm sınırları ortalamada sağlandı |
| Teknik devam | Desteklendi | 24 kesme ve 6 son kayıt kontrolünde ayrı süreç aynı duruma ulaştı |

**Gürültü.** Temiz değişimde KAPI’nın GÜVEN’e göre üstünlüğü +9,44 puandı. Gürültü önce başladığında farklar kökenlere göre −4,85, −2,88 ve +6,69 puandı. Değişim kuşkusunu sınayan yardımcı ağ 12 eşleşmenin tamamında ölçüm sonunda hâlâ bekliyordu. Erken kabul mümkün olsa da süre sonu reddi için kendi bağlamında 32 güncelleme, en az 512 tur gerekiyor. 320 turluk gözlem bu gecikmenin etkisini tek başına açıklamıyor.

**Bağlantılar.** Kanıta dayalı seçim, aynı hücre türlerini rastgele merkezlere yerleştiren dış denetimi +2,90 puan geçti. Sonraki eylem ve deneyimler ayrışabildiği için bu fark tek başına merkez seçiminin nedensel payını vermez. Tavanı 256’dan 288’e yükseltmek +0,01 puan kazandırdı. B ayrı bir görev dizisidir. Buradaki %91,21 ile birleşik yaşamdaki %67,63 farklı koşullara aittir.

## Ek tanı · Kalıcı kapı hangi bilgiyi taşıyor?

Bu bölüm resmî ölçütler kapandıktan sonra incelendi. Resmî kararlar korunuyor. **İzsiz okuma, öğrenilmiş kalıcı kapıyı kullanıyor.** Bu kapı, gözleme göre ağın verdiği kararın yönünü değiştirebiliyor.

Aynı tam tersleme akışında, değişimden hemen önceki ve uzun O döneminin sonundaki ağ ile kapı çaprazlandı. Dört hücre de aynı ters kuralda ölçüldü.

| Kalıcı ağ | Kapı nötr | Sonradan öğrenilmiş kapı |
|---|---:|---:|
| Değişimden hemen önceki ağ | %16,29 | %81,60 |
| Uzun O sonundaki ağ | %15,52 | %82,51 |

Son ağda kapıyı nötrleştirmek 12 eşleşmenin tamamında doğruluğu düşürdü. Ortalama kayıp 66,98 puan, yön değiştiren kararların payı %96,875 oldu. O doğruluğu iki okumada da %91,99’du. Aynı kontrol kısmi değişimde 13,27 puan, geçici terslemede 0 puan fark verdi. Tam terslemedeki etkiyi tüm görevlerde beklemek için dayanak yok.

Doğrudan yazımdaki %22,31 farklı eğitim geçmişine aittir. Aynı ağda yalnız kapının etkisini ölçen karşılaştırma %82,51 ile %15,52 arasındadır. Kapının kendisi de öğrenilmiş parametreler taşır.

### Altı son kayıtta iki farklı okuma

Yalnız ilk zamanlamanın altı son kaydı kullanıldı. Bu örneklem yukarıdaki 12 eşleşmeden daha dardır.

| Görev | İzsiz, kalıcı kapı açık | Aynı ağ, kapı nötr |
|---|---:|---:|
| N | %56,84 | %81,57 |
| U | %76,63 | %56,54 |
| O | %90,90 | %90,90 |

Dış denetleyici N için nötr, U için kapılı okumayı seçtiğinde aynı örneğin iki cevabı da çelişen yarıda %47,41, ortak yarıda %82,67 oranında doğruydu. Bu seçimde denetleyici görev adını biliyordu. Öğrencinin doğru yolu kendi başına seçebildiği hâlâ açık bir soru.

## İşlem bedeli ve devam

Tek işçide, aynı 1.280 tur ve üç tekrarda en kısa öğrenci CPU süreleri yalın ağ için 0,1524 saniye, birleşik ağ için 1,8141 saniyeydi. Oran **11,90 kat** oldu. Medyan sürelerin oranı 11,48 kattı. Yapısal değişim kolu tek başına 1,4214 saniye kullandı. Birlikte çalışan parçaların süreleri doğrudan toplanamaz.

86 aşamanın toplam işlem süresi 1.724,18 saniye, en uzun aşama 41,77 saniyeydi. Paralel çalışma nedeniyle bu toplam duvar saatini göstermez.

Altı başlangıç önceki deneyin 660 kayıtlı ölçümüyle eşleşti. Başlangıçların özgün iç durumları saklanmadığından geçmiş ağırlıkların birebir eşliği bilinmiyor. Bu deneyde ise 24 kesmeden sonra 384–848 tur, altı son kayıttan sonra da 256 yeni tur karşılaştırıldı. Ayrık fark ve en büyük sayısal fark sıfırdı. Devam başarısı, davranış ölçütlerinden ayrı değerlendirildi.
