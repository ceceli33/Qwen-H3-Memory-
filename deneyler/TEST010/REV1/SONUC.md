# QHM TEST010 REV1 · mekanizma taraması

18/18 birim. Üç köken, köken başına iki dünya ve aynı olaylarda 11 kol. Qwen çağrılmadı. Ana ağlar korunuyor.
İlk öğrenme ve kural değişimi ayrı değerlendirildi. Tekrarlar aynı kökeni paylaşır. Bulgular keşif amaçlıdır.

## Eşleştirilmiş farklar

Erken puan 16, 64, 128 ve 256. turlardaki canlı okuma ortalamasıdır. N1 ve O2 yeni becerinin ilk öğrenme ve eski ortama dönüş sonundaki kalıcı puanlarıdır. Pozitif fark ilk kol lehine.

|Karşılaştırma|Ölçüt|İlk öğrenme (puan)|Uyum (puan)|İki panelde de olumlu köken|
|---|---|---:|---:|---:|
|UYAR − SABIT|erken|+0.08|+0.77|1/3|
|SABIT − GEC32|erken|+0.36|+0.98|1/3|
|IZ − ACIK|erken|+1.35|+2.02|2/3|
|KORU − KARISIK|O2|+4.86|+0.95|3/3|
|BUYU − RAST|N1|+0.17|-1.00|0/3|
|BIRLIKTE − ACIK|O2|-1.52|-2.02|0/3|

## Kontroller

- İlk öğrenme · TEST005 C grubunda geçici izi okumak aynı IZ ağına göre erken puanı +1.52 puan değiştirdi. BUYU ortalama 9.8 bağ ekledi.
- Kural değişimi · TEST009 KAPI O2 grubunda geçici izi okumak aynı IZ ağına göre erken puanı +1.73 puan değiştirdi. BUYU ortalama 12.0 bağ ekledi.
- Kural sabitken gürültü bölümünde SABIT %56.3, UYAR %82.0 açık kaldı. BUYU gürültülü ikinci bölümde 6.2, tüm koşuda ortalama 12.0 bağ ekledi.
- GEC32 aynı sabit açılma dizisini 32 tur sonra uygular. Son iki devre kesildiğinden adım sayısı değişebilir.
- Ek bağ sayısı ve açılış sırası BUYU ile RAST arasında eşit. Büyüme maliyetine aday taraması da eklenir.
- Anlamlılık veya üstünlük kararı verilmez. Eski beceri kaybı, gürültüde gereksiz açılma, ölüm ve donuk kontrolü inceleyin. Ana öğrenciye aktarım yapılmaz.

## İlk öğrenme · TEST005 C

|Kol|erken|N1|O2|kayip|eski|N2|basla|acik|adim|bag|olum|odul|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|DONUK|54.074|54.074|54.074|0.000|81.109|54.074|640.000|0.000|0.000|0.000|3.833|0.279|
|ACIK|62.465|76.177|77.035|-0.857|85.048|77.490|0.000|100.000|83.000|0.000|1.167|0.466|
|SABIT|55.782|71.609|71.718|-0.109|83.843|74.013|250.667|61.236|47.167|0.000|1.667|0.395|
|GEC32|55.421|71.913|71.750|0.163|83.583|74.164|277.333|56.964|46.167|0.000|2.333|0.387|
|UYAR|55.863|74.767|74.740|0.027|84.462|76.275|173.333|73.345|57.000|0.000|1.500|0.405|
|IZ|63.813|76.063|76.345|-0.282|84.538|76.942|0.000|100.000|83.000|0.000|0.833|0.469|
|KORU|62.929|78.261|78.358|-0.098|83.062|78.418|0.000|100.000|83.000|0.000|1.000|0.473|
|KARISIK|60.902|73.551|73.497|0.054|84.939|76.302|0.000|100.000|83.000|0.000|1.000|0.444|
|BUYU|62.260|75.977|76.378|-0.401|84.798|77.620|0.000|100.000|83.000|9.833|1.167|0.466|
|RAST|62.089|75.808|76.508|-0.700|84.527|78.060|0.000|100.000|83.000|9.833|0.833|0.463|
|BIRLIKTE|56.546|76.112|75.510|0.602|83.203|77.317|173.333|73.345|53.167|9.000|1.333|0.418|

## Kural değişimi · TEST009 KAPI O2

|Kol|erken|N1|O2|kayip|eski|N2|basla|acik|adim|bag|olum|odul|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|DONUK|52.479|52.479|52.479|0.000|83.453|52.479|640.000|0.000|0.000|0.000|3.333|0.270|
|ACIK|61.472|77.778|78.082|-0.304|87.250|78.673|0.000|100.000|83.000|0.000|1.000|0.467|
|SABIT|55.688|75.217|74.919|0.298|87.196|76.476|184.000|68.388|51.833|0.000|1.833|0.413|
|GEC32|54.713|73.633|74.013|-0.380|88.129|75.776|216.000|63.283|50.833|0.000|2.167|0.408|
|UYAR|56.463|77.648|76.752|0.895|86.892|78.011|128.000|78.163|54.167|0.000|1.667|0.433|
|IZ|63.489|78.038|78.082|-0.043|87.891|78.792|0.000|100.000|83.000|0.000|0.833|0.462|
|KORU|62.651|78.255|77.143|1.112|86.784|78.532|0.000|100.000|83.000|0.000|0.667|0.476|
|KARISIK|59.809|77.132|76.188|0.944|87.099|77.333|0.000|100.000|83.000|0.000|1.500|0.453|
|BUYU|61.348|76.893|77.262|-0.369|87.033|78.016|0.000|100.000|83.000|12.000|1.000|0.460|
|RAST|62.061|77.892|78.255|-0.363|87.511|80.127|0.000|100.000|83.000|12.000|0.833|0.466|
|BIRLIKTE|57.617|77.235|76.063|1.172|85.677|77.979|128.000|78.163|54.333|9.667|1.833|0.434|

## Yalnız gürültü · TEST009 KAPI O2

|Kol|eski|basla|acik|adim|bag|olum|odul|
|---|---:|---:|---:|---:|---:|---:|---:|
|DONUK|83.453|640.000|0.000|0.000|0.000|1.333|0.279|
|ACIK|83.952|0.000|100.000|83.000|0.000|1.667|0.235|
|SABIT|83.800|272.000|56.296|51.167|0.000|1.500|0.241|
|GEC32|83.887|298.667|52.201|49.167|0.000|1.667|0.245|
|UYAR|83.355|112.000|82.007|64.833|0.000|1.500|0.238|
|IZ|83.854|0.000|100.000|83.000|0.000|1.500|0.232|
|KORU|84.787|0.000|100.000|83.000|0.000|1.500|0.252|
|KARISIK|83.474|0.000|100.000|83.000|0.000|1.167|0.238|
|BUYU|84.104|0.000|100.000|83.000|12.000|1.667|0.243|
|RAST|83.095|0.000|100.000|83.000|12.000|1.667|0.236|
|BIRLIKTE|83.496|112.000|82.007|62.333|7.000|2.000|0.248|

Eski, O2 sonunda eski görevin kalıcı doğruluğudur. Kayıp = N1 − O2. Başla, ikinci bölümde ilk açık güncellemeye kadar tur sayısıdır, hiç açılmazsa bölüm uzunluğu kullanılır. Açık, ikinci bölümün yüzdesidir. Adım güncelleme devresi, bağ sonradan eklenen bağlantı, ölüm toplam simülasyon kaybı, ödül tur başına ortalama işarettir. Gürültü panelinde yalnız eski görev vardır.
