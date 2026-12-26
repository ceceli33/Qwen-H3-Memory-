# -*- coding: utf-8 -*-
"""QHM TEST009 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive ve google.colab taklittir.
Çalıştırma: python -m pytest -q test_qhm_009.py"""
import copy, importlib.util, itertools, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("q9_sinama", BURASI / "QHM_TEST009_CPU.py")
q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(q)
q8, q7, q6, q5 = q.q8, q.q7, q.q6, q.q5
KUCUK = {"oran": 16, "grup": "gelisim", "devam": 1, "uzak": 8, "bolum": 8, "en_cok": 16}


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
    t2 = {"dizi": e[None], "uzunluk": np.full((1, 40), 6), "eylem": r.integers(0, 2, (1, 40)), "getiri": r.choice([1.0, -1.0], (1, 40)), "gercek": (np.arange(40) % 2)[None], "degisim": dg, "metin": q6.olay_satiri(0, dg[..., 0], r.integers(0, 4, (1, 40)))}
    t4 = {"D_eylem": r.integers(0, 2, 1536), "D_sonuc": r.choice([1, -1], 1536)}
    t5 = {}
    for k in "CD":
        f = r.choice([1, -1], (64, 16))
        t5.update({k + "_eylem": r.integers(0, 2, (64, 16, 3)), k + "_verilen": f, k + "_stok_once": r.integers(1, 10, (64, 16)), k + "_stok_farki": f, k + "_ihtiyac": np.zeros((64, 16), np.int64)})
    return t1, t2, t4, t5


KAYIT = yapay_kayit(1013)
G0 = {"ag_C": yapay_ag(1), "t1": KAYIT[0], "t2": KAYIT[1], "t4": KAYIT[2], "t5": KAYIT[3]}
ogr = lambda k="HEPSI", kume="D1", c=None, g=G0, **a: q.ogrenci9(g, 1013, "A", kume, k, c, **a)
bolum = lambda i=0, n=128: q.kes(q.bolum9(1013, "D1", i), n)
MAN0 = q.mandal_kur(np.random.default_rng(3))


def ayni(a, b):
    a, b = (x.ag() if hasattr(x, "ag") else x for x in (a, b))
    return all(a[k].tobytes() == b[k].tobytes() for k in a)


def tam_ayni(a, b):
    return ayni(a, b) and all(a.p[k].tobytes() == b.p[k].tobytes() for k in a.p) and all(np.array_equal(getattr(a.opt, m), getattr(b.opt, m)) for m in "mvn") and a.opt.t == b.opt.t and all(np.array_equal(np.stack(a.kay[k]), np.stack(b.kay[k])) for k in a.kay) and all(np.array_equal(a.Z.a[k], b.Z.a[k]) for k in a.Z.a)


# ───────── kaynak, akış, sızıntı ─────────
def test_gomulu_kod_ozetleri():
    o = {"QHM_TEST008_CPU.py": "6cfa7e4dedf4", "QHM_TEST007_CPU.py": "2130000413b9", "QHM_TEST006_CPU.py": "b153b9136800", "QHM_TEST005_CPU.py": "97ee65ee6316", "qhm_ortak.py": "d5425362ad64", "QHM_TEST004_CPU.py": "c3d48aa9162111c7", "QHM_TEST002_T4.py": "a34bcbaed2677153", "QHM_TEST001_T4.py": "6b1edd2e6b8c2761"}
    assert all(q.sha((BURASI / a).read_bytes()).startswith(h) for a, h in o.items())
    assert q.KAYNAKLAR["TEST008"][:2] == ("4447c3997a871db5", "K0001-af7b0f6c") and q.OZET["TEST008.json"].startswith("c573e0bab842")


def test_akis_ve_panel_sizintisiz():
    d = q.akis_denetimi9(q.OLCEK9)
    assert all(d["denetim"].values()) and abs(d["kural_ters_donen_baglam"] - .5) < .02 and d["siklik_zemin1_pay"] > .7
    u = q.uzunluklar("D2")
    assert len(u) == 4 and all(x % 16 == 0 for x in u) and tuple(u) != q.uzunluklar("D1")


def test_ogrenciye_gelecek_ve_dis_bilgi_girmez():
    """Son devrelerin sonucu değişince önceki kararlar, kanıt ve kapı değişmez; kural değişimi gözlemi değiştirmez."""
    x, y = bolum(1, 512), bolum(1, 512)
    y["u"] = y["u"].copy()
    y["u"][16:] = 1 - y["u"][16:]
    a, b = ogr("KAPI", esik=.2).yasa(x), ogr("KAPI", esik=.2).yasa(y)
    f = lambda z: np.stack(z.kay["eylem"])
    assert np.array_equal(f(a)[:17], f(b)[:17]) and a.kapi_iz[:16] == b.kapi_iz[:16] and a.kapi_iz != b.kapi_iz and any(z[2] for z in a.kapi_iz)
    k = q.kural_degis(x) if x["v"].shape[-1] == 4 else q.kural_degis(bolum(2, 512))
    o = bolum(2, 512)
    assert all(np.array_equal(k[z], o[z]) for z in ("D", "S", "U", "u", "iz", "kesif")) and not np.array_equal(k["v"], o["v"])
    kod = (BURASI / "QHM_TEST009_CPU.py").read_text("utf-8")
    g = kod[kod.index("    def _kapi_isle"):kod.index("    # ── bağlantı duyarlılığı")] + kod[kod.index("def celiski_kaniti"):kod.index("class Ogrenci9")]
    assert not re.search(r"self\.(t|d)\b|dogru|hedef|KUME|EVRE|\[\"v\"\]", g)               # kapı kodunda köken, dünya, evre ve doğru kapı yok


def test_kapali_onek_ogrenciye_girmez():
    a = ogr("KAPI", esik=.1)
    for i in range(3):
        a.yasa(bolum(i))
    O = q.Olcer9(1013, "A", q.OLCEK9)
    kapali = {tuple(z) for z in O.D.tolist()} | {tuple(z) for z in q6.genis6(O.Do).tolist()}
    S, U = a.B.a["S"][:a.B.k].reshape(-1, q5.GENIS), a.B.a["U"][:a.B.k].ravel()
    assert not kapali & {tuple(s[q5.GENIS - u:].tolist() + [-1] * (q6.GEN - u)) for s, u in zip(S, U)}


# ───────── öğrenci ─────────
@pytest.mark.parametrize("kol", ["HEPSI", "OLG", "P", "YARIM", "DONUK"])
def test_test008_ogrencisiyle_bayt_bayt_ayni(kol):
    S, Y, sira = q.KUME9["D1"][:3]
    kay = {"eski": q5.eski_kayitlar(1013, 2, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 2}
    a, b = ogr(kol), q8.Ogrenci8(G0["ag_C"], q8.KOL8[kol], 1013, "A", sira, yedek=q6.eski_yedek(1013, kay, G0["ag_C"], True), kol_ad=kol)
    for i in (0, 1):
        a.yasa(bolum(i, 256))
        b.yasa(bolum(i, 256))
    assert tam_ayni(a, b)


def test_banka_gecici_agirlik_ve_iyilestirici_silinince_temiz_olcum_ayni():
    a = ogr("KAPI", esik=.2).yasa(bolum(1, 512))
    O, w = q.Olcer9(1013, "A", KUCUK), a.ag()
    once = q.temiz_olc9({"x": w}, O)[0]
    a.B, a.p = q6.Banka(a.B.kap), {k: v * 0 for k, v in a.p.items()}
    a.opt.m[:], a.Z.a["m0"][:], a.pencere9 = 0, 0, []
    assert a.say["guncelleme"] > 0 and q.temiz_olc9({"x": {**a.p, **a.yavas}}, O)[0] == once


def test_yanlis_eslenmis_hedef_ve_karisik_kanit(monkeypatch):
    """Yanlış hedef: TEST008'in TERS kontrolü aynen çalışır. Karışık kanıt: aynı durumlar ve sonuçlar, bağları kopuk."""
    t = ogr("TERS", c={**q._H, **q8.KOL8["TERS"]}).yasa(bolum(1, 256))
    j = np.flatnonzero(t.tur - t.yazim <= 512)
    m = q6.ileri6(t.ag(), q6.Agac(t.Z.a["S"][j].reshape(-1, q5.GENIS), t.Z.a["U"][j].ravel()))[0].reshape(-1, 3)
    assert len(j) > 5 and np.array_equal(t.Z.a["m0"][j], np.roll(m, 1, 0))
    gor = {}
    asil = q.celiski_kaniti
    for k in ("KAPI", "KARIS"):
        monkeypatch.setattr(q, "celiski_kaniti", lambda a, x, m, t, k=k: gor.setdefault(k, (a.copy(), x.copy(), m.copy())) and asil(a, x, m, t))
        ogr(k, esik=1e9).yasa(bolum(1, 64))
    a, b = gor["KAPI"], gor["KARIS"]
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[2], b[2]) and not np.array_equal(a[1], b[1]) and np.array_equal(np.sort(a[1], 0), np.sort(b[1], 0))


def test_kapi_kapaliyken_hesap_yok_ve_hicbir_sey_kimildamaz():
    a = ogr("KAPI", esik=1e9)
    w, r = {k: v.copy() for k, v in a.p.items()}, a.r["banka"].bit_generator.state
    a.yasa(bolum(0))
    assert all(np.array_equal(w[k], a.p[k]) and np.array_equal(w[k], a.ag()[k]) for k in w) and not a.opt.m.any() and a.opt.t == 0 and a.say["guncelleme"] == 0 and a.mal["atlanan_adim"] == 128 and a.mal["geri_dizi"] == 0
    assert a.say["ileri_dizi"] == 128 * 3 and a.r["banka"].bit_generator.state == r and a.B.k == 64                  # yalnız karar için ileri okuma; deneyim yine saklanır


def test_kapi_acikken_hepsi_ile_ayni_ve_kapaninca_kalici_agirliga_doner():
    a, b = ogr("RAST", acik_sira=[1] * 99), ogr("HEPSI")
    a.acik = True
    a.yasa(bolum(1, 256))
    b.yasa(bolum(1, 256))
    assert tam_ayni(a, b)
    a.kapat()
    assert all(np.array_equal(a.p[k], a.yavas[k]) for k in a.og) and not a.opt.m.any() and ayni(a, b)


def test_kapi_kanitla_acilir_sure_dolunca_kapanir(monkeypatch):
    monkeypatch.setitem(q.AYAR9, "surme", 64)
    K = iter([.1, .1, .9, .1, .1, .1, .1, .1, .1, .9] + [.1] * 90)
    monkeypatch.setattr(q, "celiski_kaniti", lambda *a: next(K))
    a = ogr("KAPI").yasa(bolum(0, 256))
    assert [z[2] for z in a.kapi_iz] == [0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 0, 1, 1, 1, 1]


def test_celiski_kaniti_kural_ve_gurultuyu_ayirir():
    """Aynı büyüklükte hata: kararın yarısında tutarlı ters sonuç ile her yere yayılmış rastgele sonuç."""
    r, k, g = np.random.default_rng(0), [], []
    for _ in range(20):
        b = r.integers(0, 8, 384)
        x, m, t = np.eye(8)[b] * 3 + r.normal(size=(384, 8)) * .3, r.choice([-1., 1.], 8)[b], np.repeat(np.arange(128), 3)
        ters = np.where(b < 4, -1., 1.)
        k.append(q.celiski_kaniti(m * ters * np.where(r.random(384) < .75, 1, -1), x, m, t))
        g.append(q.celiski_kaniti(r.choice([-1., 1.], 384), x, m, t))
    assert min(k) > 2 * max(g)
    a = np.ones(6)
    x = np.random.default_rng(1).normal(size=(6, 4))
    assert q.celiski_kaniti(-a, x, a, np.zeros(6)) == 0.0        # aynı turun üç kararı birbirine kanıt sayılmaz


def test_donuk_cekirdek_ve_maske_moment_ve_ortalamayla_kaymaz():
    a = ogr("CEKDON")
    w = {k: v.copy() for k, v in a.p.items()}
    a.yasa(bolum(1, 256))
    assert all(np.array_equal(w[k], a.p[k]) and np.array_equal(w[k], a.yavas[k]) for k in q.CEKIRDEK) and not np.array_equal(w["K"], a.p["K"])
    b = ogr("HEPSI").yasa(bolum(0))
    c = q.ogrenci9(G0, 1013, "A", "D1", "HEPSI", {**q.KOL9["HEPSI"], "maske": ("Uh",)}).yukle(b.durum())
    c.yasa(bolum(1))
    assert all(np.array_equal(b.p[k], c.p[k]) and np.array_equal(b.yavas[k], c.yavas[k]) for k in q.HEPSI if k != "Uh") and not np.array_equal(b.p["Uh"], c.p["Uh"])


def test_es_norm_ve_yer_degistirmis_fren():
    x = bolum(1, 64)
    kes = {}
    for k in ("SEC", "ESNORM", "SECRAST"):
        a = ogr(k).yasa(bolum(0, 64))
        kes[k] = a
        assert len(a.adim_orani) == 64 and .05 < np.mean(a.adim_orani[16:]) < 1 and a.adim_orani[0] == pytest.approx(1)
    a = kes["SEC"]
    o = a.onem / a.onem.mean()
    assert np.allclose(a.fren, 1 / (1 + 4 * o)) and np.corrcoef(a.fren, a.onem)[0, 1] < 0
    b = kes["SECRAST"]
    assert np.allclose(np.sort(b.fren), np.sort(1 / (1 + 4 * b.onem / b.onem.mean()))) and not np.allclose(b.fren, 1 / (1 + 4 * b.onem / b.onem.mean()))


def test_onem_yalniz_onaylanan_kararlardan_ve_koruma_cozulebilir():
    a = ogr("SEC")
    a._onem_isle(bolum(0)["S"][0], bolum(0)["U"][0], -np.ones(16))
    assert not a.onem.any()                                  # hiçbir karar onaylanmadıysa koruma birikmez
    a.onem[:] = 0
    a.onem[5] = 1.0
    f0 = 1 / (1 + 4 * a.onem / a.onem.mean())
    for _ in range(40):
        a._onem_isle(bolum(0)["S"][0], bolum(0)["U"][0], np.ones(16))
    assert a.fren[5] > f0[5]                                 # yeni kanıtla en korunan bağlantı açılır


def test_cift_hiz_devir_toplami_korur_ve_kapaliyken_kalici_kimildamaz():
    for k in ("IKI", "IKIDUZ", "IKIKAPALI"):
        a = ogr(k)
        w = {x: v.copy() for x, v in a.p.items()}
        a.yasa(bolum(1, 256))
        assert all(np.allclose(a.p[x], y, atol=1e-12) for x, y in a.opt.ac(a.iki["k"] + a.iki["f"]).items()) and all(np.array_equal(a.yavas[x], y) for x, y in a.opt.ac(a.iki["k"]).items())
        assert np.abs(a.iki["f"]).max() > 0 and all(np.array_equal(w[x], a.ag()[x]) for x in q.HEPSI) == (k == "IKIKAPALI")


@pytest.mark.parametrize("kol", ["HEPSI", "KAPI", "HATA", "KARIS", "RAST", "SEC", "SECRAST", "IKI", "MELEZ", "OLG", "MANDAL"])
def test_kesinti_ve_kesintisiz_ayni(kol):
    x, ek = bolum(1, 320), {"KAPI": {"esik": .2}, "KARIS": {"esik": .2}, "MELEZ": {"esik": .2}, "HATA": {"esik": .9}, "RAST": {"acik_sira": [i % 2 for i in range(40)]}, "MANDAL": {"ag0": MAN0, "esik": .2}}.get(kol, {})
    kur = lambda: ogr("KAPI" if kol == "MANDAL" else kol, **ek)
    a, b = kur().yasa(x), kur().yasa(x, dur=9)
    d = q.npz_oku(q.npz_bayt(b.durum()))
    b.yasa(x, dur=12)                                        # kayıttan sonra yaşamak kaydı bozmaz
    c = kur().yukle(d).yasa(x)
    assert tam_ayni(a, c) and a.kapi_iz == c.kapi_iz and a.say == c.say and a.mal == c.mal and a.adim_orani == c.adim_orani
    if ek and kol != "RAST":
        assert a.say["guncelleme"] > 0                       # kapı bu sınamada gerçekten açıldı


def test_test008_durum_dosyasi_acilir():
    S, Y, sira = q.KUME9["D1"][:3]
    kay = {"eski": q5.eski_kayitlar(1013, 2, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 2}
    e = q8.Ogrenci8(G0["ag_C"], q8.KOL8["HEPSI"], 1013, "A", sira, yedek=q6.eski_yedek(1013, kay, G0["ag_C"], True)).yasa(bolum(0))
    d = e.durum()
    a, k = ogr("HEPSI").yukle(d), ogr("KAPI").yukle(d)
    assert not k.acik and all(np.array_equal(k.p[x], e.yavas[x]) for x in e.yavas) and ayni(k, e)
    assert tam_ayni(a.yasa(bolum(1)), e.yasa(bolum(1)))


# ───────── yeni çekirdek ─────────
def test_mandal_turevi_ve_okuyucu():
    b = q6.bolum_kur(1013, 901, 60, "N", 32)
    S, U = b["D"].reshape(-1, q5.GENIS), b["U"].ravel()
    B = q6.Agac(q5.saga_yasla(S, U), U)
    dm = np.random.default_rng(1).normal(size=B.n)
    m, on = q.ileri_m(MAN0, B, np.float64)
    G = q.geri_m(MAN0, B, on, dm)
    assert np.allclose(m, q.tara_m(MAN0, S, U), atol=1e-10) and np.abs(q.ileri_m(MAN0, B)[0] - m).max() < 1e-4 and set(G) == set(q.MAN)
    for k in q.MAN:
        j = np.unravel_index(np.abs(G[k]).argmax(), G[k].shape)
        f = lambda e: q.ileri_m({**MAN0, k: MAN0[k] + e * (np.arange(MAN0[k].size).reshape(MAN0[k].shape) == np.ravel_multi_index(j, MAN0[k].shape))}, B, np.float64)[0] @ dm
        assert G[k][j] == pytest.approx((f(1e-5) - f(-1e-5)) / 2e-5, rel=1e-4)


def test_mandal_bir_kez_yazilir_ve_durum_sifirdan_baslar():
    p = {k: v.copy() for k, v in MAN0.items()}
    p["gW"][:], p["gA"][:], p["gb"][:] = -50, 0, 0
    p["gW"][3, 0] = 50                                       # mandal 0 yalnız 3. işarette tam açılır
    p["iV"][:], p["ic"][:] = 0, 0
    p["iV"][3, 0] = 1
    D = np.array([[3, 1, 2, 5], [1, 3, 2, 5], [1, 2, 3, 3]])
    B = q6.Agac(q5.saga_yasla(np.c_[D, np.full((3, q5.GENIS - 4), -1)], np.full(3, 4)), np.full(3, 4))
    son = q.ileri_m(p, B, np.float64)[1][8]
    assert np.allclose(son[:, 0], np.tanh(1)) and np.allclose(son[:, 44], 1)             # yazıldıktan sonra ne silinir ne tekrar yazılır
    f = q.tara_m(MAN0, D, np.full(3, 4))
    assert np.array_equal(f, q.tara_m(MAN0, D[::-1], np.full(3, 4))[::-1]) and not np.allclose(f, q.tara_m(MAN0, D, np.full(3, 4), "sil")) and not np.allclose(f, q.tara_m(MAN0, D, np.full(3, 4), "mandalsiz"))


def test_mandal_ogrenir_ve_gru_yolu_degismez():
    a = ogr("HEPSI", ag0=MAN0)
    w = {k: v.copy() for k, v in a.p.items()}
    a.yasa(bolum(1))
    assert set(a.ag()) == set(q.MAN) and all(not np.array_equal(w[k], a.p[k]) for k in q.MAN) and a.opt.m.size == sum(MAN0[k].size for k in q.MAN) == 9353
    O = q.Olcer9(1013, "A", KUCUK)
    o, ay = q.temiz_olc9({"m": a.ag(), "g": G0["ag_C"]}, O)
    assert all(ay.values()) and set(o) == {"m", "g"} and np.array_equal(q._tara(G0["ag_C"], O.D, O.U), q.tara(G0["ag_C"], O.D, O.U))


# ───────── Faz 0 ─────────
def test_faz0_dallari():
    a = ogr("HEPSI", "A")
    for i in (0, 1):
        a.yasa({k: v[:8] for k, v in q7.bolum7(1013, 4, "donus", i).items()})
    n1 = a.durum()
    a.yasa({k: v[:4] for k, v in q7.bolum7(1013, 4, "donus", 2).items()})
    c, _ = q.faz0({**G0, "durum_N1": n1, "durum_O2": a.durum()}, "1013_A_A_faz0", KUCUK)
    d = c["dal"]
    assert all(z["hizli"] == d["dondur"][0]["hizli"] and z["yavas"] == d["dondur"][0]["yavas"] for z in d["dondur"] + d["eğitim: DONUK"])
    assert all(z["hizli"] == d["dondur"][0]["hizli"] and z["analitik_fark"] < 1e-12 for z in d["ortalama"]) and all(z["yavas"] == d["dondur"][0]["yavas"] for z in d["moment"])
    assert [z["hizli"] for z in d["moment"]] == [z["hizli"] for z in d["ikisi"]] and d["moment"][0] == {k: v for k, v in d["ikisi"][0].items()}
    A = c["aile"]
    assert A["N1"] == A["N1, çekirdeği kendisiyle (kontrol)"] and len(A) == 3 + 2 * len(q.AILE) + 3 + 4 + 1 and sum(c["aile_boy"][k]["sayi"] for k in list(q.AILE)[:7]) == c["aile_boy"]["çekirdeğin tamamı"]["sayi"] == 9360
    assert c["tek_gecmis"]["hepsi"]["iz"] == c["kapali_dongu"]["hepsi"]["iz"] and c["tek_gecmis"]["yalnız çekirdek"]["farkli_karar"][0] == 0      # aynı geçmişte kararlar HEPSI'nindir


def test_yeni_koken_zinciri_onceki_kodla_ve_belirli():
    a, b = q.koken_uret(108, "A"), q.koken_uret(108, "A")
    assert all(a["ag_C"][k].tobytes() == b["ag_C"][k].tobytes() for k in a["ag_C"]) and set(a["ag_C"]) == set(G0["ag_C"]) and not set(q.TOHUMLAR) & set(q.YENI_TOHUM)
    q.ogrenci9(a, 108, "A", "Y", "HEPSI").yasa(q.kes(q.bolum9(108, "Y", 0), 32))


# ───────── TEST007 kapasite hatası (zorunlu regresyon) ─────────
def buyuk(golge=True):
    a = q7.Ogrenci7(G0["ag_C"], q7.KOL7["YB"] | {"ek_birim": 4}, 1013, "A", 4, yedek=q6.eski_yedek(1013, {"eski": q5.eski_kayitlar(1013, 1, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 1}, G0["ag_C"], True))
    a.yasa({k: v[:6] for k, v in q7.bolum7(1013, 4, "donus", 1).items()})
    for i in range(2, 6):
        a.bilgi.setdefault(i, {"tur": 0, "neden": "baştan"})
    a.cikar(5, "sınama")
    q8.yapi_denetle(a)
    a.cikar(4, "sınama")
    q8.yapi_denetle(a)
    if golge:
        a._golge_ac(hata=1.0, duzensizlik=3.0)
    return a


def test_dort_etkin_iki_golge_bir_geri_donus():
    a = buyuk()
    q8.yapi_denetle(a)
    K = {z["kimlik"]: z["K"].copy() for z in a.arsiv}
    a.geri_al(4)
    if a.golge:
        a._ac(8)
    assert a.p["c"].size == 5 and a.golge is None and a.kimlik == [0, 1, 2, 3, 4] and np.array_equal(a.p["K"][:, 4:5], K[4])
    q8.yapi_denetle(a)
    a.geri_al(5)
    assert a.p["c"].size == 6 and not a.arsiv
    q8.yapi_denetle(a)
    with pytest.raises(q.Durdur):
        a._ekle_birim([9], np.zeros((48, 1)), np.zeros(1), np.zeros((1, 48)), None, None)
    b = buyuk()                                              # denetleyici gevşetilmedi: 7 birimlik hâl hâlâ reddedilir
    b.p = q7.yola_ekle(b.p, np.zeros((48, 3)), np.zeros(3), np.zeros((3, 48)))
    with pytest.raises(q.Durdur):
        q8.yapi_denetle(b)
    with pytest.raises(q.Durdur):
        q7.temiz_ag_denetle7(q.npz_bayt(b.p))


# ───────── karar sözleşmesi ─────────
def sahte(n1=76, o2=75, h1=77, h2=68, p2=72, uy=60, huy=61, hbas=45):
    """Bütün doğrulama aşamalarını verilen düzeyde dolu yapay sonuç; açıklayıcı aşamalar da hüküm için gereken alanlarla."""
    y = lambda N, O=84, t=120, e=64: {"N": {"6": {"dogru": [int(N * 100), 10000]}}, "O": {"6": [int(O * 100), 10000]}, "t4": {"eski": [e, 64], "6": [100, 100]}, "yasam_N": {"ortalama_tur": t}, "yasam_O": {"ortalama_tur": 128}}
    B, egri = {}, lambda b, s: {"egri": [{"tur": t, "K": [int(100 * (b if t == 0 else s)), 10000]} for t in (0, 16, 32, 64, 128, 256, 1024)]}
    for ad in [a for z in q.asama_adlari9() for a in z]:
        s = ad.split("_")[3]
        if s == "dogrulama":
            o, but = {"D0": y(50, 80)}, lambda g: {"butce": {"guncelleme": g, "egitim_cpu_s": g, "geri_dizi": g, "ileri_dizi": g}}
            for k, (a, b) in {"HEPSI": (h1, h2), "OLG": (h1, h2), "P": (h1, p2), "KAPI": (n1, o2)}.items():
                o.update({k + "@N1": y(a), k + "@O2": y(b), k + "@N2": y(a)})
            B[ad] = {"olc": o, "temiz_karar_ayni": {"x": True}, "kural": {"HEPSI": egri(hbas, huy), "KAPI": egri(hbas, uy), "P": egri(hbas, huy)}, "kol": {k: but(3328 if k != "KAPI" else 1500) for k in q.DOGRULAMA}}
        elif s == "prototip":
            B[ad] = {"olc": {"%s@%s" % (k, e): y(n1 if k not in ("KARIS", "RAST") else n1 - 8) for k in q.PROTOTIP for e in ("N1", "O2")}, "temiz_karar_ayni": {}}
        elif s == "dunya":
            f = lambda a: {"egri": [{"bolum": w, "tur": t, "N6": [70, 100], "O6": [80, 100], "K": [50, 100]} for w in "Ogsk" for t in (0, 128, 256)], "kapi_izi": [[0, 0, 0]] + [[0, 0, int(i < a)] for i in range(4)], "taze_hata_ilk128": 1.0, "butce": {}}
            B[ad] = {"on_tur": 16, "tur": 64, "kol": {k: {w: f({"KAPI": {"k": 4}, "HATA": {"g": 4, "k": 4}}.get(k, {}).get(w, 0)) for w in "Ogsk"} for k in ("HEPSI", "P", "HATA", "KAPI", "RAST", "YARIM")}}
        else:
            B[ad] = {}
    return B, y, egri


def test_hukum_sirasi():
    H = lambda B: q.hukum9(B, [a for z in q.asama_adlari9() for a in z])
    B, y, egri = sahte()
    h = H(B)
    assert h["hukum"] == "DESTEKLENDI" and all(h[k]["hukum"] == "DESTEKLENDI" for k in ("mekanizma", "ekonomi", "basit_rakip", "yeni_koken"))
    A = lambda kume, kol, an, v, L=None: [B["%s_%s_dogrulama" % (g, kume)]["olc"].update({kol + "@" + an: v}) for g in (L or q.AGLAR)]
    A("D1", "KAPI", "O2", y(70.5))                           # tek akış geçmezse
    assert H(B)["hukum"] == "BELIRSIZ" and not H(B)["D1"]["KAPI"]["gecti"]
    A("D2", "KAPI", "O2", y(70.5))
    assert H(B)["hukum"] == "OLUMSUZ"
    B, y, _ = sahte(n1=66, o2=66, h1=77, h2=62)
    assert H(B)["hukum"] == "OLUMSUZ" and not H(B)["D1"]["KAPI"]["kapi"]["N1_geri"]                          # başlangıçtan zayıf öğrenip az unutarak geçilemez
    B, y, _ = sahte(p2=75)
    assert H(B)["hukum"] == "DESTEKLENDI" and H(B)["basit_rakip"]["hukum"] == "DESTEKLENMEDI"
    B, y, _ = sahte(uy=56)
    assert H(B)["hukum"] == "OLUMSUZ" and H(B)["D1"]["KAPI"]["kapi"]["uyum"] is False
    B, y, _ = sahte(uy=47, huy=48)                           # HEPSI de öğrenemiyorsa uyum belirsizdir, başarı sayılmaz
    assert H(B)["hukum"] == "BELIRSIZ" and H(B)["D1"]["KAPI"]["kapi"]["uyum"] is None and not H(B)["D1"]["KAPI"]["gecti"]
    B, y, _ = sahte()
    A("D1", "KAPI", "O2", y(66), ["431_A", "431_B"])
    A("D1", "KAPI", "O2", y(80), q.AGLAR[2:])
    assert H(B)["D1"]["KAPI"]["gecti"] and H(B)["hukum"] == "BELIRSIZ"                                       # bir köken ters yönde
    for v in (y(75, e=59), y(75, O=70), y(75, t=100)):
        B, y, _ = sahte()
        A("D2", "KAPI", "O2", v)
        assert H(B)["hukum"] == "DURDUR"
    B, y, _ = sahte()
    [B[g + "_Y_dogrulama"]["olc"].update({"KAPI@O2": y(60)}) for g in q.YENI]
    assert H(B)["hukum"] == "DESTEKLENDI" and H(B)["yeni_koken"]["hukum"] == "DESTEKLENMEDI"                  # ayrı hüküm
    B, y, _ = sahte()
    B["431_A_D2_dogrulama"]["temiz_karar_ayni"]["x"] = False
    assert H(B)["hukum"] == "GECERSIZ"
    B, y, _ = sahte()
    del B["2411_B_Y_dogrulama"]
    assert H(B)["hukum"] == "GECERSIZ" and H(B)["eksik"] == ["2411_B_Y_dogrulama"]


def test_yavas_makinede_dogrulama_kuculmez():
    tam, az = q.asama_adlari9(), q.asama_adlari9(q.IKINCIL)
    assert sum(map(len, tam)) == 42 and az[0] == tam[0] and [a for a in az[1] if a.endswith("dogrulama")] == [a for a in tam[1] if a.endswith("dogrulama")]
    assert {a.split("_")[3] for z in az for a in z} == {a.split("_")[3] for z in tam for a in z} and all(len([a for a in az[1] if a.endswith(s)]) == 3 for s in q.IKINCIL)


# ───────── bütün akış, yapay arşivle ─────────
def muhurle(y, ad, F):
    k = q.kaynak_yolu9(y, ad)
    for a, b in F.items():
        (k / a).parent.mkdir(parents=True, exist_ok=True)
        (k / a).write_bytes(b)
    b = q.guzel({"dosyalar": {a: q.sha(v) for a, v in F.items()}})
    (k / "TAMAM.json").write_bytes(b)
    return q.sha(b)


@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli yapay arşivler; TEST008 durumları gerçek öğrenci koduyla küçük ölçekte kurulur, sayıları yapaydır."""
    y, F = tmp_path_factory.mktemp("drive") / q.KOK_ADI, {k: {} for k in q.KAYNAKLAR}
    eski = {a: copy.deepcopy(getattr(q, a)) for a in ("KAYNAKLAR", "OZET", "TOHUMLAR", "AGLAR", "YENI_TOHUM", "YENI")}
    q.TOHUMLAR, q.AGLAR, q.YENI_TOHUM, q.YENI = (1013,), ["1013_A", "1013_B"], (108,), ["108_A", "108_B"]
    t1, t2, t4, t5 = KAYIT
    for i, (d, S, Y) in enumerate(itertools.product("AB", (1, 2), (1, 2))):
        ad = "1013_%s_S%d_Y%d" % (d, S, Y)
        F["TEST002"].update({"ozel/eski_yasam_1013_%s.npz" % d: q.npz_bayt(t1), "ozel/yasam_1013_%s.npz" % d: q.npz_bayt(t2)})
        F["TEST004"]["ozel/yasam_kaydi_1013_%s_S%d.npz" % (d, S)] = q.npz_bayt(t4)
        F["TEST005"].update({"ozel/yasam_kaydi_%s.npz" % ad: q.npz_bayt(t5), "temiz_ag/%s_C.npz" % ad: q5.temiz_ag5(yapay_ag(i))})
    for t, L in q.GOMULU.items():
        for a in L:
            F[t]["kod/" + a.replace("_t4.py", ".py")] = (BURASI / a).read_bytes()
    ozet = {a: muhurle(y, a, F[a]) for a in ("TEST002", "TEST004", "TEST005")}
    v, B = (lambda N, O=84: {"N": {"6": {"dogru": [N, 100]}}, "O": {"6": [O, 100]}, "t4": {"eski": [64, 64], "6": [1, 1]}, "yasam_N": {"ortalama_tur": 1}, "yasam_O": {"ortalama_tur": 1}}), {}
    ol = lambda n: {"N6": [n, 100], "O6": [84, 100]}
    for a in [x for z in q8.asama_adlari8() for x in z]:
        t, d, z, s = a.split("_")
        if t == "1013":
            B[a] = {"olc": {"D0": v(50), **{"%s@%s" % (k, e): v(n) for k in ("HEPSI", "OLG", "OLGP") for e, n in (("N1", 78), ("O2", 70), ("N2", 78))}}, "agirlik": {"N1": ol(79), "O2": ol(70), "N1_hizli": ol(73), "O2_hizli": ol(68), "O2 <- N1 tekrarlayan çekirdek": ol(78), "N1 <- O2 tekrarlayan çekirdek": ol(71)}}
            F["TEST008"]["birimler/%s.json" % a] = q.guzel(B[a])
    for d in "AB":
        e = q.ogrenci9({**G0, "ag_C": q.npz_oku(F["TEST005"]["temiz_ag/1013_%s_S1_Y1_C.npz" % d])}, 1013, d, "A", "HEPSI")
        for i, an in ((0, "O1"), (1, "N1"), (2, "O2")):
            e.yasa({k: x[:4] for k, x in q7.bolum7(1013, 4, "donus", i).items()})
            F["TEST008"]["ozel/durum_%s_1013_%s_A_teshis.npz" % (an, d)] = q.npz_bayt({k: x for k, x in e.durum().items() if not k.startswith("9/") and k != "json9"})
    F["TEST008"].update({"TEST008.json": q.guzel({"birimler": B, "hukum": {"hukum": "OLUMSUZ"}}), "kaynak_zinciri.json": q.guzel({a: {"deney": q.KAYNAKLAR[a][0], "kosu": q.KAYNAKLAR[a][1], "tamam_sha256": o} for a, o in ozet.items()})})
    ozet["TEST008"] = muhurle(y, "TEST008", F["TEST008"])
    q.KAYNAKLAR = {a: (*x[:2], ozet[a]) for a, x in q.KAYNAKLAR.items()}
    q.OZET = {"TEST008.json": q.sha(F["TEST008"]["TEST008.json"])}
    yield y
    for a, x in eski.items():
        setattr(q, a, x)


izler = lambda d: {str(x.relative_to(d)): q.sha(x.read_bytes()) for x in Path(d).rglob("*") if x.is_file()}
kaynaklar = lambda d: {k: v for k, v in izler(d).items() if not k.startswith("TEST009")}


def kopya(kok, tmp_path):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y, ignore=shutil.ignore_patterns("TEST009"))
    return y


@pytest.fixture(scope="module")
def bitmis(kok):
    once, sorular = izler(kok), []
    r = q.ana(lambda m: (sorular.append(m), " e ")[1], kok=kok, olcek=KUCUK)
    return kok, once, sorular, r


def test_e_yolu_tek_soru_kaynak_degismez(bitmis):
    kok, once, sorular, r = bitmis
    assert r and not r["hazir"] and sorular == ["Drive’a kaydedilsin mi? (E/H) "] and r["sonuc"]["hukum"]["gecerli"] and kaynaklar(kok) == once
    d = Path(r["dizin"])
    assert d.parent.parent == kok / "TEST009" / "gercek"
    T = ("ogrenci_ciftleri", "uyum_gecikmesi", "es_dunyalar", "erken_unutma", "plastiklik", "maliyet", "dogruluk_yasam", "ogrenme_egrisi", "faz0", "mandal_mudahale")
    for a in ("TEST009.json", "rapor.md", "ogrenme_unutma.svg", "iki_dunya.svg", "kaynak_zinciri.json", "karar_sozlesmesi.md", "pilot.json", "test008_yeniden_hesap.csv", "TAMAM.json", "kod/QHM_TEST009_CPU.py", "ozel/son_durum_KAPI_1013_A_D2_dogrulama.npz", "ozel/koken_108_A_Y_dogrulama.npz") + tuple("tablolar/%s.csv" % t for t in T):
        assert (d / a).is_file() and (d / a).stat().st_size > 100, a
    for a in d.glob("*.svg"):
        xml.dom.minidom.parse(str(a))
    m = (d / "rapor.md").read_text("utf-8")
    assert "## Karar:" in m and "nan" not in re.findall(r"\w+", m.lower()) and "Bedeli" in m and m.index("Hangi beceri") < 900
    B, H = r["sonuc"]["birimler"], r["sonuc"]["hukum"]
    assert len(B) == 14 and set(B["1013_A_D1_dogrulama"]["kol"]) == {"HEPSI", "OLG", "P", "KAPI"}
    for k in ("HEPSI", "KAPI"):
        e = B["1013_B_D2_dogrulama"]["kol"][k]["egri"]
        for a, b in zip(q.EVRE, q.EVRE[1:]):
            assert next(x for x in e if x["bolum"] == b)["N6"] == [x for x in e if x["bolum"] == a][-1]["N6"]     # geçişteki ilk ölçüm güncellemesizdir
        assert B["1013_B_D2_dogrulama"]["kural"][k]["egri"][0]["N6"] == next(x for x in e if x["bolum"] == "O2")["N6"]      # iki dünya aynı N1 kopyasından dallanır
    for g in q.AGLAR:                                        # RAST, KAPI ile tam aynı sayıda güncelleme yapar
        iz = [z[2] for z in B[g + "_D1_dogrulama"]["kol"]["KAPI"]["kapi_izi"]]
        n = sum(len(q.bolum9(1013, "D1", i, {**q.OLCEK9, **KUCUK})["no"]) for i in range(3))
        assert B[g + "_D1_prototip"]["kol"]["RAST"]["butce"]["guncelleme"] in (16 * sum(iz[:n]), 16 * (sum(iz[:n]) - 1))
    # her sayı kaynak tablodan yeniden hesaplanır
    import csv
    sat = [z for z in csv.DictReader((d / "tablolar/ogrenci_ciftleri.csv").read_text("utf-8-sig").splitlines()) if z["akis"] == "D1" and z["kol"] == "KAPI"]
    assert np.mean([float(z["O2"]) - float(z["HEPSI_O2"]) for z in sat]) == pytest.approx(H["D1"]["KAPI"]["O2_fark"], abs=1e-3)


def test_yanlis_veya_bozuk_kaynakta_durur(kok, tmp_path):
    y = kopya(kok, tmp_path)
    k = q.kaynak_yolu9(y, "TEST008")
    dur = lambda: q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST009").rglob("TAMAM.json"))
    f = k / "ozel/durum_N1_1013_A_A_teshis.npz"
    b = f.read_bytes()
    f.write_bytes(b[:-1] + b"x")
    assert dur()
    f.write_bytes(b)
    t = (k / "TAMAM.json").read_bytes()
    (k / "TAMAM.json").write_bytes(t + b" ")
    assert dur()
    (k / "TAMAM.json").write_bytes(t)
    f = k / "kod/QHM_TEST008_CPU.py"
    f.write_bytes(f.read_bytes() + b"\n")                    # eski ya da başka kod
    assert dur()
    shutil.rmtree(y / "TEST004")
    assert dur()


def test_bitmis_kosu_yeniden_baslamaz(bitmis, monkeypatch):
    kok, _, _, r = bitmis
    once = izler(kok)
    monkeypatch.setattr(q, "deneyi_yap9", lambda *a: pytest.fail("bitmiş koşu yeniden başladı"))
    s = q.ana(lambda m: "E", kok=kok, olcek=KUCUK)
    assert s["hazir"] and s["dizin"] == r["dizin"] and izler(kok) == once


@pytest.mark.parametrize("nerede,bozuk", [(2, False), (11, True)])
def test_kesinti_bozuk_parca_ve_devam_ayni_sonuc(bitmis, tmp_path, monkeypatch, nerede, bozuk):
    kok, _, _, r = bitmis
    y = kopya(kok, tmp_path)
    asil, say = q.birimleri_calistir9, [0]

    def kes(adlar, is_, bitti, isci):
        def b(a, d):
            bitti(a, d)
            say[0] += 1
            if say[0] == nerede:
                raise KeyboardInterrupt
        return asil(adlar, is_, b, isci)
    monkeypatch.setattr(q, "birimleri_calistir9", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert not list((y / "TEST009").rglob("TAMAM.json")) and not list((y / "TEST009").rglob("TEST009.json"))
    if bozuk:
        f = next(x for x in (y / "TEST009").rglob("birimler/*_D1_dogrulama.json"))
        f.write_bytes(f.read_bytes()[:-5])
    kos = []
    monkeypatch.setattr(q, "birimleri_calistir9", lambda adlar, *a: kos.extend(adlar) or asil(adlar, *a))
    s = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert len(kos) == 14 - nerede + bozuk
    sade = lambda o: json.loads(re.sub(r'"(egitim_cpu_s|koken_cpu_s|cpu_s|tepe_bellek_mb|sure_s|bitis|pilot_128_tur_s|kestirim_dk|tam_kapsam_dk)": [^,\n}]+', r'"\1": 0', q.guzel(o).decode()))
    assert sade(s["sonuc"]) == sade(r["sonuc"]) and s["dizin"].endswith(Path(r["dizin"]).name)


def test_yavas_makinede_ikincil_asama_azalir(kok, tmp_path, monkeypatch):
    y = kopya(kok, tmp_path)
    monkeypatch.setitem(q.PILOT_YUK, "cekirdek", 1e9)
    monkeypatch.setitem(q.PILOT_YUK, "prototip", 0)
    monkeypatch.setitem(q.PILOT_YUK, "faz0", 0)
    p = {}
    monkeypatch.setattr(q, "birimleri_calistir9", lambda adlar, is_, bitti, isci: p.setdefault("ad", adlar) and (_ for _ in ()).throw(q.Durdur("yeter")))
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None
    j = json.loads(next((y / "TEST009").rglob("pilot.json")).read_text())
    assert j["yarim"] == list(q.IKINCIL) and j["kestirim_dk"] < j["tam_kapsam_dk"] and len(p["ad"]) == 4 and not list((y / "TEST009").rglob("TAMAM.json"))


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
        t = json.loads(z.read("TAMAM.json"))["dosyalar"]
        assert z.testzip() is None and all(q.sha(z.read(a)) == o for a, o in t.items())


@pytest.mark.parametrize("yanit", ["", "evet", "x", "E H", None])
def test_gecersiz_yanitta_yazmaz(kok, yanit, monkeypatch):
    once, say = izler(kok), []
    monkeypatch.setattr(q.q5, "drive_bagla", lambda y: pytest.fail("bağlanmamalı"))
    assert q.ana(lambda m: (say.append(1), yanit)[1], olcek=KUCUK) is None and len(say) == 1 and izler(kok) == once


def test_drive_izni_reddedilirse_ve_alan_yoksa_durur(kok, monkeypatch, tmp_path):
    y = kopya(kok, tmp_path)
    monkeypatch.setitem(q.KURAL9, "alan_mb", 10 ** 12)
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST009").rglob("*.json"))

    def red(y):
        raise q.Durdur("izin yok")
    monkeypatch.setattr(q.q5, "drive_bagla", red)
    monkeypatch.setattr(q, "yerel_kaynak9", lambda a, g: None)
    monkeypatch.chdir(tmp_path)
    assert q.ana(lambda m: "E") is None and q.ana(lambda m: "H", yerel=tmp_path / "y") is None and not (tmp_path / "y").exists()


def test_cift_oturum_engellenir(kok, tmp_path):
    y = kopya(kok, tmp_path)
    k = q.ortak.Kilit(y / "TEST009").al()
    try:
        assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST009").rglob("TEST009.json"))
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter_tek_hucre_kaynak_ozdesligi_ve_yasak_icerik():
    d = json.loads((BURASI / "QHM_TEST009_CPU.ipynb").read_text("utf-8"))
    k = [c for c in d["cells"] if c["cell_type"] == "code"]
    m = "".join(k[0]["source"])
    assert len(k) == 1 and k[0]["outputs"] == [] and k[0]["execution_count"] is None and d["metadata"].get("accelerator") is None
    e = {}
    exec(compile(m[:m.rindex("_y = pathlib")], "defter", "exec"), e)
    for a in q.DOSYALAR:
        assert e["_D"][a].encode() == (BURASI / a).read_bytes() and e["_OZET"][a] == q.sha(e["_D"][a].encode())
    kod = "".join(e["_D"][a] for a in q.DOSYALAR if a.endswith("_CPU.py") or a.startswith("qhm_"))
    assert not any(y in e["_D"]["QHM_TEST009_CPU.py"].lower() for y in ("torch", "transformers", "drive.goo" + "gle.com", "model_indir"))
    for y in ("github.com", "api.github", "import torch", "import transformers", "ghp_", "getpass", "allow_pickle=true"):
        assert y not in kod.lower()
    assert e["_D"]["QHM_TEST009_CPU.py"].count("sor(SORU)") == 1 and m.rstrip().endswith("_r = qhm9.ana(input)")
