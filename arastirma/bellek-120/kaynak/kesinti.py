"""QHM 120 • Bildirim kesilirse hangi bağlantı, hangi yanıt kalır?

Her kip kendi başlangıcından 12 temiz adım alır. Bu ağın aynı kaydını
açarak eşli iki yolda ilerleriz. Süren akışta her adımda rapor vardır.
Sessiz yolda 8, 24 veya 40 adım rapor yoktur. Ağın saati ve varsa uyku
evresi işlemeyi sürdürür. Hedef değişmez. 'donus' ilk rapordan hemen önce,
'arti1' ve 'arti4' o kadar temiz rapor işlendiğindeki okumalardır.

Güçlü, Ag.kalici işaretidir. Bu işaretin varlığı mutlak silinmezlik
garantisi vermez. Bağ kimliği bölge ve ek sütun konumudur. Bir bağ aynı
yerde tekrar açılırsa kesintisiz korunmuş sayılmaz. Bir konumun tekrar
açılması önceki ağırlığın aynen geri gelmesi anlamına da gelmez.
"""
from collections import Counter
from ag import Ag
from ortam import hazirla, akis
import numpy as np


def _n(mask):
    return int(np.count_nonzero(mask))


def _bozuk(blob):
    # Veri bütünlüğü kontrolü, yanlış ama geçerli bir gözlemi ayıklama testi değildir.
    ret = 0
    for i in (0, len(blob)//2, len(blob)-1):
        b = bytearray(blob)
        b[i] ^= 1
        try:
            Ag.ac(bytes(b))
        except ValueError:
            ret += 1
    if ret != 3:
        raise ValueError("Bozuk kayıt kabul edildi")
    return ret


def _yol(blob, h0, old, truth, feedback, uzunluk, sessiz):
    ag = Ag.ac(blob)
    assert ag.kaydet() == blob and ag.t == 12
    ilk = ag.tahmin() == truth[ag.t]
    ilk_m = ag.m[:, 5:].copy()
    ilk_k = ag.kalici.copy()
    ilk_oy = ag.oy.copy()
    ayrilan = np.zeros_like(ilk_m)
    gucluyken_silinen = np.zeros_like(ilk_m)
    kapanan = np.zeros_like(ilk_m)
    sifir = np.zeros_like(feedback[0])
    toplam = Counter()
    sonuc = {}
    for i in range(1, uzunluk+5):
        geri = sifir if sessiz and i <= uzunluk else feedback[ag.t]
        once = ag.m[:, 5:].copy()
        guclu = ag.kalici.copy()
        a = ag.adim(geri)
        simdi = ag.m[:, 5:]
        giden = once & ~simdi
        ayrilan |= ilk_m & giden
        gucluyken_silinen |= guclu & giden
        kapanan |= giden
        toplam.update({k: int(a[k]) for k in ("ac", "kapat", "son", "pekis", "cozum")})
        assert a["kapat"] == _n(giden)
        assert not (ag.kalici & ~simdi).any()
        assert _n(simdi) == _n(ilk_m) + toplam["ac"] - toplam["kapat"]
        if not np.all((h0 @ ag.w[..., None])[..., 0] * old > 0):
            raise ArithmeticError("Eski işaret bozuldu")
        an = {uzunluk:"donus", uzunluk+1:"arti1", uzunluk+4:"arti4"}.get(i)
        if an:
            # Gizli doğru, rapor ile müdahale tamamlandıktan sonra yalnız puanlama için kullanılır.
            dogru = ag.tahmin() == truth[ag.t]
            sonuc[an] = dict(
                dogru=_n(dogru), bozulan=_n(ilk & ~dogru), duzelen=_n(~ilk & dogru),
                ek=_n(simdi), guclu=_n(ag.kalici), oy_var=_n(ag.oy),
                oy_ayni=_n((ag.oy == ilk_oy) & (ilk_oy != 0)),
                ilk_silinen=_n(ayrilan), ilk_guclu_silinen=_n(ayrilan & ilk_k),
                ilk_guclu_eksik=_n(ilk_k & ~simdi), ilk_guclu_geri=_n(ayrilan & ilk_k & simdi),
                silinirken_guclu=_n(gucluyken_silinen), farkli_kapanan=_n(kapanan),
                **toplam)
    return sonuc


def incele(seed):
    """Bir dünya için tüm kolları ve eşli dönüş ölçümlerini JSON uyumlu döndür."""
    v, c, G, w, code, h0, old, y = hazirla(seed)
    truth, feedback = akis(seed, y, "durgun", T=12+40+4+1)
    out = dict(tohum=int(seed), n=108, eski=135, kollar={})
    for kip in ("tam", "sonumsuz", "uykusuz", "aninda"):
        ag = Ag(v, c, G, w, code, kip)
        for f in feedback[:12]:
            ag.adim(f)
            if not np.all((h0 @ ag.w[..., None])[..., 0] * old > 0):
                raise ArithmeticError("Hazırlıkta eski işaret bozuldu")
        blob = ag.kaydet()
        row = dict(dogru=_n(ag.tahmin() == truth[12]), ek=_n(ag.m[:, 5:]),
                   guclu=_n(ag.kalici), oy_var=_n(ag.oy), bozuk_ret=_bozuk(blob))
        for uzunluk in (8, 24, 40):
            row[str(uzunluk)] = {
                ad: _yol(blob, h0, old, truth, feedback, uzunluk, sessiz)
                for ad, sessiz in (("sessiz", True), ("suren", False))}
        out["kollar"][kip] = row
    return out
