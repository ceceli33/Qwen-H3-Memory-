# -*- coding: utf-8 -*-
"""QHM TEST006 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive taklittir.
Çalıştırma: python -m pytest -q test_qhm_006.py"""
import copy, importlib.util, io, itertools, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("q6_sinama", BURASI / "QHM_TEST006_CPU.py")
q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(q)
KUCUK = {"tur": 48, "donus": 32, "grup": "gelisim", "devam": 1, "uzak": 8, "bolum": 8, "en_cok": 16}
T8 = np.random.default_rng(4).normal(size=(48, 8)) * .02
TABLO = q.kod_tablosu(T8)


def yapay_ag(no):
    r = np.random.default_rng([78, no])
    p = {"E": r.normal(size=(8, 16)), "Va": r.normal(size=(48, 2)) * .3, "ba": np.zeros(2), "K": r.normal(size=(48, 2)) / 7, "c": np.zeros(2), "Yd": r.normal(size=(2, 48)) * .1}
    for k in "zrh":
        p["W" + k], p["U" + k], p["b" + k] = r.normal(size=(16, 48)) / 4, np.linalg.qr(r.normal(size=(48, 48)))[0], np.zeros(48)
    return p


def yapay_kayit(t):
    r = np.random.default_rng(5)
    d = q.ortak.panel(t)[0]["egitim"][:40]
    t1 = {"gozlem": d[None], "eylem": r.integers(0, 2, (1, 40)), "getiri": r.choice([1.0, -1.0], (1, 40)), "metin": np.zeros((1, 40), np.int64)}
    e = np.full((40, 9), -1)
    e[:, :6] = np.c_[np.full(40, 6), d[:, :1], d[:, 1:4], d[:, 4:]]
    dg = r.choice([-1, 0, 1], (1, 40, 2))
    t2 = {"dizi": e[None], "uzunluk": np.full((1, 40), 6), "eylem": r.integers(0, 2, (1, 40)), "getiri": r.choice([1.0, -1.0], (1, 40)), "gercek": (np.arange(40) % 2)[None], "degisim": dg, "metin": q.olay_satiri(0, dg[..., 0], r.integers(0, 4, (1, 40)))}
    t4 = {"D_eylem": r.integers(0, 2, 1536), "D_sonuc": r.choice([1, -1], 1536)}
    t5 = {}
    for k in "CD":
        f = r.choice([1, -1], (64, 16))
        t5.update({k + "_eylem": r.integers(0, 2, (64, 16, 3)), k + "_verilen": f, k + "_stok_once": r.integers(1, 10, (64, 16)), k + "_stok_farki": f})
    return t1, t2, t4, t5


P0, KAYIT = yapay_ag(1), yapay_kayit(1013)
BAG = {"eski": q.q5.eski_kayitlar(1013, 1, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 1}


def yedek(bagli=True, p=P0):
    return q.eski_yedek(1013, BAG, p, bagli)


def bolum(ortam="N", tur=64, evre=0, sira=1):
    return q.bolum_kur(1013, sira, evre, ortam, tur)


def ogr(kol="FIFO", dunya="A", sira=1, p=P0, z=None, **k):
    c = {**(q.KOL[kol] if isinstance(kol, str) else kol)}
    return q.Ogrenci(p, c, 1013, dunya, sira, yedek=z or yedek(c["hedef"] == "fark", p), tablo=TABLO, **k)


def kucuk(kol, kap):
    return {**q.KOL[kol], "kap": kap}


def ayni_ag(a, b):
    a, b = a.ag(), b.ag()
    return all(a[k].tobytes() == b[k].tobytes() for k in q.HEPSI)


# ───────── kaynak ve çevre ─────────
def test_gomulu_test005_kodu_arsiv_ozetinde():
    assert q.sha((BURASI / "QHM_TEST005_CPU.py").read_bytes()) == q.OZET["kod/QHM_TEST005_CPU.py"]


def test_gorev_denetimi_onek_ve_kacak(monkeypatch):
    c = q.cakisma_denetimi6(q.OLCEK)
    assert all(c["denetim"].values()) and c["adet"] == {"N4": 3072, "N6": 6144, "N7": 3072, "N8": 3072}
    b, P = q.bolme(), q.panel6(q.OLCEK)
    assert not set(b["egitim"]) & set(b["sinama"]) and not set(b["gelisim"]) & set(b["sinama"])
    for L, no in P.items():
        assert np.isin(no // 4 ** (L - 4), b["sinama"]).all() and len(np.unique(no)) == len(no)
    asil = q.akis6

    def bozuk(*a):
        no, L, v = asil(*a)
        no = no.copy()
        no[0, 0, 0] = b["sinama"][0] * 4 ** (L[0, 0, 0] - 4)
        return no, L, v
    monkeypatch.setattr(q, "akis6", bozuk)
    with pytest.raises(q.Durdur):
        q.cakisma_denetimi6(KUCUK)


def test_n_kurali_bes_isareti_de_ister():
    y = q.hedef6(q.V32, "A")
    assert (q.hedef6(q.V32, "B") == 1 - y).all()
    for r in range(1, 5):                                    # dört işaret bile yetmez
        for s in itertools.combinations(range(5), r):
            for d in itertools.product((0, 1), repeat=r):
                assert y[(q.V32[:, s] == d).all(1)].mean() == .5
    ayni = q.V32[:, 1] == q.V32[:, 2]                        # zemin değişmediyse TEST004 düzeni
    assert (y[ayni] == q.ortak.hedef(*q.V32[ayni][:, [0, 3, 4]].T, "A")).all() and (y[~ayni] == 1 - q.ortak.hedef(*q.V32[~ayni][:, [0, 3, 4]].T, "A")).all()


def test_akis_eslenmis_ve_dengeli():
    for ortam, m in (("N", 5), ("O", 4)):
        no, L, v = q.akis6(1, 0, ortam, 1024)
        assert v.shape == (64, 16, 3, m) and (v[..., 0] == v[..., :1, 0]).all() and set(np.unique(L)) == {4, 6} and np.ptp(np.bincount((v[..., 1:] @ 2 ** np.arange(m - 1)).ravel())) == 0
    assert not np.array_equal(q.akis6(1, 0, "N", 1024)[0], q.akis6(2, 0, "N", 1024)[0])


def test_stok_ust_sinir_olum_ve_sonuc_sirasi():
    b, c = bolum(), q.Cevre6(16)
    dogru = q.hedef6(b["v"][0], "A")
    c.stok[:] = [10, 10]
    c.tur_ac(b["D"][0], b["U"][0], b["v"][0], "A", np.full((16, 3), .5))
    with pytest.raises(q.Durdur):
        c.sonuc()                                            # üç karar bitmeden sonuç yok
    for j in range(3):
        list(c.gozlemler(j))
        assert c.karar(j, dogru[:, j]) is None
        assert (c.stok == 10).all()
    fark, once, stok, olen = c.sonuc()
    assert (fark == 0).all() and (stok == 10).all() and not len(olen)
    assert (q.olay_satiri(b["v"][0][:, 0, 0], fark, 0) // 16 == 2).all()     # sıfır değişim 'sabit' satırıdır
    c.stok[:] = 1
    c.tur_ac(b["D"][0], b["U"][0], b["v"][0], "A", np.full((16, 3), .5))
    for j in range(3):
        list(c.gozlemler(j))
        c.karar(j, 1 - dogru[:, j])
    fark, once, stok, olen = c.sonuc()
    assert (fark == -1).all() and len(olen) == 16 and (c.stok == 5).all()    # yeni yaşam temiz stokla başlar


def test_gelecek_sizmaz_ve_tur_icinde_agirlik_degismez():
    a, c = ogr(dunya="A").yasa(bolum()), ogr(dunya="B").yasa(bolum())
    assert np.array_equal(a.kay["eylem"][0], c.kay["eylem"][0]) and not np.array_equal(a.kay["fark"][0], c.kay["fark"][0]) and not np.array_equal(np.stack(a.kay["eylem"]), np.stack(c.kay["eylem"]))
    x = bolum()
    x["u"] = x["u"].copy()
    x["u"][2:] = 1 - x["u"][2:]                              # yalnız 3. devreden sonraki teslimler değişir
    d = ogr(dunya="A").yasa(x)
    assert np.array_equal(np.stack(a.kay["eylem"][:3]), np.stack(d.kay["eylem"][:3])) and not np.array_equal(np.stack(a.kay["fark"]), np.stack(d.kay["fark"]))


def test_ogrenci_yalniz_isaretten_karar_verir():
    x = bolum()
    y = {**x, "v": x["v"].copy()}
    y["v"][0, :, :, 1:] ^= 1                                 # gizli varyant değişir, işaretler aynı: ilk kararlar aynı kalmalı
    assert np.array_equal(ogr().yasa(x).kay["eylem"][0], ogr().yasa(y).kay["eylem"][0])


# ───────── öğrenme kuralı ─────────
def test_turevler_sayisal():
    r, b = np.random.default_rng(3), q.AYAR["pay"]
    z = {"e": r.choice([1.0, -1.0], (6, 3)), "w": np.ones((6, 3)), "y": r.choice([1.0, -1.0], 6), "o": r.normal(size=6) * .1, "tip": np.array([0, 0, 1, 1, 0, 1]), "bagli": np.array([0, 0, 0, 0, 1, 1]), "m0": r.normal(size=(6, 3))}
    m = r.normal(size=(6, 3))

    def kayip(m):
        a = .5 * (z["y"] - z["o"] - (z["e"] * m * b).sum(1)) ** 2
        t = np.logaddexp(0, -m * z["e"]).sum(1)
        c = q.AYAR["bag"] / 72 * ((m - z["m0"]) ** 2).sum(1)
        return np.where(z["bagli"] == 1, c, np.where(z["tip"] == 1, t, a)).sum()
    g, h = q.tur_turevi(m, z)
    for i, j in itertools.product(range(6), range(3)):
        d = np.zeros_like(m)
        d[i, j] = 1e-6
        assert abs(g[i, j] - (kayip(m + d) - kayip(m - d)) / 2e-6) < 1e-6
    assert np.allclose(h[:2], (z["y"] - z["o"] - (z["e"] * m * b).sum(1))[:2]) and (h[2:4] == 0).all()


@pytest.mark.parametrize("birim", [2, 6])
def test_ortak_onekli_hesap_test005_ile_ayni(birim):
    p = q.bagla(P0, birim - 2, 1) if birim > 2 else P0
    if birim > 2:
        p["Yd"][2:] += .03
    z = yedek().a
    S, U = np.concatenate([z["S"][:40].reshape(-1, 12), z["S"][:9].reshape(-1, 12)]), np.concatenate([z["U"][:40].ravel(), z["U"][:9].ravel()])
    x = bolum()                                              # N dizileri ve yinelenen kayıtlarla birlikte
    S, U = np.concatenate([S, x["S"][0].reshape(-1, 12)]), np.concatenate([U, x["U"][0].ravel()])
    P, A = q.q5.Paket(S, U), q.Agac(S, U)
    d = np.random.default_rng(0).normal(size=len(U))
    m, on = q.q5.ileri5(p, P)
    k, on6 = q.ileri6(p, A)
    h = np.empty((P.n, 48), np.float32)
    h[P.sira] = on[2]
    assert np.abs(m - k).max() < 1e-4 and np.abs(h - on6[6]).max() < 1e-5 and A.bas[-1] < sum(P.k)
    for kume in ("yol", "hepsi"):
        a, b = q.q5.geri5(p, P, on, d, kume), q.geri6(p, A, on6, d, kume == "hepsi")
        assert set(a) == set(b) and all(np.abs(a[g] - b[g]).max() < 2e-4 * max(1, np.abs(a[g]).max()) for g in a)


def test_sunum_sayaclari_ve_butce():
    S = {k: ogr(k).yasa(bolum()).say for k in ("R0", "R1", "FIFO", "R", "P", "M", "M0", "TAM")}
    for k, s in S.items():
        assert s["guncelleme"] == 64 and s["karar"] == 192 and s["eski_sunum"] == 512 and s["yeni_sunum"] == (64 if k == "R0" else 1024)
    k, z = ogr("KAPALI").yasa(bolum()), ogr("KARMA").yasa(bolum())
    assert k.say["eski_sunum"] == 0 and k.say["yeni_sunum"] == 64 * 24 and z.say["eski_sunum"] + z.say["yeni_sunum"] == 64 * 24 and z.say["eski_sunum"] > 0
    assert k.B.kap == z.B.kap == 160 == ogr().B.kap + ogr().Z.kap


def test_ayni_turu_16_kez_sunmak_yeni_bilgi_degil():
    a, b = ogr("R0").yasa(bolum(tur=32)), ogr("R1").yasa(bolum(tur=32))
    assert all(np.abs(a.ag()[k] - b.ag()[k]).max() < 1e-4 for k in q.HEPSI) and b.say["yeni_sunum"] == 16 * a.say["yeni_sunum"]


def test_yalniz_izinli_agirlik_degisir():
    once = q.ag_ozeti(P0)
    a, b = ogr("FIFO").yasa(bolum()).ag(), ogr("G").yasa(bolum()).ag()
    assert q.ag_ozeti(P0) == once and all(not np.array_equal(a[k], P0[k]) for k in P0)
    assert all(b[k].tobytes() == P0[k].tobytes() for k in q.TEMIZ_ANAHTAR) and not np.array_equal(b["K"][:, :2], P0["K"])


def test_eski_yedek_gercek_kayittan():
    z = yedek()
    assert z.k == z.kap == 96 and (z.a["tip"] == 1).sum() == 32 and (z.a["bagli"] == 1).all() and (z.a["no"] < 0).all()
    m = q.q5.ileri5(P0, q.q5.Paket(z.a["S"].reshape(-1, 12), z.a["U"].ravel()))[0].reshape(-1, 3)
    assert np.abs(m - z.a["m0"]).max() < 1e-5                # hedef, öğrencinin kendi başlangıç kararıdır
    no, L, v = q.q5.akis5(1, 1024, 3)
    egitim = {x.tobytes() for x in q.q5.saga_yasla(np.concatenate([q.q5.genis(q.q5.dizi5(1013, no.ravel()[j], l, v.reshape(-1, 4)[j])) for l in (4, 6) for j in [L.ravel() == l]]), np.concatenate([np.full((L == l).sum(), l + 4) for l in (4, 6)]))}
    assert all(x.tobytes() in egitim for x in z.a["S"][:64].reshape(-1, 12))
    assert (yedek(False).a["bagli"] == 0).all()


# ───────── bellek ─────────
@pytest.mark.parametrize("kol", ["FIFO", "R", "P", "M", "M0"])
def test_kapasite_ve_unutulan_kayit(kol, monkeypatch):
    a = ogr(kucuk(kol, 8))
    okunan, asil = [], q.Banka.al

    def al(self, i):
        if self is a.B:
            okunan.append((a.tur, self.a["no"][i].copy()))
        return asil(self, i)
    monkeypatch.setattr(q.Banka, "al", al)
    a.yasa(bolum())
    assert a.B.k == 8 and len(np.unique(a.B.a["no"])) == 8
    cikan = {}
    for no, j, eski in a.tutma:
        if j < 8 and eski >= 0:
            cikan[eski] = no
        if j == 8:
            cikan[no] = no
    for t, no in okunan:                                     # t: işlenen turun numarası; kendisi henüz yazılmamıştır
        assert (no < t).all() and all(cikan.get(int(n), 10 ** 9) >= t for n in no)
    assert len(a.tutma) == 64 and [x[0] for x in a.tutma] == list(range(64))


def test_fifo_ve_rezervuar_dogru():
    a = ogr(kucuk("FIFO", 8)).yasa(bolum())
    assert sorted(a.B.a["no"]) == list(range(56, 64))
    say = np.zeros(64)
    for s in range(400):                                     # rezervuar kuralı tek başına: her turun kalma olasılığı eşit
        r, yer = np.random.default_rng(s), {}
        for no in range(64):
            j = no if no < 8 else min(int(r.random() * (no + 1)), 8)
            if j < 8:
                yer[j] = no
        say[list(yer.values())] += 1
    assert abs(say[:32].mean() - say[32:].mean()) < 6 and abs(say.mean() - 50) < 1e-9


def test_fayda_sonraki_turlardan_ve_egitimden_once():
    a = ogr("M").yasa(bolum(tur=96))
    f = np.concatenate(a.fayda, 1)
    assert (f[2] == f[1] + 1).all() and (f[0] <= f[1] * 16 + 15).all() and a.sec.n == 5
    x = bolum(tur=96)
    x["u"] = x["u"].copy()
    x["u"][-1] = 1 - x["u"][-1]                              # son devrenin sonucu yalnız son faydayı değiştirir
    g = np.concatenate(ogr("M").yasa(x).fayda, 1)
    s = f[2] == 5
    assert np.array_equal(f[:, ~s], g[:, ~s]) and not np.array_equal(f[3, s], g[3, s])


def test_secici_ogrenir_ve_dondurulur():
    r, s, d = np.random.default_rng(1), q.Secici(), q.Secici(False)
    for _ in range(60):
        F = r.normal(size=(40, s.d))
        u = 2 * F[:, 3] - F[:, 7] + r.normal(size=40)
        s.fayda_isle(F, u)
        d.fayda_isle(F, u)
        d.basinc_isle(2.0, 0.1)
    assert s.w[3] > .5 and s.w[7] < -.2 and np.abs(np.delete(s.w, [3, 7])).max() < .1 and not d.w.any() and d.basinc == 0
    F = np.zeros((9, s.d))
    F[4, 3] = -3
    assert np.mean([s.cikar(F, x) == 4 for x in r.random(200)]) > .8 and len({d.cikar(F, x) for x in r.random(200)}) == 9
    s.basinc_isle(1.0, 0.2)
    assert abs(s.basinc - .8) < 1e-12
    m = ogr("M0").yasa(bolum(tur=96))
    assert not m.sec.w.any() and m.sec.basinc == 0 and m.sec.n > 0      # aynı hesap yapılır, öğrenme uygulanmaz


def test_kayitla_yeniden_oynatma_birebir():
    a = ogr(kucuk("M", 16)).yasa(bolum())
    b = ogr(kucuk("M", 16)).yasa(bolum(), zorla=np.array([x[1] for x in a.tutma]))
    assert ayni_ag(a, b) and a.tutma == b.tutma
    f = {k: np.stack(a.kay[k]) for k in ("eylem", "fark", "once", "en_az")}
    c = ogr(kucuk("R", 16)).yasa(bolum(), kayit=f)           # çevrimdışı kontrol: aynı kararlar ve sonuçlar, yalnız tutma değişir
    assert all(np.array_equal(np.stack(c.kay[k]), f[k]) for k in f) and c.tutma != a.tutma


@pytest.mark.parametrize("kol", ["FIFO", "M", "KARMA", "G", "Q"])
def test_kesinti_ve_kesintisiz_ayni(kol):
    x = bolum(tur=96)
    a = ogr(kol).yasa(x)
    b = ogr(kol).yasa(x, dur=3)
    paket = q.npz_oku(q.npz_bayt(b.durum()))
    c = ogr(kol, p=yapay_ag(9), z=yedek()).yukle(paket)      # başka ağırlıkla kurulan nesne bütün durumu paketten alır
    c.yasa(x)
    assert ayni_ag(a, c) and a.tutma == c.tutma and np.array_equal(a.sec.w, c.sec.w) and np.array_equal(a.cevre.stok, c.cevre.stok) and a.say == c.say and a.acilis == c.acilis
    assert np.array_equal(np.stack(a.kay["eylem"]), np.stack(c.kay["eylem"]))


# ───────── bağlantı ─────────
def test_baglanti_acilinca_kararlar_ayni():
    D = q.Olcer(1013, "A", KUCUK)
    y = q.bagla(P0, 2, 1)
    assert y["K"].shape == (48, 4) and not y["Yd"][2:].any() and np.array_equal(q.tara(P0, D.D, D.U), q.tara(y, D.D, D.U))


def zorla_buyu(monkeypatch, birikim=.05, **k):
    monkeypatch.setitem(q.AYAR, "buyume", {**q.AYAR["buyume"], "birikim": birikim})
    return ogr("G", **k).yasa(bolum(tur=96))


def test_tetik_kendi_gecmisinden(monkeypatch):
    a = zorla_buyu(monkeypatch)
    assert 1 <= len(a.acilis) <= 2 and all(x["karar_ayni"] and x["en_buyuk_fark"] < 1e-5 for x in a.acilis) and a.p["c"].size == 2 + 2 * len(a.acilis)
    h, b, ac = [x[0] for x in a.devre_ist], 0.0, []
    for r, x in enumerate(h):                                # açılma turları yalnız öğrencinin hata geçmişinden yeniden hesaplanır
        b = max(0.0, b + x - .9)
        if b > .05 and len(ac) < 2:
            ac.append((r + 1) * 16)
            b = 0.0
    assert ac == [x["tur"] for x in a.acilis]
    x = bolum(tur=96)
    x["u"] = x["u"].copy()
    t = a.acilis[0]["tur"] // 16
    x["u"][t:] = 1 - x["u"][t:]                              # açılmadan sonraki sonuçlar ilk açılmayı değiştiremez
    assert ogr("G").yasa(x).acilis[0] == a.acilis[0]


def test_sahte_tetik_ve_zorlamama():
    a = ogr("G")
    for _ in range(50):
        a._buyu(.5, None)
    assert not a.acilis and a.birikim == 0 and a.p["c"].size == 2        # düşük hata hiç açtırmaz; gizli zorlama yok
    a.yasa(bolum(tur=16))
    for h in (3.0, .2, .2):
        a._buyu(h, None)
    assert len(a.acilis) == 1
    for _ in range(9):
        a._buyu(5.0, None)
    assert len(a.acilis) == 2 and a.p["c"].size == 6                     # üst sınır
    assert not ogr("KUCUK").yasa(bolum()).acilis


def test_rastgele_zaman_kontrolu():
    a = ogr("RAST", zaman=(32, 80)).yasa(bolum(tur=96))
    assert [x["tur"] for x in a.acilis] == [32, 80] and a.p["c"].size == 6 and a.birim_tur == 32 * 2 + 48 * 4 + 16 * 6


def test_yeni_baglantinin_iyilestiricisi_eskisini_bozmaz():
    r = np.random.default_rng(0)
    p, y = {k: P0[k].copy() for k in q.YOL}, {k: P0[k].copy() for k in q.YOL}
    o = q.Adam6(.01, p, q.YOL)
    g = {k: r.normal(size=P0[k].shape) for k in q.YOL}
    o.adim(p, y, g)
    e = q.q5.Adam5(.01)
    p2 = {k: P0[k].copy() for k in q.YOL}
    e.adim(p2, g)
    assert all(np.allclose(p[k], p2[k], atol=1e-14) for k in q.YOL)      # TEST005 Adam'ı ile aynı
    v = q.bagla({**P0, **p}, 2, 1)
    z, w = {k: v[k] for k in q.YOL}, {k: v[k].copy() for k in q.YOL}
    o.genislet(2, z)
    n = o.ac(o.n)
    assert (n["K"][:, :2] == 1).all() and not n["K"][:, 2:].any() and not n["Yd"][2:].any()
    g2 = {k: r.normal(size=z[k].shape) * 1e-3 for k in q.YOL}
    once = z["Yd"][2:].copy()
    o.adim(z, w, g2)
    assert np.allclose(np.abs(z["Yd"][2:] - once), .01, atol=1e-4)       # yeni sayı ilk adımını sıfırdan başlamış gibi atar


def test_kes_geri_tak_ve_temiz_surec(monkeypatch):
    a = zorla_buyu(monkeypatch).ag()
    O = q.Olcer(1013, "A", KUCUK)
    f = lambda p: q.tara(p, O.D, O.U)
    assert np.array_equal(f({**a, **{k: P0[k] for k in q.YOL}}), f(P0))
    c = q.temiz_kos6({"G": a, "D0": P0}, O.D, O.U)
    assert np.array_equal(c["G"] > 0, f(a) > 0) and np.abs(c["G"] - f(a)).max() < 1e-10 and np.array_equal(c["D0"] > 0, f(P0) > 0)
    b = {k: a[k] for k in q.HEPSI}
    for ek in ({"banka": np.zeros(3)}, {"c": np.zeros(3)}, {"ba": np.array([np.nan, 0.0])}):
        with pytest.raises(q.Durdur):
            q.temiz_ag_denetle6(q.npz_bayt({**b, **ek}))


def test_donuste_banka_yalniz_agirliktan_acilinca_bos():
    a = ogr("FIFO").yasa(bolum())
    t = q.Ogrenci(q.npz_oku(q.npz_bayt(a.ag())), q.KOL["KAPALI"], 1013, "A", 1)
    assert t.B.k == 0 and t.Z is None and t.opt.t == 0 and all(np.array_equal(t.p[k], a.ag()[k]) for k in q.HEPSI)
    b = copy.deepcopy(a).yasa(bolum("O", 32, 1))
    assert b.tur == 96 and b.B.k == 64


# ───────── Qwen ─────────
def test_olay_satiri_ve_ust_sinir():
    olay = [None] * 48
    for n, f, k in itertools.product((0, 1), (1, -1, 0), range(4)):
        s = int(q.olay_satiri(n, f, k))
        assert olay[s] is None and s % 4 == n and s % 16 // 4 == k and s // 16 == {1: 0, -1: 1, 0: 2}[f]
        olay[s] = 1
    assert sorted(q.DESTEKLENEN) == [i for i in range(48) if olay[i]] and len(q.DESTEKLENEN) == 24


def test_kod_eslerinin_boyutu_normu_ve_karisimi():
    D = q.DESTEKLENEN
    n = lambda x: np.linalg.norm(x[D], axis=1)
    assert np.allclose(n(TABLO["Q"]), n(TABLO["K"])) and np.allclose(sorted(n(TABLO["QK"])), sorted(n(TABLO["Q"]))) and abs(n(TABLO["Q"]).mean() - 1) < 1e-12
    e = [int(np.where((TABLO["Q"] == x).all(1))[0][0]) for x in TABLO["QK"][D]]
    assert sorted(e) == sorted(D) and all(a != b for a, b in zip(e, D)) and np.array_equal(q.kod_tablosu(T8)["QK"], TABLO["QK"])
    s = q.basit_ozellik([0, 1], [0, -1], [10, 1], [5, 0])
    assert s.shape == (2, 8) and .5 < np.linalg.norm(s, axis=1).mean() < 1.5
    assert {len(ogr(k).sec.w) for k in ("M", "Q", "QK", "QZ", "K", "S")} == {18}


def test_kod_yalniz_secicide_ve_sonuctan_sonra():
    A = {k: ogr(k).yasa(bolum()) for k in ("M", "Q", "QK", "QZ", "K", "S")}
    F = {k: a.B.a["F"][:, q.NF:] for k, a in A.items()}
    assert not F["M"].any() and all(F[k].any() for k in ("Q", "QK", "QZ", "K", "S"))
    a = A["Q"]
    s, no = np.stack(a.kay["satir"]).ravel(), a.B.a["no"]
    assert np.allclose(F["Q"], TABLO["Q"][s[no]]) and np.allclose(F["QK"], TABLO["QK"][np.stack(A["QK"].kay["satir"]).ravel()[A["QK"].B.a["no"]]])
    z = A["QZ"]
    e = np.array([(np.abs(TABLO["Q"][q.DESTEKLENEN] - x).sum(1)).argmin() for x in F["QZ"]])
    assert np.mean(q.DESTEKLENEN[e] == np.stack(z.kay["satir"]).ravel()[z.B.a["no"]]) < .3 and np.allclose(z.B.a["F"], ogr("QZ").yasa(bolum()).B.a["F"])
    assert all(ayni_ag(A["M"], A[k]) for k in A)              # banka dolmadan kod hiçbir kararı veya ağırlığı değiştiremez


def test_ayni_ani_indeksinde_qwen_kapali_esdeger():
    a = ogr(kucuk("Q", 8)).yasa(bolum(tur=96))
    k = ogr({**kucuk("M", 8), "ogren": False}).yasa(bolum(tur=96), zorla=np.array([x[1] for x in a.tutma]))
    assert ayni_ag(a, k) and np.array_equal(np.stack(a.kay["eylem"]), np.stack(k.kay["eylem"])) and a.sec.w.any() and not k.sec.w.any()


# ───────── karar kuralları ─────────
def kayit_yap(n6=50, yn=50, n=None, o=80, yo=100, eski=64, alan=None, alanlar=None, ac=0, bt=2048):
    y = lambda x: [int(round(100 * x)), 10000]
    e = {"olc": {"N": {L: {"dogru": y((n or {}).get(L, n6))} for L in "4678"}, "onek_N6": [n6] * 100, "O": {L: y(o) for L in "4678"}, "t4": {"eski": [eski, 64], **{L: y(100) for L in "2345678"}},
                 "yasam_N": {"ortalama_tur": yn, "tur": [yn] * 8}, "yasam_O": {"ortalama_tur": yo, "tur": [yo] * 8}},
         "egri": [{"tur": t, "N6": y(alan or n6), "O6": y(o), "onek": [(alan or n6) * .32] * 96} for t in (0, 256, 512, 1024)], "O6_baslangic": y(80),
         "cevrimici": {"butce": {"birim_tur": bt}, "acilis": [{"tur": 1}] * ac}}
    e["olc"]["N"]["6"]["dogru"] = [100 * n6, 10000]
    return e


def birimler(ust=None, **kol):
    B = {}
    for t, d, z in itertools.product(q.TOHUMLAR, "AB", q.KUME):
        kk = {k: {} for k in ("D0", "R0", "R1", "R", "FIFO", "P", "M", "M0", "TAM", "KUCUK", "BASTAN", "G", "RAST", "G_O", "G_ek_kesik", "Q", "QK", "QZ", "K", "S", "KAPALI", "KARMA", *(a + b for a in ("SABIT", "KAPALI", "KARMA", "SABIT_bos", "SABIT_temiz") for b in ("", ">O", ">N")))}
        kk["BASTAN"] = {"bt": 6144}
        for k, v in kol.items():
            kk[k.replace("_O_", ">O").replace("_N_", ">N")] = v
        for (tt, zz), v in (ust or {}).items():
            if tt == t and zz == z:
                kk.update(v)
        B["%d_%s_%s_ani" % (t, d, z)] = {"kol": {k: kayit_yap(**v) for k, v in kk.items()}, "temiz_karar_ayni": {"a": True}, "esleme": {"a": True}}
    return B


def test_hukum_ani():
    H = lambda ust=None, **k: q.hukumler6(birimler(ust, **k))["ani"]
    h = H(M={"n6": 75}, FIFO={"n6": 70}, R={"n6": 60})
    assert h["hukum"] == "OLUMLU" and h["en_iyi_rakip"] == "FIFO" and H(M={"n6": 74.9}, P={"n6": 70})["hukum"] == "OLUMSUZ"
    assert H(M={"yn": 58})["hukum"] == "OLUMLU" and H(M={"yn": 57.9})["hukum"] == "OLUMSUZ" and H(M={"n6": 60, "yn": 40})["hukum"] == "OLUMSUZ" and H(M={"n6": 49, "yn": 70})["hukum"] == "OLUMSUZ"
    kotu = {(t, "Z3"): {"M": {"n6": 50}} for t in q.TOHUMLAR}
    assert H(kotu, M={"n6": 80})["hukum"] == "BELIRSIZ"      # yalnız taramada geçti
    tek = {(t, z): {"M": {"n6": 50}} for t in q.TOHUMLAR[:2] for z in q.KUME}
    assert H(tek, M={"n6": 80})["hukum"] == "OLUMSUZ"        # tek köken yetmez
    B = birimler(M={"n6": 80})
    next(iter(B.values()))["temiz_karar_ayni"]["a"] = False
    assert q.hukumler6(B)["ani"]["hukum"] == "GECERSIZ"
    B = birimler(M={"n6": 80})
    B.popitem()
    assert {q.hukumler6(B)[k]["hukum"] for k in ("ani", "buyume", "uyum", "qwen")} == {"BELIRSIZ"}


def test_hukum_buyume():
    H = lambda **k: q.hukumler6(birimler(**k))
    h = H(G={"n6": 60}, BASTAN={"n6": 61, "bt": 6144}, RAST={"n6": 54})
    assert [h[k]["hukum"] for k in ("buyume", "buyume_gereksinim", "buyume_zamanlama", "buyume_verimlilik")] == ["OLUMLU"] * 4
    h = H(G={"n6": 60}, BASTAN={"n6": 63, "bt": 6144}, RAST={"n6": 60}, G_O={})
    assert [h[k]["hukum"] for k in ("buyume", "buyume_gereksinim", "buyume_zamanlama", "buyume_verimlilik")] == ["OLUMLU", "OLUMLU", "GOSTERILMEDI", "OLUMSUZ"]
    h = H()
    assert h["buyume"]["hukum"] == "OLUMSUZ" and h["buyume_verimlilik"]["hukum"] == "BELIRSIZ"     # gereksinim yoksa verimlilik sorusu anlamsızdır


def test_hukum_uyum():
    iyi = {"n6": 65, "yn": 60, "o": 77, "yo": 95}
    H = lambda **k: q.hukumler6(birimler(**{"SABIT": iyi, "SABIT_O_": iyi, "SABIT_N_": iyi, **k}))["uyum"]
    h = H()
    assert h["hukum"] == "OLUMLU" and not h["ihlaller"] and h["ek_deneyim"]["SABIT>O"] == [0] * 18 and h["yeni_beceri_donuste"] == "OLUMLU" and h["uzak"] == "OLUMLU"
    assert H(SABIT={**iyi, "o": 76.9})["donus"] == "OLUMSUZ" and H(SABIT={**iyi, "yo": 94.9})["donus"] == "OLUMSUZ" and H(SABIT={**iyi, "n6": 64.9})["kazanc"] == "OLUMSUZ" and H(SABIT={**iyi, "yn": 59.9})["kazanc"] == "OLUMSUZ"
    h = H(SABIT={**iyi, "eski": 59})
    assert h["hukum"] == "OLUMSUZ" and len(h["ihlaller"]) == 18 and H(SABIT={**iyi, "eski": 60})["hukum"] == "OLUMLU"
    assert H(SABIT={**iyi, "eski": 59}, D0={"eski": 63})["donus"] == "OLUMLU"        # başta zaten kayıp olan beceri TEST006 hasarı sayılmaz
    assert H(SABIT_O_={**iyi, "n6": 61.9})["yeni_beceri_donuste"] == "OLUMSUZ"


def test_hukum_qwen():
    H = lambda **k: q.hukumler6(birimler(**k))["qwen"]
    assert H(Q={"alan": 53})["hukum"] == "OLUMLU" and H(Q={"alan": 52.9})["hukum"] == "OLUMSUZ" and H(Q={"alan": 60}, S={"alan": 58})["hukum"] == "OLUMSUZ"
    assert H(Q={"alan": 60}, QZ={"alan": 60})["hukum"] == "BELIRSIZ"         # kopuk eşten ayrılmadı
    assert abs(q.egri_alani({"egri": [{"tur": 0, "N6": [0, 1]}, {"tur": 256, "N6": [1, 1]}, {"tur": 512, "N6": [1, 1]}, {"tur": 1024, "N6": [0, 1]}]}, 512) - 75) < 1e-9
    B = birimler()
    for b in B.values():
        for k in ("Q", "QK", "QZ", "K"):
            del b["kol"][k]
    h = q.hukumler6(B)
    assert h["qwen"]["hukum"] == "BELIRSIZ" and h["ani"]["hukum"] == "OLUMSUZ"


# ───────── arşiv, akış ve kayıt (yapay arşiv) ─────────
SABIT = ("KAYNAKLAR", "OZET", "TOHUMLAR", "AGLAR", "QWEN")


@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli yapay arşivler. TEST005 kodu olarak gömülü dosyaların kendisi mühürlenir."""
    y, F, B = tmp_path_factory.mktemp("drive") / q.KOK_ADI, {k: {} for k in q.KAYNAKLAR}, {}
    t1, t2, t4, t5 = KAYIT
    for a in ("QHM_TEST005_CPU.py", "qhm_ortak.py"):
        F["TEST005"]["kod/" + a] = (BURASI / a).read_bytes()
    D, U, T = q.q5.panel_dizileri5(1013, q.q5.OLCEK)
    yp = q.q5.yasam_paneli5(q.q5.OLCEK, 3)
    for i, (d, S, Y, k) in enumerate(itertools.product("AB", (1, 2), (1, 2), "CD")):
        ad, p = "1013_%s_S%d_Y%d" % (d, S, Y), yapay_ag(i)
        F["TEST002"].update({"ozel/eski_yasam_1013_%s.npz" % d: q.npz_bayt(t1), "ozel/yasam_1013_%s.npz" % d: q.npz_bayt(t2)})
        F["TEST004"]["ozel/yasam_kaydi_1013_%s_S%d.npz" % (d, S)] = q.npz_bayt(t4)
        F["TEST005"]["ozel/yasam_kaydi_%s.npz" % ad] = q.npz_bayt(t5)
        b = q.q5.temiz_ag5(p)
        F["TEST005"]["temiz_ag/%s_%s.npz" % (ad, k)] = b
        f = q.tara(p, D, U)
        g = q.q5.yeni_dogru(T, f, d)
        B.setdefault(ad, {"kol": {}})["kol"][k] = {"olcum": {str(L): {"dogru": q.pay(x)} for L, x in g.items()}, "t4": {str(L): q.pay(x) for L, x in q.q5.t4_dogru(T, f, d).items()},
                                                   "yasam": {"tur": q.q5.yasam_oyna(q.q5.yasam_kararlari(g, yp), yp)["tur"].tolist()}, "temiz": {"ag_sha256": q.sha(b)}}
    F["TEST005"]["TEST005.json"] = q.guzel({"birimler": B})
    olay = []
    for c, k in itertools.product((("arttı", "yükseldi", "çoğaldı", "büyüdü"), ("azaldı", "düştü", "eksildi", "küçüldü"), ("değişmedi", "aynı kaldı", "sabit kaldı", "olduğu gibi kaldı")), range(4)):
        olay += ["Yapay örnek %s %s." % (a, c[k]) for a in ("su", "tahıl", "odun", "ışık")]
    F["TEST001"] = {"ozel/tepki.npz": q.npz_bayt({"t8": T8}), "ozel/olaylar.json": json.dumps(olay).encode(), "model.json": q.guzel({"model": {"model": q.QWEN["model"], "parametre_sha256_once": "yapay", "parametre_sha256_sonra": "yapay"}})}
    ozet = {}
    for a, f in F.items():
        k = q.kaynak_yolu6(y, a)
        for ad, b in f.items():
            (k / ad).parent.mkdir(parents=True, exist_ok=True)
            (k / ad).write_bytes(b)
        b = q.guzel({"dosyalar": {ad: q.sha(b) for ad, b in f.items()}})
        (k / "TAMAM.json").write_bytes(b)
        ozet[a] = q.sha(b)
    eski = {a: getattr(q, a) for a in SABIT}
    q.KAYNAKLAR = {a: (*v[:2], ozet[a]) for a, v in q.KAYNAKLAR.items()}
    q.OZET = {**q.OZET, "TEST005.json": q.sha(F["TEST005"]["TEST005.json"]), "ozel/tepki.npz": q.sha(F["TEST001"]["ozel/tepki.npz"])}
    q.TOHUMLAR, q.AGLAR, q.QWEN = (1013,), ["1013_A", "1013_B"], {**q.QWEN, "parametre": "yapay"}
    yield y
    for a, v in eski.items():
        setattr(q, a, v)


def izler(d):
    return {str(x.relative_to(d)): q.sha(x.read_bytes()) for x in Path(d).rglob("*") if x.is_file()}


def kopya(kok, tmp_path):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y, ignore=shutil.ignore_patterns("TEST006"))
    return y


@pytest.fixture(scope="module")
def bitmis(kok):
    once, sorular = izler(kok), []
    r = q.ana(lambda m: (sorular.append(m), " e ")[1], kok=kok, olcek=KUCUK)
    return kok, once, sorular, r


def test_baslangic_birebir_ve_bozuk_yakalanir(kok, tmp_path):
    K = {a: q.Kaynak(a, q.kaynak_yolu6(kok, a), q.KAYNAKLAR[a][2]) for a in q.KAYNAKLAR}
    b = q.baslangic_denetimi6(K)
    assert not b["uyusmazlik"] and len(b["ag"]) == 16 and all(x[0] == x[1] for x in b["olay_eslemesi"].values())
    asil = q.tara
    try:
        q.tara = lambda p, D, U: asil({**p, "ba": p["ba"] + [0, 5]}, D, U)
        assert q.baslangic_denetimi6(K)["uyusmazlik"]
    finally:
        q.tara = asil
    y = kopya(kok, tmp_path)
    f = q.kaynak_yolu6(y, "TEST005") / "temiz_ag/1013_A_S1_Y1_C.npz"
    f.write_bytes(f.read_bytes()[:-1] + b"x")
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST006").rglob("TAMAM.json"))
    f.unlink()
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None


def test_eksik_kaynakta_yazmadan_durur(kok, tmp_path):
    y = kopya(kok, tmp_path)
    shutil.rmtree(y / "TEST004")
    once = izler(y)
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and izler(y) == once


def test_e_yolu_tek_soru_kaynak_degismez(bitmis, capsys):
    kok, once, sorular, r = bitmis
    assert r and not r["hazir"] and sorular == ["Drive’a kaydedilsin mi? (E/H) "] and r["sonuc"]["hukumler"]["gecerli"]
    simdi = izler(kok)
    assert {k: v for k, v in simdi.items() if not k.startswith("TEST006")} == once
    d = Path(r["dizin"])
    assert d.parent.parent == kok / "TEST006" / "gercek"
    for a in ("TEST006.json", "rapor.md", "gelisim_egrisi.svg", "donus_egrisi.svg", "yasam_egrisi.svg", "kaynak_zinciri.json", "ortam.json", "sure.json", "durum.json", "TAMAM.json", "karar_belgesi.md", "tablolar/kayit_secimi.csv", "tablolar/baglanti_acilma.csv", "tablolar/secici.csv", "kod/QHM_TEST006_CPU.py"):
        assert (d / a).is_file(), a
    for a in d.glob("*.svg"):
        xml.dom.minidom.parse(str(a))
    m = (d / "rapor.md").read_text("utf-8")
    assert [m.index(x) for x in q.SORULAR] == sorted(m.index(x) for x in q.SORULAR) and "nan" not in m.lower().split() and "dünyada ilk" not in m
    z = json.loads((d / "kaynak_zinciri.json").read_text("utf-8"))
    assert z["once_sonra_ayni"] and "temiz_ag/1013_A_S1_Y1_C.npz" in z["TEST005"]["okunan"] and "ozel/tepki.npz" in z["TEST001"]["okunan"]
    B = r["sonuc"]["birimler"]
    assert len(B) == 24 and all(b["qwen_kapali_esdeger"]["agirlik"] for a, b in B.items() if a == "1013_A_Z1_qwen") and all(all(b["temiz_karar_ayni"].values()) for b in B.values())
    assert all(b["kol"]["D0"]["olc"]["O"] == {L: v["dogru"] for L, v in [(L, {"dogru": x}) for L, x in b["kol"]["D0"]["olc"]["O"].items()]} for b in B.values())


def test_bitmis_kosu_yeniden_baslamaz(bitmis, monkeypatch):
    kok, _, _, r = bitmis
    once = izler(kok)
    monkeypatch.setattr(q, "deneyi_yap6", lambda *a: pytest.fail("bitmiş koşu yeniden başladı"))
    s = q.ana(lambda m: "E", kok=kok, olcek=KUCUK)
    assert s["hazir"] and s["dizin"] == r["dizin"] and izler(kok) == once


def test_kesinti_ve_devam_ayni_sonuc(bitmis, tmp_path, monkeypatch):
    kok, _, _, r = bitmis
    y = kopya(kok, tmp_path)
    asil, say = q.birimleri_calistir6, [0]

    def kes(adlar, is_, bitti, isci):
        def b(a, d):
            bitti(a, d)
            say[0] += 1
            if say[0] == 9:
                raise KeyboardInterrupt
        return asil(adlar, is_, b, isci)
    monkeypatch.setattr(q, "birimleri_calistir6", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert not list((y / "TEST006").rglob("TAMAM.json"))
    kos = []
    monkeypatch.setattr(q, "birimleri_calistir6", lambda adlar, *a: kos.append(list(adlar)) or asil(adlar, *a))
    s = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert 0 < len(kos[0]) <= 15
    sade = lambda o: json.loads(re.sub(r'"(egitim_cpu_s|tepe_bellek_mb|sure_s|bitis)": [^,\n}]+', r'"\1": 0', q.guzel(o).decode()))
    assert sade(s["sonuc"]) == sade(r["sonuc"]) and s["dizin"].endswith(Path(r["dizin"]).name)


def test_h_yolu_drive_a_yazmaz(kok, tmp_path, monkeypatch):
    once, inen = izler(kok), []
    g, c = types.ModuleType("google"), types.ModuleType("google.colab")
    c.files = types.SimpleNamespace(download=inen.append)
    c.drive = types.SimpleNamespace(mount=lambda *a, **k: pytest.fail("yerel arşiv varken Drive istendi"))
    g.colab = c
    monkeypatch.setitem(sys.modules, "google", g)
    monkeypatch.setitem(sys.modules, "google.colab", c)
    s = []
    r = q.ana(lambda m: (s.append(m), "h")[1], kaynak_kok=kok, yerel=tmp_path / "yerel", olcek=KUCUK)
    assert r and len(s) == 1 and izler(kok) == once and len(inen) == 1
    with zipfile.ZipFile(inen[0]) as z:
        assert z.testzip() is None and "TAMAM.json" in z.namelist() and "rapor.md" in z.namelist()
        t = json.loads(z.read("TAMAM.json"))["dosyalar"]
        assert all(q.sha(z.read(a)) == o for a, o in t.items())


@pytest.mark.parametrize("yanit", ["", "evet", "x", "E H", None])
def test_gecersiz_yanitta_yazmaz(kok, yanit, monkeypatch):
    once, say = izler(kok), []
    monkeypatch.setattr(q.q5, "drive_bagla", lambda y: pytest.fail("bağlanmamalı"))
    assert q.ana(lambda m: (say.append(1), yanit)[1], olcek=KUCUK) is None and len(say) == 1 and izler(kok) == once


def test_drive_izni_reddedilirse_durur(kok, monkeypatch, tmp_path):
    def red(y):
        raise q.Durdur("izin yok")
    monkeypatch.setattr(q.q5, "drive_bagla", red)
    monkeypatch.setattr(q, "yerel_kaynak6", lambda a, g: None)
    monkeypatch.chdir(tmp_path)
    assert q.ana(lambda m: "E") is None and q.ana(lambda m: "H", yerel=tmp_path / "y") is None and not (tmp_path / "y").exists()


def test_qwen_arsivi_eksikse_otekiler_surer(kok, tmp_path, monkeypatch):
    y = kopya(kok, tmp_path)
    (q.kaynak_yolu6(y, "TEST001") / "ozel/tepki.npz").write_bytes(b"bozuk")
    monkeypatch.setattr(q, "KUME", q.KUME)
    r = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    H = r["sonuc"]["hukumler"]
    assert H["qwen"]["hukum"] == "BELIRSIZ" and all(H[k]["hukum"] in ("OLUMLU", "OLUMSUZ", "BELIRSIZ") and "fark" in H[k] for k in ("ani", "buyume")) and "N6" in H["uyum"]
    assert "TEST001 Qwen arşivi kullanılamadı" in (Path(r["dizin"]) / "rapor.md").read_text("utf-8")


def test_eszamanli_yazim_engellenir(kok, tmp_path):
    k = q.ortak.Kilit(tmp_path / "TEST006").al()
    try:
        with pytest.raises(q.Durdur):
            q.ortak.Kilit(tmp_path / "TEST006").al()
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter_tek_hucre_ve_yasak_icerik():
    d = json.loads((BURASI / "QHM_TEST006_CPU.ipynb").read_text("utf-8"))
    k = [c for c in d["cells"] if c["cell_type"] == "code"]
    m = "".join(k[0]["source"])
    assert len(k) == 1 and k[0]["outputs"] == [] and k[0]["execution_count"] is None
    e = {}
    exec(compile(m[:m.rindex("_y = pathlib")], "defter", "exec"), e)
    for a in q.DOSYALAR:
        assert e["_D"][a].encode() == (BURASI / a).read_bytes() and e["_OZET"][a] == q.sha(e["_D"][a].encode())
    kod = "".join(e["_D"][a] for a in ("QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py"))
    for y in ("github.com", "api.github", "import torch", "import transformers", "ghp_", "getpass", "huggingface"):
        assert y not in kod.lower()
    assert e["_D"]["QHM_TEST006_CPU.py"].count("sor(SORU)") == 1 and "allow_pickle=True" not in kod and m.rstrip().endswith("_r = qhm6.ana(input)")
