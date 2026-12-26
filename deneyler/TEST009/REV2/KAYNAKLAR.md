# Yakın birincil yayınlar ve farkları

Yalnız genel konuyla arandı; proje verisi aramaya girmedi. Sayfalar 26.12.2026'da görüldü. İlk olma iddiası yoktur.

- **Task-Free Continual Learning** (Aljundi, Kelchtermans, Tuytelaars), https://arxiv.org/abs/1812.03596. Kayıp yüzeyindeki düzlük ve tepeleri kayan pencereyle bulur; ne zaman koruma güncelleneceğine onunla karar verir. Bizde sinyal kaybın büyüklüğü değil, benzer durumlardaki sonuçların kararla çelişmesidir. HATA kolu, kayıp büyüklüğü fikrinin yakın eşidir.
- **Online Fast Adaptation and Knowledge Accumulation** (Continual-MAML), https://arxiv.org/abs/2003.05856. Kalıcı parametreler yalnız dağılım dışı görevde güncellenir ve geçiş, kayıp farkıyla sezilir. Amaç yakın; bizde meta-öğrenme ve görev kümesi yoktur, ödül tek ve gecikmelidir.
- **Memory Aware Synapses**, https://arxiv.org/abs/1711.09601. Bağlantı önemini çıktının duyarlılığından, etiketsiz kestirir. SEC kolu bu fikre dayanır; farkı, yalnız sonucu olumlu kararları sayması ve kayba ceza eklemek yerine Adam adımını frenlemesidir.
- **Continual Learning Through Synaptic Intelligence**, https://arxiv.org/abs/1703.04200. Önem, öğrenme yolundaki katkıdan çevrimiçi birikir. SEC'te yol integrali yoktur.
- **Using Fast Weights to Attend to the Recent Past**, https://arxiv.org/abs/1610.06258. Hızlı sönen ağırlık yakın geçmişi dizi içinde taşır. IKI'de geçici iz diziler arasındadır ve yön tutarlılığıyla kalıcıya devredilir.
- **Temporal Ensembles** (Soutif-Cormerais ve ark.), https://arxiv.org/abs/2306.16817 ve **stability gap** (De Lange ve ark.), https://arxiv.org/abs/2205.13452. Ağırlıkların üstel ortalaması çevrimiçi öğrenmede ölçümü yükseltir; ilk güncellemelerdeki düşüş yalnız sık ölçümle görünür. Faz 0'ın ayırdığı karıştırıcı budur: ortalamanın kazandırdığı puanın bir bölümü, ağ değişmeden de geri verilir.
- **The unreasonable effectiveness of the forget gate** (JANET), https://arxiv.org/abs/1804.04849. LSTM'yi yalnız unutma kapısına indirir. Mandal çekirdek ters uçtadır: unutma kapısı hiç yoktur.
- Önceki QHM testlerinden kalanlar: deneyim tekrarı, eski çıktıya bağlı tekrar, hataya bağlı hız (P).
