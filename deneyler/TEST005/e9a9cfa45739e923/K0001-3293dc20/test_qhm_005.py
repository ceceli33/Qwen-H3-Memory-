# -*- coding: utf-8 -*-
"""QHM TEST005 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive taklittir.
Çalıştırma: python -m pytest -q test_qhm_005.py"""
import importlib.util, io, itertools, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("q5_sinama", BURASI / "QHM_TEST005_CPU.py")
q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(q)
KUCUK = {"tur": 64, "grup": "gelisim", "devam": 1, "uzak": 8, "bolum": 16, "en_cok": 24, "ornekleme": 50}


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
    t2 = {"dizi": e[None], "uzunluk": np.full((1, 40), 6), "eylem": r.integers(0, 2, (1, 40)), "getiri": r.choice([1.0, -1.0], (1, 40)), "gercek": (np.arange(40) % 2)[None]}
    t4 = {"D_eylem": r.integers(0, 2, 1536), "D_sonuc": r.choice([1, -1], 1536)}
    return t1, t2, t4


P0, KAYIT = yapay_ag(1), yapay_kayit(1013)
ESKI = q.eski_kayitlar(1013, 1, *KAYIT)


def yasa(kol="D", dunya="B", tur=64, sira=1, **k):
    return q.yasa5(P0, ESKI, 1013, dunya, sira, kol, tur, **k)


# ───────── görev ─────────
def test_gorev_denetimi_ve_kacak():
    c = q.cakisma_denetimi(q.OLCEK)
    assert all(c["denetim"].values()) and c["adet"] == {"panel_4": 1536, "panel_6": 6144, "panel_7": 2048, "panel_8": 2048}
    P, b = q.panel5(q.OLCEK), q.bolme()
    for L in (7, 8):
        eski = np.concatenate([q.ortak.rng3(9, t, L).choice(4 ** L, 256, replace=False) for t in (431, 719, 1013)] + [q.ortak.panel4(q.ortak.OLCEK)[L]])
        assert not np.isin(P[L], eski).any() and np.isin(P[L] // 4 ** (L - 4), b["sinama"]).all()


def test_kacak_yakalanir(monkeypatch):
    asil = q.akis5

    def bozuk(*a):
        no, L, v = asil(*a)
        no = no.copy()
        no[0, 0, 0] = q.bolme()["sinama"][0] * 4 ** (L[0, 0, 0] - 4)
        return no, L, v
    monkeypatch.setattr(q, "akis5", bozuk)
    with pytest.raises(q.Durdur):
        q.cakisma_denetimi(KUCUK)


def test_kural_dort_isareti_de_ister():
    y = q.hedef5(q.V16, "A")
    for k in range(4):
        v = q.V16.copy()
        v[:, k] ^= 1
        assert (q.hedef5(v, "A") == 1 - y).all()
    for r in range(1, 4):                                    # üç işaret bile yetmez
        for s in itertools.combinations(range(4), r):
            for d in itertools.product((0, 1), repeat=r):
                assert y[(q.V16[:, s] == d).all(1)].mean() == .5
    assert (q.hedef5(q.V16, "B") == 1 - y).all()
    e = q.V16[q.V16[:, 1] == 0][:, [0, 2, 3]]                # zemin 0'da TEST004 kuralı
    assert (q.hedef5(q.V16, "A")[q.V16[:, 1] == 0] == q.ortak.hedef(*e.T, "A")).all()


def test_akis_dengeli_ve_eslenmis():
    no, L, v = q.akis5(1, 1024, 3)
    assert no.shape == (64, 16, 3) and (v[..., 0] == v[..., :1, 0]).all() and (v[:, :, 0, 0].sum(1) == 8).all()
    assert (np.bincount(v[..., 1:].reshape(-1, 3) @ [4, 2, 1]) == 384).all() and (np.bincount(L.ravel())[[4, 6]] == 1536).all()
    assert not np.array_equal(no, q.akis5(2, 1024, 3)[0])
    assert q.akis5(1, 1024, 3, True)[2][:, :, -1, 1].max() == 0 and 0 < q.akis5(1, 1024, 3, True)[2][:, :, :2, 1].mean() < 1


# ───────── çevre ─────────
def test_toplu_olasilik_analitik_ve_sentetik():
    assert np.allclose(q.toplu_olasilik(3), [.104, .296, .704, .896]) and np.allclose(q.toplu_olasilik(5)[::5], [.05792, .94208])
    r = np.random.default_rng(0)
    u = r.random((200000, 3))
    for k, p in enumerate(q.toplu_olasilik(3)):
        assert abs(((u < np.where(np.arange(3) < k, .8, .2)).sum(1) >= 2).mean() - p) < .005
    # tek sonuç doğru kapıyı kesinleştirmez: her doğru/yanlış dizilimi iki sonucu da verebilir
    assert all(0 < p < 1 for p in q.toplu_olasilik(3)) and abs(np.mean([.104, .296, .296, .296, .704, .704, .704, .896]) - .5) < 1e-12


def cevre(dunya="A", V=4, u=None, K=3):
    c, v = q.Yasam5(V), np.zeros((V, K, 4), int)
    v[..., 3] = np.arange(K) % 2
    D = q.genis(q.dizi5(1013, np.zeros(V * K, int), 4, v.reshape(-1, 4))).reshape(V, K, -1)
    c.tur_ac(D, np.full((V, K), 8), v, dunya, np.full((V, K), .5) if u is None else u)
    return c, v


def oyna(c, v, dunya, dogru):
    for j in range(v.shape[1]):
        list(c.gozlemler(j))
        y = q.hedef5(v[:, j], dunya)
        assert c.karar(j, y if dogru else 1 - y) is None      # karar hiçbir bilgi döndürmez


def test_sonuc_sirasi_ve_gizlilik():
    c, v = cevre()
    for f in (c.sonuc, c.tekil_teslim, lambda: c.karar(0, np.zeros(4, int)), lambda: list(c.gozlemler(1)), lambda: c.bekle(1)):
        with pytest.raises(q.Durdur):
            f()
    stok = c.stok.copy()
    for j in range(3):
        list(c.gozlemler(j))
        c.karar(j, np.zeros(4, int))
        assert np.array_equal(c.stok, stok) and not c.olum and (j == 2 or c._durum == "KARAR")
        with pytest.raises(q.Durdur):
            c.tekil_teslim()
    c.sonuc()
    assert not np.array_equal(c.stok, stok)
    with pytest.raises(q.Durdur):
        c.sonuc()


def test_stok_fizigi_doygunluk_olum_ters_dunya():
    for w in "AB":
        c, v = cevre(w)
        oyna(c, v, w, True)
        f, once, stok, olen = c.sonuc()
        assert (f == 1).all() and (stok[:, 0] == 6).all() and (stok[:, 1] == 5).all()
    c, v = cevre()
    oyna(c, v, "B", True)                                    # öteki dünyanın kuralı hep yanlış kapıdır
    assert (c.sonuc()[0] == -1).all()
    c, v = cevre()
    c.stok[:, 0] = [10, 9, 1, 2]
    oyna(c, v, "A", True)
    f, once, stok, olen = c.sonuc()
    assert f.tolist() == [0, 1, 1, 1] and (np.where(f >= 0, 1, -1) == 1).all() and c.denetci()[1].all()       # sınırda sıfır fark başarıdır
    c, v = cevre()
    c.stok[:, 0] = [10, 9, 1, 2]
    c.stok[2, 1] = 3
    oyna(c, v, "A", False)
    f, once, stok, olen = c.sonuc()
    assert (f == -1).all() and olen.tolist() == [2] and stok[2, 0] == 0 and c.stok[2].tolist() == [5, 5] and c.dogum.tolist() == [0, 0, 1, 0] and c.olum == [(2, 0)]


def test_tur_icinde_agirlik_degismez_ve_gelecek_sizmaz(monkeypatch):
    a = yasa("D", "A")[1]
    b = yasa("D", "B")[1]                                    # dünyalar ters: ilk devrenin kararları aynı, teslimler farklı
    assert np.array_equal(a["eylem"][0], b["eylem"][0]) and not np.array_equal(a["cogunluk"][0], b["cogunluk"][0]) and not np.array_equal(a["eylem"], b["eylem"])
    r5 = q.rng5

    def baska(*k):                                           # yalnız 3. devreden sonraki teslim rastgeleliği değişir
        g = r5(*k)
        if k[0] != 6:
            return g
        u = g.random((4, 16, 3))
        u[2:] = 1 - u[2:]
        return types.SimpleNamespace(random=lambda s: u)
    monkeypatch.setattr(q, "rng5", baska)
    c = yasa("D", "A")[1]
    assert np.array_equal(a["eylem"][:3], c["eylem"][:3]) and np.array_equal(a["sinyal"][:2], c["sinyal"][:2]) and not np.array_equal(a["cogunluk"][2:], c["cogunluk"][2:])
    izli = []
    ileri = q.ileri5
    monkeypatch.setattr(q, "ileri5", lambda p, B, *x: izli.append((B.n, q.sha(p["K"].tobytes()))) or ileri(p, B, *x))
    yasa("D", "A")
    karar = [h for m, h in izli if m == 16]
    assert len(karar) == 12 and all(len(set(karar[i:i + 3])) == 1 for i in range(0, 12, 3)) and len(set(karar)) == 4


def test_yasam_referanslari():
    k = q.kalibrasyon(q.OLCEK)["politika"]
    assert k["ideal"]["karar3"]["ortalama_tur"] > 120 and k["hep_yanlis"]["karar3"]["ortalama_tur"] < 15 and 40 < k["rastgele"]["karar3"]["ortalama_tur"] < 90
    for a in ("sabit_kapi", "yalniz_son_isaret", "zemini_yok_sayan"):
        assert abs(q.yuzde(k[a]["karar3"]["kapi_dogru"]) - 50) < 2


def test_yasam_oyna_cevreyle_ayni_fizik():
    yp = q.yasam_paneli5(KUCUK, 3)
    d = np.random.default_rng(3).random(yp["satir"].shape) < .4
    x = q.yasam_oyna(d, yp)
    for b in range(4):                                       # elle, tek tek
        s, t, neden = [5, 5], 0, -1
        for i in range(KUCUK["en_cok"]):
            n = yp["ihtiyac"][b, i]
            g = sum(yp["u"][b, i, j] < (.8 if d[b, i, j] else .2) for j in range(3)) >= 2
            s[n] = min(s[n] - 1 + 2 * g, 10)
            if s[n] <= 0:
                neden = n
                break
            t += 1
        assert x["tur"][b] == t and x["neden"][b] == neden


# ───────── öğrenme ─────────
def paket(n=12):
    r = np.random.default_rng(3)
    d = np.concatenate([q.genis(q.dizi5(1013, r.integers(0, 4 ** L, n), L, q.V16[r.integers(0, 16, n)])) for L in (4, 6)])
    u = np.repeat([8, 10], n)
    return d, u, q.Paket(q.saga_yasla(d, u), u)


def test_hizli_ileri_test004_adimiyla_ayni():
    d, u, B = paket()
    for p in (P0, q.ek_yol(P0)):
        assert np.abs(q.ileri5(p, B, np.float64)[0] - q.tara(p, d, u)).max() < 1e-12 and np.abs(q.ileri5(p, B)[0] - q.tara(p, d, u)).max() < 1e-4


@pytest.mark.parametrize("kume", ["yol", "ek", "hepsi"])
def test_turev_sayisal(kume):
    p = q.ek_yol(P0) if kume == "ek" else {k: v.copy() for k, v in P0.items()}
    if kume == "ek":
        p["Yd"][2:] += .05
    _, _, B = paket(6)
    r = np.random.default_rng(2)
    e, w, R = r.choice([1.0, -1.0], (4, 3)), np.array([[.6, .8, 1]] * 4), r.choice([1.0, -1.0], 4)

    def kayip():                                             # w: iz ağırlığı yalnız geri giden payı ölçekler; sayısal türevde 1 alınır
        m = q.ileri5(p, B, np.float64)[0].reshape(4, 3)
        return .5 * ((R - .1 - (e * m * .3 / 6).sum(1)) ** 2).sum()
    m, on = q.ileri5(p, B, np.float64)
    g = q.geri5(p, B, on, q.sinyal_turevi(m.reshape(4, 3), e, np.ones((4, 3)), R, .1).ravel(), kume)
    assert set(g) == set(q.YOL if kume != "hepsi" else q.TEMIZ_ANAHTAR + q.YOL)
    for k in g:
        i = np.unravel_index(np.argmax(np.abs(g[k])), g[k].shape)
        x = p[k][i]
        p[k][i] = x + 1e-5
        a = kayip()
        p[k][i] = x - 1e-5
        b = kayip()
        p[k][i] = x
        assert abs(g[k][i] - (a - b) / 2e-5) < 1e-7
    if kume == "ek":
        assert not g["K"][:, :2].any() and not g["Yd"][:2].any() and not g["c"][:2].any()


def test_pay_isareti_ve_iz():
    m, e = np.zeros((1, 3)), np.array([[1.0, -1.0, 1.0]])
    w = np.array([[.5, .8, 1.0]])
    iyi, kotu = q.sinyal_turevi(m, e, w, np.array([1.0]), 0.0), q.sinyal_turevi(m, e, w, np.array([-1.0]), 0.0)
    assert (np.sign(-iyi) == e).all() and (np.sign(-kotu) == -e).all()      # iyi sonuç yapılan eylemi, kötü sonuç ötekini güçlendirir
    assert np.allclose(np.abs(iyi), w * .05) and np.allclose(q.sinyal_turevi(m, e, w * [0, 0, 1], np.array([1.0]), 0.0)[0, :2], 0)
    # sonuç beklendiği gibiyse pay dağıtılmaz
    assert np.allclose(q.sinyal_turevi(np.full((1, 3), 2.0) * e, e, w, np.array([.3]), 0.0), 0)
    # tekil bilgi kontrolü (I): her karar yalnız kendi teslimini görür; sırayla verilmesi (G) aynı toplamı verir
    t = np.array([[1.0, -1.0, -1.0]])
    I = q.sinyal_turevi(m, e, w, np.array([9.0]), 0.0, t)
    assert np.allclose(I, sum(q.sinyal_turevi(m, e, w * np.eye(3)[j], np.array([0.0]), 0.0, t) for j in range(3)))


def test_iz_gercek_zamanla_soner(monkeypatch):
    gor, asil = {}, q.sinyal_turevi
    for k in ("D", "W5", "L", "DZ"):
        gor[k] = []
        monkeypatch.setattr(q, "sinyal_turevi", lambda m, e, w, *a, _k=k: gor[_k].append(w.copy()) or asil(m, e, w, *a))
        yasa(k)
    no, L, v = q.akis5(1, 64, 3)
    U = L[0] + 4
    assert np.allclose(gor["D"][0], .98 ** np.stack([U[:, 1] + U[:, 2], U[:, 2], 0 * U[:, 0]], 1)) and np.allclose(gor["W5"][0], gor["D"][0] * .98 ** 5)
    assert (gor["L"][0][:, :2] == 0).all() and (gor["L"][0][:, 2] == 1).all() and not np.any(gor["DZ"])


@pytest.mark.parametrize("kol", ["I", "D", "L", "F", "C", "H"])
def test_yalniz_izinli_agirlik_degisir(kol):
    once = q.ag_ozeti(P0)
    p, k = yasa(kol)
    assert q.ag_ozeti(P0) == once
    if kol == "C":
        assert all(not np.array_equal(p[a], P0[a]) for a in P0)
    else:
        assert all(p[a].tobytes() == P0[a].tobytes() for a in q.TEMIZ_ANAHTAR) and not np.array_equal(p["K"][:, -1], (q.ek_yol(P0) if kol == "H" else P0)["K"][:, -1])
    if kol == "H":
        assert np.array_equal(p["K"][:, :2], P0["K"]) and np.array_equal(p["c"][:2], P0["c"]) and np.array_equal(p["Yd"][:2], P0["Yd"]) and p["Yd"][2:].any()
    assert k["butce"]["ogrenen_sayi"] == {"C": 9780, "H": 388}.get(kol, 194)


def test_izler_silinirse_sonuctan_ogrenilmez(monkeypatch):
    a = yasa("DZ")[0]
    monkeypatch.setitem(q.KOL, "DZ", {"kume": "yol", "iz": "yok", "sinyal": "karisik"})
    assert q.ag_ozeti(a) == q.ag_ozeti(yasa("DZ")[0])        # iz yoksa sonucun ne olduğu önemsizdir


def test_esit_butce_ortak_rastgelelik():
    K = {k: yasa(k)[1] for k in ("D", "I", "L", "F", "C", "H")}
    b = [{a: K[k]["butce"][a] for a in ("tur", "karar", "guncelleme", "yeni_tur_sunumu", "eski_kayit_sunumu", "kesif")} for k in K]
    assert all(x == b[0] for x in b) and b[0]["guncelleme"] == 64 and b[0]["karar"] == 192
    assert all(np.array_equal(K[k]["eylem"][0], K["D"]["eylem"][0]) and np.array_equal(K[k]["stok_farki"][0], K["D"]["stok_farki"][0]) for k in K)


def test_karistirma_kosut_ve_ihtiyac_icinde():
    k = yasa("F", tur=256)[1]
    for r in range(16):
        for n in (0, 1):
            j = k["ihtiyac"][r] == n
            assert sorted(k["sinyal"][r][j]) == sorted(k["verilen"][r][j])
    assert (k["sinyal"] != k["verilen"]).any() and np.array_equal(*(yasa("D")[1][a] for a in ("sinyal", "verilen")))


def test_eski_kayitlar_gercek_ve_kapali_gorevden_almaz():
    assert [len(x[1]) for x in ESKI] == [1536, 32, 20]        # TEST002'den yalnız gerçekten yapılan seçimler
    gizli = {tuple(x) for x in q.ortak.panel(1013)[0]["sinama"].tolist()}
    assert not any(tuple(x[-5:]) in gizli for x in ESKI[1][0].tolist())
    b = q.bolme()
    a = q.ortak.akis(1, 1536)
    assert np.isin(a[:, 0] // 4 ** (a[:, 1] - 4), b["egitim"]).all()


# ───────── değerlendirme ─────────
def test_temiz_surec_ve_paket():
    D, U, T = q.panel_dizileri5(1013, KUCUK)
    P = {"D": yasa("D")[0], "H": yasa("H")[0]}
    c = q.temiz_kos5({k: q.temiz_ag5(p) for k, p in P.items()}, D, U, np.random.default_rng(0).permutation(len(D)))
    for k, p in P.items():
        f = q.tara(p, D, U)
        assert np.array_equal(c[k]["acik"] > 0, f > 0) and np.abs(c[k]["acik"] - f).max() < 1e-11 and len(np.unique(c[k]["silik"].round(8))) <= 6
    for ek in ({"banka": np.zeros(3)}, {"K": np.zeros((48, 6))}, {"ba": np.array([np.nan, 0.0])}):
        with pytest.raises(q.Durdur):
            q.temiz_ag_denetle5(q.npz_bayt({**{k: P0[k] for k in q.TEMIZ_ANAHTAR + q.YOL}, **ek}))
    b = io.BytesIO()
    np.savez(b, E=np.array([{}], dtype=object))
    with pytest.raises(Exception):
        q.temiz_ag_denetle5(b.getvalue())


def test_geri_alma_ve_yakalama():
    D, U, T = q.panel_dizileri5(1013, KUCUK)
    P = {"A": P0, **{k: yasa(k)[0] for k in ("I", "D", "L", "F", "H")}}
    assert all(q.geri_alma(P, P0, D, U).values())
    P["D"] = {**P["D"], "Uz": P["D"]["Uz"] + 1e-9}
    assert not all(q.geri_alma(P, P0, D, U).values())


def test_cift_olcumu():
    v = np.tile(q.V16, (2, 1))
    y = np.where(q.hedef5(v, "A") == 1, 1.0, -1.0)
    o = q.olcum5(v, y, "A")
    assert o["dogru"] == [32, 32] and all(o["cift_" + k]["ikisi_de_dogru"] == [16, 16] and o["cift_" + k]["karar_degisen"] == [16, 16] for k in ("ihtiyac", "zemin", "ilk", "son"))
    o = q.olcum5(v, np.where(v[:, 1] == 1, -y, y), "A")      # zemini yok sayan ağ
    assert o["dogru"] == [16, 32] and o["cift_zemin"] == {"karar_degisen": [0, 16], "ikisi_de_dogru": [0, 16]} and o["zemin0"] == [16, 16] and o["zemin1"] == [0, 16]


def test_tek_secim_etkisi_isaret():
    e = q.tek_secim_etkisi(np.ones((64, 64, 3), bool), {"u": np.random.default_rng(0).random((64, 64, 3))})
    assert all(abs(x - 19.2) < 3 for x in e)                  # 0,896 - 0,704


# ───────── karar kuralları ─────────
def birim(a6, l4=100.0, eski=64, tur=None, z1=None, uzak=None, temiz=True, ek=False, ilk=None):
    k, y = {}, lambda x: [int(round(x * 100)), 10000]
    for x in q.ANA + (q.EK if ek else ()):
        d = a6.get(x, 50)
        o = {L: {"dogru": y(d if L in "46" else (uzak or {}).get(x, d)), "zemin1": y((z1 or {}).get(x, d))} for L in "4678"}
        k[x] = {"olcum": o, "t4": {**{L: y(l4 if x == "D" else 100) for L in "2345678"}, "eski": [eski if x == "D" else 64, 64]}, "temiz": {"karar_ayni": temiz}, "eski_yasam": {"gecilen": 64.0},
                "yasam": {"ilk_iki": y((ilk or {}).get(x, d)), "tur": ((tur or {}).get(x) or [50] * 8)}}
    return {"kol": k, "geri_alma": {"a": True}, "esleme": {"a": True}}


def hepsi(ust=None, **k):
    o = {}
    for t, d, b, s in itertools.product(q.TOHUMLAR, "AB", (1, 2), (1, 2)):
        z = {**k, **((ust or {}).get((t, s), {}))}
        o["%s_%s_S%d_Y%d" % (t, d, b, s)] = birim(z.pop("a6", {}), ek=b == 1 and s == 1, **z)
    return o


def test_hukum_sinirlari():
    H = lambda **k: q.hukumler5(hepsi(**k))
    h = H(a6={"D": 75, "L": 70, "I": 95, "C": 80, "H": 79.99})
    assert h["ogrenme"]["hukum"] == "OLUMLU" and h["erken"]["hukum"] == "OLUMLU" and h["mimari"]["hukum"] == "GEREKMEDI" and [h["mimari"]["kol"][k]["hukum"] for k in "CH"] == ["USTUN", "USTUNLUK_GOSTERILMEDI"]
    assert H(a6={"D": 74.99})["ogrenme"]["hukum"] == "OLUMSUZ" and H(a6={"D": 80, "A": 65.01})["ogrenme"]["hukum"] == "OLUMSUZ" and H(a6={"D": 80, "F": 70.01})["ogrenme"]["hukum"] == "OLUMSUZ"
    assert H(a6={"D": 80, "L": 75.01})["erken"]["hukum"] == "OLUMSUZ" and H(a6={"D": 70, "C": 80})["mimari"]["hukum"] == "GEREKLI" and H(a6={"D": 70, "C": 72})["mimari"]["hukum"] == "BELIRSIZ"
    assert H(a6={"D": 80}, temiz=False)["ogrenme"]["hukum"] == "GECERSIZ"
    assert H(a6={"D": 80}, eski=59)["koruma"]["hukum"] == "OLUMSUZ" and H(a6={"D": 80}, eski=60, l4=97.0)["koruma"]["hukum"] == "OLUMLU" and H(a6={"D": 80}, l4=96.99)["koruma"]["hukum"] == "OLUMSUZ"
    assert H(a6={"D": 80}, uzak={"D": 70, "A": 60})["aktarim"]["hukum"] == "OLUMLU" and H(a6={"D": 80}, uzak={"D": 69.9})["aktarim"]["hukum"] == "OLUMSUZ"
    assert H(tur={"D": [60] * 8})["yasam"]["hukum"] == "OLUMLU" and H(tur={"D": [59] * 8})["yasam"]["hukum"] == "OLUMSUZ" and H(tur={"D": [300] + [31] * 7})["yasam"]["hukum"] == "BELIRSIZ"
    assert H(z1={"DE": 80, "LE": 70})["erken_baglam"]["hukum"] == "OLUMLU" and H(z1={"DE": 80, "LE": 70.1})["erken_baglam"]["hukum"] == "OLUMSUZ"


def test_hukum_tutarlilik_ve_eksik():
    kotu = {(t, 2): {"a6": {"D": 49}} for t in q.TOHUMLAR[:2]}
    assert q.hukumler5(hepsi(ust=kotu, a6={"D": 100}))["ogrenme"]["hukum"] == "BELIRSIZ"
    assert q.hukumler5(hepsi(ust={(q.TOHUMLAR[0], 2): {"a6": {"D": 49}}}, a6={"D": 100}))["ogrenme"]["hukum"] == "OLUMLU"
    B = hepsi(a6={"D": 90})
    B.popitem()
    assert {v["hukum"] for v in q.hukumler5(B).values()} == {"BELIRSIZ"}


# ───────── arşiv, akış ve kayıt (yapay arşiv) ─────────
SABIT = ("KAYNAKLAR", "T4_JSON_SHA", "TOHUMLAR", "DUNYALAR", "BASLANGIC", "BEKLENEN")


@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli, iki dünyalı yapay arşivler. Özgün kod yerine ortak parçaların kendisi mühürlenir."""
    y = tmp_path_factory.mktemp("drive") / q.KOK_ADI
    o = Path(q.ortak.__file__).read_bytes()
    F = {"TEST002": {"kod/QHM_TEST001_T4.py": o, "kod/QHM_TEST002_T4.py": o}, "TEST003": {"kod/QHM_TEST003_CPU.py": o}, "TEST004": {"kod/QHM_TEST004_CPU.py": o}}
    B, top = {}, {}
    for i, d in enumerate("AB"):
        t1, t2, t4 = KAYIT
        F["TEST002"].update({"ozel/eski_yasam_1013_%s.npz" % d: q.npz_bayt(t1), "ozel/yasam_1013_%s.npz" % d: q.npz_bayt(t2)})
        p, ad = yapay_ag(i), "1013_%s_S1" % d
        F["TEST004"].update({"temiz_ag/%s_D.npz" % ad: q.temiz_ag5(p), "ozel/yasam_kaydi_%s.npz" % ad: q.npz_bayt(t4)})
        D, U, T = q.ortak.panel_dizileri(1013, q.ortak.OLCEK)
        f = q.tara(p, D, U)
        g = {str(L): q.pay(x) for L, x in q.ortak.panel_dogru(T, f, d).items()}
        z = T["yasam"]
        gec = q.ortak.yasam_ozeti(q.ortak.yasamlar((f[z["yer"]] > 0).astype(int), z["varyant"], d))["gecilen"]
        B[ad] = {"kol": {"D": {"olcum": {L: {"dogru": g[L]} for L in "2345678"}, "eski": {"dogru": g["eski"]}, "yasam": {"gecilen": gec}}}}
        for L in q.BEKLENEN:
            top[L] = [a + b for a, b in zip(top.get(L, [0, 0]), g[L])]
    F["TEST004"]["TEST004.json"] = q.guzel({"birimler": B})
    F["TEST004"]["veri_bolmesi.json"] = q.guzel({"ozet": {k: q.sha(v.astype("<i8").tobytes()) for k, v in q.bolme().items()}})
    kay = {}
    for a, f in F.items():
        k = q.kaynak_yolu5(y, a)
        for ad, b in f.items():
            (k / ad).parent.mkdir(parents=True, exist_ok=True)
            (k / ad).write_bytes(b)
        b = q.guzel({"dosyalar": {ad: q.sha(b) for ad, b in f.items()}})
        (k / "TAMAM.json").write_bytes(b)
        kay[a] = (*q.KAYNAKLAR[a][:2], q.sha(b))
    q._sinama = dict(zip(SABIT, (kay, q.sha(F["TEST004"]["TEST004.json"]), (1013,), ("A", "B"), (1,), top)))
    q._sinama["ORTAK"] = {k: {**v, "dosya": q.sha(o)} for k, v in q.ortak.KAYNAK.items()}
    return y


def yama(mp):
    for k in SABIT:
        mp.setattr(q, k, q._sinama[k])
    mp.setattr(q.ortak, "KAYNAK", q._sinama["ORTAK"])


@pytest.fixture
def m(kok, monkeypatch):
    yama(monkeypatch)
    return q


class Sor:
    def __init__(self, c):
        self.c, self.n = c, []

    def __call__(self, s):
        self.n.append(s)
        return self.c


def iz(y):
    return {str(x.relative_to(y)): q.sha(x.read_bytes()) for x in sorted(Path(y).rglob("*")) if x.is_file()}


def kaynak_izi(k):
    return {a: v for a, v in iz(k).items() if not a.startswith("TEST005")}


@pytest.fixture(scope="module")
def tam(kok, tmp_path_factory):
    """Kesintisiz E koşusu; sonraki sınamalar bunu karşılaştırır."""
    y = tmp_path_factory.mktemp("tam") / q.KOK_ADI
    shutil.copytree(kok, y)
    mp = pytest.MonkeyPatch()
    yama(mp)
    once, s = kaynak_izi(y), Sor("  e ")
    r = q.ana(s, kok=y, olcek=KUCUK)
    mp.undo()
    return {"kok": y, "r": r, "sor": s, "once": once}


SURELI = ("sure.json", "TEST005.json", "rapor.md", "TAMAM.json", "SHA256SUMS.txt", "durum.json", "durum.onceki.json", "gunluk.txt", "tablolar/butce_ve_sinyal.csv")


def yalin(o):
    if isinstance(o, dict):
        return {k: yalin(v) for k, v in o.items() if k not in ("egitim_cpu_s", "sure_s", "bitis")}
    return [yalin(v) for v in o] if isinstance(o, list) else o


def test_E_kosusu(tam):
    r, d = tam["r"], Path(tam["r"]["dizin"])
    assert tam["sor"].n == [q.SORU] and q.SORU.strip() == "Drive’a kaydedilsin mi? (E/H)" and not r["hazir"] and kaynak_izi(tam["kok"]) == tam["once"]
    assert d.parent.parent == tam["kok"] / "TEST005" / "gercek" and re.fullmatch(r"K0001-[0-9a-f]{8}", d.name)
    for a in ("TEST005.json", "rapor.md", "ogrenme_egrisi.svg", "yasam_egrisi.svg", "TAMAM.json", "karar_belgesi.md", "ortam.json", "kaynak_zinciri.json", "gorev_denetimi.json", "kalibrasyon.json", "gunluk.txt", "durum.json", "sure.json",
              "tablolar/dogruluk.csv", "tablolar/yasam.csv", "tablolar/konum_ogrenme.csv", "temiz_ag/1013_B_S1_Y2_D.npz", "ozel/yasam_kaydi_1013_A_S1_Y1.npz", "kod/qhm_ortak.py"):
        assert (d / a).is_file(), a
    t = json.loads((d / "TAMAM.json").read_text("utf-8"))["dosyalar"]
    assert all(q.sha((d / a).read_bytes()) == h for a, h in t.items()) and not (tam["kok"] / "TEST005" / "kilit.json").exists()


def test_rapor_ve_egriler(tam):
    d = Path(tam["r"]["dizin"])
    y = (d / "rapor.md").read_text("utf-8")
    yer = [y.index(s) for s in q.SORULAR]
    assert yer == sorted(yer) and yer[-1] < y.index("## Hükümler") and not re.search(r"\bnan\b|\bNone\b|%s|OLUMSUZ|GEREKMEDI", y)
    assert len(xml.dom.minidom.parseString((d / "ogrenme_egrisi.svg").read_bytes()).getElementsByTagName("polyline")) == 6
    assert len(xml.dom.minidom.parseString((d / "yasam_egrisi.svg").read_bytes()).getElementsByTagName("polyline")) == 4


def test_birim_kaydi_tutarli(tam):
    for u, b in tam["r"]["sonuc"]["birimler"].items():
        assert set(b["kol"]) == set(q.ANA + (q.EK if u.endswith("S1_Y1") else ())) and all(b["geri_alma"].values()) and all(b["esleme"].values())
        assert all(b["kol"][k]["temiz"]["karar_ayni"] and (k == "A" or b["kol"][k]["cevrimici"]["sinyal_cogunlukla_ayni"]) for k in q.ANA)
        e = b["kol"]["D"]["egri"]
        assert [x["tur"] for x in e] == [0, 32, 64] and e[0]["6"] == b["kol"]["A"]["olcum"]["6"]["dogru"] and e[-1]["6"] == b["kol"]["D"]["olcum"]["6"]["dogru"]


def test_ham_kayitta_ogrenme_sinyali_stoktan(tam):
    z = np.load(Path(tam["r"]["dizin"]) / "ozel" / "yasam_kaydi_1013_B_S1_Y1.npz", allow_pickle=False)
    assert np.array_equal(z["D_sinyal"], np.where(z["D_stok_farki"] >= 0, 1, -1)) and np.array_equal(z["D_verilen"], z["D_sinyal"]) and not np.array_equal(z["F_verilen"], z["F_sinyal"])


def test_bitmis_kosu_yeniden_calismaz(tam, m, monkeypatch):
    monkeypatch.setattr(q, "birimleri_calistir5", lambda *a: pytest.fail("eğitim yeniden başladı"))
    once = iz(tam["kok"])
    r = q.ana(Sor("E"), kok=tam["kok"], olcek=KUCUK)
    assert r["hazir"] and r["sonuc"] == tam["r"]["sonuc"] and iz(tam["kok"]) == once


def test_kesinti_ve_devam_ayni_sonuc(kok, tam, m, tmp_path, monkeypatch):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    asil, n = q.ortak.Kosu4.parca_yaz, []

    def kes(self, ad, d):
        asil(self, ad, d)
        n.append(ad)
        if sum(a.startswith("birim_") for a in n) == 2:
            raise KeyboardInterrupt
    monkeypatch.setattr(q.ortak.Kosu4, "parca_yaz", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(Sor("E"), kok=y, olcek=KUCUK, isci=1)
    monkeypatch.setattr(q.ortak.Kosu4, "parca_yaz", asil)
    d = next((y / "TEST005" / "gercek").glob("*/K0001-*"))
    assert not (d / "TAMAM.json").exists()
    (d / "birimler" / "1013_A_S1_Y1.json").write_bytes(b"{}")  # kaydedilmiş bir parça da bozulursa yeniden yapılır
    once = {a: h for a, h in iz(d).items() if "1013_A_S1_Y2" in a}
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
    monkeypatch.setattr(q, "yerel_kaynak5", lambda *a: None)
    istek, asil = [], q.drive_bagla
    monkeypatch.setattr(q, "drive_bagla", lambda o: istek.append(o) or asil(o))
    assert q.ana(Sor("H"), yerel=tmp_path / "y") is None and istek == [True] and not (tmp_path / "y").exists()


def test_yerel_zip_kaynagi(kok, m, tmp_path):
    (tmp_path / "i").mkdir()
    k = q.kaynak_yolu5(kok, "TEST004")
    with zipfile.ZipFile(tmp_path / "i" / (q.ZIP_ADI["TEST004"] % q.KAYNAKLAR["TEST004"][1]), "w") as z:
        for a in iz(k):
            z.write(k / a, a)
    y = q.yerel_kaynak5("TEST004", tmp_path, tmp_path / "i")
    assert q.Kaynak("TEST004", y, q.KAYNAKLAR["TEST004"][2]).oku("TEST004.json") and q.yerel_kaynak5("TEST002", tmp_path, tmp_path / "i") is None
    with zipfile.ZipFile(tmp_path / "i" / (q.ZIP_ADI["TEST002"] % q.KAYNAKLAR["TEST002"][1]), "w") as z:
        z.writestr("../kotu", "x")
    with pytest.raises(q.Durdur):
        q.yerel_kaynak5("TEST002", tmp_path, tmp_path / "i")


@pytest.mark.parametrize("ad,dosya,ne", [("TEST004", "TAMAM.json", "boz"), ("TEST002", "TAMAM.json", "sil"), ("TEST004", "temiz_ag/1013_B_S1_D.npz", "boz"), ("TEST004", "ozel/yasam_kaydi_1013_A_S1.npz", "sil"),
                                         ("TEST002", "ozel/yasam_1013_A.npz", "boz"), ("TEST003", "kod/QHM_TEST003_CPU.py", "boz")])
def test_bozuk_arsiv_durdurur(kok, m, tmp_path, capsys, ad, dosya, ne):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    f = q.kaynak_yolu5(y, ad) / dosya
    f.unlink() if ne == "sil" else f.write_bytes(f.read_bytes()[:-1] + b"X")
    assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None and "DURDU" in capsys.readouterr().out
    assert not list(y.glob("TEST005/gercek/*/*/TAMAM.json")) and not list(y.glob("TEST005/gercek/*/*/birimler"))


def test_baslangic_uyusmazligi_tani_birakir(kok, m, tmp_path, monkeypatch):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    monkeypatch.setattr(q, "BEKLENEN", {**q.BEKLENEN, "8": [1, 2]})
    assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None
    assert json.loads(next(y.glob("TEST005/gercek/*/*/tani.json")).read_text("utf-8"))["uyusmazlik"] and not list(y.glob("TEST005/gercek/*/*/birimler"))


def test_ortak_kod_degisirse_durur(kok, m, monkeypatch):
    K = {a: q.Kaynak(a, q.kaynak_yolu5(kok, a), v[2]) for a, v in q.KAYNAKLAR.items()}
    assert q.kod_denetle5(K)
    x = json.loads(json.dumps(q.ortak.KAYNAK))
    x["QHM_TEST004_CPU.py"]["parca"]["tara"] = "0" * 64
    monkeypatch.setattr(q.ortak, "KAYNAK", x)
    with pytest.raises(q.Durdur):
        q.kod_denetle5(K)


def test_birim_hatasi_basari_gosterilmez(kok, m, tmp_path, capsys):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    assert q.ana(Sor("E"), kok=y, olcek={**KUCUK, "tur": 0}) is None      # sıfır tur: birim hata verir
    assert "DURDU" in capsys.readouterr().out and not list(y.glob("TEST005/gercek/*/*/TAMAM.json"))


def test_ikinci_oturum_reddedilir(kok, m, tmp_path, capsys):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y)
    k = q.ortak.Kilit(y / "TEST005").al()
    try:
        assert q.ana(Sor("E"), kok=y, olcek=KUCUK) is None and "başka bir oturum" in capsys.readouterr().out
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter():
    n = json.loads((BURASI / "QHM_TEST005_CPU.ipynb").read_text("utf-8"))
    kod = [c for c in n["cells"] if c["cell_type"] == "code"]
    assert len(kod) == 1 and kod[0]["outputs"] == [] and kod[0]["execution_count"] is None
    k = "".join(kod[0]["source"])
    compile(k, "defter", "exec")
    kaynak = (BURASI / "QHM_TEST005_CPU.py").read_text("utf-8") + (BURASI / "qhm_ortak.py").read_text("utf-8")
    assert "#" + "@param" not in k and kaynak.count("sor(SORU)") == 1 and not re.search(r"(?<![\w.])input\(", kaynak)
    for x in ("github.com", "api.github", "urllib", "requests", "http.client", "userdata", "getpass", "torch.", "AutoModel"):
        assert x not in kaynak, x
    for ad in ("QHM_TEST005_CPU.py", "qhm_ortak.py", "test_qhm_005.py", "requirements.txt"):
        assert (BURASI / ad).read_text("utf-8") in k
    assert "allow_pickle=True" not in kaynak and len(k) < 500000
