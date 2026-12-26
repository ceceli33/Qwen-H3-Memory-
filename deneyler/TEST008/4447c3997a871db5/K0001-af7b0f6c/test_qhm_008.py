# -*- coding: utf-8 -*-
"""QHM TEST008 sınamaları. Özel ağ ve Drive gerekmez: rastgele yapay ağlar ve yapay arşiv kullanılır. Google Drive ve google.colab taklittir.
Çalıştırma: python -m pytest -q test_qhm_008.py"""
import copy, importlib.util, itertools, json, re, shutil, sys, types, xml.dom.minidom, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent
_s = importlib.util.spec_from_file_location("q8_sinama", BURASI / "QHM_TEST008_CPU.py")
q = importlib.util.module_from_spec(_s)
_s.loader.exec_module(q)
q6, q7, q5 = q.q6, q.q7, q.q5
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


KAYIT = yapay_kayit(1013)
G0 = {"ag_C": yapay_ag(1), "t1": KAYIT[0], "t2": KAYIT[1], "t4": KAYIT[2], "t5": KAYIT[3]}
ogr = lambda k="HEPSI", kume="T", c=None, g=G0: q.ogrenci8(g, 1013, "A", kume, k, c)
bolum = lambda i=0, n=128: {k: v[:n // 16] for k, v in q.bolum8(1013, "T", i).items()}


def ayni(a, b):
    a, b = (x.ag() if hasattr(x, "ag") else x for x in (a, b))
    return all(a[k].tobytes() == b[k].tobytes() for k in q.HEPSI)


# ───────── kaynak, akış, sızıntı ─────────
def test_gomulu_kod_ozetleri():
    o = {"QHM_TEST007_CPU.py": "2130000413b9", "QHM_TEST006_CPU.py": "b153b9136800", "QHM_TEST005_CPU.py": "97ee65ee6316", "qhm_ortak.py": "d5425362ad64"}
    assert all(q.sha((BURASI / a).read_bytes()).startswith(h) for a, h in o.items())
    assert q.KAYNAKLAR["TEST007"][:2] == ("f7ba2596fc417f30", "K0001-4e4e4bed") and q.OZET["TEST007.json"] == "b15479fcf59ac9541c53c5859c32e098d4d59ff6bcc609fe73c214d709c7a8bb" and q7.SURUM == "TEST007-REV2"


def test_akis_ve_panel_sizintisiz():
    d = q.akis_denetimi8(q.OLCEK8)
    assert all(d["denetim"].values()) and d["yeni_dizi"] == {"N6": 6144, "O6": 6144}
    u = q.uzunluklar("D2")
    assert len(u) == 4 and all(x % 16 == 0 for x in u) and tuple(u) != q.uzunluklar("T")
    c = q.gorunen_celiski(1013)
    assert c["ayirt_edilir"] and c["ortak_onek_payi"] == {"1": 1.0, "2": 1.0, "3": 0.0}


def test_yeni_panel_dogru_puanlanir():
    a, b = q.Olcer8(1013, "A", KUCUK, False), q.Olcer8(1013, "A", KUCUK)
    t = b.T[6]["yer"]
    assert not {x.tobytes() for x in a.D[t]} & {x.tobytes() for x in b.D[t]} and np.array_equal(a.D[b.T[4]["yer"]], b.D[b.T[4]["yer"]])
    X, Y, ara = q.ortak.isaretler(1013)
    d, v = b.D[t], b.T[6]["v"]
    assert np.array_equal((d[:, 0] == q.ortak.IHTIYAC_ISARETI[1]).astype(int), v[:, 0]) and np.array_equal((d[:, 3] == Y).astype(int), v[:, 3]) and np.array_equal((d[:, 10] == Y).astype(int), v[:, 4])


def test_kapali_onek_ogrenciye_girmez():
    a = ogr("OLGP")
    for i in range(3):
        a.yasa(bolum(i))
    O = q.Olcer8(1013, "A", q.OLCEK8)
    kapali = {tuple(z) for z in O.D.tolist()} | {tuple(z) for z in q6.genis6(O.Do).tolist()}
    S = np.concatenate([a.B.a["S"][:a.B.k].reshape(-1, q5.GENIS), a.Z.a["S"][:64].reshape(-1, q5.GENIS)])
    U = np.concatenate([a.B.a["U"][:a.B.k].ravel(), a.Z.a["U"][:64].ravel()])
    sol = [tuple(s[q5.GENIS - u:].tolist() + [-1] * (q6.GEN - u)) for s, u in zip(S, U)]
    assert a.mal["yazilan"] > 0 and not kapali & set(sol)


def test_gelecek_sonucu_onceki_karari_degistirmez():
    x, y = bolum(1, 256), bolum(1, 256)
    y["u"] = y["u"].copy()
    y["u"][8:] = 1 - y["u"][8:]
    a, b = ogr("OLGP").yasa(x), ogr("OLGP").yasa(y)
    f = lambda z: np.stack(z.kay["eylem"])
    assert np.array_equal(f(a)[:9], f(b)[:9]) and a.olcu[:8] == b.olcu[:8] and not np.array_equal(np.stack(a.kay["fark"])[8:], np.stack(b.kay["fark"])[8:])


# ───────── öğrenci ─────────
def test_hepsi_test007_ile_bayt_bayt_ayni():
    a = ogr("HEPSI", "A")
    S, Y, sira = q7.KUME7["A"]
    kay = {"eski": q5.eski_kayitlar(1013, 1, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 1}
    b = q7.Ogrenci7(G0["ag_C"], q7.KOL7["HEPSI"], 1013, "A", sira, yedek=q6.eski_yedek(1013, kay, G0["ag_C"], True))
    for i in (0, 1):
        x = {k: v[:16] for k, v in q7.bolum7(1013, sira, "donus", i).items()}
        a.yasa(x)
        b.yasa(x)
    assert ayni(a, b) and all(a.p[k].tobytes() == b.p[k].tobytes() for k in a.p) and all(np.array_equal(getattr(a.opt, m), getattr(b.opt, m)) for m in "mvn") and all(np.array_equal(np.stack(a.kay[k]), np.stack(b.kay[k])) for k in a.kay)
    assert all(np.array_equal(a.Z.a[k], b.Z.a[k]) for k in q6.ALAN) and np.array_equal(a.cevre.stok, b.cevre.stok)


def test_ilk_devre_butun_kollarda_ayni_ve_butce_esit():
    A = {k: ogr(k).yasa(bolum(0)) for k in q.TARAMA + q.AYIRMA}
    assert len({np.stack(a.kay["eylem"])[0].tobytes() for a in A.values()}) == 1
    assert len({(a.say["yeni_sunum"], a.say["eski_sunum"], a.say["guncelleme"], a.Z.k, a.B.kap) for a in A.values()}) == 1 and A["OLG"].Z.k == 96
    b = {k: q.ek_durum_bayt(a) for k, a in A.items()}
    assert all(z["eski_pay"] == b["HEPSI"]["eski_pay"] and z["gecici_banka"] == b["HEPSI"]["gecici_banka"] for z in b.values()) and b["OLG"]["olgunluk_sayaclari"] <= 600


def test_eski_gorev_kayitlari_degismez_ve_olumlu_secim():
    for k in ("RES", "OLG"):
        a = ogr(k)
        z = {x: v.copy() for x, v in a.Z.a.items()}
        a.yasa(bolum(1, 512))
        yeni = a.yazim > 0
        assert all(np.array_equal(z[x][64:], a.Z.a[x][64:]) for x in ("S", "m0", "bagli")) and yeni.any() and np.array_equal(z["S"][:64][~yeni], a.Z.a["S"][:64][~yeni]) and np.array_equal(z["m0"][:64][~yeni], a.Z.a["m0"][:64][~yeni])
        assert (a.Z.a["y"][:64][yeni] > 0).all() == (k == "OLG")


def test_hedef_olgunlasir_sonra_donar(monkeypatch):
    monkeypatch.setitem(q.AYAR8, "olgunluk", 64)
    a, iz = ogr("OLG"), []
    for r in range(24):
        a.yasa({k: v[r:r + 1] for k, v in bolum(1, 512).items()})
        iz.append((a.tur, a.yazim.copy(), a.Z.a["m0"][:64].copy()))
    donmus = olgun = 0
    for (t0, y0, m0), (t1, y1, m1) in zip(iz, iz[1:]):
        for j in np.flatnonzero((y0 == y1) & (y0 > 0)):
            if t1 - y1[j] > 64:
                assert np.array_equal(m0[j], m1[j])
                donmus += 1
            else:
                olgun += not np.array_equal(m0[j], m1[j])
    assert donmus > 20 and olgun > 20
    b = ogr("RES")
    b.yasa(bolum(1, 256))
    m, y = b.Z.a["m0"][:64].copy(), b.yazim.copy()
    b.yasa(bolum(2, 64))
    assert np.array_equal(m[b.yazim == y], b.Z.a["m0"][:64][b.yazim == y])                                     # kontrolde hedef bir defa yazılır


def test_yanlis_eslenmis_hedef_gercekten_kayik():
    a = ogr("TERS").yasa(bolum(1, 256))
    j = np.flatnonzero(a.tur - a.yazim <= 512)
    m = q6.ileri6(a.ag(), q6.Agac(a.Z.a["S"][j].reshape(-1, q5.GENIS), a.Z.a["U"][j].ravel()))[0].reshape(-1, 3)
    assert len(j) > 5 and np.array_equal(a.Z.a["m0"][j], np.roll(m, 1, 0)) and not np.allclose(a.Z.a["m0"][j], m)


def test_hiz_carpani_ve_sabit_yarim():
    a = ogr("OLGP").yasa(bolum(0))
    c = np.array(a.olcu)[:, 1]
    assert ((c >= .1) & (c <= 1)).all() and a.opt.hiz == ogr("OLG").opt.hiz
    b, d = ogr("YARIM"), ogr("HEPSI")
    w = {k: v.copy() for k, v in d.p.items()}
    x = {k: v[:1] for k, v in bolum(0).items()}
    b.B.kap = d.B.kap
    kes = []
    for o in (b, d):
        asil = o._adim
        o._adim = lambda *z, asil=asil, o=o: (asil(*z), kes.append({k: v.copy() for k, v in o.p.items()}) if len(kes) < 1 or o is d and len(kes) < 2 else None)
        o.yasa(x)
    assert np.allclose(kes[0]["Uh"] - w["Uh"], (kes[1]["Uh"] - w["Uh"]) / 2)                                  # ilk adım tam yarısı


def test_donmus_es_ve_sifir_gradyan():
    a = ogr("HEPSI").yasa(bolum(0))
    d = a.durum()
    b = q.yeniden_ac(G0, 1013, "A", "T", "DONUK", d)
    p, m = {k: v.copy() for k, v in b.p.items()}, b.opt.m.copy()
    b.yasa(bolum(1))
    assert ayni(a, b) and all(np.array_equal(p[k], b.p[k]) for k in p) and np.array_equal(m, b.opt.m) and b.mal["atlanan_adim"] == 128
    c = q.yeniden_ac(G0, 1013, "A", "T", "SIFIR", d).yasa(bolum(1))
    assert not ayni(a, c)                                    # sıfır gradyan dondurma değildir: moment ağı oynatır


def test_gradyan_ayristirmasi_toplami_verir_ve_ogrenmeyi_degistirmez():
    a, b = ogr("HEPSI"), ogr("HEPSI")
    b.gradyan = []
    a.yasa(bolum(0, 64))
    b.yasa(bolum(0, 64))
    g = np.array(b.gradyan)
    assert ayni(a, b) and len(g) == 64 and np.allclose(g[:, 2] ** 2, g[:, 0] ** 2 + g[:, 1] ** 2 + 2 * g[:, 3] * g[:, 0] * g[:, 1], rtol=2e-3)
    assert np.allclose(g[:, 4], np.minimum(1, 1 / g[:, 2]), rtol=1e-6)


@pytest.mark.parametrize("kol", ["HEPSI", "RES", "OLG", "OLGP", "TERS"])
def test_kesinti_ve_kesintisiz_ayni(kol):
    x = bolum(1, 320)
    a, b = ogr(kol).yasa(x), ogr(kol).yasa(x, dur=9)
    d = q.npz_oku(q.npz_bayt(b.durum()))
    b.yasa(x, dur=12)                                        # kayıttan sonra yaşamak kaydı bozmaz
    c = q.yeniden_ac({**G0}, 1013, "A", "T", kol, d).yasa(x)
    assert ayni(a, c) and a.olcu == c.olcu and a.say == c.say and a.gor == c.gor and np.array_equal(a.yazim, c.yazim) and all(np.array_equal(a.Z.a[k], c.Z.a[k]) for k in a.Z.a)


def test_banka_silme_yalniz_icerigi_siler():
    a = ogr("HEPSI").yasa(bolum(0))
    d = a.durum()
    b = q.yeniden_ac(G0, 1013, "A", "T", "HEPSI", d)
    b.B = q6.Banka(b.B.kap)
    assert ayni(a, b) and b.B.kap == 64 and b.c["sunum"] == 16 and np.array_equal(a.opt.m, b.opt.m) and np.array_equal(a.Z.a["m0"], b.Z.a["m0"]) and np.array_equal(a.cevre.stok, b.cevre.stok) and all(a.r[k].bit_generator.state == b.r[k].bit_generator.state for k in a.r)
    O = q.Olcer8(1013, "A", KUCUK)
    assert q.temiz_olc({"x": a.ag()}, O)[0] == q.temiz_olc({"x": b.ag()}, O)[0]                             # panel bankayı hiç görmez


def test_cevrimdisi_ayni_kararlarla_ayni_ag():
    x = bolum(1)
    a = ogr("HEPSI").yasa(x)
    b = ogr("HEPSI").yasa(x, kayit={k: np.stack(v) for k, v in a.kay.items()})
    assert ayni(a, b)


# ───────── TEST007 kapasite hatası (zorunlu regresyon) ─────────
def buyuk(golge=True):
    a = q7.Ogrenci7(G0["ag_C"], q7.KOL7["YB"] | {"ek_birim": 4}, 1013, "A", 4, yedek=q6.eski_yedek(1013, {"eski": q5.eski_kayitlar(1013, 1, *KAYIT[:3]), "t5": {k[2:]: v for k, v in KAYIT[3].items() if k.startswith("C_")}, "sira": 1}, G0["ag_C"], True))
    a.yasa({k: v[:6] for k, v in q7.bolum7(1013, 4, "donus", 1).items()})
    for i in range(2, 6):
        a.bilgi.setdefault(i, {"tur": 0, "neden": "baştan"})
    a.cikar(5, "sınama")
    q.yapi_denetle(a)
    a.cikar(4, "sınama")
    q.yapi_denetle(a)
    if golge:
        a._golge_ac(hata=1.0, duzensizlik=3.0)
    return a


def test_dort_etkin_iki_golge_bir_geri_donus():
    a = buyuk()
    q.yapi_denetle(a)
    K = {z["kimlik"]: z["K"].copy() for z in a.arsiv}
    a.geri_al(4)
    if a.golge:
        a._ac(8)
    assert a.p["c"].size == 5 and a.golge is None and a.kimlik == [0, 1, 2, 3, 4] and np.array_equal(a.p["K"][:, 4:5], K[4])
    q.yapi_denetle(a)
    a.geri_al(5)
    assert a.p["c"].size == 6 and not a.arsiv
    q.yapi_denetle(a)
    with pytest.raises(q.Durdur):
        a._ekle_birim([9], np.zeros((48, 1)), np.zeros(1), np.zeros((1, 48)), None, None)
    b = buyuk()                                              # denetleyici gevşetilmedi: 7 birimlik hâl hâlâ reddedilir
    b.p = q7.yola_ekle(b.p, np.zeros((48, 3)), np.zeros(3), np.zeros((3, 48)))
    with pytest.raises(q.Durdur):
        q.yapi_denetle(b)
    with pytest.raises(q.Durdur):
        q7.temiz_ag_denetle7(q.npz_bayt(b.p))


# ───────── karar sözleşmesi ─────────
def sahte(n1=70, o2=69, h1=70, h2=60, **k):
    """Bütün aşamaları verilen düzeyde dolu yapay sonuç."""
    y = lambda N, O=80, t=120, e=64: {"N": {"6": {"dogru": [int(N * 100), 10000]}}, "O": {"6": [int(O * 100), 10000]}, "t4": {"eski": [e, 64], "6": [100, 100]}, "yasam_N": {"ortalama_tur": t}, "yasam_O": {"ortalama_tur": 128}}
    B = {}
    for dal in q.asama_adlari8():
        for ad in dal:
            s = ad.split("_")[3]
            kol = {"tarama": q.TARAMA, "ayir": q.AYIRMA, "dogrulama": ("HEPSI", "RES", "OLG")}.get(s, ())
            o = {"D0": y(50)}
            for a in kol:
                x, z = (h1, h2) if a in ("HEPSI", "RES") else (n1, o2)
                o.update({a + "@N1": y(x), a + "@O2": y(z), a + "@N2": y(x)})
            B[ad] = {"olc": o, "temiz_karar_ayni": {"x": True}}
    return B, y


def test_hukum_sirasi():
    H = lambda B, s=None: q.hukum8(B, [a for z in q.asama_adlari8() for a in z], s or q.secim8(B))
    B, y = sahte()
    h = H(B)
    assert h["hukum"] == "DESTEKLENDI" and h["secilen"] == "OLG" and h["secim"]["taramada_gecen"] == ["OLG", "OLGP"]            # eşitlikte yalın aday
    A = lambda kume, kol, an, v, ag=None: [B[g + "_%s_%s" % (kume, "tarama" if kume == "T" else "dogrulama")]["olc"].update({kol + "@" + an: v}) for g in (ag or q.AGLAR)]
    A("T", "OLGP", "O2", y(70.5))
    assert q.secim8(B)["secilen"] == "OLGP"
    B, y = sahte()
    A("D1", "OLG", "O2", y(66.9))
    assert H(B)["hukum"] == "ADAY"
    B, y = sahte(n1=60, o2=59, h1=60, h2=57)
    assert H(B)["hukum"] == "OLUMSUZ"                        # az unutma, ama HEPSI'ye göre üstünlük yok
    B, y = sahte(n1=60, o2=60, h1=70, h2=55)
    assert H(B)["hukum"] == "OLUMSUZ" and not H(B)["T"]["OLG"]["kapi"]["N1_geri"]                             # zayıf N1'e göre küçük düşüş başarı sayılmaz
    B, y = sahte()
    A("D1", "OLG", "O2", y(59), ["%d_%s" % (q.TOHUMLAR[0], d) for d in "AB"])
    A("D1", "OLG", "O2", y(75), [g for g in q.AGLAR if not g.startswith(str(q.TOHUMLAR[0]))])
    assert H(B)["hukum"] == "BELIRSIZ" and H(B)["D1"]["OLG"]["gecti"]
    B, y = sahte()
    A("D2", "OLG", "O2", y(59))
    assert H(B)["hukum"] == "BELIRSIZ"
    for v in (y(69, e=59), y(69, O=70), y(69, t=100)):
        B, y = sahte()
        A("D1", "OLG", "O2", v)
        if v["O"]["6"][0] == 7000:                           # D0'a göre ölçülür: D0 80 düzeyinde
            for b in B.values():
                b["olc"]["D0"] = y(50, O=80)
        assert H(B)["hukum"] == "DURDUR"
    B, y = sahte()
    B["431_A_D2_dogrulama"]["temiz_karar_ayni"]["x"] = False
    assert H(B)["hukum"] == "GECERSIZ"
    B, y = sahte()
    s = q.secim8(B)
    del B["719_B_D1_dogrulama"]
    assert H(B, s)["hukum"] == "GECERSIZ" and H(B, s)["eksik"] == ["719_B_D1_dogrulama"]


def test_ertelemede_dogrulama_kuculmez():
    tam, az = q.asama_adlari8(), q.asama_adlari8(("ayir", "donus"))
    assert az[0] == tam[0] and az[2] == tam[2] and [a for a in tam[1] if not a.endswith(("ayir", "donus"))] == az[1] and sum(map(len, tam)) == 48


# ───────── yeniden kurma ─────────
@pytest.fixture(scope="module")
def tam007():
    """Tam ölçekte TEST007 HEPSI kolunun yapay ağla gerçek kaydı."""
    r = q7.asama_olc(G0, "1013_A_B_kalici", dict(q7.OLCEK7))
    return {"yasam007": q.npz_oku(r["ozel/yasam_1013_A_B_kalici.npz"]), "aday007": q.npz_oku(r["ozel/adaylar_1013_A_B_kalici.npz"]), "olc007": json.loads(r["birimler/1013_A_B_kalici.json"])["olc"]}


def test_yeniden_kurma_ve_uyusmazlikta_durma(tam007):
    c, oz = q.teshis8({**G0, **tam007}, "1013_A_B_teshis", q.OLCEK8)
    k = c["yeniden_kurma"]
    assert k["kabul"] and k["karar_ayni"] and k["N1_en_buyuk_fark"] <= 1e-12 and all(k["panel_ayni"].values()) and "kucuk_olcek" not in k
    assert c["agirlik"]["N1 <- N1 (kontrol)"] == c["agirlik"]["N1"] and c["bozulma"]["o_anda_yanlis"][0][0] == 0
    e = c["esleme"]["N6"]
    assert e["once"][0] - e["dogru_yanlis"][0] + e["yanlis_dogru"][0] == e["sonra"][0]
    assert int(json.loads(oz["durum_N1_1013_A_B_teshis"]["json"].tobytes())["tur"]) == 1280 and int(json.loads(oz["durum_O2_1013_A_B_teshis"]["json"].tobytes())["tur"]) == 2304
    y = {**tam007["yasam007"]}
    y["HEPSI/eylem"] = y["HEPSI/eylem"].copy()
    y["HEPSI/eylem"][100, 0, 0] ^= 1
    with pytest.raises(q.Durdur):
        q.teshis8({**G0, **tam007, "yasam007": y}, "1013_A_B_teshis", q.OLCEK8)
    with pytest.raises(q.Durdur):
        q.teshis8({**G0, **tam007, "aday007": {k: v + 1e-9 for k, v in tam007["aday007"].items()}}, "1013_A_B_teshis", q.OLCEK8)


# ───────── bütün akış, yapay arşivle ─────────
def muhurle(y, ad, F):
    k = q.kaynak_yolu8(y, ad)
    for a, b in F.items():
        (k / a).parent.mkdir(parents=True, exist_ok=True)
        (k / a).write_bytes(b)
    b = q.guzel({"dosyalar": {a: q.sha(v) for a, v in F.items()}})
    (k / "TAMAM.json").write_bytes(b)
    return q.sha(b)


@pytest.fixture(scope="module")
def kok(tmp_path_factory):
    """Tek kökenli yapay arşivler; TEST007 aşamaları TEST007'nin kendi koduyla küçük ölçekte gerçekten koşulur."""
    y, F, B = tmp_path_factory.mktemp("drive") / q.KOK_ADI, {k: {} for k in q.KAYNAKLAR}, {}
    eski = {(m, a): getattr(m, a) for m, a in ((q, "KAYNAKLAR"), (q, "OZET"), (q, "TOHUMLAR"), (q, "AGLAR"), (q7, "TOHUMLAR"))}
    q.TOHUMLAR = q7.TOHUMLAR = (1013,)
    q.AGLAR = ["1013_A", "1013_B"]
    t1, t2, t4, t5 = KAYIT
    for i, (d, S, Y) in enumerate(itertools.product("AB", (1, 2), (1, 2))):
        ad = "1013_%s_S%d_Y%d" % (d, S, Y)
        F["TEST002"].update({"ozel/eski_yasam_1013_%s.npz" % d: q.npz_bayt(t1), "ozel/yasam_1013_%s.npz" % d: q.npz_bayt(t2)})
        F["TEST004"]["ozel/yasam_kaydi_1013_%s_S%d.npz" % (d, S)] = q.npz_bayt(t4)
        F["TEST005"].update({"ozel/yasam_kaydi_%s.npz" % ad: q.npz_bayt(t5), "temiz_ag/%s_C.npz" % ad: q5.temiz_ag5(yapay_ag(i))})
    for a in q7.asama_adlari():
        t, d, kume, s = a.split("_")
        S, Y, _ = q7.KUME7[kume]
        if s in ("kalici", "pay"):
            r = q7.asama_olc({"ag_C": q.npz_oku(F["TEST005"]["temiz_ag/1013_%s_%s_%s_C.npz" % (d, S, Y)]), "t1": t1, "t2": t2, "t4": t4, "t5": t5}, a, {**q7.OLCEK7, **KUCUK})
            B[a] = json.loads(r["birimler/%s.json" % a])
            F["TEST007"].update({k: v for k, v in r.items() if s == "kalici" and k.startswith(("ozel/adaylar", "ozel/yasam"))})
        else:
            B[a] = {}
        F["TEST007"]["birimler/%s.json" % a] = q.guzel(B[a])
    ozet = {a: muhurle(y, a, F[a]) for a in ("TEST002", "TEST004", "TEST005")}
    for a in q.GOMULU:
        F["TEST007"]["kod/" + a] = (BURASI / a).read_bytes()
    F["TEST007"]["TEST007.json"] = q.guzel({"birimler": B})
    F["TEST007"]["kaynak_zinciri.json"] = q.guzel({a: {"deney": q.KAYNAKLAR[a][0], "kosu": q.KAYNAKLAR[a][1], "tamam_sha256": o} for a, o in ozet.items()})
    ozet["TEST007"] = muhurle(y, "TEST007", F["TEST007"])
    q.KAYNAKLAR = {a: (*v[:2], ozet[a]) for a, v in q.KAYNAKLAR.items()}
    q.OZET = {"TEST007.json": q.sha(F["TEST007"]["TEST007.json"])}
    yield y
    for (m, a), v in eski.items():
        setattr(m, a, v)


izler = lambda d: {str(x.relative_to(d)): q.sha(x.read_bytes()) for x in Path(d).rglob("*") if x.is_file()}
kaynaklar = lambda d: {k: v for k, v in izler(d).items() if not k.startswith("TEST008")}


def kopya(kok, tmp_path):
    y = tmp_path / q.KOK_ADI
    shutil.copytree(kok, y, ignore=shutil.ignore_patterns("TEST008"))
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
    assert d.parent.parent == kok / "TEST008" / "gercek"
    for a in ("TEST008.json", "rapor.md", "ogrenme_unutma.svg", "kaybin_kaynagi.svg", "kaynak_zinciri.json", "karar_sozlesmesi.md", "secim.json", "pilot.json", "test007_yeniden_hesap.csv", "TAMAM.json", "tablolar/eslestirilmis_kiyas.csv", "tablolar/ogrenme_unutma_egrisi.csv", "tablolar/karar_gecisleri.csv", "kod/QHM_TEST008_CPU.py", "ozel/durum_N1_1013_A_A_teshis.npz", "ozel/durum_O2_1013_A_A_teshis.npz", "ozel/son_durum_HEPSI_1013_A_T_tarama.npz"):
        assert (d / a).is_file(), a
    for a in d.glob("*.svg"):
        xml.dom.minidom.parse(str(a))
    m = (d / "rapor.md").read_text("utf-8")
    assert "## Karar:" in m and "nan" not in re.findall(r"\w+", m.lower()) and "En güçlü karşı açıklama" in m
    B = r["sonuc"]["birimler"]
    assert len(B) == 16 and all(b["teshisle_ayni"] and b["kayit_ayni"] for a, b in B.items() if a.endswith("neden"))
    s = json.loads((d / "secim.json").read_text())["secilen"]
    assert set(B["1013_A_D1_dogrulama"]["kol"]) == {"HEPSI", "RES", s}                                         # doğrulamaya yalnız bir aday geçer
    for k in ("HEPSI", s):
        e = B["1013_B_D2_dogrulama"]["kol"][k]["egri"]
        for a, b in zip(q.EVRE, q.EVRE[1:]):
            assert next(x for x in e if x["bolum"] == b)["N6"] == [x for x in e if x["bolum"] == a][-1]["N6"]     # geçişteki ilk ölçüm güncellemesizdir


def test_yanlis_veya_bozuk_kaynakta_durur(kok, tmp_path):
    y = kopya(kok, tmp_path)
    k = q.kaynak_yolu8(y, "TEST007")
    dur = lambda: q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST008").rglob("TAMAM.json"))
    f = k / "ozel/adaylar_1013_A_A_kalici.npz"
    b = f.read_bytes()
    f.write_bytes(b[:-1] + b"x")
    assert dur()
    f.write_bytes(b)
    t = (k / "TAMAM.json").read_bytes()
    (k / "TAMAM.json").write_bytes(t + b" ")
    assert dur()
    (k / "TAMAM.json").write_bytes(t)
    f = k / "kod/QHM_TEST007_CPU.py"
    f.write_bytes(f.read_bytes() + b"\n")                    # eski ya da başka kod
    assert dur()
    shutil.rmtree(y / "TEST004")
    assert dur()


def test_bitmis_kosu_yeniden_baslamaz(bitmis, monkeypatch):
    kok, _, _, r = bitmis
    once = izler(kok)
    monkeypatch.setattr(q, "deneyi_yap8", lambda *a: pytest.fail("bitmiş koşu yeniden başladı"))
    s = q.ana(lambda m: "E", kok=kok, olcek=KUCUK)
    assert s["hazir"] and s["dizin"] == r["dizin"] and izler(kok) == once


@pytest.mark.parametrize("nerede,bozuk", [(2, False), (13, True)])
def test_kesinti_bozuk_parca_ve_devam_ayni_sonuc(bitmis, tmp_path, monkeypatch, nerede, bozuk):
    kok, _, _, r = bitmis
    y = kopya(kok, tmp_path)
    asil, say = q.birimleri_calistir8, [0]

    def kes(adlar, is_, bitti, isci):
        def b(a, d):
            bitti(a, d)
            say[0] += 1
            if say[0] == nerede:
                raise KeyboardInterrupt
        return asil(adlar, is_, b, isci)
    monkeypatch.setattr(q, "birimleri_calistir8", kes)
    with pytest.raises(KeyboardInterrupt):
        q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert not list((y / "TEST008").rglob("TAMAM.json")) and not list((y / "TEST008").rglob("TEST008.json"))
    if bozuk:
        f = next(x for x in (y / "TEST008").rglob("birimler/*_teshis.json"))
        f.write_bytes(f.read_bytes()[:-5])
    kos = []
    monkeypatch.setattr(q, "birimleri_calistir8", lambda adlar, *a: kos.extend(adlar) or asil(adlar, *a))
    s = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert len(kos) == 16 - nerede + bozuk
    sade = lambda o: json.loads(re.sub(r'"(egitim_cpu_s|tepe_bellek_mb|sure_s|bitis|pilot_128_tur_s|kestirim_dk|ertelemesiz_dk)": [^,\n}]+', r'"\1": 0', q.guzel(o).decode()))
    assert sade(s["sonuc"]) == sade(r["sonuc"]) and s["dizin"].endswith(Path(r["dizin"]).name)


def test_yavas_makinede_ikincil_dal_ertelenir(kok, tmp_path, monkeypatch):
    y = kopya(kok, tmp_path)
    monkeypatch.setitem(q.PILOT_YUK, "ayir", 1e9)
    r = q.ana(lambda m: "E", kok=y, olcek=KUCUK)
    assert r["sonuc"]["pilot"]["ertelenen"] == ["ayir"] and not any(a.endswith("ayir") for a in r["sonuc"]["birimler"]) and "ertelendi" in (Path(r["dizin"]) / "rapor.md").read_text("utf-8")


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
    monkeypatch.setitem(q.KURAL8, "alan_mb", 10 ** 12)
    assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST008").rglob("*.json"))

    def red(y):
        raise q.Durdur("izin yok")
    monkeypatch.setattr(q.q5, "drive_bagla", red)
    monkeypatch.setattr(q, "yerel_kaynak8", lambda a, g: None)
    monkeypatch.chdir(tmp_path)
    assert q.ana(lambda m: "E") is None and q.ana(lambda m: "H", yerel=tmp_path / "y") is None and not (tmp_path / "y").exists()


def test_cift_oturum_engellenir(kok, tmp_path):
    y = kopya(kok, tmp_path)
    k = q.ortak.Kilit(y / "TEST008").al()
    try:
        assert q.ana(lambda m: "E", kok=y, olcek=KUCUK) is None and not list((y / "TEST008").rglob("TEST008.json"))
    finally:
        k.birak()


# ───────── defter ─────────
def test_defter_tek_hucre_kaynak_ozdesligi_ve_yasak_icerik():
    d = json.loads((BURASI / "QHM_TEST008_CPU.ipynb").read_text("utf-8"))
    k = [c for c in d["cells"] if c["cell_type"] == "code"]
    m = "".join(k[0]["source"])
    assert len(k) == 1 and k[0]["outputs"] == [] and k[0]["execution_count"] is None and d["metadata"].get("accelerator") is None
    e = {}
    exec(compile(m[:m.rindex("_y = pathlib")], "defter", "exec"), e)
    for a in q.DOSYALAR:
        assert e["_D"][a].encode() == (BURASI / a).read_bytes() and e["_OZET"][a] == q.sha(e["_D"][a].encode())
    kod = "".join(e["_D"][a] for a in q.DOSYALAR if a.endswith(".py") and not a.startswith("test_"))
    for y in ("github.com", "api.github", "import torch", "import transformers", "ghp_", "getpass", "huggingface", "allow_pickle=true"):
        assert y not in kod.lower()
    assert e["_D"]["QHM_TEST008_CPU.py"].count("sor(SORU)") == 1 and m.rstrip().endswith("_r = qhm8.ana(input)")
