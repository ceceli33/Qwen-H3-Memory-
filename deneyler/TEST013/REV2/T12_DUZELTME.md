# TEST012 hesap düzeltmesi

TEST012 `rapor.py`, “bekleme (0,60), GUVEN - ODUL” satırında üç gürültülü dala gürültüsüz `degisim_80` dalını da katıyordu.

|Hesap|GÜVEN|ÖDÜL|Fark (tur)|
|---|---:|---:|---:|
|Yalnız `degisim_60_once`, `_es`, `_sonra`|98,37|145,78|**−47,41**|
|Eski (temiz dal dahil)|||−57,11|

Kaçan değişim 320 tur sayılır. Düzeltilmiş hesap `src/deney.py` içindeki `bekleme_farki` işlevidir. `test_bekleme_duzeltmesi` temiz dala uç değer verip bu sayının değişmediğini gösterir. TEST012 dosyaları değiştirilmedi.
