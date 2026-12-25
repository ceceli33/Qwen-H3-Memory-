# -*- coding: utf-8 -*-
"""TEST003 sınamaları. Kaynak, prova kökeniyle burada üretilen sahte bir TEST002 koşusudur; gerçek kayıt değildir.
Aynı klasörde değişmemiş QHM_TEST001_T4.py ve QHM_TEST002_T4.py bulunmalıdır."""
import contextlib, importlib.util, io, json, re, shutil, socket, subprocess, sys, types, zipfile
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent


def yukle(ad="QHM_TEST003_CPU.py"):
    s = importlib.util.spec_from_file_location("m_" + ad[:-3], BURASI / ad)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


@pytest.fixture(scope="session")
def t2():
    return yukle("QHM_TEST002_T4.py")


@pytest.fixture(scope="session")
def sahte(tmp_path_factory, t2):
    """Tam ayarlı tek kökenli prova koşusu, gerçek arşivin klasör düzenine konmuş."""
    g = tmp_path_factory.mktemp("kaynak")
    with contextlib.redirect_stdout(io.StringIO()):
        r = t2.ana("PROVA_CPU", GITHUB_YAYIN="H", proje_kok=g / "uretim", tohumlar=(9001,))
    m = yukle()
    hedef = m.arsiv_yolu(g / "Drive" / m.KOK_ADI)
    shutil.copytree(r["dizin"], hedef)
    return g / "Drive" / m.KOK_ADI, hedef


def ayarla(m, hedef, t2):
    m.T2_TAMAM_SHA, m.T2_KOD_SHA = m.sha((hedef / "TAMAM.json").read_bytes()), m.sha((BURASI / "QHM_TEST002_T4.py").read_bytes())
    m.TOHUMLAR, m.ONCELIK = (9001,), "9001_B"
    m.BEKLENEN = {"uzun_ortak": {9001: 0}, "eski": 128, "ortak4": {9001: 0.}, "ortak6": {9001: 0.}, "oncelik": {}}
    o = m.baslangic_denetimi(t2, m.Kaynak(hedef))
    y, d = (lambda p: round(m.yuzde(p), 2)), o["dunya"]["9001_B"]
    m.BEKLENEN = {"uzun_ortak": {9001: o["uzun_ortak"]["9001"][0]}, "eski": 128, "ortak4": {9001: y(o["ortak4"]["9001"])}, "ortak6": {9001: y(o["ortak6"]["9001"])},
                  "oncelik": {k: y(d[k]) for k in ("dogru6", "ihtiyac6", "ilk6", "son6", "ihtiyac4", "ilk4", "son4")}}
    return m


@pytest.fixture
def m(sahte, t2):
    return ayarla(yukle(), sahte[1], t2)


@pytest.fixture(scope="session")
def ag(sahte, t2):
    q = yukle()
    p = t2.npz_oku((sahte[1] / "temiz_ag/9001_B_YENI_AG.npz").read_bytes())
    a = q.Ag(t2, p, 9001)
    return q, a, a.agac(6), p


def goruntu(d):
    return {str(y.relative_to(d)): (y.read_bytes(), y.stat().st_mtime_ns) for y in sorted(d.rglob("*")) if y.is_file()}


class Soru:
    def __init__(self, yanit):
        self.y, self.n, self.m = yanit, 0, None

    def __call__(self, m):
        self.n, self.m = self.n + 1, m
        if self.y is None:
            raise EOFError
        return self.y


# ───────── Evren, anahtarlar, maske ─────────
def test_agac_ozgun_ileri_ile_ayni_ve_uzunluk_genisler(ag, t2):
    q, a, S, p = ag
    for L in (2, 3, 4, 5, 6):
        T = q.tablo_kur(a, S, L)
        assert len(T["marj"]) == 4 ** L * 8
        j = np.random.default_rng(L).choice(len(T["marj"]), 60, replace=False)
        d = np.full((60, 9), -1)
        for z, x in enumerate(j):
            d[z, :L + 3] = [a.ihtiyac[T["n"][x]], (a.X, a.Y)[T["i"][x]], *a.ara[q.ara_rakamlari(T["ara"][x], L)], (a.X, a.Y)[T["s"][x]]]
        assert np.abs(t2.marj(p, d, np.full(60, L + 3)) - T["marj"][j]).max() < 1e-9       # sağ dolgu durumu değiştirmez
        assert np.abs(a.oynat(T["ara"][j], L, T["n"][j], T["i"][j], T["s"][j]) - T["marj"][j]).max() < 1e-9
    r = np.random.default_rng(0)                                                            # 7-8: özgün işlev de dolgu sınırı olmadan aynı
    for L in (7, 8):
        no, n, i, s = r.integers(0, 4 ** L, 40), r.integers(0, 2, 40), r.integers(0, 2, 40), r.integers(0, 2, 40)
        d = np.array([[a.ihtiyac[x], (a.X, a.Y)[y], *a.ara[q.ara_rakamlari(z, L)], (a.X, a.Y)[w]] for x, y, z, w in zip(n, i, no, s)])
        assert np.abs(t2.marj(p, d, np.full(40, L + 3)) - a.oynat(no, L, n, i, s)).max() < 1e-9


def test_hedef_tanimi_ozgun_cevreyle_ayni(t2):
    q = yukle()
    v = t2.VARYANT
    for d in "AB":
        assert (q.hedef(v[:, 0], v[:, 1], v[:, 2], d) == t2.dogru_kapi2(v, d)).all()
    assert (q.hedef(1 - v[:, 0], 1 - v[:, 1], v[:, 2], "A") == q.hedef(*v.T, "A")).all()    # n ve i birlikte: hedef sabit


def test_ciftler_satir_sirasindan_bagimsiz(ag):
    q, a, S, _ = ag
    T = q.tablo_kur(a, S, 4)
    z = np.random.default_rng(1).permutation(len(T["marj"]))
    K = {k: v[z] for k, v in T.items()}
    assert q.olcumler(T, "B") == q.olcumler(K, "B")
    for e in ("n", "i", "s", "ni"):
        y = q.es_bul(K, e)
        assert (K["ara"][y] == K["ara"]).all() and (y[y] == np.arange(len(y))).all()
        assert all(((K[b][y] != K[b]) == (b in e)).all() for b in "nis")
    with pytest.raises(q.Durdur):
        q.es_bul({k: v[1:] for k, v in K.items()}, "n")
    with pytest.raises(q.Durdur):
        q.es_bul({k: np.r_[v, v[:1]] for k, v in K.items()}, "n")


def test_olcum_bilinen_davranislar():
    q = yukle()
    j = np.arange(256 * 8)
    T = {"ara": j // 8, "n": (j // 4) % 2, "i": (j // 2) % 2, "s": j % 2}
    ideal = q.olcumler({**T, "marj": np.where(q.hedef(T["n"], T["i"], T["s"], "B") == 1, 2., -2.)}, "B")
    assert ideal["dogru"] == [2048, 2048] and ideal["cift_ihtiyac"]["ikisi_de_dogru"] == [1024, 1024] and ideal["cift_ihtiyac_ve_ilk"]["karar_degisen"] == [0, 1024]
    kopya = q.olcumler({**T, "marj": np.where(T["s"] == 1, 2., -2.)}, "B")
    assert kopya["dogru"] == [1024, 2048] and kopya["son_kopyalama"] == [2048, 2048] and kopya["cift_son"]["karar_degisen"] == [1024, 1024] and kopya["cift_ihtiyac"]["karar_degisen"] == [0, 1024]


def test_onek_analizi_yapay():
    q = yukle()
    D = {4: np.ones((256, 4, 2), bool), 5: np.ones((1024, 4, 2), bool), 6: np.ones((4096, 4, 2), bool)}
    D[6].reshape(256, 4, 4, 4, 2)[:, 2, 1] = False                                          # yalnız "2 sonra 1" devamı bozuk
    o = q.onek_analizi(D, "A")
    assert o["devam_dogru"][2][1] == [0, 2048] and o["devam_dogru"][1][2] == [2048, 2048] and o["devam_araligi"] == o["sira_farki_en_buyuk"] == 100
    assert o["en_dusuk_dususu"] == 0 and o["gecis"]["110"] == 2048 and o["ayni_sayim"]["sira_payi"] > 0


# ───────── Sondalar ─────────
def test_gruplar_arasi_sizinti_yok():
    q = yukle()
    for L in (4, 5, 6):
        ara, n, i, p = q.etiketler(L)
        kat, g = q.kat_no(ara, L)
        assert (g == ara // 4 ** (L - 4)).all() and set(kat) == set(range(5))
        assert all(len(set(kat[g == x])) == 1 for x in range(0, 256, 17))
    k4, k6 = q.kat_no(np.arange(256), 4)[0], q.kat_no(np.arange(4096), 6)[0]
    assert (k6 == np.repeat(k4, 16)).all()                                                  # taşınan okuyucu aynı önekleri görmez


def test_sonda_sentetik_ve_karisik():
    q = yukle()
    r = np.random.default_rng(0)
    ara, _, _, p = q.etiketler(4)
    kat, g = q.kat_no(ara, 4)
    X = r.normal(size=(1024, 48))
    X[:, 5] += 6 * p
    X[:, 7:9] += r.normal(size=2) * 3
    assert q.yuzde(q.sonda(X, p, kat, g)) > 95 and 40 < q.yuzde(q.sonda(X, r.integers(0, 2, 1024), kat, g)) < 60
    xor = (X[:, 0] > 0) ^ (X[:, 1] > 0)                                                     # yalnız grupta bilinen kimlik: ayrılmış grupta işe yaramaz
    kimlik = np.eye(256)[ara]
    assert 35 < q.yuzde(q.sonda(kimlik, r.integers(0, 2, 256)[ara], kat, g)) < 65 and xor.any()


def test_olcekleme_ve_ayar_yalniz_egitim_katinda():
    q = yukle()
    r = np.random.default_rng(0)
    X = r.normal(size=(200, 6))
    e = np.arange(200) < 150
    Y = X.copy()
    Y[~e] = 1e6
    a, b = q.ozellik(X, e, True)(X[e]), q.ozellik(Y, e, True)(X[e])
    assert np.array_equal(a, b)
    u, v = q.p_yonleri(X, (X[:, 0] > 0).astype(int), e), q.p_yonleri(Y, (X[:, 0] > 0).astype(int), e)
    assert np.array_equal(u[1], v[1]) and all(np.array_equal(u[0][k], v[0][k]) for k in u[0])


# ───────── Müdahaleler ─────────
def test_gecis_esitlikleri(ag):
    q, a, S, _ = ag
    o = q.gecis_mudahaleleri(a, S, "B")
    assert all(o["denetim"].values())
    k = o["kosul"]
    T = {L: q.olcumler(q.tablo_kur(a, S, L), "B")["dogru"] for L in (4, 5, 6)}
    assert k["normal"]["dogru"] == k["kendine_nakil"]["dogru"] == T[6] and k["kendine_nakil"]["bozulan"][0] == 0
    assert k["ikisini_atla"] == k["geri_yerlestir"] and k["ikisini_atla"]["dogru"][0] == 16 * T[4][0]      # atlama = kısaltma
    assert k["yalniz_5_atla"]["dogru"][0] == k["yalniz_6_atla"]["dogru"][0] == 4 * T[5][0]
    assert k["erken_sifirla"]["dogru"] == [16384, 32768]
    for v in k.values():
        assert v["dogru"][0] == T[6][0] + v["kurtarilan"][0] - v["bozulan"][0]


def test_sifir_mudahale_ve_tam_nakil(ag):
    q, a, S, _ = ag
    for L in (4, 6):
        o = q.son_isaret_ve_yon(a, S, "B", L)
        z = o["p_yonu_nakli"]["sifir"]
        assert z["karar_degisen"][0] == z["kurtarilan"][0] == z["bozulan"][0] == 0 and z["marj_degisimi"] == z["norm"] == 0
        assert o["tam_nakil"]["karsi_verici_kararini_uretir"]
        for y in ("sonda", "sinif_farki"):
            assert abs(o["p_yonu_nakli"][y + "_karsi_p"]["norm"] - o["p_yonu_nakli"][y + "_rastgele_yon"]["norm"]) < 1e-5     # eş norm


def test_ana_ag_degismez_ve_girdi_sizmaz(ag, t2):
    q, a, S, p = ag
    once = t2.t1.ag_ozeti(p)
    o, _ = q.ag_olc(t2, p, 9001, "B")
    assert t2.t1.ag_ozeti(p) == once and set(p) == set(t2.t1.TEMIZ_ANAHTAR)
    import inspect
    for f in (q.Ag.adim, q.Ag.marj, q.Ag.son, q.Ag.bas, q.Ag.agac):
        assert not {"dunya", "p", "hedef", "etiket", "banka", "tohum", "adim_no"} & set(inspect.signature(f).parameters)
    k = (BURASI / "QHM_TEST003_CPU.py").read_text("utf-8")
    assert "hedef(" not in k[k.index("class Ag:"):k.index("def tablo_kur")]


# ───────── Kaynak ─────────
def test_yanlis_arsiv_ve_bozuk_ozet(m, sahte, t2, tmp_path, capsys):
    k = tmp_path / "Drive" / m.KOK_ADI
    shutil.copytree(sahte[0], k)
    d = m.arsiv_yolu(k)
    f = d / "temiz_ag/9001_B_YENI_AG.npz"
    asil = f.read_bytes()
    f.write_bytes((d / "temiz_ag/9001_A_YENI_AG.npz").read_bytes())
    s = Soru("E")
    assert m.ana(s, kok=k) is None and "özeti uyuşmuyor" in capsys.readouterr().out and s.n == 1
    f.write_bytes(asil)
    (d / "TAMAM.json").write_bytes((d / "TAMAM.json").read_bytes() + b" ")
    assert m.ana(Soru("E"), kok=k) is None and "TAMAM.json" in capsys.readouterr().out
    shutil.rmtree(d)
    (d.parent / "K0002-ffffffff").mkdir()
    assert m.ana(Soru("E"), kok=k) is None and "bulunamadı" in capsys.readouterr().out and not list(k.rglob("TEST003.json"))


def test_baslangic_uyusmazligi_hukmu_durdurur(m, sahte, tmp_path, capsys):
    k = tmp_path / "Drive" / m.KOK_ADI
    shutil.copytree(sahte[0], k)
    m.BEKLENEN["uzun_ortak"][9001] += 1
    assert m.ana(Soru("E"), kok=k) is None
    assert "Mekanizma hükmü verilmedi" in capsys.readouterr().out and list(k.rglob("tani.json")) and not list(k.rglob("TAMAM.json"))[1:]


def test_pekistirme_uyusmazsa_ayrilir(m, sahte, t2, monkeypatch):
    kay = m.Kaynak(sahte[1])
    asil = t2.banka2
    monkeypatch.setattr(t2, "banka2", lambda y, k, t, q: {a: b[::-1] for a, b in asil(y, k, t, q).items()})
    o = m.pekistirme_izi(t2, kay, 9001, "B")
    assert o["durum"] == "DOGRULANAMADI" and not o["denetim"]["banka_ayni"] and o["adimlar"] == {}
    v = json.loads(json.dumps(m.ag_olc(t2, t2.npz_oku(kay.oku("temiz_ag/9001_B_YENI_AG.npz")), 9001, "B")[0]))
    h = m.hukumler(v, o)
    assert h["pekistirme_etkisi"]["hukum"] == "DOGRULANAMADI" and set(h) == set(m.HIPOTEZ)


# ───────── Akış: E, H, kesinti, tek soru ─────────
def test_e_yolu_tam_kosu_kesinti_ve_yeniden_acma(m, sahte, tmp_path, monkeypatch, capsys):
    k = tmp_path / "Drive" / m.KOK_ADI
    shutil.copytree(sahte[0], k)
    once = goruntu(k)
    monkeypatch.setattr(socket.socket, "connect", lambda *a: pytest.fail("Dış bağlantı denendi"))
    asil, say = m.pekistirme_izi, []

    def kes(*a):
        say.append(a[2:])
        if len(say) == 2:
            raise KeyboardInterrupt
        return asil(*a)
    monkeypatch.setattr(m, "pekistirme_izi", kes)
    s1 = Soru("e")                                                                          # küçük harf geçerli
    with pytest.raises(KeyboardInterrupt):
        m.ana(s1, kok=k)
    d = next(k.glob("TEST003/gercek/*/K0001-*"))
    assert s1.n == 1 and s1.m == "Drive’a kaydedilsin mi? (E/H) " and not (d / "TAMAM.json").exists() and not (k / "TEST003/kilit.json").exists()
    assert (d / "karar_belgesi.md").read_text("utf-8") == m.PLAN_METNI
    y = d / "aglar/9001_A.json"
    y.write_bytes(y.read_bytes()[:-20])                                                     # yarım yazılmış parça
    olc, n = m.ag_olc, []
    monkeypatch.setattr(m, "ag_olc", lambda *a: (n.append(a[2:]), olc(*a))[1])
    s2 = Soru("E")
    r = m.ana(s2, kok=k)
    assert s2.n == 1 and Path(r["dizin"]) == d and n == [(9001, "A")] and say == [(9001, "A"), (9001, "B"), (9001, "B")] and list(d.rglob("*.bozuk-*"))
    for ad in ("TEST003.json", "rapor.md", "kaynak_zinciri.json", "ortam.json", "gunluk.txt", "durum.json", "SHA256SUMS.txt", "TAMAM.json", "yapilandirma.json",
               *("tablolar/%s.csv" % x for x in ("dogruluk", "ciftler", "sondalar", "gecis_mudahaleleri", "p_yonu", "pekistirme", "devamlar"))):
        assert (d / ad).is_file(), ad
    assert max((d / "TAMAM.json").stat().st_mtime_ns, 0) >= max(x.stat().st_mtime_ns for x in d.rglob("*") if x.is_file())    # tamam işareti en son
    rapor = (d / "rapor.md").read_text("utf-8")
    assert [rapor.index(x) for x in ("Hangi adımda ne kayboldu?", "Hangi müdahale neyi geri getirdi?", "Hangi açıklama hâlâ açık?")] == sorted(
        rapor.index(x) for x in ("Hangi adımda ne kayboldu?", "Hangi müdahale neyi geri getirdi?", "Hangi açıklama hâlâ açık?"))
    assert not re.search(r"\bnan\b", rapor) and r["sonuc"]["pekistirme"]["9001_B"]["durum"] == "DOGRULANDI"
    zincir = json.loads((d / "kaynak_zinciri.json").read_text("utf-8"))["okunan"]
    assert len(zincir) == 2 + 5 * 2 + 1
    simdi = goruntu(k)
    assert all(simdi[a] == v for a, v in once.items())                                      # kaynak: içerik ve zaman aynı
    assert all(a.startswith("TEST003/") for a in set(simdi) - set(once))
    bitti = goruntu(d)
    for f in ("ag_olc", "deneyi_yap3"):
        monkeypatch.setattr(m, f, lambda *a: pytest.fail("Bitmiş koşu yeniden çalıştı"))
    capsys.readouterr()
    s3 = Soru("E")
    assert m.ana(s3, kok=k)["hazir"] and s3.n == 1 and "yeniden çalıştırılmadı" in capsys.readouterr().out and goruntu(d) == bitti
    (d / "rapor.md").write_text("x")
    assert m.ana(Soru("E"), kok=k) is None and "bozuk" in capsys.readouterr().out and (d / "rapor.md").read_text() == "x"


def test_h_yolu_drivea_yazmaz(m, sahte, tmp_path, capsys):
    once = goruntu(sahte[0])
    s = Soru("h")
    r = m.ana(s, kaynak_klasoru=sahte[1], yerel=tmp_path / "yerel")
    assert s.n == 1 and goruntu(sahte[0]) == once and Path(r["dizin"]).is_relative_to(tmp_path)
    z = zipfile.ZipFile(next((tmp_path / "yerel").glob("*.zip")))
    assert {"TAMAM.json", "TEST003.json", "rapor.md"} <= set(z.namelist()) and z.testzip() is None
    assert not any("temiz_ag" in x or "ebeveyn" in x for x in z.namelist())
    c = capsys.readouterr().out
    assert c.index("H: Drive'a hiçbir şey yazılmaz") < c.index("Kaynak doğrulandı") and len(c.splitlines()) < 60


def test_h_yerel_paket_ve_salt_okunur_baglama(m, sahte, tmp_path, monkeypatch, capsys):
    ic = tmp_path / "content"
    ic.mkdir()
    assert m.yerel_kaynak(tmp_path / "g", ic) is None
    with zipfile.ZipFile(ic / ("QHM_TEST002_kayit_%s.zip" % m.T2_KOSU), "w") as z:
        for y in sahte[1].rglob("*"):
            if y.is_file():
                z.write(y, y.relative_to(sahte[1]))
    m.Kaynak(m.yerel_kaynak(tmp_path / "g", ic))
    shutil.copytree(sahte[0], ic / m.KOK_ADI)
    assert m.yerel_kaynak(tmp_path / "g", ic) == m.arsiv_yolu(ic / m.KOK_ADI)
    gor = []
    dr = types.SimpleNamespace(mount=lambda y, **k: gor.append(k) or (_ for _ in ()).throw(ValueError("izin yok")))
    for ad, x in (("google", types.ModuleType("google")), ("google.colab", types.SimpleNamespace(drive=dr))):
        monkeypatch.setitem(sys.modules, ad, x)
    monkeypatch.setattr(m, "yerel_kaynak", lambda g: None)
    s = Soru("H")
    assert m.ana(s, yerel=tmp_path / "y2") is None and s.n == 1 and gor == [{"readonly": True}] and "izin verilmedi" in capsys.readouterr().out
    assert not (tmp_path / "y2").exists()


@pytest.mark.parametrize("yanit", ("", "x", "evet", "EH", None))
def test_gecersiz_yanit_guvenli_durur(m, sahte, yanit, capsys):
    once = goruntu(sahte[0])
    s = Soru(yanit)
    assert m.ana(s, kok=sahte[0]) is None and s.n == 1 and goruntu(sahte[0]) == once and "Hiçbir şey yazılmadı" in capsys.readouterr().out


def test_kilit_ikinci_oturum(m, sahte, t2, tmp_path, capsys):
    k = tmp_path / "Drive" / m.KOK_ADI
    shutil.copytree(sahte[0], k)
    (k / "TEST003").mkdir()
    import time as z
    (k / "TEST003/kilit.json").write_bytes(m.guzel({"im": "x", "makine": "baska", "pid": 1, "zaman": z.time()}))
    assert m.ana(Soru("E"), kok=k) is None and "başka bir oturum" in capsys.readouterr().out and not list((k / "TEST003").rglob("K0001*"))


# ───────── Hüküm kuralları ─────────
def yapay(p6=100., eg6=100., tasi=100., sonra=100., d6=50., dar=1., geri=50., atla=100., son=99.7, ih=.3, d4=93.):
    Y = lambda x: [int(round(x * 100)), 10000]
    k = {a: {"dogru": Y(d6)} for a in ("normal", "ortalama_kayma", "ortalama_kayma_rastgele")}
    k.update(ikisini_atla={"dogru": Y(atla)}, dogrusal_geri_cevirme={"dogru": Y(geri)})
    du = {x: {"p": Y(100 if x != "6" else p6), "p_egrisel": Y(100 if x != "6" else eg6), "p_gurultu_0.2": Y(90)} for x in "456"}
    c = lambda x: {"karar_degisen": Y(x)}
    return {"olcum": {"4": {"dogru": Y(d4)}, "6": {"dogru": Y(d6), "cift_son": c(son), "cift_ihtiyac": c(ih)}},
            "sonda": {"durum": du, "tasima_4ten_dogrusal": {"5": Y(90), "6": Y(tasi)}, "tasima_4ten_egrisel": {"5": Y(90), "6": Y(tasi)},
                      "sonra": {x: {"dogrusal": Y(sonra), "egrisel": Y(sonra)} for x in "46"}},
            "mesafe": {"ihtiyac": [1, 1, 1, 1, 1, 1, dar, 1]}, "gecis": {"kosul": k}, "son_isaret": {"6": {"dogal": {"yon_p0": Y(90), "yon_p1": Y(90)}}},
            "onek": {"devam_araligi": 5., "sira_farki_en_buyuk": 1., "en_dusuk_dususu": 30., "ayni_sayim": {"sira_payi": .1}}}


PEK = {"durum": "DOGRULANDI", "denetim": {}, "adimlar": {u: {L: {"dogru": [x, 100]} for L, x in zip("346", v)} for u, v in (("0", (75, 75, 75)), ("300", (100, 93, 50)))}}


def test_hukum_kurallari():
    q = yukle()
    h = lambda **k: {a: b["hukum"] for a, b in q.hukumler(yapay(**k), PEK).items()}
    a = h(p6=55, eg6=58, tasi=50, dar=.1, geri=52)
    assert a["bilgi_zayiflamasi"] == "DESTEKLENDI" and a["kodlama_degisimi"] == "DESTEKLENMEDI" and a["son_guncelleme_veya_cikis"] == "BELIRSIZ"
    b = h(tasi=60, geri=92)
    assert b["bilgi_zayiflamasi"] == "DESTEKLENMEDI" and b["kodlama_degisimi"] == "DESTEKLENDI" and b["son_guncelleme_veya_cikis"] == "CIKIS_AGIRLIKLARI"
    assert b["son_isarete_bagimlilik"] == "GOZLENDI" and b["icerik_ve_uzunluk"] == "UZUNLUK" and b["pekistirme_etkisi"] == "KISA_EGITIME_UYUM_OLASI"
    assert h(tasi=60)["kodlama_degisimi"] == h(geri=92)["kodlama_degisimi"] == "OLASI" and h(dar=.1)["bilgi_zayiflamasi"] == "KISMI"
    assert h(sonra=55)["son_guncelleme_veya_cikis"] == "SON_GUNCELLEME" and h(ih=30)["son_isarete_bagimlilik"] == "GOZLENMEDI"
    assert set(h(d6=90).values()) == {"KAYIP_YOK"}


# ───────── Teslim ─────────
def test_kaynakta_yayin_token_ve_ikinci_soru_yok():
    q = yukle()
    k = (BURASI / "QHM_TEST003_CPU.py").read_text("utf-8")
    assert not re.search(r"github|urllib|requests|http\.client|socket|token|userdata|getpass|cuda|nvidia|allow_pickle=True", k, re.I)
    assert len(re.findall(r"\binput\b", k)) == 2 and len(re.findall(r"sor\(SORU\)", k)) == 1        # varsayılan parametre ve defter satırı
    kod = [h for h in json.loads((BURASI / "QHM_TEST003_CPU.ipynb").read_text("utf-8"))["cells"] if h["cell_type"] == "code"]
    met = "".join(kod[0]["source"])
    d = {n: (BURASI / n).read_text("utf-8") for n in ("QHM_TEST003_CPU.py", "test_qhm_003.py", "requirements.txt")}
    assert len(kod) == 1 and not kod[0]["outputs"] and (BURASI / "QHM_TEST003_CPU.ipynb").read_text("utf-8") == q.defter_uret3(d)
    assert "#" + "@param" not in met and "npz" not in kod[0]["metadata"] and (BURASI / "DENEY_PLANI.md").read_text("utf-8") == q.PLAN_METNI


def test_defter_hucresi_yeni_surecte(sahte, t2, tmp_path):
    """Hücre olduğu gibi çalışır; yalnız son satırdan önce sahte kaynağın özetleri verilir. Yanıt standart girdiden gelir."""
    m = ayarla(yukle(), sahte[1], t2)
    met = "".join(next(h for h in json.loads((BURASI / "QHM_TEST003_CPU.ipynb").read_text("utf-8"))["cells"] if h["cell_type"] == "code")["source"])
    son = "_r = qhm3.ana(input)"
    assert met.endswith(son)
    ek = "".join("qhm3.%s = %r\n" % (a, getattr(m, a)) for a in ("T2_TAMAM_SHA", "T2_KOD_SHA", "TOHUMLAR", "ONCELIK", "BEKLENEN"))
    (tmp_path / "hucre.py").write_text(met[:-len(son)] + ek + "_r = qhm3.ana(input, kaynak_klasoru=%r, yerel='yerel')" % str(sahte[1]), "utf-8")
    s = subprocess.run([sys.executable, "hucre.py"], cwd=tmp_path, input="H\n", capture_output=True, text=True)
    assert "tamamlandı ve doğrulandı" in s.stdout and s.stdout.count("kaydedilsin mi?") == 1, s.stdout[-800:] + s.stderr[-1500:]
    s = subprocess.run([sys.executable, "hucre.py"], cwd=tmp_path, input="H\n", capture_output=True, text=True)
    assert "yeniden çalıştırılmadı" in s.stdout, s.stdout[-800:] + s.stderr[-800:]              # aynı kod, aynı kimlik
