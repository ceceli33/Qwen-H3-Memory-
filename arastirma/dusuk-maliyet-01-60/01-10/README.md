# QHM • 10 oturumluk CPU araştırması

Önce SONUC.md, ardından PLAN.md ve TRI_PLAN.md okunabilir. TARIH.md tarih araştırmasını, KIRMIZI.md eleştirileri ve alternatif deneyi, QHM.md başlangıç incelemesini içerir. Ana depoların dosyaları ve ağırlıklar bu kolda bulunmaz.

## Tekrar

Linux, GCC, binutils, awk, sha256sum ve POSIX kabuğu ile paket dizininde çalıştırın.

```sh
sh chain.sh tekrar
```

Boşta zamanlayıcı yoktur. Aynı süreç bir işin çıkışını alıp sonrakini hemen çağırır. Önceki klasörün üzerine yazılmaz. Bağlantı, model indirme veya GPU gerekmez. Komut deneyleri tekrarlar. Ekip araştırması ve tarih incelemesi önceden hazırlanmış belgelerdir. Her çalıştırmada yeni yapay zekâ ajanı açılmaz. Kütüphane kısıtı öğrenme ve hesap çekirdeğine uygulanır. Ölçüm araçları standart sistem olanaklarını kullanır.

## Kod ve kayıtlar

- edge.h ve arena.c seçilen sonuca bağlı bağlantı öğrenimini, scale ve fuse dosyaları hesap eşliğini ve kaynak kullanımını, red.c ve alias.c eleştirel sınamaları, tri.h ve tri.c ortak sonucun paylaştırılmasını yürütür. core_build.c bağlantısız çekirdek derlemesini sınar. Yapılar sıfırdan başlatılır. 32 bit unsigned ve 8 bit bayt varsayılır. Girdi 4 işaretli görevde 0–15, üçlüde 0–31, sonuç ±1 olmalıdır.
- run01/flow.log oturum sırasıdır. Kontrol için bu dizinde sha256sum -c run01/sources.sha256, sonra run01 içinde sha256sum -c results.sha256 çalıştırılır. Paket derlenmiş ikilileri içermez. run02 aynı tohumlarla defter komutlarından yerel tekrarın sonuçlarıdır.
- verdict.csv satır başına sınır ve kararı gösterir. 0 hipotezin reddidir. edges.csv ve triples.csv özetlerdir. fixed, return, stress ve repeat ham iki seçenekli sonuçlar, tri ve tri_repeat üçlü sonuçlardır. repeat ikinci tohum kümesidir. Zamanın değişmesi beklenir. Ölçüm dosyalarında nokta ondalık ayracıdır.
- edges içinde reward tüm yaşam, early ilk 128 dönüş, late dönüşün tümü, gap ara ödül yüzdesi. learn ve sleep sırasıyla araya ve dönüşe girerkenki durumdur. cycle tam çevrim, qkeep ikinci bağın kesintisiz korunumu, both her ikisinin birlikte sayısıdır. woke daha sonra kapanabilen uyanmayı, anyreturn herhangi bir yönün dönüş aralığında kullanılmasını, pair herhangi bir çiftin en az bir kez etkinliğini, active ortalama etkin sayısını verir. delay_if_seen yalnız görülen gecikmelerin ortalaması. Özel ölçüler yalnız anlamlı sahnelerde yorumlanır. DENSE ve TINY için ayrı bağ arşivi yoktur. Ölçülmeyen alanlar boş veya −1.
- triples içindeki sayımlar dünya adedidir. Başarı yüzde, loss64 puan, cpu_us iki devam kolu dahil mikrosaniye. Salt zaman karşılaştırması için cpu.csv adım başına nanosaniyedir. fused girdileri yeniden üretir. scale önceden hazırlanmış satırları işler. İkisi farklı işleri ölçer.
