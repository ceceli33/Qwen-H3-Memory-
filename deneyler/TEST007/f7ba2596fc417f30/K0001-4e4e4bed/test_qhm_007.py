# -*- coding: utf-8 -*-
"""QHM TEST007 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive ve google.colab taklittir.
Çalıştırma: python -m pytest -q test_qhm_007.py"""
import copy, importlib.util, itertools, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("q7_sinama", BURASI / "QHM_TEST007_CPU.py")
q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(q)
q6 = q.q6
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
        t5.update({k + "_eylem": r.integers(0, 2, (64, 16, 3)), k + "_verilen": f, k + "_stok_once": r.integers(1, 10, (64, 16)), k + "_stok_farki": f})
    return t1, t2, t4, t5


P0, KAYIT = yapay_ag(1), yapay_kayit(1013)
BAG = {"eski": q.q5.eski_kayitlar(1013, 1, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 1}


def ogr(kol="KUCUK", dunya="A", p=P0, sinif=None, **k):
    c = q.KOL7[kol] if isinstance(kol, str) else kol
    z = q6.eski_yedek(1013, BAG, p, c["hedef"] == "fark") if c["yedek"] != "yok" else None
    return (sinif or q.Ogrenci7)(p, dict(c), 1013, dunya, 4, yedek=z, **k)


def bolum(tur=320, ortam="N", evre=0):
    return q6.bolum_kur(1013, 4, evre, ortam, tur)


def ayni(a, b):
    a, b = a.ag() if hasattr(a, "ag") else a, b.ag() if hasattr(b, "ag") else b
    return all(a[k].tobytes() == b[k].tobytes() for k in q.HEPSI)


@pytest.fixture
def kolay(monkeypatch):
    """Kısa sınamada büyüme ve budama görülsün diye eşikler gevşetilir; kural aynıdır."""
    monkeypatch.setitem(q.AYAR7, "buyume", {**q.AYAR7["buyume"], "hata_esik": 0, "duzensizlik": -9, "bekleme": 32, "en_az": 2})
    monkeypatch.setitem(q.AYAR7, "golge", {**q.AYAR7["golge"], "en_az": 2, "kanit": -9, "rampa": 2})
    monkeypatch.setitem(q.AYAR7, "budama", {**q.AYAR7["budama"], "aralik": 1, "yas": 32, "bekleme": 16, "pencere": 4, "degisen": 1, "eski_donen": 1, "kritik": 1, "geri_en_az": 2})


olay = lambda a, ad: [z for z in a.gunluk if z["olay"] == ad]


# ───────── kaynak ve akış ─────────
def test_gomulu_kodlar_beklenen_ozette():
    assert q.sha((BURASI / "QHM_TEST006_CPU.py").read_bytes()) == q.OZET["kod/QHM_TEST006_CPU.py"]
    assert q.sha((BURASI / "QHM_TEST005_CPU.py").read_bytes()) == q6.OZET["kod/QHM_TEST005_CPU.py"]
    assert q.KAYNAKLAR["TEST006"] == ("60eba3f5341aa804", "K0001-b7852391", "ca16db5be630c2891ce92723bde392c120b9714650bb4c94bfea6cd99451bb7f") and q.KAYNAKLAR["TEST005"][2].startswith("635fca1533b4275c")


def test_akislar_ve_gurultu():
    d = q.akis_denetimi7(q.OLCEK7)
    assert all(d["denetim"].values())
    x = bolum(1024, "O")
    y = q.gurultu(x)
    assert all(np.array_equal(x[k], y[k]) for k in x if k != "u") and .62 < (y["u"] < .8).mean() < .68       # yalnız ödülün belirsizliği değişir


def test_kapali_onek_ogrenciye_girmez():
    a = ogr("HEPSI").yasa(bolum())
    kapali = {tuple(z) for z in np.asarray(q6.Olcer(1013, "A", q6.OLCEK).D).tolist()}
    assert not kapali & {tuple(z) for z in a.B.a["S"][:a.B.k].reshape(-1, q.q5.GENIS).tolist()}


@pytest.mark.parametrize("kol,eski", [("KUCUK", "KUCUK"), ("G", "G"), ("BASTAN", "BASTAN"), ("HEPSI", "FIFO")])
def test_eski_kollar_test006_ile_bayt_bayt_ayni(kol, eski):
    a = ogr(kol).yasa(bolum())
    b = q6.Ogrenci(P0, dict(q6.KOL[eski]), 1013, "A", 4, yedek=q6.eski_yedek(1013, BAG, P0, True)).yasa(bolum())
    assert ayni(a, b) and np.array_equal(np.stack(a.kay["eylem"]), np.stack(b.kay["eylem"]))


# ───────── büyüme ─────────
def test_duzensizlik_gurultuyle_iliskiyi_ayirir():
    a, u = ogr("Y"), {}
    for ad in ("gurultu", "cok_gurultu", "iliski"):
        v = []
        for no in range(20):
            r = np.random.default_rng([1, no])
            X = np.stack([np.bincount(r.integers(0, 8, 3), minlength=8) for _ in range(256)]).astype(float)
            p = {"gurultu": .8, "cok_gurultu": .5}.get(ad, .5 + .1 * (X @ np.array([1, -1, 1, -1, 1, -1, 1, -1])))
            y = np.where(r.random(256) < p, 1.0, -1.0)
            a.pencere = [np.c_[X, y, np.ones(256)]]
            v.append(a.duzensizlik())
        u[ad] = np.mean(v)
    assert abs(u["gurultu"]) < .8 and abs(u["cok_gurultu"]) < .8 and u["iliski"] > 3


def test_golge_karar_vermez_ve_ilk_acilma_karari_korur(kolay):
    a, b = ogr("Y").yasa(bolum()), ogr("KUCUK").yasa(bolum())
    ac = olay(a, "açıldı")
    r = ac[0]["tur"] // 16
    assert ac[0]["karar_ayni"] and ac[0]["en_buyuk_fark"] < 1e-12 and ac[0]["golge_suresi"] >= 32
    assert np.array_equal(np.stack(a.kay["eylem"][:r + 1]), np.stack(b.kay["eylem"][:r + 1]))                 # gölge çalışırken ve açıldıktan sonraki ilk devrede kararlar gölgesiz eşle aynı
    assert np.array_equal(np.stack(a.kay["fark"][:r]), np.stack(b.kay["fark"][:r]))
    assert a.mal["golge_ileri"] > 0 and a.mal["golge_guncelleme"] >= 16 and b.mal["golge_ileri"] == 0 and a.say["guncelleme"] == b.say["guncelleme"]
    assert a.p["c"].size == 6 and len(ac) == 2 and a.kimlik == [0, 1, 2, 3, 4, 5]                             # tavan


def test_kanit_gelmezse_acilmaz(kolay, monkeypatch):
    monkeypatch.setitem(q.AYAR7, "golge", {**q.AYAR7["golge"], "kanit": 99, "en_cok": 4})
    a = ogr("Y").yasa(bolum())
    assert not olay(a, "açıldı") and len(olay(a, "gölge bırakıldı")) >= 2 and a.p["c"].size == 2 and ayni(a, ogr("KUCUK").yasa(bolum()))


def test_isaret_sirasi_ve_gelecek_sizintisi(kolay):
    a = ogr("YB").yasa(bolum())
    x = bolum()
    x["u"] = x["u"].copy()
    x["u"][8:] = 1 - x["u"][8:]                              # 128. turdan sonraki sonuçlar değişir
    b = ogr("YB").yasa(x)
    f = lambda c: [z for z in c.gunluk if z["tur"] <= 128]
    assert f(a) and f(a) == f(b) and a.gunluk != b.gunluk
    c, h = ogr("Y"), []
    asil = c._olc
    c._olc = lambda on, v: (asil(on, v), h.append(c.h_son))
    c.yasa(bolum(96))
    assert np.allclose(h, [z[0] for z in c.devre_ist], atol=1e-9)                                             # ölçüm, tur eğitime girmeden önceki ağla yapılır


# ───────── budama ─────────
def test_sil_ve_geri_al_tam_durum(kolay):
    a = ogr("BASTAN").yasa(bolum(96))
    for i in range(2, 6):
        a.bilgi.setdefault(i, {"tur": 0, "neden": "baştan"})
    once, w, o = a.durum(), a.ag(), [getattr(a.opt, k).copy() for k in "mvn"]
    a.cikar(4, "sınama")
    assert a.kimlik == [0, 1, 2, 3, 5] and a.p["K"].shape == (48, 5) and a.opt.m.size == 97 * 5 and a.yavas["Yd"].shape == (5, 48)
    assert ayni(a, q.yoldan_cikar(w, 4)) and olay(a, "çıkarıldı")[0]["geri_takinca_ayni"]                     # gerçek silme = maske, ama diziler gerçekten küçülür
    a.geri_al(4)
    assert a.kimlik == list(range(6)) and ayni(a, w) and all(np.array_equal(x, getattr(a.opt, k)) for x, k in zip(o, "mvn"))
    s = a.durum()
    assert all(np.array_equal(once[k], s[k]) for k in once if not k.startswith(("json", "7")))


def test_kimlik_kaymaz_ve_yeniden_kullanilmaz(kolay):
    a = ogr("YB").yasa(bolum(640))
    acilan = [b for z in olay(a, "açıldı") for b in z["birim"]]
    assert olay(a, "çıkarıldı") and len(acilan) == len(set(acilan)) and len(set(a.kimlik)) == len(a.kimlik) == a.p["c"].size <= 6 and {0, 1} <= set(a.kimlik)
    assert not {z["kimlik"] for z in a.arsiv} & set(a.kimlik) and len(a.arsiv) <= 4 and a.sonraki == max(acilan) + 1
    assert all(len(z["birim"]) == 1 for z in olay(a, "çıkarıldı")) and a.mal["arsiv_en_cok"] >= 485 and a.mal["arsiv_sayi_tur"] > 0 and a.mal["denetim_ileri"] > 0
    t = [z["tur"] for z in a.gunluk if z["olay"] in ("açıldı", "çıkarıldı", "geri alındı")]
    assert len(t) == len(set(t))                             # bir devrede en çok bir yapı değişikliği


def test_az_kullanilan_ama_hayati_birim_silinmez():
    a, d = ogr("YB"), {"degisen": .01, "eski_donen": .0, "dusuk_stok_degisen": .0, "en_cok_baglam": .0}
    assert a.silinebilir(d)
    for k, v in (("degisen", .03), ("eski_donen", .02), ("dusuk_stok_degisen", .2), ("en_cok_baglam", .2)):
        assert not a.silinebilir({**d, k: v})
    b = ogr("YB").yasa(bolum(160))
    assert not olay(b, "çıkarıldı") and not b.adaylar()       # asgari yaş dolmadan aday yok


def test_dis_kardes_olcumu_secimi_etkilemez(kolay):
    a, b, g = ogr("YB"), ogr("YB"), []
    a.budama_izle = lambda o, s, ad: g.append((s, list(ad), o.durum()))
    a.yasa(bolum(480))
    b.yasa(bolum(480))
    assert g and a.gunluk == b.gunluk and ayni(a, b)
    c = ogr("YB", p=yapay_ag(9)).yukle(g[0][2])               # rastgele eşin ayrıldığı anlık kopya: aynı seçim yapılırsa aynı yaşam sürer
    n = c.tur
    assert n == olay(b, "çıkarıldı")[0]["tur"] and c.B.a["no"].max() == n - 1
    c.cikar(g[0][0], "sınama")
    c._devre, c._ilk = n // 16, 0
    c.yasa(bolum(480))
    assert ayni(c, b) and c.kimlik == b.kimlik


@pytest.mark.parametrize("kol,dur", [("Y", 5), ("YB", 11), ("YB", 23), ("YB", 30), ("G", 11), ("PAY", 7)])
def test_kesinti_ve_kesintisiz_ayni(kolay, kol, dur):
    x = bolum(640)
    a, b = ogr(kol).yasa(x), ogr(kol).yasa(x, dur=dur)
    c = ogr(kol, p=yapay_ag(9)).yukle(q.npz_oku(q.npz_bayt(b.durum())))
    c.yasa(x)
    assert ayni(a, c) and a.gunluk == c.gunluk and a.mal == c.mal and a.kimlik == c.kimlik and a.say == c.say and np.array_equal(a.cevre.stok, c.cevre.stok)
    if a.Z is not None:
        assert all(np.array_equal(a.Z.a[k], c.Z.a[k]) for k in a.Z.a)


# ───────── kalıcı öğrenme ─────────
def test_eski_pay_sabit_ve_sunum_esit():
    a, p, k, s = (ogr(z) for z in ("HEPSI", "PAY", "KAPALI", "SONUC"))
    z0 = {x: v.copy() for x, v in a.Z.a.items()}
    for o in (a, p, k, s):
        o.yasa(bolum())
    assert all(np.array_equal(z0[x], a.Z.a[x]) for x in ("S", "e", "y", "m0", "bagli")) and a.Z.k == p.Z.k == 96 and k.Z is None and k.B.kap == 160 == a.B.kap + a.Z.kap
    t = lambda o: o.say["yeni_sunum"] + o.say["eski_sunum"]
    assert a.say["eski_sunum"] == 8 * a.say["guncelleme"] == p.say["eski_sunum"] and t(a) == t(p) == t(k) == t(s) == 24 * a.say["guncelleme"]
    d = np.array([not np.array_equal(z0["S"][i], p.Z.a["S"][i]) for i in range(96)])
    assert 1 <= d.sum() <= 32 and not d[:32].any() and not d[64:].any()                                       # yalnız ayrılmış 32 yer değişir
    assert (a.Z.a["bagli"] == 1).all() and not (s.Z.a["bagli"] == 1).any()


def test_pay_hedefi_bir_defa_yazilir():
    a = ogr("PAY")
    a.yasa(bolum(), dur=6)
    z = {k: v.copy() for k, v in a.Z.a.items()}
    a.yasa(bolum(), dur=7)
    ayniyer = [i for i in range(96) if np.array_equal(z["S"][i], a.Z.a["S"][i]) and z["no"][i] == a.Z.a["no"][i]]
    assert len(ayniyer) >= 80 and all(np.array_equal(z["m0"][i], a.Z.a["m0"][i]) for i in ayniyer)


def test_agirliktan_baslangic_esit_kural():
    for k in q.UZUN_KOL:
        a = ogr({**q.KOL7[k], "ek_birim": 0, "buyume": None, "kural": None}, p=q.yola_ekle(P0, np.ones((48, 4)), np.zeros(4), np.zeros((4, 48))) if k in ("G", "BASTAN") else P0).agirliktan_basla(1024)
        assert a.tur == 1024 and a.B.k == 0 and a.opt.t == 0 and not a.opt.m.any() and a.Z.k == 96 and len(a.kimlik) == a.p["c"].size


# ───────── ölçüm ve temiz süreç ─────────
def test_temiz_surec_ve_paket_siniri():
    O = q.Olcer7(1013, "A", KUCUK)
    a = {n: q.yola_ekle(P0, np.ones((48, n - 2)) / 9, np.zeros(n - 2), np.ones((n - 2, 48)) / 50) if n > 2 else P0 for n in range(2, 7)}
    f = q6.temiz_kos6({str(n): p for n, p in a.items()}, O.D, O.U)
    assert all(np.array_equal(f[str(n)] > 0, q.tara(p, O.D, O.U) > 0) for n, p in a.items())
    for ek in ({"banka": np.zeros(3)}, {"c": np.zeros(9)}, {"ba": np.array([np.nan, 0.0])}):
        with pytest.raises(q.Durdur):
            q.temiz_ag_denetle7(q.npz_bayt({**P0, **ek}))


def test_aliskanlik_sayimi():
    O = q.Olcer7(1013, "A", KUCUK)
    f = q.tara(P0, O.Do, O.Uo)
    a, b = O.aliskanlik(f, f), O.aliskanlik(-f, f)
    assert a["yanlis_kalan"][0] == a["yanlis_kalan"][1] and a["dogru_kalan"][0] == a["dogru_kalan"][1] and b["yanlis_kalan"][0] == b["dogru_kalan"][0] == 0


# ───────── bütün akış, yapay arşivle ─────────
SABIT = ("KAYNAKLAR", "OZET", "TOHUMLAR", "AGLAR")


def muhurle(y, ad, F):
    k = q.kaynak_yolu7(y, ad)
    for a, b in F.items():
        (k / a).parent.mkdir(parents=True, exist_ok=True)
        (k / a).write_bytes(b)
    b = q.guzel({"dosyalar": {a: q.sha(v) for a, v in F.items()}})
    (k / "TAMAM.json").write_bytes(b)
    return q.sha(b)


@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli yapay arşivler. TEST006 adayları rastgele yapay ağlardan, TEST006'nın kendi koduyla gerçekten 1024 tur eğitilir."""
    y, F, B, B6 = tmp_path_factory.mktemp("drive") / q.KOK_ADI, {k: {} for k in q.KAYNAKLAR}, {}, {}
    t1, t2, t4, t5 = KAYIT
    for a in q.GOMULU:
        F["TEST006"]["kod/" + a] = (BURASI / a).read_bytes()
    for a in q.GOMULU[1:]:
        F["TEST005"]["kod/" + a] = (BURASI / a).read_bytes()
    D, U, T = q.q5.panel_dizileri5(1013, q.q5.OLCEK)
    yp, C = q.q5.yasam_paneli5(q.q5.OLCEK, 3), {}
    for i, (d, S, Y, k) in enumerate(itertools.product("AB", (1, 2), (1, 2), "CD")):
        ad, p = "1013_%s_S%d_Y%d" % (d, S, Y), yapay_ag(i)
        C[ad, k] = p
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
    for d in "AB":
        p, O, u = C["1013_%s_S1_Y1" % d, "C"], q.Olcer7(1013, d, q6.OLCEK), "1013_%s_Z1_" % d
        aday, yasam = {}, {}
        for k in ("KUCUK", "G", "BASTAN", "FIFO"):
            a = q6.Ogrenci(p, dict(q6.KOL[k]), 1013, d, 1, yedek=q6.eski_yedek(1013, BAG, p, True)).yasa(q6.bolum_kur(1013, 1, 0, "N", 1024))
            z = {"olc": O.hepsi(a.ag()), "cevrimici": {"acilis": a.acilis}}
            B6.setdefault(u + ("ani" if k == "FIFO" else "bag"), {"kol": {}})["kol"][k] = z
            if k == "FIFO":
                F["TEST006"]["ozel/durum_FIFO_%sani.npz" % u] = q.npz_bayt(a.durum())
            else:
                aday.update({"%s/%s" % (k, x): v for x, v in a.ag().items()})
                yasam.update({"%s/%s" % (k, x): np.stack(v) for x, v in a.kay.items()})
        F["TEST006"].update({"ozel/adaylar_%sbag.npz" % u: q.npz_bayt(aday), "ozel/yasam_%sbag.npz" % u: q.npz_bayt(yasam)})
    F["TEST006"]["TEST006.json"] = q.guzel({"birimler": B6})
    ozet = {a: muhurle(y, a, f) for a, f in F.items()}
    eski = {(m, a): getattr(m, a) for m in (q, q6) for a in SABIT}
    q.KAYNAKLAR = {a: (*v[:2], ozet[a]) for a, v in q.KAYNAKLAR.items()}
    q6.KAYNAKLAR = {**q6.KAYNAKLAR, **{a: v for a, v in q.KAYNAKLAR.items() if a != "TEST006"}}
    q.OZET, q6.OZET = {**q.OZET, "TEST006.json": q.sha(F["TEST006"]["TEST006.json"])}, {**q6.OZET, "TEST005.json": q.sha(F["TEST005"]["TEST005.json"])}
    q.TOHUMLAR = q6.TOHUMLAR = (1013,)
    q.AGLAR = q6.AGLAR = ["1013_A", "1013_B"]
    yield y
    for (m, a), v in eski.items():
        setattr(m, a, v)


def izler(d):
    return {str(x.relative_to(d)): q.sha(x.read_bytes()) for x in Path(d).rglob("*") if x.is_file()}


def kopya(kok, tmp_path):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y, ignore=shutil.ignore_patterns("TEST007"))
    return y


@pytest.fixture(scope="module")
def bitmis(kok):
    once, sorular = izler(kok), []
    r = q.ana(lambda m: (sorular.append(m), " e ")[1], kok=kok, olcek=KUCUK)
    return kok, once, sorular, r


def test_baslangic_birebir_ve_yanlis_arsiv(kok, tmp_path, monkeypatch):
    ac = lambda y: {a: q.Kaynak(a, q.kaynak_yolu7(y, a), v[2]) for a, v in q.KAYNAKLAR.items()}
    b = q.baslangic_denetimi7(ac(kok))
    assert not b["uyusmazlik"] and len(b["aday_1024"]) == 8
    asil = q.tara
    monkeypatch.setattr(q, "tara", lambda p, D, U: asil({**p, "ba": p["ba"] + [0, 5]}, D, U))
    assert q.baslangic_denetimi7(ac(kok))["uyusmazlik"]
    monkeypatch.undo()
    y = kopya(kok, tmp_path)
    k = q.kaynak_yolu7(y, "TEST006")
    f = k / "ozel/adaylar_1013_A_Z1_bag.npz"
    asil_b = f.read_bytes()
    f.write_bytes(asil_b[:-1] + b"x")                        # bozuk dosya
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST007").rglob("TAMAM.json"))
    f.write_bytes(asil_b)
    (k / "TAMAM.json").write_bytes((k / "TAMAM.json").read_bytes() + b" ")                                    # başka bir koşunun belgesi
    once = izler(y)
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and {a: v for a, v in izler(y).items() if not a.startswith("TEST007")} == {a: v for a, v in once.items() if not a.startswith("TEST007")}
    shutil.rmtree(y / "TEST004")
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None


def test_e_yolu_tek_soru_kaynak_degismez(bitmis):
    kok, once, sorular, r = bitmis
    assert r and not r["hazir"] and sorular == ["Drive’a kaydedilsin mi? (E/H) "] and r["sonuc"]["hukumler"]["gecerli"]
    assert {k: v for k, v in izler(kok).items() if not k.startswith("TEST007")} == once
    d = Path(r["dizin"])
    assert d.parent.parent == kok / "TEST007" / "gercek"
    for a in ("TEST007.json", "rapor.md", "gelisim_egrisi.svg", "yasam_egrisi.svg", "kaynak_zinciri.json", "ortam.json", "sure.json", "durum.json", "TAMAM.json", "karar_belgesi.md", "tablolar/birim_gunlugu.csv", "tablolar/birim_katkisi.csv", "tablolar/butce.csv", "kod/QHM_TEST007_CPU.py", "ozel/adaylar_1013_A_A_uzun.npz", "ozel/son_durum_HEPSI_1013_A_A_kalici.npz"):
        assert (d / a).is_file(), a
    for a in d.glob("*.svg"):
        xml.dom.minidom.parse(str(a))
    m = (d / "rapor.md").read_text("utf-8")
    assert all(x in m for x in q.SORULAR7) and "nan" not in re.findall(r"\w+", m.lower())
    z = json.loads((d / "kaynak_zinciri.json").read_text("utf-8"))
    assert z["once_sonra_ayni"] and {"ozel/durum_FIFO_1013_A_Z1_ani.npz", "ozel/adaylar_1013_B_Z1_bag.npz", "kod/QHM_TEST006_CPU.py"} <= set(z["TEST006"]["okunan"])
    B = r["sonuc"]["birimler"]
    assert len(B) == 22 and all(x["kabul"] for a in "AB" for x in B["1013_%s_A_kur" % a]["yeniden_kurma"].values()) and B["1013_A_A_uzun"]["devam"] == "kesintisiz"
    e = B["1013_A_A_kalici"]["kol"]["HEPSI"]["egri"]
    son = lambda i: [x for x in e if x["bolum"] == i][-1]
    ilk = lambda i: next(x for x in e if x["bolum"] == i)
    assert all(ilk(i)["tur"] == 0 and ilk(i)["N6"] == son(i - 1)["N6"] and ilk(i)["O6"] == son(i - 1)["O6"] for i in (1, 2, 3))      # geçişteki ilk ölçüm güncellemesizdir


def test_yeniden_kurulamazsa_hepsi_agirliktan(kok, tmp_path, monkeypatch):
    y = kopya(kok, tmp_path)
    k = q.kaynak_yolu7(y, "TEST006")
    a = "ozel/yasam_1013_B_Z1_bag.npz"
    z = q.npz_oku((k / a).read_bytes())
    z["G/eylem"] = z["G/eylem"].copy()
    z["G/eylem"][40, 0, 0] ^= 1                              # tek öğrencide tek karar farklı
    (k / a).write_bytes(q.npz_bayt(z))
    t = json.loads((k / "TAMAM.json").read_bytes())
    t["dosyalar"][a] = q.sha((k / a).read_bytes())
    (k / "TAMAM.json").write_bytes(q.guzel(t))
    monkeypatch.setattr(q, "KAYNAKLAR", {**q.KAYNAKLAR, "TEST006": (*q.KAYNAKLAR["TEST006"][:2], q.sha((k / "TAMAM.json").read_bytes()))})
    r = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    B = r["sonuc"]["birimler"]
    assert not B["1013_B_A_kur"]["yeniden_kurma"]["G"]["kabul"] and all(B["1013_%s_A_uzun" % d]["devam"] == "ağırlıktan" for d in "AB")
    assert "ağırlıktan devam" in (Path(r["dizin"]) / "rapor.md").read_text("utf-8")


def test_hukum_kurallari(bitmis):
    B0, adlar = bitmis[3]["sonuc"]["birimler"], q.asama_adlari()

    def koy(B, kume, k, f):
        for ad, b in B.items():
            if ad.split("_")[2] == kume:
                for a in b.get("olc", {}):
                    if a == k:
                        f(b["olc"][a])
    n6 = lambda v: lambda e: e["N"]["6"].update(dogru=[int(v * 10), 1000])
    o6 = lambda v: lambda e: e["O"].update({"6": [int(v * 10), 1000]})
    yas = lambda ad, v: lambda e: e[ad].update(ortalama_tur=v)

    def kur(**d):
        B = copy.deepcopy(B0)
        for ad, b in B.items():
            for a, e in b.get("olc", {}).items():
                n6(70)(e), o6(80)(e), yas("yasam_N", 100)(e), yas("yasam_O", 100)(e)
                e["t4"]["eski"] = [64, 64]
        return B
    H = lambda B: q.hukumler7(B, adlar)
    h = H(kur())
    assert h["yetisme"]["hukum"] == "OLUMLU" and h["koruma_O"]["hukum"] == h["koruma_N"]["hukum"] == "OLUMLU" and h["hedef"]["hukum"] == "OLUMSUZ" and h["budama"]["hukum"] == "SILME_YOK" and h["secim"]["hukum"] == "GOSTERILMEDI" and h["secici"]["hukum"] == "BELIRSIZ"
    B = kur()
    koy(B, "A", "G@4096", n6(67.9))
    assert H(B)["yetisme"]["hukum"] == "OLUMSUZ"
    B = kur()
    n6(60)(B["1013_A_A_uzun"]["olc"]["G@4096"])
    n6(80)(B["1013_B_A_uzun"]["olc"]["G@4096"])
    assert H(B)["yetisme"]["hukum"] == "BELIRSIZ"            # ortalama tutar ama aralık geniş: eşdeğer denmez
    B = kur()
    koy(B, "B", "HEPSI@O2", n6(66))
    assert H(B)["koruma_N"]["hukum"] == "BELIRSIZ" and H(B)["koruma_O"]["hukum"] == "OLUMLU"
    koy(B, "A", "HEPSI@O2", n6(66))
    assert H(B)["koruma_N"]["hukum"] == "OLUMSUZ" and any("N 6 ara, O'dan sonra -4.0" in x for x in H(B)["koruma_O"]["ihlaller"])
    B = kur()
    B["1013_A_A_kalici"]["olc"]["HEPSI@N1"]["t4"]["eski"] = [59, 64]
    assert H(B)["koruma_O"]["hukum"] == "BELIRSIZ"           # tek öğrencide 60'ın altı o kümeyi düşürür
    ac = {"tur": 160, "olay": "açıldı", "birim": [2, 3], "karar_ayni": True}
    B = kur()
    for z in "AB":
        B["1013_A_%s_sabit" % z]["kol"]["G|sabit"]["cevrimici"]["olay"] = [ac]
    assert H(B)["secici"]["hukum"] == "OLUMLU" and H(B)["gurultu"]["hukum"] == "BELIRSIZ"
    koy(B, "B", "Y@N1", n6(67))
    assert H(B)["secici"]["hukum"] == "BELIRSIZ"
    B = kur()
    for z in "AB":
        for d in "AB":
            c = B["1013_%s_%s_budama" % (d, z)]["kol"]["YB"]["cevrimici"]
            c["olay"], c["butce"]["birim_tur"] = [{"tur": 300, "olay": "çıkarıldı", "birim": [2], "geri_takinca_ayni": True}], B["1013_%s_%s_budama" % (d, z)]["kol"]["Y"]["cevrimici"]["butce"]["birim_tur"] * .8
    assert H(B)["budama"]["hukum"] == "OLUMLU"
    koy(B, "B", "YB@N2", n6(67))
    assert H(B)["budama"]["hukum"] == "BELIRSIZ"
    B["1013_A_A_budama"]["temiz_karar_ayni"]["Y@N1"] = False
    assert H(B)["budama"]["hukum"] == "GECERSIZ"
    B = kur()
    del B["1013_A_A_pay"]
    assert H(B)["yetisme"]["hukum"] == "BELIRSIZ" and not H(B)["gecerli"]


def test_bitmis_kosu_yeniden_baslamaz(bitmis, monkeypatch):
    kok, _, _, r = bitmis
    once = izler(kok)
    monkeypatch.setattr(q, "deneyi_yap7", lambda *a: pytest.fail("bitmiş koşu yeniden başladı"))
    s = q.ana(lambda m: "E", kok=kok, olcek=KUCUK)
    assert s["hazir"] and s["dizin"] == r["dizin"] and izler(kok) == once


@pytest.mark.parametrize("nerede", [1, 7])
def test_kesinti_ve_devam_ayni_sonuc(bitmis, tmp_path, monkeypatch, nerede):
    kok, _, _, r = bitmis
    y = kopya(kok, tmp_path)
    asil, say = q.birimleri_calistir7, [0]

    def kes(adlar, is_, bitti, isci):
        def b(a, d):
            bitti(a, d)
            say[0] += 1
            if say[0] == nerede:
                raise KeyboardInterrupt
        return asil(adlar, is_, b, isci)
    monkeypatch.setattr(q, "birimleri_calistir7", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert not list((y / "TEST007").rglob("TAMAM.json"))
    kos = []
    monkeypatch.setattr(q, "birimleri_calistir7", lambda adlar, *a: kos.append(list(adlar)) or asil(adlar, *a))
    s = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert len(kos[0]) == 22 - nerede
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
    monkeypatch.setattr(q, "yerel_kaynak7", lambda a, g: None)
    monkeypatch.chdir(tmp_path)
    assert q.ana(lambda m: "E") is None and q.ana(lambda m: "H", yerel=tmp_path / "y") is None and not (tmp_path / "y").exists()


def test_cift_oturum_engellenir(kok, tmp_path):
    y = kopya(kok, tmp_path)
    k = q.ortak.Kilit(y / "TEST007").al()
    try:
        assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST007").rglob("TEST007.json"))
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter_tek_hucre_ve_yasak_icerik():
    d = json.loads((BURASI / "QHM_TEST007_CPU.ipynb").read_text("utf-8"))
    k = [c for c in d["cells"] if c["cell_type"] == "code"]
    m = "".join(k[0]["source"])
    assert len(k) == 1 and k[0]["outputs"] == [] and k[0]["execution_count"] is None and d["metadata"].get("accelerator") is None
    e = {}
    exec(compile(m[:m.rindex("_y = pathlib")], "defter", "exec"), e)
    for a in q.DOSYALAR:
        assert e["_D"][a].encode() == (BURASI / a).read_bytes() and e["_OZET"][a] == q.sha(e["_D"][a].encode())
    kod = "".join(e["_D"][a] for a in ("QHM_TEST007_CPU.py", "QHM_TEST006_CPU.py", "QHM_TEST005_CPU.py", "qhm_ortak.py"))
    for y in ("github.com", "api.github", "import torch", "import transformers", "ghp_", "getpass", "huggingface"):
        assert y not in kod.lower()
    assert e["_D"]["QHM_TEST007_CPU.py"].count("sor(SORU)") == 1 and "allow_pickle=True" not in kod and m.rstrip().endswith("_r = qhm7.ana(input)")

def test_arsiv_golge_cakismasi():
    a = ogr("BASTAN").yasa(bolum(96))
    for i in range(2,6):
        a.bilgi.setdefault(i, {"tur":0})
    a.cikar(5,"test")
    a.cikar(4,"test")
    a._golge_ac(hata=1.,duzensizlik=3.)
    a.geri_al(4)
    if a.golge:
        a._ac(0)
    assert len(a.kimlik)==5 and a.golge is None
    a.geri_al(5)
    assert len(a.kimlik)==6 and len(a.arsiv)==0
    q.temiz_ag_denetle7(q.npz_bayt(a.ag()))
    a._golge_ac(hata=1.,duzensizlik=3.)
    a._ac(0)
    assert len(a.kimlik)==6 and not a.golge


def test_aktarim_secici(tmp_path):
    class K:
        def yenile(self): pass
    eski = tmp_path / "eski"
    yeni = tmp_path / "yeni"
    eski.mkdir()
    yeni.mkdir()
    k = q.ortak.Kosu4(eski,K())
    for n in ("1013_A_A_kur","1013_B_A_kur","1013_A_A_budama"):
        k.parca_yaz("birim_"+n,{n:b"123"})
    onay=q.sha(k.oku("durum.json"))
    (eski/"1013_B_A_kur").write_bytes(b"124")
    b=q.ortak.Kosu4(yeni,K())
    assert q.aktar7(b,eski,"yanlis")==[]
    assert q.aktar7(b,eski,onay)==["1013_A_A_kur"]
    assert b.parca_saglam("birim_1013_A_A_kur")
    assert not (yeni/"1013_A_A_budama").exists()
    assert q.aktar7(b,eski,onay)==[]
