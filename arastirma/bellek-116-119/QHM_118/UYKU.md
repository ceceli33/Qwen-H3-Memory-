# Geçici yazım ve uyku sırasında doğrulama

Bu kontrol, aynı kanıtı uyanıkken ve uyku sırasında işleyerek iki etkiyi ayırır. Bir kaynak üç kez dinlendiğinde ağ o kaynağa üç oy mu vermeli? Aynı kanıtı daha sonra topluca işlemenin ek yararı var mı?

## Deney düzeni

Her bağımsız dünyada 24 eski ve 24 yeni olayı QHM 117 duyusal üreticisiyle oluştururuz. Üretici yapay RGB görüntüden ve PCM sesinden 56 özellik çıkarır. DKA1 v2 halkasına dört bit olarak yazar, 4.096 baytlık bellekten yeniden okuruz. Her olay 28 bayt özellik ve 4 bayt zaman ve duyu bilgisi taşır. Kaynak kimlikleri ve raporlar deneydeki ek verilerdir. Bunlar duyusal kayda dahil değildir.

İlk ağırlıklar yalnız eski kodlar ve onların işaretleriyle hesaplanır. Yeni kodların her biri için 56 boyutlu bir güncelleme yönü ayrılır. Eski ve yeni kod matrisleri A ve B, güncelleme yönleri D olsun. D her eski çıkışı koruyacak ve her yeni kodu ayrı ayrı değiştirecek biçimde hesaplanır. Sayısal denetim A × D değerinin sıfıra ve B × D değerinin birim matrise en fazla 1e-8 hata ile yakın olmasını gerektirir. İşlemde 64 bit kayan noktalı sayılar kullanılır.

İlk raporlar geçici ağırlıklara yazılır. Sonraki raporlar geldiğinde doğrulanan yönler kalıcı ağırlıklara eklenir. Ters karar verilen yönün önerisi kaldırılır ve karşı işaret için yeniden hesaplanır. Yetersiz kanıtlı öneri kalıcı ağırlıklara katılmaz. Son ölçüm, her kabul edilen kodun yalnız kalıcı ağırlıklarla verdiği yanıttır. Yanıtsız kalan kodları bildirmek için ayrıca bir kabul maskesi kullanılır.

Eski ve yeni işaretler rastgele seçilir. İlk raporun yanlış olma olasılığı %25, ayrı tanıklarınki %10’dur. Tüm yöntemler her dünyanın aynı duyusal kodlarını ve aynı raporlarını görür. Gerçek yeni işaretlere yalnız veri üreticisi ve puanlama erişir. Bu kolda öğrenilen bir karar politikası ya da ayarlanan eşik yoktur.

## Yedi kanıt düzeni

| Durum | Gözlem |
|---|---|
| bagimsiz | İlk rapor ve bağımsız dört ek tanık |
| iki_tanik | İlk rapor ve ilk iki ek tanık |
| kopya | İlk rapor, aynı kimlikle iki kopyası ve aynı iki ek tanık |
| gizli_kopya | Bir önceki satırla aynı raporlar. Kopyalar farklı kimlikler taşır. |
| ortak_hata | İlk rapor ve dört ayrı kimlik altında ortak bir tanığın yanıtı |
| tek_tanik | İlk rapor ve bir ek tanık. Çelişki durumunda beklemek mümkündür. |
| eksik | Yalnız ilk rapor |

## Altı karşılaştırma

- **aninda** ilk öneriyi hemen kalıcı yapar.
- **oy** tüm raporları sayıp çoğunluğu seçer. Eşitlikte bekler.
- **uykusuz** önerileri geçici bellekte bırakır. Kalıcı öğrenmenin sıfır olduğu sınır kontrolüdür.
- **uyku** raporları ters sırada topluca işler. Her kimliğin son oyunu bir kez sayar. İki ayrı kimlik bulunmalı ve oylar eşit olmamalıdır.
- **uyanik** aynı kuralı her yeni bildirimde günceller. Son kararı uyku kolu ile aynı olmalıdır.
- **korumasiz** uyku kararını yalnız yeni kodları gözeten en küçük normlu güncellemeyle uygular. Eski çıkışların korunmasına ilişkin kısıt kaldırılır.

## Sayımları yorumlama

Her hücrede dogru_kalici, yanlis_kalici ve bekle toplamı n değerine eşittir. yanlis_geri yanlış ilk önerinin düzeltilme sayısıdır. dogru_geri doğru ilk önerinin yanlışlıkla tersine çevrilme sayısıdır. Yalnız beklemeye alınan doğru ve yanlış öneriler dogru_bekle ve yanlis_bekle olarak ayrı tutulur. eski_kayip, eski_n doğru yanıttan sonradan bozulanların sayısıdır.

Dünya başına kopya_fark_dunya, görünür kopyalarda uyku ve düz oylamanın doğru kalıcı sayıları farkını verir. Koşullar eşlidir. Aynı dünyadaki gözlemleri bağımsız deneyler gibi toplamayın.

Bu kontrol, 27 bölgeli ağdan ayrı bir doğrusal okuma deneyidir. Görünür kopyayı ayıran bilgi dışarıdan sağlanan kimliktir. Sahte kimlikler ve ortak hata bu yöntemi yanıltır. Eski bilgiyi koruma matematiksel kısıttan gelir. Uyku ve uyanık kolları aynı son kanıtı kullandığında eşitlik beklenir. Gerçek biyolojik uykuya özgü yarar, kendiliğinden gelişen sinapslar ve benzer yeni sahnelere genelleme bu kontrolün kapsamı dışındadır.
