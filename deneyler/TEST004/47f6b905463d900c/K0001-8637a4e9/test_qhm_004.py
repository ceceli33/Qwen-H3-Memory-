# -*- coding: utf-8 -*-
"""QHM TEST004 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive taklittir.
Çalıştırma: python -m pytest -q test_qhm_004.py"""
import importlib.util, io, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent


def modul():
    s = importlib.util.spec_from_file_location("q4_sinama", BURASI / "QHM_TEST004_CPU.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


q = modul()
KUCUK = {"deneyim": 64, "grup": "gelisim", "uzak": 8, "ornekleme": 50}


def yapay_ag(no):
    r = np.random.default_rng([77, no])
    p = {"E": r.normal(size=(8, 16)), "Va": r.normal(size=(48, 2)) * .3, "ba": np.zeros(2)}
    for k in "zrh":
        p["W" + k], p["U" + k], p["b" + k] = r.normal(size=(16, 48)) / 4, np.linalg.qr(r.normal(size=(48, 48)))[0], np.zeros(48)
    return p


def yapay_yasam(tohum):
    d = q.ortak.panel(tohum)[0]["egitim"][:40]
    r = np.random.default_rng(5)
    return {"gozlem": d[None], "eylem": r.integers(0, 2, (1, 40)), "getiri": r.choice([1.0, -1.0], (1, 40)), "metin": np.zeros((1, 40), np.int64)}


EBEVEYN, YASAM = yapay_ag(1), yapay_yasam(1013)
ESKI = q.ortak.eski_banka(YASAM, 1013)


def yasa(kol="D", dunya="B", n=64, sira=1, **k):
    return q.yasa4(EBEVEYN, ESKI, 1013, dunya, sira, kol, n, **k)


def esit(a, b):
    return set(a) == set(b) and all(np.array_equal(a[k], b[k]) for k in a)


# ───────── veri bölmesi ─────────
def test_bolme_ve_kacak():
    b = q.bolme()
    assert [len(b[k]) for k in ("egitim", "gelisim", "sinama")] == [128, 32, 96]
    k = q.kacak_denetimi(q.OLCEK)
    assert all(k["denetim"].values()) and set(k["ortusme_7_8"].values()) == {0}
    a = {s: {tuple(x) for x in q.akis(s, 1536)[:, :2].tolist()} for s in (1, 2)}
    P = q.panel4(q.OLCEK)
    assert not any((int(n), L) in a[s] for s in a for L in (4, 5, 6) for n in P[L])
    assert [len(P[L]) for L in (4, 5, 6, 7, 8)] == [96, 384, 1536, 256, 256] and a[1] != a[2]


def test_kacak_yakalanir(monkeypatch):
    asil = q.akis
    monkeypatch.setattr(q, "akis", lambda s, n: np.r_[asil(s, n)[:-1], [[int(q.bolme()["sinama"][0]), 4, 0, 0, 0]]])
    with pytest.raises(q.Durdur):
        q.kacak_denetimi(q.OLCEK)


def test_isaretler_anlamsal_eslenir():
    v = q.V8
    for t in (431, 1013):
        X, Y, ara = q.ortak.isaretler(t)
        d = q.dizi_yap(t, np.full(8, 27), 4, v)               # 27 = 0,1,2,3
        assert (d[:, 2:6] == ara[[0, 1, 2, 3]]).all() and set(d[:, 0]) == {6, 7} and set(d[:, 1]) == {X, Y} == set(d[:, -1])


def test_eski_kayit_kapali_gorevden_almaz():
    gizli = {tuple(x) for x in q.ortak.panel(1013)[0]["sinama"].tolist()}
    assert len(ESKI["eylem"]) == 32 and not any(tuple(x[:5]) in gizli for x in ESKI["dizi"].tolist())


# ───────── çevre ─────────
def gecit(dunya="A", L=(4, 6)):
    v = q.V8[:2]
    d = np.concatenate([q.doldur(q.dizi_yap(1013, np.array([5]), l, v[i:i + 1])) for i, l in enumerate(L)])
    return q.Gecit(d, np.array(L) + 3, v, dunya), v


def test_isaret_ve_odul_zamani():
    g, v = gecit()
    with pytest.raises(q.Durdur):
        g.karar(np.zeros(2, int), [q.ortak.Beden()], [])      # gözlem bitmeden karar yok
    n = 0
    while (x := g.gozle()) is not None:
        n += 1
        assert x.shape == (2,)
    assert n == 9
    g.karar(np.zeros(2, int), [q.ortak.Beden()], [])
    with pytest.raises(q.Durdur):
        g.gozle()
    with pytest.raises(q.Durdur):
        g.karar(np.zeros(2, int), [q.ortak.Beden()], [])


def test_odul_dogru_ve_ters_dunya():
    for e in (0, 1):
        s = {}
        for w in "AB":
            g, v = gecit(w)
            while g.gozle() is not None:
                pass
            s[w] = g.karar(np.full(2, e), [q.ortak.Beden()], [])[0]
            assert ((s[w] > 0) == (q.ortak.dogru_kapi2(v, w) == e)).all()
        assert (s["A"] == -s["B"]).all()


def test_karsiolgusal_sonuc_hesaplanmaz(monkeypatch):
    cagri, asil = [], q.ortak.verilen_kaynak
    monkeypatch.setattr(q.ortak, "verilen_kaynak", lambda v, e, w: cagri.append(np.array(e)) or asil(v, e, w))
    _, k = yasa("B")
    assert np.array_equal(np.concatenate(cagri), k["eylem"]) and len(cagri) == 2


def test_gelecek_bilgi_sizmaz():
    # ilk bloktaki kararlar dünyadan (yani henüz görülmemiş sonuçtan) etkilenmez; sonrakiler etkilenir
    a, b = yasa("C", "A")[1], yasa("C", "B")[1]
    assert np.array_equal(a["eylem"][:32], b["eylem"][:32]) and (a["sonuc"][:32] == -b["sonuc"][:32]).all()
    # sonraki işaret değişince önceki durum değişmez
    d = q.doldur(q.dizi_yap(1013, np.array([100, 101]), 6, q.V8[[0, 1]]))
    iz = []
    q.ileri4(EBEVEYN, d, np.array([9, 9]), iz)
    assert np.array_equal(iz[6][1][1][0], iz[6][1][1][1]) and not np.array_equal(iz[7][1][1][0], iz[7][1][1][1])


def test_olum_cevreyi_sifirlar_agirligi_sifirlamaz():
    izli = {}
    p, k = yasa("B", n=256, izle=lambda b, p: izli.__setitem__(b, p["Va"].copy()))
    assert len(k["olum"]) > 0 and len({v.tobytes() for v in izli.values()}) == len(izli)
    for j in k["olum"]:
        assert min(k["stok"][j]) == 0
        if j + 1 < 256:
            assert max(abs(int(x) - 4) for x in k["stok"][j + 1]) <= 1


# ───────── öğrenme ─────────
def paket(n=12):
    r = np.random.default_rng(3)
    d = np.concatenate([q.doldur(q.dizi_yap(1013, r.integers(0, 4 ** L, n), L, q.V8[r.integers(0, 8, n)])) for L in (4, 6)])
    return d, np.repeat([7, 9], n), r.integers(0, 2, 2 * n), r.choice([1.0, -1.0], 2 * n)


@pytest.mark.parametrize("kol", ["B", "C", "D"])
def test_turev_sayisal(kol):
    p, (d, u, e, s) = q.yol_ekle(EBEVEYN), paket()
    p["Yd"] += np.random.default_rng(1).normal(size=p["Yd"].shape) * .1
    p["c"] += .1

    def kayip():
        h = q.ileri4(p, d, u) @ p["Va"] + p["ba"]
        return np.logaddexp(0, -(h[:, 1] - h[:, 0]) * np.where(e == 1, 1, -1) * s).mean()
    g = q.turev4(p, d, u, e, s, kol)
    assert set(g) == set(q.OGRENEN[kol])
    for k in g:
        i = np.unravel_index(np.argmax(np.abs(g[k])), g[k].shape)
        x = p[k][i]
        p[k][i] = x + 1e-5
        a = kayip()
        p[k][i] = x - 1e-5
        b = kayip()
        p[k][i] = x
        assert abs(g[k][i] - (a - b) / 2e-5) < 1e-7


def test_yerel_kural_ileri_izle_ayni():
    """Y kuralı yalnız ileri taşınan izler ve sondaki hatayla da hesaplanabilir; geçmişe geri hesap gerekmez."""
    p, (d, u, e, s) = q.yol_ekle(EBEVEYN), paket(4)
    p["Yd"] += .05
    g = q.turev4(p, d, u, e, s, "Y")
    iz_, n = [], len(d)
    h = q.ileri4(p, d, u, iz_)
    iY, iK, ic = np.zeros((n, 2, 48)), np.zeros((n, 48, 2, 48)), np.zeros((n, 2, 48))
    for m, ((x, hp, z, r, c), y, a) in iz_:                   # zaman ileri akar
        sonum = np.where(m[:, None], 1 - z, 1.0)
        iY, iK, ic = iY * sonum[:, None], iK * sonum[:, None, None], ic * sonum[:, None]
        t = (1 - a * a)[:, :, None] * p["Yd"][None]
        iY += m[:, None, None] * a[:, :, None]
        iK += m[:, None, None, None] * y[:, :, None, None] * t[:, None]
        ic += m[:, None, None] * t
    f = h @ p["Va"] + p["ba"]
    yon = np.where(e == 1, 1.0, -1.0) * s
    b = -q.ortak._s(-(f[:, 1] - f[:, 0]) * yon) * yon / n
    L = np.stack([-b, b], 1) @ p["Va"].T
    assert np.allclose((iY * L[:, None]).sum(0), g["Yd"], atol=1e-12)
    assert np.allclose((iK * L[:, None, None]).sum((0, 3)), g["K"], atol=1e-12) and np.allclose((ic * L[:, None]).sum((0, 2)), g["c"], atol=1e-12)


@pytest.mark.parametrize("kol", ["B", "C", "D", "Y"])
def test_yalniz_izinli_agirlik_degisir(kol):
    once = q.ag_ozeti(EBEVEYN)
    p, _ = yasa(kol)
    ilk = q.yol_ekle(EBEVEYN) if kol in "DY" else EBEVEYN
    assert {k for k in p if not np.array_equal(p[k], ilk[k])} == set(q.OGRENEN[kol])
    assert q.ag_ozeti(EBEVEYN) == once


def test_yeni_yapi_baslangicta_ayni_ve_ogrenmesiz_kol():
    D, U, T = q.panel_dizileri(1013, KUCUK)
    assert np.array_equal(q.tara(q.yol_ekle(EBEVEYN), D, U), q.tara(EBEVEYN, D, U))
    p, k = yasa("D", ogrenme=False)
    assert esit(p, q.yol_ekle(EBEVEYN)) and len(k["sonuc"]) == 64


def test_esit_butce_ve_ayni_sinyal(monkeypatch):
    adet, asil = {}, q.turev4

    def say(p, d, u, e, s, kol):
        adet.setdefault(kol, []).append((len(d), d.tobytes(), (np.where(e == 1, 1, -1) * s).tobytes()))
        return asil(p, d, u, e, s, kol)
    monkeypatch.setattr(q, "turev4", say)
    K = {k: yasa(k)[1] for k in "BCDY"}
    assert all(len(v) == 16 and all(x[0] == 32 for x in v) for v in adet.values())
    assert adet["B"] == adet["C"] == adet["D"] == adet["Y"]   # aynı diziler ve aynı öğrenme yönü
    assert all(np.array_equal(K[k]["kesif"], K["B"]["kesif"]) for k in K)


def test_karistirma_yalniz_bagi_bozar():
    _, k = yasa("D", karisik=True)
    for b in (0, 32):
        assert sorted(k["sonuc"][b:b + 32]) == sorted(k["verilen_sonuc"][b:b + 32])
    assert (k["sonuc"] != k["verilen_sonuc"]).any()
    assert np.array_equal(*(yasa("D")[1][a] for a in ("sonuc", "verilen_sonuc")))


@pytest.mark.parametrize("kol", ["B", "C", "D", "Y"])
def test_ogrenme_kaybi_dusurur(kol):
    p, (d, u, e, s) = (q.yol_ekle(EBEVEYN) if kol in "DY" else dict(EBEVEYN)), paket(4)
    f = lambda: float(np.logaddexp(0, -q.tara(p, d, u) * np.where(e == 1, 1, -1) * s).mean())
    a, o = f(), q.Adam4(q.OGREN["hiz"][kol])
    for _ in range(60):
        o.adim(p, q.turev4(p, d, u, e, s, kol))
    assert f() < a


# ───────── değerlendirme ─────────
def test_tarama_ve_temiz_acilis():
    D, U, T = q.panel_dizileri(1013, KUCUK)
    for p in (EBEVEYN, yasa("D")[0]):
        h = q.ileri4(p, D, U) @ p["Va"] + p["ba"]
        f = q.tara(p, D, U)
        assert np.abs(f - (h[:, 1] - h[:, 0])).max() < 1e-12
        c = q.temiz_kos4(q.temiz_ag(p), D, U, np.random.default_rng(0).permutation(len(D)))
        assert np.array_equal(c["acik"] > 0, f > 0) and np.abs(c["acik"] - f).max() < 1e-12
        assert np.abs(c["hep"] - q.tara(p, D, U, "hep")).max() < 1e-12 and np.abs(c["ilk"] - q.tara(p, D, U, "ilk")).max() < 1e-12
        assert len(np.unique(c["hep"].round(9))) <= 6         # geçmiş silinince karar yalnız son işarete bağlı


def test_temiz_paket_yabanci_alan_reddeder():
    for ek in ({"banka": np.zeros(3)}, {"K": np.zeros((48, 2))}, {"Va": np.zeros((48, 3))}, {"ba": np.array([np.nan, 0.0])}):
        with pytest.raises(q.Durdur):
            q.temiz_ag_denetle(q.npz_bayt({**{k: EBEVEYN[k] for k in q.TEMIZ_ANAHTAR}, **ek}))
    b = io.BytesIO()
    np.savez(b, E=np.array([{}], dtype=object))
    with pytest.raises(Exception):
        q.temiz_ag_denetle(b.getvalue())


def test_kesme_ve_geri_yukleme():
    P = {"A": EBEVEYN, **{k: yasa(k)[0] for k in "BCDY"}}
    D, U, T = q.panel_dizileri(1013, KUCUK)
    m = q.mudahaleler(P, D, U, T, "B")
    assert all(m["denetim"].values())
    d = q.panel_dogru(T, q.tara(EBEVEYN, D, U), "B")
    assert m["kosul"]["B_eski_cikis"]["6"] == q.pay(d[6])
    P["D"] = {**P["D"], "Uz": P["D"]["Uz"] + 1e-6}            # eski ağırlığa dokunulursa denetim yakalar
    assert not all(q.mudahaleler(P, D, U, T, "B")["denetim"].values())


def test_yasam_sinamasi_ters_dunya():
    v = np.random.default_rng(1).integers(0, 2, (2048, 3))
    A = q.ortak.dogru_kapi2(v, "A")
    assert q.ortak.yasam_ozeti(q.ortak.yasamlar(A, v, "A"))["gecilen"] == 64 and q.ortak.yasam_ozeti(q.ortak.yasamlar(A, v, "B"))["gecilen"] < 32


# ───────── karar kuralları ─────────
def birim(a6, eski=64, temiz=True, d4=None, uzak=None, cift=100, egri=None):
    """a6: kol -> yüzde"""
    k = {}
    for x in q.HEPSI:
        o = {L: {"dogru": [int(round(a6[x] * 100)), 10000]} for L in "2345678"}
        o["4"] = {"dogru": [(d4 or {}).get(x, 10000), 10000]}
        for L in "78":
            o[L] = {"dogru": [(uzak or {}).get(x, 5000), 10000]}
        o["6"]["cift_ihtiyac"] = {"ikisi_de_dogru": [cift, 100]}
        k[x] = {"olcum": o, "eski": {"dogru": [eski, 64]}, "temiz": {"karar_ayni": temiz}, "yasam": {"fark_A": {"gecilen": 0, "aralik95": [0, 0]}},
                "egri": [{"deneyim": n, "6": [z, 100], "ihtiyac_cift6": [z, 100]} for n, z in (egri or {}).get(x, [(0, 10), (64, 90), (128, 90)])]}
    return {"kol": k}


def hepsi(**k):
    a = {**{x: 50 for x in q.HEPSI}, **k.pop("a6", {})}
    return {"%s_%s_S%d" % (t, d, s): birim(a, **k) for t in q.TOHUMLAR for d in "AB" for s in (1, 2)}


def test_hukum_sinirlari():
    H = lambda **k: q.hukumler4(hepsi(**k))
    h = H(a6={"C": 80, "D": 85, "B": 79.99, "Y": 60})
    assert [h[k]["kazanim"]["hukum"] for k in "BCDY"] == ["GECMEDI", "GECTI", "GECTI", "GECMEDI"]
    assert h["D"]["ek_deger"]["hukum"] == "GECTI" and h["Y"]["sonuc_katkisi"]["hukum"] == "GECTI" and h["C"]["ek_deger"]["hukum"] == "UYGULANMAZ"
    assert H(a6={"D": 90, "F": 80.01})["D"]["sonuc_katkisi"]["hukum"] == "GECMEDI"
    assert H(a6={"D": 90, "A": 71})["D"]["kazanim"]["hukum"] == "GECMEDI" and H(a6={"D": 90}, cift=69)["D"]["kazanim"]["hukum"] == "GECMEDI"
    assert H(a6={"D": 90}, temiz=False)["D"]["kazanim"]["hukum"] == "GECERSIZ"
    assert H(eski=59)["B"]["koruma"]["hukum"] == "GECMEDI" and H(eski=60)["B"]["koruma"]["hukum"] == "GECTI"
    assert H(d4={"D": 9699})["D"]["koruma"]["hukum"] == "GECMEDI" and H(d4={"D": 9700})["D"]["koruma"]["hukum"] == "GECTI"
    assert H(uzak={"D": 6000})["D"]["uzunluk"]["hukum"] == "GECTI" and H(uzak={"D": 5999})["D"]["uzunluk"]["hukum"] == "GECMEDI"
    e = {"D": [(0, 10), (32, 90), (64, 90)], "B": [(0, 10), (32, 10), (64, 90)], "C": [(0, 10), (32, 10), (64, 90)]}
    assert H(egri=e)["D"]["ek_deger"]["hukum"] == "AZ_DENEYIM" and H()["D"]["ek_deger"]["hukum"] == "GECMEDI"


def test_hukum_tek_sira_yetmez_ve_eksik_belirsiz():
    B = hepsi(a6={"D": 95})
    B["1013_B_S2"] = birim({**{x: 50 for x in q.HEPSI}, "D": 60})
    assert q.hukumler4(B)["D"]["kazanim"]["hukum"] == "GECMEDI"
    del B["431_A_S1"]
    assert {v["hukum"] for v in q.hukumler4(B)["D"].values()} == {"BELIRSIZ"}


def test_basari_deneyimi_kalici_olmali():
    e = lambda *z: [{"deneyim": n, "6": [v, 100], "ihtiyac_cift6": [v, 100]} for n, v in z]
    assert q.basari_deneyimi(e((0, 0), (32, 90), (64, 50), (128, 90))) == 128 and q.basari_deneyimi(e((0, 0), (32, 90), (64, 50))) is None


# ───────── arşiv, akış ve kayıt (yapay arşiv) ─────────
@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli yapay TEST002 ve TEST003 arşivi. Özgün kod yerine ortak parçaların kendisi mühürlenir."""
    y = tmp_path_factory.mktemp("drive") / q.KOK_ADI
    o = Path(q.ortak.__file__).read_bytes()
    a = {d: yapay_ag(i) for i, d in enumerate("AB")}
    aglar, uz, eski = {}, {}, 0
    P = q.ortak.paneller(1013)
    for d, p in a.items():
        dog = lambda x: (q.tara(p, P[x]["dizi"], P[x]["uzunluk"]) > 0) == q.ortak.dogru_vektor(P, x, d)
        uz[d] = dog("uzun")
        eski += int(dog("eski").sum())
        ag = q.ortak.Ag(q.ortak.t2, p, 1013)
        S = ag.agac(6)
        aglar["1013_" + d] = {"olcum": {str(L): {"dogru": q.olcumler(q.ortak.tablo_kur(ag, S, L), d)["dogru"]} for L in (2, 3, 4, 5, 6)}}
    f2 = {"kod/QHM_TEST001_T4.py": o, "kod/QHM_TEST002_T4.py": o, **{"temiz_ag/1013_%s_YENI_AG.npz" % d: q.npz_bayt(a[d]) for d in a},
          **{"ozel/eski_yasam_1013_%s.npz" % d: q.npz_bayt(YASAM) for d in a}}
    f3 = {"kod/QHM_TEST003_CPU.py": o, "TEST003.json": q.guzel({"aglar": aglar})}
    t = {}
    for no, f in ((2, f2), (3, f3)):
        k = q.kaynak_yolu(y, no)
        for ad, b in f.items():
            (k / ad).parent.mkdir(parents=True, exist_ok=True)
            (k / ad).write_bytes(b)
        b = q.guzel({"dosyalar": {ad: q.sha(b) for ad, b in f.items()}})
        (k / "TAMAM.json").write_bytes(b)
        t[no] = q.sha(b)
    q._sinama = {"T2_TAMAM": t[2], "T3_TAMAM": t[3], "TOHUMLAR": (1013,), "BEKLENEN": {"eski": eski, "uzun_ortak": {1013: int((uz["A"] & uz["B"]).sum())},
                 "odak": {L: aglar["1013_B"]["olcum"][L]["dogru"][0] for L in "456"}}, "ozet": q.sha(o)}
    return y


@pytest.fixture
def m(kok, monkeypatch):
    for k in ("T2_TAMAM", "T3_TAMAM", "TOHUMLAR", "BEKLENEN"):
        monkeypatch.setattr(q, k, q._sinama[k])
    monkeypatch.setattr(q.ortak, "KAYNAK", {k: {**v, "dosya": q._sinama["ozet"]} for k, v in q.ortak.KAYNAK.items()})
    return q


class Sor:
    def __init__(self, c):
        self.c, self.n = c, []

    def __call__(self, m):
        self.n.append(m)
        return self.c


def iz(y):
    return {str(x.relative_to(y)): q.sha(x.read_bytes()) for x in sorted(Path(y).rglob("*")) if x.is_file()}


def kaynak_izi(k):
    return {a: v for a, v in iz(k).items() if not a.startswith("TEST004")}


@pytest.fixture(scope="module")
def tam(kok, tmp_path_factory):
    """Kesintisiz E koşusu; sonraki sınamalar bunu karşılaştırır."""
    y = tmp_path_factory.mktemp("tam") / q.KOK_ADI
    shutil.copytree(kok, y)
    mp = pytest.MonkeyPatch()
    for k in ("T2_TAMAM", "T3_TAMAM", "TOHUMLAR", "BEKLENEN"):
        mp.setattr(q, k, q._sinama[k])
    mp.setattr(q.ortak, "KAYNAK", {k: {**v, "dosya": q._sinama["ozet"]} for k, v in q.ortak.KAYNAK.items()})
    once, s = kaynak_izi(y), Sor("e")
    r = q.ana(s, kok=y, olcek=KUCUK)
    mp.undo()
    return {"kok": y, "r": r, "sor": s, "once": once}


SURELI = ("sure.json", "TEST004.json", "rapor.md", "TAMAM.json", "SHA256SUMS.txt", "durum.json", "durum.onceki.json", "gunluk.txt", "tablolar/cevrimici.csv")


def yalin(o):
    """Süreler dışında aynı mı?"""
    if isinstance(o, dict):
        return {k: yalin(v) for k, v in o.items() if k not in ("egitim_cpu_s", "sure_s", "bitis", "TAMAM")}
    return [yalin(v) for v in o] if isinstance(o, list) else o


def test_E_kosusu(tam):
    r, d = tam["r"], Path(tam["r"]["dizin"])
    assert tam["sor"].n == [q.SORU] and not r["hazir"] and kaynak_izi(tam["kok"]) == tam["once"]
    assert d.parent.parent == tam["kok"] / "TEST004" / "gercek" and re.fullmatch(r"K0001-[0-9a-f]{8}", d.name)
    for a in ("TEST004.json", "rapor.md", "gelisim_egrisi.svg", "TAMAM.json", "karar_belgesi.md", "ortam.json", "kaynak_zinciri.json", "veri_bolmesi.json", "gunluk.txt", "durum.json",
              "tablolar/dogruluk.csv", "tablolar/gelisim_egrisi.csv", "tablolar/yasam.csv", "tablolar/eski_hatalar.csv", "temiz_ag/1013_B_S2_D.npz", "kod/qhm_ortak.py"):
        assert (d / a).is_file(), a
    t = json.loads((d / "TAMAM.json").read_text("utf-8"))["dosyalar"]
    assert all(q.sha((d / a).read_bytes()) == h for a, h in t.items())
    assert not (tam["kok"] / "TEST004" / "kilit.json").exists()


def test_rapor_ve_egri_okunur(tam):
    d = Path(tam["r"]["dizin"])
    y = (d / "rapor.md").read_text("utf-8")
    assert [y.index(s) for s in q.SORULAR] == sorted(y.index(s) for s in q.SORULAR) and y.index(q.SORULAR[4]) < y.index("## Hükümler")
    assert not re.search(r"\bnan\b|\bNone\b|%s", y) and "GECTI" not in y
    x = xml.dom.minidom.parseString((d / "gelisim_egrisi.svg").read_bytes())
    assert len(x.getElementsByTagName("polyline")) == 8


def test_birim_kaydi_tutarli(tam):
    s = tam["r"]["sonuc"]
    for u, b in s["birimler"].items():
        assert set(b["kol"]) == set(q.HEPSI) and all(k["temiz"]["karar_ayni"] for k in b["kol"].values()) and all(b["mudahale"]["denetim"].values())
        assert b["sinyaller"]["sinyal_kollarda_ayni"] and b["E"]["ebeveynle_ayni_karar"] and b["sinyaller"]["gercek_sonuc"] == 64
        assert [e["deneyim"] for e in b["kol"]["D"]["egri"]] == [0, 32, 64] and b["kol"]["D"]["egri"][0]["6"] == b["kol"]["A"]["olcum"]["6"]["dogru"]
        assert b["kol"]["D"]["egri"][-1]["6"] == b["kol"]["D"]["olcum"]["6"]["dogru"]
        assert b["kol"]["A"]["olcum"]["6"]["cift_ihtiyac"]["karar_degisen"][1] == 32 * 16 * 4


def test_bitmis_kosu_yeniden_calismaz(tam, m, monkeypatch):
    monkeypatch.setattr(q, "birimleri_calistir", lambda *a: pytest.fail("eğitim yeniden başladı"))
    once = iz(tam["kok"])
    r = q.ana(Sor("E"), kok=tam["kok"], olcek=KUCUK)
    assert r["hazir"] and r["sonuc"] == tam["r"]["sonuc"] and iz(tam["kok"]) == once


def test_kesinti_ve_devam_ayni_sonuc(kok, tam, m, tmp_path, monkeypatch):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    asil, n = q.Kosu4.parca_yaz, []

    def kes(self, ad, d):
        asil(self, ad, d)
        n.append(ad)
        if sum(a.startswith("birim_") for a in n) == 2:
            raise KeyboardInterrupt
    monkeypatch.setattr(q.Kosu4, "parca_yaz", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(Sor("E"), kok=y, olcek=KUCUK, isci=1)
    monkeypatch.setattr(q.Kosu4, "parca_yaz", asil)
    d = next((y / "TEST004" / "gercek").glob("*/K0001-*"))
    assert not (d / "TAMAM.json").exists()
    bozuk = d / "birimler" / "1013_A_S1.json"                 # kaydedilmiş bir parça da bozulursa yeniden yapılır
    bozuk.write_bytes(b"{}")
    once = {a: h for a, h in iz(d).items() if "1013_A_S2" in a}
    r = q.ana(Sor("E"), kok=y, olcek=KUCUK)
    assert yalin(r["sonuc"]) == yalin(tam["r"]["sonuc"]) and all(iz(d)[a] == h for a, h in once.items())
    a, b = iz(r["dizin"]), iz(tam["r"]["dizin"])
    assert all(a[k] == b[k] for k in b if k not in SURELI and not k.startswith("birimler/")) and list(d.glob("birimler/*.bozuk-*"))


def test_H_drive_yazmaz_zip_saglam(kok, tam, m, tmp_path):
    once, s = iz(kok), Sor("h")
    r = q.ana(s, kaynak_kok=kok, yerel=tmp_path / "y", olcek=KUCUK)
    assert s.n == [q.SORU] and iz(kok) == once and yalin(r["sonuc"]) == yalin(tam["r"]["sonuc"])
    with zipfile.ZipFile(next((tmp_path / "y").glob("*.zip"))) as z:
        assert z.testzip() is None
        t = json.loads(z.read("TAMAM.json"))["dosyalar"]
        assert set(z.namelist()) == set(t) | {"TAMAM.json"} and all(q.sha(z.read(a)) == h for a, h in t.items())


@pytest.mark.parametrize("c", ["", "x", "evet", "EH"])
def test_gecersiz_yanit_tek_soru(c, tmp_path, monkeypatch, m):
    monkeypatch.setattr(q, "drive_bagla", lambda *_: pytest.fail("Drive istendi"))
    s = Sor(c)
    assert q.ana(s, kok=tmp_path / "k", yerel=tmp_path / "y") is None and len(s.n) == 1 and not list(tmp_path.iterdir())


def test_H_kaynak_yoksa_yalniz_okuma_ister(m, tmp_path, monkeypatch):
    g = types.ModuleType("google.colab")
    g.drive = types.SimpleNamespace(mount=lambda y, **k: (_ for _ in ()).throw(ValueError(str(k))))
    monkeypatch.setitem(sys.modules, "google", types.ModuleType("google"))
    monkeypatch.setitem(sys.modules, "google.colab", g)
    monkeypatch.setattr(q, "yerel_kaynak", lambda *a: None)
    istek, asil = [], q.drive_bagla
    monkeypatch.setattr(q, "drive_bagla", lambda o: istek.append(o) or asil(o))
    assert q.ana(Sor("H"), yerel=tmp_path / "y") is None and istek == [True] and not (tmp_path / "y").exists()


def test_yerel_zip_kaynagi(kok, m, tmp_path):
    (tmp_path / "i").mkdir()
    k = q.kaynak_yolu(kok, 3)
    with zipfile.ZipFile(tmp_path / "i" / ("QHM_TEST003_sonuc_%s.zip" % q.T3_KOSU), "w") as z:
        for a in iz(k):
            z.write(k / a, a)
    y = q.yerel_kaynak(3, tmp_path, tmp_path / "i")
    assert q.Kaynak("TEST003", y, q.T3_TAMAM).oku("TEST003.json") and q.yerel_kaynak(2, tmp_path, tmp_path / "i") is None
    with zipfile.ZipFile(tmp_path / "i" / ("QHM_TEST002_kayit_%s.zip" % q.T2_KOSU), "w") as z:
        z.writestr("../kotu", "x")
    with pytest.raises(q.Durdur):
        q.yerel_kaynak(2, tmp_path, tmp_path / "i")


@pytest.mark.parametrize("dosya,no,ne", [("TAMAM.json", 2, "boz"), ("TAMAM.json", 3, "sil"), ("temiz_ag/1013_B_YENI_AG.npz", 2, "boz"), ("temiz_ag/1013_A_YENI_AG.npz", 2, "sil"), ("TEST003.json", 3, "boz")])
def test_bozuk_arsiv_durdurur(kok, m, tmp_path, capsys, dosya, no, ne):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    f = q.kaynak_yolu(y, no) / dosya
    f.unlink() if ne == "sil" else f.write_bytes(f.read_bytes()[:-1] + b"X")
    assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None and "DURDU" in capsys.readouterr().out
    assert not list(y.glob("TEST004/gercek/*/*/TAMAM.json")) and not list(y.glob("TEST004/gercek/*/*/birimler"))


def test_baslangic_uyusmazligi_tani_birakir(kok, m, tmp_path, monkeypatch):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    monkeypatch.setattr(q, "BEKLENEN", {**q.BEKLENEN, "eski": 1})
    assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None
    assert json.loads(next(y.glob("TEST004/gercek/*/*/tani.json")).read_text("utf-8"))["uyusmazlik"] and not list(y.glob("TEST004/gercek/*/*/birimler"))


def test_ortak_kod_degisirse_durur(kok, m, monkeypatch):
    k = [q.Kaynak("TEST00%d" % n, q.kaynak_yolu(kok, n), t) for n, t in ((2, q.T2_TAMAM), (3, q.T3_TAMAM))]
    assert q.kod_denetle(*k)
    K = json.loads(json.dumps(q.ortak.KAYNAK))
    K["QHM_TEST002_T4.py"]["parca"]["Beden"] = "0" * 64
    monkeypatch.setattr(q.ortak, "KAYNAK", K)
    with pytest.raises(q.Durdur):
        q.kod_denetle(*k)


def test_birim_hatasi_basari_gosterilmez(kok, m, tmp_path, monkeypatch, capsys):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    assert q.ana(Sor("E"), kok=y, olcek={**KUCUK, "deneyim": 33}) is None      # 32'nin katı değil: birim hata verir
    assert "DURDU" in capsys.readouterr().out and not list(y.glob("TEST004/gercek/*/*/TAMAM.json"))


def test_ikinci_oturum_reddedilir(kok, m, tmp_path, capsys):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    k = q.ortak.Kilit(y / "TEST004").al()
    try:
        assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None and "başka bir oturum" in capsys.readouterr().out
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter():
    n = json.loads((BURASI / "QHM_TEST004_CPU.ipynb").read_text("utf-8"))
    kod = [c for c in n["cells"] if c["cell_type"] == "code"]
    assert len(kod) == 1 and kod[0]["outputs"] == [] and kod[0]["execution_count"] is None
    k = "".join(kod[0]["source"])
    compile(k, "defter", "exec")
    kaynak = (BURASI / "QHM_TEST004_CPU.py").read_text("utf-8") + (BURASI / "qhm_ortak.py").read_text("utf-8")
    assert "#" + "@param" not in k and kaynak.count("sor(SORU)") == 1 and not re.search(r"(?<![\w.])input\(", kaynak)
    for x in ("github.com", "api.github", "urllib", "requests", "http.client", "userdata", "getpass", "torch.", "AutoModel"):
        assert x not in kaynak, x
    for ad in ("QHM_TEST004_CPU.py", "qhm_ortak.py", "test_qhm_004.py", "requirements.txt"):
        assert (BURASI / ad).read_text("utf-8") in k
    assert "allow_pickle=True" not in kaynak and len(k) < 400000
