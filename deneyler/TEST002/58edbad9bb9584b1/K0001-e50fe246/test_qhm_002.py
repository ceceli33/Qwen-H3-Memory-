# -*- coding: utf-8 -*-
"""TEST002 kabul testleri. Uzak hizmete yazmaz. Drive, GitHub ve Qwen burada sahtedir.
Buradaki hiçbir sayı gerçek TEST002 sonucu değildir."""
import importlib.util, inspect, itertools, json, re, subprocess, sys
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent


def yukle():
    s = importlib.util.spec_from_file_location("qhm_test002", BURASI / "QHM_TEST002_T4.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


q = yukle()
t1 = q.t1
KISA = dict(deneme_sayisi=8, deneme_adim=1, pekistirme_adim=4, olcum_adim=[0, 1, 2, 3, 4], yeniden_ornekleme=200)


@pytest.fixture
def m():
    x = yukle()
    x.AYAR.update(KISA)
    return x


@pytest.fixture(scope="module")
def ebeveyn():
    return {d: q.ebeveyn_uret(9001, d) for d in "AB"}


@pytest.fixture(scope="module")
def yasam(ebeveyn):
    p, y, _ = q.ebeveyn_denetle(*ebeveyn["A"], 9001, "A")
    p0 = q.genislet(p, 9001)
    eski, q.AYAR["deneme_sayisi"] = q.AYAR["deneme_sayisi"], 16
    try:
        p1, Y, sira = q.yasa2(p0, 9001, "A")
    finally:
        q.AYAR["deneme_sayisi"] = eski
    return p0, p1, Y, sira, q.eski_banka(y, 9001)


# ───────── Paneller ve kısa yollar ─────────
@pytest.mark.parametrize("t", (431, 719, 1013, 9001))
def test_panel_boyut_ayrilik_ve_varyant(t):
    pn = q.panel2(t)
    assert {k: len(v) for k, v in pn.items()} == {"egitim": 40, "yeni": 24, "uzun": 64, "yasam": 128, "eski_kilitli": 16}
    assert [len(q.grup_dizileri(t, pn[k])["dizi"]) for k in ("egitim", "yeni", "uzun")] == [320, 192, 512]
    for a, b in itertools.combinations(pn, 2):
        assert not set(pn[a]) & set(pn[b])
    assert all(len(set(v)) == len(v) for v in pn.values())
    X, Y, ara = q.isaretler(t)
    eski = {tuple(x[1:4]) for x in t1.panel(t)[0]["sinama"].tolist()}
    assert eski == {tuple(ara[list(g)].tolist()) for g in pn["eski_kilitli"]}
    for b in range(8):
        assert sorted(len(g) for g in pn["egitim"][5 * b:5 * b + 5]) == [2, 3, 3, 3, 3]
    d = q.grup_dizileri(t, pn["uzun"])
    for g in range(64):
        i = d["grup"] == g
        assert i.sum() == 8 and len(set(d["uzunluk"][i])) == 1 and len({tuple(x[2:u - 1]) for x, u in zip(d["dizi"][i], d["uzunluk"][i])}) == 1
    assert set(d["dizi"][:, 0]) == {6, 7} and not np.isin(d["dizi"][:, 1:], (6, 7)).any()


@pytest.mark.parametrize("ad", ("egitim", "yeni", "uzun"))
def test_hicbir_kisa_yol_yetmez(ad):
    d = q.grup_dizileri(431, q.panel2(431)[ad])
    v, u = d["varyant"], d["uzunluk"]
    for w in "AB":
        k = q.dogru_kapi2(v, w)
        for sut in ((0,), (1,), (2,), (0, 1), (0, 2), (1, 2)):               # ihtiyaç, ilk, son ve ikilileri + uzunluk
            anahtar = [tuple(a) + (b,) for a, b in zip(v[:, sut].tolist(), u.tolist())]
            for s in set(anahtar):
                assert k[[x == s for x in anahtar]].mean() == .5
        eski = v[:, 1] ^ v[:, 2]                                             # eski kural en çok %50
        assert ((eski if w == "A" else 1 - eski) == k).mean() == .5
        assert (k.reshape(-1, 2, 4)[:, 0] == 1 - k.reshape(-1, 2, 4)[:, 1]).all()    # ihtiyaç çevrilince karar terslenir


def test_dunyalar_ve_ihtiyac_anlami():
    v = q.VARYANT
    assert (q.dogru_kapi2(v, "A") == 1 - q.dogru_kapi2(v, "B")).all()
    for w in "AB":
        k = q.dogru_kapi2(v, w)
        assert (q.verilen_kaynak(v, k, w) == v[:, 0]).all() and (q.verilen_kaynak(v, 1 - k, w) == 1 - v[:, 0]).all()
    ayni_su = v[(v[:, 0] == 0) & (v[:, 1] == v[:, 2])]
    assert (q.dogru_kapi2(ayni_su, "A") == 0).all()                          # A'da aynıysa kapı 0 su


# ───────── Fizik ─────────
def test_beden_fizigi():
    b = q.Beden()
    assert b.gec(0, 0) == [0, 0] and b.stok == [4, 4]
    assert b.gec(0, 1) == [-1, 1] and b.stok == [3, 5]
    b = q.Beden([2, 6])
    assert b.gec(0, 1) == [-1, 0] and b.stok == [1, 6] and b.canli           # üst sınır tüketimden sonra uygulanır
    assert q.Beden([3, 6]).gec(1, 1) == [0, 0]
    k = b.kopya()
    k.gec(0, 1)
    assert not k.canli and b.canli and b.stok == [1, 6]                      # dal gerçek yaşama sızmaz
    with pytest.raises(q.Durdur):
        k.gec(0, 0)


def test_ideal_rastgele_ters_politika_sirasi():
    v = q.yasam_paneli(9001)["varyant"]
    k = q.dogru_kapi2(v, "A")
    o = [q.yasamlar(e, v, "A") for e in (k, np.random.default_rng(0).integers(0, 2, len(k)), 1 - k)]
    g = [x["gecilen"].mean() for x in o]
    assert g[0] == 64 and o[0]["tamam"].all() and (o[0]["tukenen"] == -1).all() and o[0]["dusuk"].sum() == 0
    assert g[0] > g[1] > g[2] and o[2]["tamam"].mean() < .2 and set(o[2]["tukenen"][~o[2]["tamam"]]) == {0, 1}
    assert all((x["gecilen"][~x["tamam"]] == x["ilk_olum"][~x["tamam"]] - 1).all() for x in o)
    tekrar = q.yasamlar(1 - k, v, "A")
    assert all((tekrar[a] == o[2][a]).all() for a in tekrar)


# ───────── Ağ ─────────
def test_genisletme_eski_davranisi_birebir_korur(ebeveyn):
    p = q.ebeveyn_denetle(*ebeveyn["A"], 9001, "A")[0]
    g = q.genislet(p, 9001)
    assert np.array_equal(g["E"][:6], p["E"]) and np.array_equal(g["E"][6], -g["E"][7]) and np.linalg.norm(g["E"][6]) > 1
    assert all(np.array_equal(g[k], p[k]) for k in t1.TEMIZ_ANAHTAR if k != "E") and g["Vs"].shape == (48, 8)


def test_yanlis_dunya_ve_tohum_reddedilir(ebeveyn):
    with pytest.raises(q.Durdur):
        q.ebeveyn_denetle(*ebeveyn["A"], 9001, "B")
    with pytest.raises(q.Durdur):
        q.ebeveyn_denetle(*ebeveyn["A"], 9002, "A")


def test_turev_degisken_uzunluk_ve_yardimci_kayip(yasam):
    p = t1.kopya(yasam[0])
    pn = q.panel2(9001)
    d = q.grup_dizileri(9001, pn["egitim"][:2] + pn["uzun"][:1] + pn["uzun"][-1:])
    n = len(d["dizi"])
    a, R = np.arange(n) % 2, np.where(np.arange(n) % 3, 1., -1.)
    g = q.turev(p, d["dizi"], d["uzunluk"], a, R, .3)[1]
    for k in p:
        for i in (np.unravel_index(np.argmax(abs(g[k])), g[k].shape), (0,) * g[k].ndim):
            o, y = p[k][i], []
            for e in (1e-5, -1e-5):
                p[k][i] = o + e
                y.append(q.turev(p, d["dizi"], d["uzunluk"], a, R, .3)[0])
            p[k][i] = o
            assert abs((y[0] - y[1]) / 2e-5 - g[k][i]) < 1e-7, k


def test_dolgu_etkisiz_tekil_toplu_ayni(yasam):
    p, d = yasam[0], q.grup_dizileri(9001, q.panel2(9001)["egitim"][:1] + q.panel2(9001)["uzun"][-2:])
    f = q.marj(p, d["dizi"], d["uzunluk"])
    b = d["dizi"].copy()
    for i, u in enumerate(d["uzunluk"]):
        assert abs(q.marj(p, d["dizi"][i:i + 1, :u], d["uzunluk"][i:i + 1])[0] - f[i]) < 1e-12
        b[i, u:] = 3
    assert np.array_equal(q.marj(p, b, d["uzunluk"]), f)
    R = np.ones(len(f))
    g1, g2 = (q.turev(p, x, d["uzunluk"], np.zeros(len(f), int), R, .3) for x in (d["dizi"], b))
    assert g1[0] == g2[0] and all(np.array_equal(g1[1][k], g2[1][k]) for k in g1[1])


# ───────── Yaşam, fayda, bankalar ─────────
def test_yasam_sirasi_dal_ve_sonuc(yasam):
    _, _, y, sira, _ = yasam
    assert [x[0] for x in sira] == ["karar", "sonuc"] * 8
    g = y["gercek"].astype(bool)
    assert y["eylem"].shape == (8, 80) and g.sum() == 320 and (~g).sum() == 320
    assert (y["eylem"][g] == 1 - y["eylem"][~g]).all() and (y["stok"][g] == y["stok"][~g]).all()    # aynı karar öncesi durum
    assert (y["getiri"][g] == -y["getiri"][~g]).all() and sorted(y["durum_no"][g]) == list(range(320))
    dg, n = y["degisim"], q.grup_dizileri(9001, q.panel2(9001)["egitim"])["varyant"][y["durum_no"], 0]
    gereken = np.take_along_axis(dg, n[..., None], 2)[..., 0]
    assert ((gereken >= 0) == (y["getiri"] > 0)).all()
    stok, sonra = y["stok"][g], y["stok"][g] + dg[g]
    yeni_bolum = np.diff(y["bolum"][g]) > 0
    assert (stok[1:][~yeni_bolum] == sonra[:-1][~yeni_bolum]).all() and (stok[1:][yeni_bolum] == 4).all()
    assert (sonra[:-1][yeni_bolum].min(1) == 0).all() if yeni_bolum.any() else True


def test_olay_metni_gercek_stok_degisimine_sadik(yasam):
    _, _, y, _, _ = yasam
    soz, n = t1.olay_sozlugu(), q.grup_dizileri(9001, q.panel2(9001)["egitim"])["varyant"][y["durum_no"], 0]
    for met, dg, ih in zip(y["metin"].ravel(), y["degisim"].reshape(-1, 2), n.ravel()):
        c = soz[met]
        assert ("su" in c.split()) == (ih == 0) and ("tahıl" in c) == (ih == 1) and "odun" not in c and "ışık" not in c
        assert (met // 16) == (1 if dg[ih] < 0 else 2)
    assert len(set(y["metin"].ravel())) == 16
    for k in range(4):                                                       # yazım kalıbı sonucu ele vermez
        assert abs((y["getiri"][(y["metin"] % 16) // 4 == k] > 0).mean() - .5) < .15


def test_gozlem_ve_tepki_karar_hattina_girmez(yasam):
    yasak = {"t8", "qwen8", "tepki", "metin", "stok", "dunya", "varyant", "dogru"}
    for f in (q.ileri, q.marj, q.turev, q.pekistir2, q.temiz_kos2, q.genislet, t1.ag_adim):
        assert not yasak & set(inspect.signature(f).parameters), f.__name__
    assert not {"t8", "qwen8", "tepki"} & set(inspect.signature(q.yasa2).parameters)
    p0, p1, y, _, eski = yasam
    a = t1.sahte_sekiz_deger()
    b1, b2 = q.banka2(y, "Q_TEPKI", 9001, a), q.banka2(y, "Q_TEPKI", 9001, a[::-1])
    assert b1["no"].tolist() != b2["no"].tolist()                            # tepki yalnız seçimi değiştirir
    eski_adim, q.AYAR["pekistirme_adim"] = q.AYAR["pekistirme_adim"], 5
    try:
        r = [t1.ag_ozeti(q.pekistir2(p1, q.al(b, slice(None)), eski, 9001, True)) for b in (b1, b1, b2)]
        z = {**b1, "metin": b1["metin"] * 0}
        assert t1.ag_ozeti(q.pekistir2(p1, z, eski, 9001, True)) == r[0]
    finally:
        q.AYAR["pekistirme_adim"] = eski_adim
    assert r[0] == r[1] != r[2]


def test_banka_esit_kapasite_gecikme_ve_ilk_blok(yasam):
    _, _, y, _, _ = yasam
    a = t1.sahte_sekiz_deger()
    B = {k: q.banka2(y, k, 9001, a) for k in q.KOLLAR}
    assert all(len(B[k]["no"]) == len(set(B[k]["no"])) == 56 for k in q.KOLLAR if k != "TAM_KAYIT") and len(B["TAM_KAYIT"]["no"]) == 640
    assert B["KORUMASIZ"]["no"].tolist() == B["YENI_AG"]["no"].tolist()
    assert len({tuple(B[k]["no"][:7]) for k in q.KOLLAR if k != "TAM_KAYIT"}) == 1
    for b in range(7):
        z = {**y, "fayda": y["fayda"].copy()}
        z["fayda"][b:] = z["fayda"][b:][:, ::-1] * 50
        assert q.banka2(z, "Q_TEPKI", 9001, a)["no"][:7 * (b + 1)].tolist() == B["Q_TEPKI"]["no"][:7 * (b + 1)].tolist()
    for b in range(8):
        s = q.yanlis_esleme2(9001, b, 80)
        assert sorted(s) == list(range(80)) and (s != np.arange(80)).all()


def test_fayda_kopyada_ve_bloklar_ayrik(yasam):
    p0, _, y, _, _ = yasam
    o = t1.ag_ozeti(p0)
    e = lambda b: {k: y[k][b] for k in q.OLAY_ALAN}
    eski, q.AYAR["deneme_sayisi"] = q.AYAR["deneme_sayisi"], 8
    try:
        u = q.fayda2(p0, e(0), e(1), np.random.default_rng(0))
    finally:
        q.AYAR["deneme_sayisi"] = eski
    assert t1.ag_ozeti(p0) == o and u.shape == (80,)
    ara = [{tuple(x[2:n - 1]) for x, n in zip(y["dizi"][b], y["uzunluk"][b])} for b in range(8)]
    assert all(not a & b for a, b in itertools.combinations(ara, 2))


def test_eski_banka_yalniz_egitim_yasami(yasam):
    eski = yasam[4]
    dz = t1.panel(9001)[0]
    s = {tuple(x) for x in dz["egitim"].tolist()}
    assert len(eski["eylem"]) == 32 and (eski["getiri"] != 0).all() and all(tuple(x[:5]) in s for x in eski["dizi"].tolist())
    assert not {tuple(x) for x in dz["sinama"].tolist()} & {tuple(x[:5]) for x in eski["dizi"].tolist()}


def test_koruma_payi_partide(yasam, monkeypatch):
    _, p1, y, _, eski = yasam
    b, gor = q.al(q.banka2(y, "YENI_AG", 9001, None), slice(None)), []
    asil = q.turev
    monkeypatch.setattr(q, "turev", lambda p, **k: (gor.append(k), asil(p, **k))[1])
    monkeypatch.setitem(q.AYAR, "pekistirme_adim", 3)
    q.pekistir2(p1, b, eski, 9001, True)
    q.pekistir2(p1, b, eski, 9001, False)
    for i, k in enumerate(gor):
        eskiler = (k["dizi"][:, 0] < 6).sum()
        assert len(k["eylem"]) == 16 and eskiler == (4 if i < 3 else 0)
    assert all(np.array_equal(gor[i]["dizi"][:12], gor[i + 3]["dizi"][:12]) for i in range(3))   # aynı takvim


# ───────── Ölçümler ve temiz okuyucu ─────────
def test_kol_olcumu_butun_zincir(yasam, ebeveyn):
    p0, p1, y, _, eski = yasam
    o, s, temiz, _ = q.kol_olc2(9001, "A", "Q_TEPKI", p0, p1, y, eski, t1.sahte_sekiz_deger())
    assert o["temiz_eslesme"] and o["geri_alma"] and o["aracilik"] and o["sifir_ilk"] == o["sifir_hep"] == .5
    assert o["takas"]["ese_uyan"] == 1.0 and o["uzun_T2"] == o["uzun_T3"] and o["egri"]["adim"] == [0, 25, 75, 150, 300]
    k = o["egri"]["kayip"]
    assert abs(o["alan"] - sum((k[i] + k[i + 1]) / 2 * (b - a) for i, (a, b) in enumerate(((0, 25), (25, 75), (75, 150), (150, 300)))) / 300) < 1e-5
    q.temiz_denetle2(temiz)


def test_donuk_kontroller_govdeyi_degistirmez(yasam):
    _, p1, y, _, eski = yasam
    q.AYAR["pekistirme_adim"], a = 3, q.AYAR["pekistirme_adim"]
    try:
        r = q.pekistir2(p1, q.al(q.banka2(y, "YENI_AG", 9001, None), slice(None)), eski, 9001, True, t1.BAS_ANAHTAR)
    finally:
        q.AYAR["pekistirme_adim"] = a
    assert sorted(k for k in p1 if not np.array_equal(p1[k], r[k])) == ["Va", "ba"]


def test_cift_orani_eksenleri():
    d = np.ones(8, bool)
    assert q.cift_oran(d, 0) == q.cift_oran(d, 1) == 1
    d = q.VARYANT[:, 0] == 0
    assert q.cift_oran(d, 0) == 0 and q.cift_oran(d, 1) == .5


def test_sonda_karara_baglanmaz(yasam):
    p = yasam[0]
    o = t1.ag_ozeti(p)
    pn = q.paneller(9001)
    assert len(q.ihtiyac_sondasi(p, pn["egitim"], pn["uzun"])) == q.EN_UZUN and t1.ag_ozeti(p) == o


def test_temiz_paket_ve_okuyucu(yasam):
    p = {k: yasam[0][k] for k in t1.TEMIZ_ANAHTAR}
    for ek in ({"Vs": np.zeros((48, 8))}, {"dogru": np.zeros(3)}, {"h3": np.zeros(1536)}, {"banka": np.zeros(3)}):
        with pytest.raises(q.Durdur):
            q.temiz_denetle2(q.npz_bayt({**p, **ek}))
    for g in ({"isaretler": [[6, 1, 2]], "dunya": "A"}, {"isaretler": [[6, 9, 2]]}, {"isaretler": [[1] * 10]}):
        with pytest.raises(q.Durdur):
            q.temiz_denetle2(q.npz_bayt(p), json.dumps(g).encode())
    assert "dogru" not in q.TEMIZ_KOD2 and "random" not in q.TEMIZ_KOD2


# ───────── İstatistik ve hükümler ─────────
def test_esli_aralik():
    r = np.random.default_rng(0)
    x = r.normal(1, .1, (3, 64))
    s = q.esli(x, "a", np.repeat([4, 6], 32))
    assert s["aralik95"][0] > .9 and s["aralik975"][0] <= s["aralik95"][0] and len(s["koken_disarida"]) == 3 and s == q.esli(x, "a", np.repeat([4, 6], 32))
    assert q.esli(np.zeros((3, 32)), "b")["aralik95"] == [0, 0]
    genis = q.esli(np.array([[1.] * 32, [0.] * 32, [-1.] * 32]), "c")["aralik95"]
    assert genis[0] == -1 and genis[1] == 1                                  # köken belirsizliği birimlerin altında kaybolmaz


def kv(ortak=.9, cift=.9, sifir=.5, eski=64, temiz=True):
    d = {"uzun_T3": .95, "ihtiyac_cift": cift, "sifir_ilk": sifir, "eski_T0": 64, "eski_T3": eski, "temiz_eslesme": temiz, "geri_alma": True}
    return {str(t): {"uzun_ortak_T3": ortak if not isinstance(ortak, tuple) else ortak[t - 1], "A": d, "B": d} for t in (1, 2, 3)}


def test_hukum_oruntu_ve_eski():
    h = lambda **k: q.hukum_oruntu(kv(**k), (1, 2, 3))["hukum"]
    assert h(ortak=.75, cift=.70, sifir=.80) == "OLUMLU"
    assert h(ortak=(.9, .74, .9)) == "BELIRSIZ" and h(ortak=.74) == h(cift=.69) == h(sifir=.81) == h(temiz=False) == "ESIK_ALTI"
    assert q.hukum_eski(kv(eski=60), (1, 2, 3))["hukum"] == "KORUNDU" and q.hukum_eski(kv(eski=59), (1, 2, 3))["hukum"] == "KAYIP_VAR"


def test_hukum_yasam_ve_qwen():
    e = lambda o, a, b: {"ortalama": o, "aralik95": [a, 1], "aralik975": [b, 1], "koken": [o] * 3}
    assert q.hukum_yasam(e(1, .1, .1)) == "KATKI_VAR" and q.hukum_yasam(e(1, 0, 0)) == q.hukum_yasam({**e(1, .1, .1), "koken": [1, 1, -.1]}) == "BELIRSIZ"
    K = {k: kv() for k in q.KOLLAR}
    f = lambda kar, bas, kim, eski="KORUNDU": q.hukum_qwen({"alan_farki": {"Q_KARISIK": kar, "BASIT_SONUC": bas, "KIMLIK": kim}}, K, (1, 2, 3), eski)["hukum"]
    iyi, kotu = e(.1, .01, .01), e(.1, .01, -.01)
    assert f(iyi, iyi, iyi) == "EK_YARAR_ICIN_PILOT_DESTEGI" and f(iyi, iyi, kotu) == f(iyi, iyi, iyi, "KAYIP_VAR") == "YALNIZ_DOGRU_ESLEME"
    assert f(e(.1, -.01, -.02), iyi, iyi) == "BELIRSIZ"
    K = {k: kv(ortak=.99) for k in q.KOLLAR}
    assert q.hukum_qwen({"alan_farki": {k: iyi for k in ("Q_KARISIK", "BASIT_SONUC", "KIMLIK")}}, K, (1, 2, 3), "KORUNDU")["tavan_kokenleri"] == ["1", "2", "3"]


# ───────── Kaynak arşivi (sahte Drive klasörü) ─────────
def sahte_cikarim(metinler):
    r = np.random.default_rng(0)
    d = {"h3": r.normal(size=(48, 1536)), "kv": r.normal(size=(48, 2048))}
    return d, {"model": t1.MODEL, "revizyon": t1.REVIZYON, "doku": "float16", "parametre_sayisi": 1, "gpu": "SAHTE", "denetim": {"a": True},
               "parametre_sha256_once": q.T1_MODEL_SHA, "parametre_sha256_sonra": q.T1_MODEL_SHA}


@pytest.fixture
def arsivli(m, tmp_path, monkeypatch, ebeveyn):
    """Prova kökeniyle kurulmuş sahte TEST001 arşivi. Gerçek arşiv veya kilitli köken değildir."""
    kok = tmp_path / "Drive" / m.KOK_ADI
    d = kok / "TEST001" / "gercek" / m.T1_DENEY / m.T1_KOSU
    oz, model = sahte_cikarim(None)
    f = {"kod/QHM_TEST001_T4.py": (BURASI / "QHM_TEST001_T4.py").read_bytes(), "model.json": m.guzel({"model": model}),
         "ozel/olaylar.json": m.guzel(m.t1.olay_sozlugu()), "ozel/tepki.npz": m.npz_bayt({**oz, "t8": m.t1.sekiz_deger(oz["h3"], oz["kv"])})}
    for w in "AB":
        f["temiz_ag/9001_%s_TAM_KAYIT.npz" % w], f["ozel/yasam_9001_%s.npz" % w] = ebeveyn[w]
    for k, v in f.items():
        m.guvenli_yaz(d / k, v)
    t = m.guzel({"dosyalar": {k: m.sha(v) for k, v in f.items()}})
    m.guvenli_yaz(d / "TAMAM.json", t)
    monkeypatch.setattr(m, "T1_TAMAM_SHA", m.sha(t))
    monkeypatch.setattr(m, "T1_TEPKI_SHA", m.sha(f["ozel/tepki.npz"]))
    monkeypatch.setattr(m, "KILITLI_TOHUMLAR", (9001,))
    monkeypatch.setattr(m, "IZINLI_AD2", re.compile(m.IZINLI_AD2.pattern.replace("431", "9001")))
    monkeypatch.setattr(m.t1, "gpu_denetle", lambda: pytest.fail("Arşiv kipinde GPU arandı"))
    return m, dict(KIP="GERCEK_T4", proje_kok=kok, yer="DRIVE"), d


def goruntu(d):
    return {str(y.relative_to(d)): (y.read_bytes(), y.stat().st_mtime_ns) for y in sorted(d.rglob("*")) if y.is_file()}


def test_arsivden_devam_kaynagi_degistirmez(arsivli, capsys):
    m, k, d = arsivli
    once = goruntu(d.parents[2])
    r = m.ana(GITHUB_YAYIN="H", **k)
    s, z = r["sonuc"], Path(r["dizin"])
    assert goruntu(d.parents[2]) == once                                     # TEST001'e tek bayt veya kilit yazılmadı
    assert s["kaynak"] == {"tur": "ARSIV", "tepki": "ARSIV", "eski_karar": "128/128",
                           "yol": "TEST001 gerçek Qwen tablosu yeniden kullanıldı, bu koşuda model yüklenmedi"} and s["maliyet"]["qwen_s"] == 0
    assert z.parts[-4:-2] == ("TEST002", "gercek") and s["gecersizlik"] == [] and r["makbuz"]["durum"] == "KAPALI"
    for ad in ("yapilandirma.json", "karar_belgesi.md", "kaynak_zinciri.json", "durum.json", "durum.onceki.json", "oturum.json", "gunluk.txt",
               "model.json", "kod", "ozel", "kollar", "temiz_ag", "TEST002.json", "rapor.md", "SHA256SUMS.txt", "TAMAM.json"):
        assert (z / ad).exists(), ad
    c = capsys.readouterr().out
    assert "yeniden kullanıldı" in c and len(c.splitlines()) < 250


def test_bozuk_arsiv_ebeveyn_durdurur_tepki_karantinaya(arsivli):
    m, k, d = arsivli
    y = d / "ozel" / "tepki.npz"
    asil = y.read_bytes()
    y.write_bytes(asil[:-5] + b"xxxxx")
    with pytest.raises(m.Durdur):
        m.ana(TEPKI_KAYNAGI="ARSIV", GITHUB_YAYIN="H", **k)
    bozuk = y.read_bytes()
    r = m.ana(GITHUB_YAYIN="H", cikarim=sahte_cikarim, **k)
    z = Path(r["dizin"])
    assert r["sonuc"]["kaynak"]["tepki"] == "CIKARIM" and (z / "karantina" / "neden.json").exists() and y.read_bytes() == bozuk
    y.write_bytes(asil)
    e = d / "temiz_ag" / "9001_A_TAM_KAYIT.npz"
    a, b = e.read_bytes(), (d / "temiz_ag" / "9001_B_TAM_KAYIT.npz").read_bytes()
    e.write_bytes(b)                                                         # A yerine B konmuş
    with pytest.raises(m.Durdur, match="özet uyuşmuyor"):
        m.ana(GITHUB_YAYIN="H", **k)
    e.write_bytes(a)
    (d / "TAMAM.json").write_bytes(b"{}")
    with pytest.raises(m.Durdur, match="TAMAM"):
        m.ana(GITHUB_YAYIN="H", **k)


def test_arsiv_yoksa_sessiz_ag_konmaz(m, tmp_path):
    with pytest.raises(m.Durdur, match="bulunamadı"):
        m.ana("GERCEK_T4", GITHUB_YAYIN="H", proje_kok=tmp_path, yer="DRIVE")
    assert not list(tmp_path.rglob("K*"))
    with pytest.raises(m.Durdur, match="DRIVE = E"):
        m.ana("GERCEK_T4", GITHUB_YAYIN="H", proje_kok=tmp_path, yer="YEREL", TEPKI_KAYNAGI="ARSIV")


def test_tepki_tablosu_denetimi():
    oz, model = sahte_cikarim(None)
    t8 = t1.sekiz_deger(oz["h3"], oz["kv"])
    iyi, soz = q.npz_bayt({**oz, "t8": t8}), t1.olay_sozlugu()
    assert np.array_equal(q.tepki_denetle(iyi, soz, model)[0], t8)
    for b, s, mo in ((q.npz_bayt({**oz, "t8": t8 + 1e-6}), soz, model), (iyi, soz[1:] + soz[:1], model), (iyi, soz, {**model, "revizyon": "x"}),
                     (iyi, soz, None), (iyi, soz, {**model, "parametre_sha256_sonra": "x"}), (iyi, soz, {**model, "denetim": {"a": False}}),
                     (q.npz_bayt({"t8": t1.sahte_sekiz_deger()}), soz, model)):      # uydurma tablo gerçek kipte ret
        with pytest.raises(q.Durdur):
            q.tepki_denetle(b, s, mo)
    with pytest.raises(q.Durdur):
        t1.tepki_tablosu("Q_TEPKI", None)


def test_bagimsiz_kip_t4_yoksa_durur_varsa_yeniden_uretir(m, tmp_path, monkeypatch):
    monkeypatch.setattr(m, "KILITLI_TOHUMLAR", (9001,))
    monkeypatch.setattr(m.t1.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError()))
    with pytest.raises(m.Durdur, match="T4"):
        m.ana("GERCEK_T4", GITHUB_YAYIN="H", proje_kok=tmp_path)
    assert not list(tmp_path.rglob("K*"))
    monkeypatch.undo()
    monkeypatch.setattr(m, "KILITLI_TOHUMLAR", (9001,))
    s = m.ana("GERCEK_T4", GITHUB_YAYIN="H", proje_kok=tmp_path, cikarim=sahte_cikarim)["sonuc"]
    assert s["kaynak"]["tur"] == "BAGIMSIZ" and s["kaynak"]["eski_karar"] == "128/128"


# ───────── Kesinti, kilit, yeniden açma ─────────
def test_kesinti_devam_bozuk_ve_bitmis(m, tmp_path, monkeypatch, capsys):
    asil, say = m.kol_olc2, []

    def kes(*a):
        say.append(a[:3])
        if len(say) == 6:
            raise KeyboardInterrupt
        return asil(*a)
    monkeypatch.setattr(m, "kol_olc2", kes)
    k = dict(KIP="PROVA_CPU", GITHUB_YAYIN="H", proje_kok=tmp_path, tohumlar=(9001,))
    with pytest.raises(KeyboardInterrupt):
        m.ana(**k)
    d = next(tmp_path.glob("TEST002/prova/*/K*"))
    assert not (d / "TAMAM.json").exists() and not (tmp_path / "TEST002" / "kilit.json").exists()
    b = d / "kollar" / "9001_YENI_AG.json"
    b.write_bytes(b.read_bytes()[:-7])
    say[:] = [0] * 6
    monkeypatch.setattr(m, "yasa2", lambda *a: pytest.fail("Tamam yaşam yeniden koştu"))
    r = m.ana(**k)
    assert Path(r["dizin"]) == d and len(say) - 6 == 12 and list(d.glob("kollar/*.bozuk-*"))     # bozulan 1 + eksik 5 kol, ikişer dünya
    monkeypatch.setattr(m, "deneyi_yap2", lambda *a: pytest.fail("Bitmiş koşu tekrarlandı"))
    rapor = (d / "rapor.md").read_bytes()
    (d / "rapor.md").unlink()
    m.ana(**k)
    assert (d / "rapor.md").read_bytes() == rapor and "eğitim tekrarlanmadı" in capsys.readouterr().out
    (d / "TEST002.json").write_text("{}")
    with pytest.raises(m.Durdur, match="bozuk"):
        m.ana(**k)


def test_kilit_iki_yazici(m, tmp_path):
    a = m.Kilit(tmp_path / "TEST002").al()
    with pytest.raises(m.Durdur, match="başka bir oturum"):
        m.ana("PROVA_CPU", GITHUB_YAYIN="H", proje_kok=tmp_path)
    a.birak()


def test_farkli_ortam_karismaz(m, tmp_path):
    kl = m.Kilit(tmp_path).al()
    k = m.Kosu2(tmp_path / "K0001-00000000", kl)
    k.parca_yaz("baslangic", {"ortam.json": m.guzel({"numpy": "0.0"})})
    with pytest.raises(m.Durdur, match="farklı bir ortam"):
        m.deneyi_yap2(k, "PROVA_CPU", (9001,), "0" * 16, {"tur": "PROVA", "tepki": "SAHTE", "arsiv": None, "sorun": None})
    kl.birak()


def test_kimlik_ve_kilitli_kokenler(m, tmp_path):
    K = {"tur": "BAGIMSIZ", "tepki": "CIKARIM", "arsiv": None}
    a = m.deney_kimligi2("GERCEK_T4", (9001,), K)
    assert a == m.deney_kimligi2("GERCEK_T4", (9001,), K) and set(inspect.signature(m.deney_kimligi2).parameters) == {"kip", "tohumlar", "K"}
    assert len({a, m.deney_kimligi2("PROVA_CPU", (9001,), K), m.deney_kimligi2("GERCEK_T4", (9001,), {**K, "tepki": "ARSIV"}), m.deney_kimligi2("GERCEK_T4", (9002,), K)}) == 4
    for x in (dict(KIP="PROVA_CPU", tohumlar=(431,)), dict(KIP="GERCEK_T4", tohumlar=(9001,)), dict(KIP="PROVA_CPU", SADECE_GITHUB="E"), dict(DRIVE="X")):
        with pytest.raises(m.Durdur):
            m.ana(proje_kok=tmp_path, **x)


def test_drive_baglanmazsa_yerele_gecmez(m):
    with pytest.raises(m.Durdur, match="sessizce geçilmedi"):
        m.kok_sec2("E")


# ───────── GitHub (bellekte sahte servis) ─────────
class SahteGitHub:
    def __init__(self, m, dosyalar=None, bos=False, ad=None):
        self.m, self.b, self.t, self.c, self.uc_, self.yaz = m, {}, {}, {}, None, []
        self.ad, self.araya, self.kaybet = ad or m.t1.DEPO_AD, None, None
        if not bos:
            self.uc_ = self.commit({k: self.blob(v) for k, v in (dosyalar or {}).items()}, None)

    def blob(self, v):
        i = self.m.t1.git_kimligi(v); self.b[i] = v; return i

    def commit(self, agac, ata):
        a = self.m.sha(json.dumps(agac, sort_keys=True).encode())[:40]; self.t[a] = dict(agac)
        i = self.m.sha((a + str(ata) + str(len(self.c))).encode())[:40]; self.c[i] = (a, ata); return i

    def agac(self):
        return self.t[self.c[self.uc_][0]]

    def __call__(self, yon, adres, g):
        import base64 as b64
        assert adres.startswith(self.m.t1.API)
        y = adres[len(self.m.t1.API):]
        if yon != "GET":
            self.yaz.append(y)
        if y == "": return 200, {"full_name": self.ad, "private": False, "default_branch": "main", "size": 0 if self.uc_ is None else 1}
        if y == "/git/ref/heads/main": return (409, {}) if self.uc_ is None else (200, {"object": {"sha": self.uc_}})
        if y == "/contents/README.md": self.uc_ = self.commit({"README.md": self.blob(b64.b64decode(g["content"]))}, None); return 201, {}
        if y.startswith("/git/trees/"): return 200, {"truncated": False, "tree": [{"path": k, "sha": v, "type": "blob"} for k, v in self.t[self.c[y[11:].split("?")[0]][0]].items()]}
        if yon == "GET" and y.startswith("/git/blobs/"): return 200, {"content": b64.encodebytes(self.b[y[11:]]).decode()}
        if yon == "GET" and y.startswith("/git/commits/"): return 200, {"tree": {"sha": self.c[y[13:]][0]}}
        if y == "/git/blobs": return 201, {"sha": self.blob(b64.b64decode(g["content"]))}
        if y == "/git/trees":
            a = {**self.t[g["base_tree"]], **{x["path"]: x["sha"] for x in g["tree"]}}
            i = self.m.sha(json.dumps(a, sort_keys=True).encode())[:40]; self.t[i] = a; return 201, {"sha": i}
        if y == "/git/commits":
            assert g["message"].startswith("TEST002")
            i = self.commit(self.t[g["tree"]], g["parents"][0])
            if self.araya: self.araya()
            return 201, {"sha": i}
        if yon == "PATCH":
            assert g["force"] is False
            if self.c[g["sha"]][1] != self.uc_: return 422, {}
            self.uc_ = g["sha"]
            if self.kaybet: self.kaybet = None; raise self.m.t1.BaglantiKoptu("koptu")
            return 200, {}
        return 404, {}


def test_yayin_butun_yollar(arsivli, monkeypatch, capsys):
    m, k, _ = arsivli
    z = Path(m.ana(GITHUB_YAYIN="H", **k)["dizin"])
    for ad in ("deneyi_yap2", "kaynak_sec", "yasa2"):
        monkeypatch.setattr(m, ad, lambda *a, _a=ad: pytest.fail("Yayın kipinde çağrıldı: " + _a))
    anahtar = "ghp" + "_" + "Z" * 36
    yay = lambda g, **e: m.ana(SADECE_GITHUB="E", baglayici=lambda: g and m.GitHub2(anahtar, g), **{**k, **e})["makbuz"]
    once = {y: y.read_bytes() for y in z.rglob("*") if y.is_file() and "yayin" not in y.parts and y.name != "oturum.json"}
    ilk = "# Benim\n\n<!-- QHM:TEST001:BASLA -->\neski bölüm\n<!-- QHM:TEST001:BITIR -->\n"
    g = SahteGitHub(m, {"README.md": ilk.encode(), "baska.txt": b"dokunma"})
    g.kaybet = True                                                          # dal güncellendi, yanıt kayboldu
    b = yay(g)
    r = g.b[g.agac()["README.md"]].decode()
    assert b["durum"] == "YAYIMLANDI" and b["commit"] == g.uc_ and r.startswith(ilk) and r.count(m.BAS2) == 1 and g.b[g.agac()["baska.txt"]] == b"dokunma"
    n = len(g.c)
    assert yay(g)["durum"] == "ZATEN_YAYINDA" and len(g.c) == n
    assert yay(g, TEMIZ_AG_YAYIN="E")["durum"] == "YAYIMLANDI" and sum(x.endswith(".npz") for x in g.agac()) == 14
    assert not any(re.search(r"ozel/|tepki|oturum\.json|gunluk|KAYNAK_INCELEMESI|karantina|yasam_", x) for x in g.agac())
    tum = b"".join(g.b[v] for v in g.agac().values())
    assert b"Z" * 36 not in tum and "Z" * 36 not in capsys.readouterr().out and not any(b"Z" * 36 in y.read_bytes() for y in z.rglob("*") if y.is_file())
    assert yay(SahteGitHub(m, bos=True))["durum"] == "YAYIMLANDI"
    g = SahteGitHub(m, {"README.md": b"# x\n"})

    def baskasi():
        g.uc_ = g.commit({"README.md": g.blob(b"# baska\n")}, g.uc_)
    g.araya = baskasi
    assert yay(g)["durum"] == "CAKISMA" and g.b[g.agac()["README.md"]] == b"# baska\n"
    yanlis = SahteGitHub(m, {}, ad="ceceli33/Dibekgoz")
    assert yay(yanlis)["durum"] == "GITHUB_HATA" and not yanlis.yaz
    bozuk = SahteGitHub(m, {"README.md": m.BAS2.encode()})
    assert yay(bozuk)["durum"] == "GITHUB_HATA" and not bozuk.yaz
    assert yay(None)["durum"] == "GITHUB_BEKLIYOR"
    assert json.loads((z / "yayin" / "github_TEST002.json").read_text("utf-8"))["durum"] in ("YAYIMLANDI", "ZATEN_YAYINDA")   # sağlam makbuz ezilmedi
    assert all(y.read_bytes() == v for y, v in once.items())


def test_prova_ve_gecersiz_yayimlanmaz(m, tmp_path):
    s = m.ana("PROVA_CPU", GITHUB_YAYIN="E", proje_kok=tmp_path, tohumlar=(9001,), baglayici=lambda: pytest.fail("Prova yayına gitti"))
    assert s["makbuz"]["durum"].startswith("YAYIN_YOK")
    x = s["sonuc"]
    with pytest.raises(m.Durdur):
        m.acik_sonuc2(x)
    k = json.loads(json.dumps(x["kollar"]))
    assert m.butunluk2(k, (9001,)) == []
    k["Q_TEPKI"]["9001"]["A"]["aracilik"] = False
    k["KIMLIK"]["9001"]["B"]["T1_ozeti"] = "x"
    assert len(m.butunluk2(k, (9001,))) == 2
    assert "TEKNİK GEÇERSİZ" in m.rapor_metni({**x, "gecersizlik": ["deneme"]})


def test_yayin_taramasi():
    q.tarama2("SONUC.md", b"temiz " + b"a" * 64)
    for ad, v in (("KAYNAK_INCELEMESI.md", b"x"), ("ozel/tepki.npz", b""), ("SONUC.md", ("ghp" + "_" + "a" * 36).encode()), ("SONUC.md", b"kimlik 1" + b"aB3_" * 8),
                  ("sonuc.json", b'"/content/drive"'), ("SONUC.md", ("https://drive.goo" + "gle.com/x").encode()), ("temiz_ag/431_A_EN_IYI.npz", b"")):
        with pytest.raises(q.Durdur):
            q.tarama2(ad, v)
    for ad in q.KAYNAK_ACIK:                                                 # açık kaynakların hepsi temiz
        q.tarama2(ad, (BURASI / ad).read_bytes())


# ───────── Teslim ─────────
def test_defter_ayni_kaynak():
    d = {n: (BURASI / n).read_text("utf-8") for n in q.GOMULU}
    met = (BURASI / q.DOSYA_NB).read_text("utf-8")
    assert met == q.defter_uret2(d) and (BURASI / q.DOSYA_PLAN).read_text("utf-8") == q.PLAN_METNI
    kod = [h for h in json.loads(met)["cells"] if h["cell_type"] == "code"]
    ad = {}
    exec(compile("".join(kod[0]["source"]).rsplit("\nimport hashlib, importlib.util", 1)[0], "defter", "exec"), ad)
    assert len(kod) == 1 and not kod[0]["outputs"] and ad["_D"] == d
    assert [ad[k] for k in ("KIP", "DRIVE", "GITHUB_YAYIN", "SADECE_GITHUB", "DEVAM", "YENI_DENEY", "TEMIZ_AG_YAYIN", "TEPKI_KAYNAGI")] == \
        ["GERCEK_T4", "SOR", "SOR", "H", "E", "H", "H", "OTOMATIK"]


def test_defter_hucresi_yeni_surecte(tmp_path):
    kod = "".join(next(h for h in json.loads((BURASI / q.DOSYA_NB).read_text("utf-8"))["cells"] if h["cell_type"] == "code")["source"])
    ayrac = "\nimport hashlib, importlib.util"
    govde, son = kod.replace('KIP = "GERCEK_T4"', 'KIP = "PROVA_CPU"', 1).rsplit(ayrac, 1)
    son = son.replace("'/content' if pathlib.Path('/content').is_dir() else '.'", "'.'").replace(
        "\ntry:\n", "\nqhm.AYAR.update(%r)\nqhm.PROVA_TOHUMLARI = (9001,)\nqhm.kok_sec2 = lambda d: (pathlib.Path('kayit'), 'YEREL')\ntry:\n" % KISA)
    (tmp_path / "hucre.py").write_text(govde + ayrac + son, "utf-8")
    s = subprocess.run([sys.executable, "hucre.py"], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert "Hüküm" in s.stdout and "DURDU" not in s.stdout, s.stdout[-600:] + s.stderr[-1500:]
    k = next(tmp_path.glob("kayit/TEST002/prova/*/K*"))
    assert (k / "TAMAM.json").exists() and {y.name for y in (k / "kod").iterdir()} == set(q.KAYNAK_ACIK)
