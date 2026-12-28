# 61–70 · Yardım ihtiyacını yerel tahmin hatasından çıkarma

28 Aralık 2026. Plan, 70501 başlangıçlı geliştirme çalışmaları (32 ve 64 dünya) ve 7044011 ile başlayan yazılım kontrolleri görüldükten sonra yazıldı. Yerel kayıttır. Dış tarih damgası yok. Önce LOCAL, sonra daha az ön tanımlı TRACE geliştirildi. Süre kısaltma koşulu ve birebir yerel ikizler pilot sonrası eklendi. Ana ölçümler 61710001 ve 62710001 ile başlayan iki ayrı 256 dünya kümesi. Her birinde 512 öğrenme ve 256 ölçüm turu, toplam 768. Puanlama sırasında da öğrenme sürer. Her turun geçmiş ve gelecek kısmında ayrı 64 gözlem vardır. Kaynak değişim sınırlarını veya hedef adresini öğrenciye bildirmek yasak. Sabit pencere ve o penceredeki süreç varsayımları tasarımdır.

## İhtiyaç ve işlem sırası

Bir isteyen ve 15 potansiyel yardımcı rastgele bir halkada. İsteyen başlangıçta yalnız sağ ve sol komşusunun adresini bilir. Her yanıt, döndüren düğümün rastgele bir komşusunun adresini bildirir. Yardımcıların adresleri dışında davranışları sabit. İsteyen için dört yerel kanal bulunur. Kanalın tahmini geçmiş sonuçlardan öğrenilen yöne göre girdinin kendisi veya tersidir. Tahmin hatası dizileri elde edilir. Yardım isteme, adres seçme ve yanıtın hangi çıkışlarda kullanılacağını belirleme sonraki sonuçlardan önce yapılır. En fazla iki farklı eş çağrılır. Her iki adayın da yeni penceredeki hata azaltma payı hesaplanabilir. Gerçek kararda tek aday veya yalnız yerel tahmin kullanılır. Geri bildirim, eylemden bağımsız dört yerel sonucu da kapsar. Seçilmeyen yardımcıların işaretleri öğrenmeye girmez.

Her turda sekiz olasılıktan dördünde rastgele atanmış bir hata çifti aynı uzak kaynaktan etkilenir. İkisinde ortak ancak ulaşılamayan bir kaynak vardır. Kalan ikisinde kaynaklar bağımsızdır. Dolayısıyla hata birlikteliği tek başına yardım gerektiği anlamına gelmez. Her kanalda gerçek yönün hata olasılığı %31,25, weak koşulunda %37,5. Bir bitin 1 olma olasılığı 1/4 olan kaynağa bağımsız 1/8 veya 1/4 gürültü uygulanır. Gizli yararlılık tanımı yardımcıya bağlı bir sonraki süreçtir. Sonuç bazında yardımın o turda kesin kazanç sağlayacağı anlamına gelmez.

## Yöntem ve kontroller

- TRACE ana aday. Dört tahmin hatasının altı ikili uzaklığıyla her yardımcıya özgü altı tamsayı ağırlık öğrenir. Yardımın doğrulandığı örnekler bu ağırlıkları değiştirir. Sabit sınıf veya doğru kanal verilmez. TRACEALL aynı öğrenme ile her tur iki çağrı yapar.
- LOCAL en yakın çifti veya belirgin çift yok durumunu yedi kayıt satırından birine yönlendirir. Hızlı ve yavaş izler arasından seçimi geçmiş tahmin hataları belirler. FULL aynı kuralı uyumadan kullanır. SLOW, FAST sabit hızlar. LOUD en çok hata yapan kanal, ONE tek kayıt satırı, STATIC yalnız başlangıç komşuları, UNIFORM edinilen adresler içinden rastgele eş. SELF yalnız yerel tahmin.
- Tüm öğrencilere aynı yerel veriler, eş geçmişleri ve kuralar sunulur. Ayrıca denetçi, çağrı yapılan anlarda öğrencinin **o andaki** adres defterinden iki rastgele eşi seçip aynı kabul kuralıyla alternatif ödül hesaplar. Bu eşit mesajlı alternatifin gelecekteki gelişimi simüle edilmez. Ölçüme ait sorgular işlem maliyetine eklenmez.
- repeat tekrarlı yapı. weak zayıf birliktelik. shift ölçüm başında başka dört uzak adres. blind yalnız tek kanal etkilendiğinden ortak hata belirtisi kaybolur. fresh her tur bağımsız eş. noise aynı yerel geçmişe rağmen hiçbir ulaşılabilir doğru eş yok. flash geçmişte geçerli, gelecekte kesik. short yeni pencerede 0–64 adım süren ilişki. Son koşuldaki yararlı adres sayacı geçici kaynağı sayar, yararlılık yorumu ölçülmüş doğruluk farkına dayanmalı.

## Ayrı kabul ölçütleri

İki küme ayrı ayrı değerlendirilir. Birincil ölçülerde istek yapılmayan gerçek ihtiyaçlar kaçırılmış sayılır. Her dünya kendi iç yüzdesiyle eşit ağırlıklıdır. İlk eş, iki istekten ilkinde doğru adresi bulmaktır. Başarı için şu sınırlar kullanılır.

1. TRACE repeat yardım fırsatlarını ≥%80 yakalamalı, gereksiz uyanma ≤%35 olmalı, doğru ilk eş ≥%75 ve eşit bütçeli anlık rastgele karşılaştırmadan ≥50 yüzde puan iyi olmalı. Dört kanalın toplam yeni doğruluğu SELF üzerine ≥3 puan olmalı. STATIC karşıt hedefte ilk isabet sıfır olmalı.
2. TRACEALL ilk eş isabeti LOUD ve ONE'dan ayrı ayrı ≥40 puan iyi olmalı. TRACE noise ile flash uyanma oranları ≤%20. Blind ilk isabet ≤%20, fresh ≤%12. Zayıf kanıtta ilk eş için ayrıca ≥%50 dayanıklılık hedefi. SHORT sonucu keşif amaçlı.
3. SHIFT durumunda LOCAL ilk isabeti SLOW'dan ≥8 puan yüksek olmalı. FAST ile fark, son 64 tur ve zayıf ilişki açıkça verilmeli. Uyarlama her sabiti geçmedikçe genel üstünlük ilan edilmez.
4. TRACE, TRACEALL'a göre ölçüm çağrılarını ≥%30 azaltmalı. Doğruluk kaybı ≤0,6 puan olmalı. Ortalama değil, 11 zaman tekrarının ortancasında tüm 768 turu içeren işlem süresi de düşmeli. Durum baytları ve eldeki hazır girdilerin kapsamı açıklanmalı. Aynı değerlendirme ikincil olarak LOCAL ve FULL için yapılır.
5. Bağımsız ihtiyaç, unutma ve kırmızı takım tanıları ana ağın parçası sayılmaz. Bunlar kendi yöntem notlarıyla değerlendirilir. Bir ölçütün kaçması zinciri durdurmaz.
