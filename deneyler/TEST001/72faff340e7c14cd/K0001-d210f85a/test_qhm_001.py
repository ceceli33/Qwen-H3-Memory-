# -*- coding: utf-8 -*-
"""TEST001 kabul testleri. Uzak hizmete yazmaz; GitHub, Drive ve torch burada sahtedir.
Buradaki hiçbir sayı gerçek Qwen/T4 sonucu değildir."""
import importlib.util, inspect, json, os, re, subprocess, sys, types
from pathlib import Path
import numpy as np
import pytest

BURASI = Path(__file__).resolve().parent


def yukle():
    s = importlib.util.spec_from_file_location("qhm_test001", BURASI / "QHM_TEST001_T4.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


q = yukle()


@pytest.fixture
def m(monkeypatch):
    """Kısaltılmış bütçeli taze modül; yalnız kayıt ve akış testleri için."""
    x = yukle()
    x.AYAR.update(deneme_sayisi=4, deneme_adim=1, pekistirme_adim=3)
    return x


def sahte_tepki(metinler):
    r = np.random.default_rng(0)
    d = {k: True for k in ("h3_sinir", "kv_rope", "parametre_degismedi")}
    return {"h3": r.normal(size=(48, 1536)), "kv": r.normal(size=(48, 2048))}, {
        "model": q.MODEL, "revizyon": q.REVIZYON, "doku": "float16", "parametre_sayisi": 1, "parametre_sha256_once": "a",
        "parametre_sha256_sonra": "a", "tokenizer_sha256": "b", "gpu": "SAHTE T4", "vram_tepe_mb": 1, "ileri_gecis": 51,
        "tekil_toplu_en_dusuk_kosinus": 1.0, "denetim": d,
        "surumler": {k: "test" for k in ("transformers", "tokenizers", "huggingface-hub", "safetensors", "torch", "cuda")}}


# ───────── Panel ve çevre ─────────
@pytest.mark.parametrize("t", (431, 719, 1013))
def test_panel(t):
    dz, fk, (X, Y) = q.panel(t)
    assert [len(dz[k]) for k in ("egitim", "gelisim", "sinama")] == [160, 32, 64]
    hepsi = np.concatenate(list(dz.values()))
    assert len({tuple(x) for x in hepsi.tolist()}) == 256
    kume = [{tuple(x[1:4]) for x in v.tolist()} for v in dz.values()]
    assert [len(k) for k in kume] == [40, 8, 16] and len(set.union(*kume)) == 64
    for v, f in zip(dz.values(), fk.values()):
        for g, h in zip(v.reshape(-1, 4, 5), f.reshape(-1, 4)):
            assert len({tuple(x[1:4]) for x in g.tolist()}) == 1
            assert {(a, b) for a, b in g[:, [0, 4]].tolist()} == {(X, X), (X, Y), (Y, X), (Y, Y)}
            assert not {X, Y} & set(g[:, 1:4].ravel().tolist())
            assert ((g[:, 0] != g[:, 4]) == h).all()
        for d in "AB":                                       # yalnız son işaret: her işarette tam %50
            k = q.dogru_kapi(f, d)
            assert all(k[v[:, 4] == s].mean() == .5 for s in (X, Y))


def test_yasam_plani_ve_notr_denge():
    for t in (431, 719, 1013):
        notr, bl = q.yasam_plani(t)
        assert notr.sum() == 80 and (notr.reshape(40, 4)[:, [0, 3]].sum(1) == 1).all() and (notr.reshape(40, 4)[:, [1, 2]].sum(1) == 1).all()
        assert (np.bincount(np.concatenate(bl)) == 2).all()
        for a, b in zip(bl, bl[1:]):
            assert not set((a // 4).tolist()) & set((b // 4).tolist())


def test_olay_metinleri():
    o = q.olay_sozlugu()
    assert len(o) == 48 == len(set(o)) and all(x.endswith(".") for x in o)
    assert not re.search(r"önemli|tehlike|doğru|ceza|kaydet|ödül|kapı|işaret|korku|[0-9]", " ".join(o).lower())
    for c in range(3):                                       # kaynak sözcükleri her kategoride eşit
        assert [sum(s in x for x in o[c * 16:c * 16 + 16]) for s in ("tahıl", "odun", "ışık")] == [4, 4, 4]


def test_koridor_sirayi_zorlar():
    dz, fk, _ = q.panel(9001)
    k = q.Koridor(dz["egitim"][:4], fk["egitim"][:4], np.array([1, 0, 0, 0], bool), np.random.default_rng(0))
    with pytest.raises(q.Durdur):
        k.karar(np.zeros(4, int))
    for t in range(5):
        assert (k.gozle() == dz["egitim"][:4, t]).all()
    g, met = k.karar(np.zeros(4, int))
    assert g.tolist() == [0, -1, -1, 1] and (met // 16).tolist() == [2, 1, 1, 0]
    with pytest.raises(q.Durdur):
        k.karar(np.zeros(4, int))


# ───────── Ağ ─────────
def test_geri_yayilim_sayisal_turevle_ayni():
    p, d = q.ag_baslat(9001), q.panel(9001)[0]["egitim"][:12]
    a, R = np.arange(12) % 2, np.array([1., -1, 0] * 4)
    g = q.ag_turev(p, d, a, R, .3)[1]
    for k in q.AG_ANAHTAR:
        i = np.unravel_index(np.argmax(abs(g[k])), g[k].shape)
        o, y = p[k][i], []
        for e in (1e-5, -1e-5):
            p[k][i] = o + e
            y.append(q.ag_turev(p, d, a, R, .3)[0])
        p[k][i] = o
        assert abs((y[0] - y[1]) / 2e-5 - g[k][i]) < 1e-7, k


def test_sonucsuz_olay_eylem_ogretmez():
    p, d = q.ag_baslat(1), q.panel(9001)[0]["egitim"][:8]
    g = q.ag_turev(p, d, np.zeros(8, int), np.zeros(8), 0.0)[1]
    assert all((v == 0).all() for v in g.values())


def test_durum_sifirlama_yalniz_son_isareti_birakir():
    dz, fk, _ = q.panel(9001)
    f = q.fark(q.ag_ileri(q.ag_baslat(1), dz["sinama"], True)[0])
    assert len(set(np.round(f, 12))) == 2 and ((f > 0) == fk["sinama"]).mean() == .5


@pytest.fixture(scope="module")
def yasam():
    eski = q.AYAR["deneme_sayisi"]
    q.AYAR["deneme_sayisi"] = 16
    y = q.yasa(9001, "A")
    q.AYAR["deneme_sayisi"] = eski
    return y


def test_karar_sonuctan_once_ve_iki_eylem_dengeli(yasam):
    _, y, sira = yasam
    assert [x[0] for x in sira] == ["karar", "sonuc"] * 8 and [x[1] for x in sira] == [b for b in range(8) for _ in range(2)]
    gorulen = {}
    for s, a in zip(y["sira"].ravel(), y["eylem"].ravel()):
        gorulen.setdefault(int(s), set()).add(int(a))
    assert len(gorulen) == 160 and all(v == {0, 1} for v in gorulen.values())
    assert (y["eylem"][:4] == y["kendi"][:4]).all()
    assert (y["getiri"] == 0).sum() == 160 and (y["getiri"] > 0).sum() == 80


def test_tepki_karara_ulasamaz_ama_yazmayi_degistirir(yasam):
    for f in (q.yasa, q.ag_adim, q.ag_ileri, q.ag_turev, q.pekistir, q.temiz_kos, q.bankali_fark, q.fayda_olc):
        assert not {"qwen8", "tepki", "T", "tablo"} & set(inspect.signature(f).parameters)
    p, y, _ = yasam
    d, once = q.panel(9001)[0]["sinama"], None
    a = q.sahte_sekiz_deger()
    f1 = q.fark(q.ag_ileri(p, d)[0])
    b1, b2 = q.banka_sec(y, "Q_TEPKI", 9001, a), q.banka_sec(y, "Q_KARISIK", 9001, a)
    assert (q.fark(q.ag_ileri(p, d)[0]) == f1).all()         # aynı ağırlık, birebir aynı karar
    assert (b1["blok"] * 40 + b1["yer"]).tolist() != (b2["blok"] * 40 + b2["yer"]).tolist()
    r1, r2 = q.pekistir(p, b1, 9001), q.pekistir(p, b2, 9001)
    assert not np.array_equal(q.fark(q.ag_ileri(r1, d)[0]), q.fark(q.ag_ileri(r2, d)[0]))


def test_banka_yalniz_yasanmis_olay_ve_esit_kapasite(yasam):
    _, y, _ = yasam
    for k in q.KOLLAR:
        b = q.banka_sec(y, k, 9001, q.sahte_sekiz_deger())
        assert len(b["eylem"]) == 56 and (np.bincount(b["blok"]) == 7).all() and set(b) == {"blok", "yer", "gozlem", "eylem", "getiri", "metin"}
        assert (b["gozlem"] == y["gozlem"][b["blok"], b["yer"]]).all() and len(set(zip(b["blok"], b["yer"]))) == 56


def test_gelecek_bilgisi_eski_secime_sizmaz(yasam):
    _, y, _ = yasam
    a, b0 = q.sahte_sekiz_deger(), None
    b0 = q.banka_sec(y, "Q_TEPKI", 9001, a)
    for b in range(7):
        z = {**y, "fayda": y["fayda"].copy()}
        z["fayda"][b:] = z["fayda"][b:][:, ::-1] * 50        # b ve sonrasının faydasını boz
        b1 = q.banka_sec(z, "Q_TEPKI", 9001, a)
        n = 7 * (b + 1)
        assert (b1["yer"][:n] == b0["yer"][:n]).all()
    ilk = [q.banka_sec(y, k, 9001, a)["yer"][:7].tolist() for k in q.KOLLAR]
    assert all(x == ilk[0] for x in ilk)                     # ilk blok bütün kollarda aynı


def test_karisik_esleme_ayni_coklu_kume_ve_yanlis():
    for b in range(8):
        s = q.yanlis_esleme(431, b, 40)
        assert sorted(s) == list(range(40)) and (s != np.arange(40)).all() and (s == q.yanlis_esleme(431, b, 40)).all()


def test_kapi_fayda_tepki_iliskisini_ogrenir():
    T, r = q.tepki_tablosu("BASIT_SONUC", None), np.random.default_rng(0)
    k, met = q.YazmaKapisi(), r.integers(0, 48, 240)
    assert np.ptp(k.oncelik(T)) == 0
    k.ogren(T[met], np.where(met >= 32, -1., 1.) + r.normal(size=240))
    v = k.oncelik(T)
    assert v[:32].min() > v[32:].max()


def test_fayda_ozgun_agi_degistirmez_ve_ayri_ornek(yasam):
    p, y, _ = yasam
    o = q.ag_ozeti(p)
    e = lambda b: (y["gozlem"][b], y["eylem"][b], y["getiri"][b])
    eski, q.AYAR["deneme_sayisi"] = q.AYAR["deneme_sayisi"], 4
    try:
        u = q.fayda_olc(p, e(0), e(1), np.random.default_rng(0))
    finally:
        q.AYAR["deneme_sayisi"] = eski
    assert q.ag_ozeti(p) == o and u.shape == (40,) and abs(u.mean()) < 1e-9
    assert not {tuple(x) for x in y["gozlem"][0][:, 1:4].tolist()} & {tuple(x) for x in y["gozlem"][1][:, 1:4].tolist()}


def test_bos_ve_dolu_banka_okuma(yasam):
    p, y, _ = yasam
    d = q.panel(9001)[0]["sinama"]
    dolu = q.banka_sec(y, "YENI_AG", 9001, None)
    bos = {k: v[:0] for k, v in dolu.items()}
    f = q.fark(q.ag_ileri(p, d)[0])
    assert (q.bankali_fark(p, d, bos) == f).all() and not np.array_equal(q.bankali_fark(p, d, dolu), f)


def test_kol_olcumu_temiz_acilis_geri_alma(yasam):
    p, y, _ = yasam
    o, _, temiz, _ = q.kol_olc(9001, "A", "TAM_KAYIT", p, y, None)
    assert o["temiz_eslesme"] and o["geri_takma"] and o["sifirlama"] == .5
    assert o["dogruluk"] > .9 and o["govde_geri"] < .7 and o["baslangica_donus"] < .7 and o["donuk_govde"] < .7
    q.temiz_paket_denetle(temiz)


def test_donuk_govde_yalniz_cikisi_degistirir(yasam):
    _, y, _ = yasam
    p0, p1 = q.ag_baslat(9001), q.donuk_govde(9001, y, q.banka_sec(y, "YENI_AG", 9001, None))
    assert [k for k in q.AG_ANAHTAR if not np.array_equal(p0[k], p1[k])] == ["Va", "ba"]


def test_temiz_paket_yabanci_icerigi_reddeder():
    p = {k: q.ag_baslat(1)[k] for k in q.TEMIZ_ANAHTAR}
    for ek in ({"cevap": np.zeros(64)}, {"h3": np.zeros(1536)}, {"banka": np.zeros(3)}, {"Vs": np.zeros((48, 6))}):
        with pytest.raises(q.Durdur):
            q.temiz_paket_denetle(q.npz_bayt({**p, **ek}))
    with pytest.raises(q.Durdur):
        q.temiz_paket_denetle(q.npz_bayt(p), json.dumps({"isaretler": [[0] * 5], "cevap": [1]}).encode())


def test_temel_kol_transformer_kutuphanesi_istemez():
    kod = ("import sys\nfor a in ('torch','transformers','tokenizers','safetensors','huggingface_hub'): sys.modules[a]=None\n"
           "import importlib.util as u\ns=u.spec_from_file_location('q',sys.argv[1]);m=u.module_from_spec(s);s.loader.exec_module(m)\n"
           "m.AYAR.update(deneme_sayisi=4,deneme_adim=1,pekistirme_adim=2)\np,y,_=m.yasa(9001,'B')\n"
           "print(m.kol_olc(9001,'B','YENI_AG',p,y,None)[0]['temiz_eslesme'])")
    s = subprocess.run([sys.executable, "-c", kod, str(BURASI / "QHM_TEST001_T4.py")], capture_output=True, text=True)
    assert s.stdout.strip() == "True", s.stderr


# ───────── Qwen arayüzü ─────────
def test_sekiz_deger_boyut_ve_red():
    r = np.random.default_rng(0)
    h, k = r.normal(size=(48, 1536)), r.normal(size=(48, 2048))
    P = q.izdusum()
    assert P.shape == (3584, 8) and np.allclose(P.T @ P, np.eye(8))
    a = q.sekiz_deger(h, k)
    assert a.shape == (48, 8) and np.allclose(a, q.sekiz_deger(h * 7, k * .1))   # bloklar ayrı normalize
    for x, y in ((h * np.nan, k), (h, k * np.inf), (h * 0, k), (h[:, :10], k)):
        with pytest.raises(q.Durdur):
            q.sekiz_deger(x, y)


SAHTE_TORCH = r"""
import sys, types, contextlib, numpy as np
class T:
    def __init__(s, a, dtype=None): s.a = np.asarray(a); s.dtype = dtype or str(s.a.dtype)
    shape = property(lambda s: s.a.shape)
    def _u(s, o): return o.a if isinstance(o, T) else o
    def __getitem__(s, i):
        i = tuple(x.a if isinstance(x, T) else x for x in i) if isinstance(i, tuple) else (i.a if isinstance(i, T) else i)
        return T(s.a[i], s.dtype)
    def __sub__(s, o): return T(s.a - s._u(o))
    def __truediv__(s, o): return T(s.a / s._u(o))
    def __float__(s): return float(s.a)
    def __int__(s): return int(s.a)
    def sum(s, *k): return T(s.a.sum(*k))
    def norm(s): return T(np.linalg.norm(s.a))
    def float(s): return T(s.a.astype(np.float32))
    def cpu(s): return s
    def detach(s): return s
    def numpy(s): return s.a
    def tolist(s): return s.a.tolist()
    def numel(s): return s.a.size
    def reshape(s, *k): return T(s.a.reshape(*k), s.dtype)
    view = reshape
    def transpose(s, a, b): return T(np.swapaxes(s.a, a, b), s.dtype)
    def to(s, *_): return s
t = types.ModuleType("torch")
t.float16, t.__version__ = "f16", "sahte"
t.version = types.SimpleNamespace(cuda="0")
t.cuda = types.SimpleNamespace(is_available=lambda: True, get_device_name=lambda i: "Tesla T4 (SAHTE)", max_memory_allocated=lambda: 1 << 20)
t.manual_seed = lambda s: None
t.inference_mode = contextlib.nullcontext
t.equal = lambda a, b: np.array_equal(a.a, b.a)
t.arange = lambda n, device=None: T(np.arange(n))
t.cat = lambda l, d: T(np.concatenate([x.a for x in l], d))
class Par(T): pass
class Dev(dict):
    def to(s, _): return s
GORULEN = []
class Tok:
    padding_side = "left"
    def __call__(s, y, **k):
        assert s.padding_side == "right" and k["add_special_tokens"] is False
        GORULEN.extend(y)
        ids = [[1 + sum(w.encode()) % 900 for w in x[:-1].split()] + [999] for x in y]
        n = max(map(len, ids))
        return Dev(input_ids=T(np.array([i + [0] * (n - len(i)) for i in ids])), attention_mask=T(np.array([[1] * len(i) + [0] * (n - len(i)) for i in ids])))
class Kat:
    def __init__(s, i):
        s.i, s.k = i, None
        s.self_attn = types.SimpleNamespace(k_proj=lambda x: T(x.a[..., :256]))
        s.input_layernorm = lambda x: x
    def register_forward_hook(s, f): s.k = f; return types.SimpleNamespace(remove=lambda: setattr(s, "k", None))
GOMME = np.random.default_rng(1).normal(size=(1000, 1536)).astype(np.float32)
class Model:
    training = False
    def __init__(s):
        s.config = types.SimpleNamespace(num_hidden_layers=28, hidden_size=1536, num_attention_heads=12, num_key_value_heads=2, _commit_hash=None)
        s.layers = [Kat(i) for i in range(28)]
        s.p = Par(np.arange(10, dtype=np.float32), "f16"); s.p.numel = lambda: ADET[0]
    def to(s, _): return s
    def eval(s): return s
    def requires_grad_(s, b): assert b is False; return s
    def parameters(s): return [s.p]
    def named_parameters(s): return [("w", Par(np.arange(10, dtype=np.float32), "f16"))]
    def __call__(s, input_ids, attention_mask, use_cache, output_hidden_states):
        assert use_cache
        x = GOMME[input_ids.a]; hs = [T(x)]; ls = []
        for i in range(28):
            n, L, _ = x.shape
            k = x[..., :256].reshape(n, L, 2, 128).transpose(0, 2, 1, 3)
            ls.append(types.SimpleNamespace(keys=T(k[..., ::-1].copy()), values=T(k)))
            x = np.cumsum(x, 1) / np.arange(1, L + 1)[None, :, None].astype(np.float32) + .1; hs.append(T(x))
            if s.layers[i].k: s.layers[i].k(s.layers[i], None, (T(x),) if i % 2 else T(x))
        return types.SimpleNamespace(hidden_states=hs if output_hidden_states else None, past_key_values=types.SimpleNamespace(layers=ls))
ADET = [1543714304]
YUKLEME = []
def fp(ad, **k):
    assert k["revision"] == R and k["trust_remote_code"] is False and k["token"] is False
    YUKLEME.append(k); return Model() if "dtype" in k else Tok()
tr = types.ModuleType("transformers"); tr.__version__ = "4.57.6"
tr.AutoModel = tr.AutoTokenizer = types.SimpleNamespace(from_pretrained=fp)
hb = types.ModuleType("huggingface_hub"); hb.__version__ = "0.36.2"
import tempfile, pathlib
R = "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
def indir(m, f, revision, token):
    y = pathlib.Path(tempfile.mkdtemp()) / revision; y.mkdir(); (y / f).write_text("{}"); return str(y / f)
hb.hf_hub_download = indir
tk = types.ModuleType("tokenizers"); tk.__version__ = "0.22.2"
st = types.ModuleType("safetensors"); st.__version__ = "0.7.0"
sys.modules.update(torch=t, transformers=tr, tokenizers=tk, safetensors=st, huggingface_hub=hb)
"""


def test_qwen_sureci_akisi_sahte_torch_ile(tmp_path):
    """Yalnız kod akışı ve boyutlar. Gerçek torch, model ve GPU davranışını kanıtlamaz."""
    (tmp_path / "istek.json").write_bytes(q.guzel({"metinler": q.olay_sozlugu()}))
    kod = SAHTE_TORCH + ("\nimport importlib.util as u\ns=u.spec_from_file_location('q',sys.argv[1]);m=u.module_from_spec(s);s.loader.exec_module(m)\n"
                         "m.qwen_alt_surec(sys.argv[2],sys.argv[3])\nassert set(GORULEN)==set(m.olay_sozlugu())\n"
                         "assert sum('dtype' in k for k in YUKLEME)==1\nprint('AKIS_TAMAM')")
    s = subprocess.run([sys.executable, "-c", kod, str(BURASI / "QHM_TEST001_T4.py"), str(tmp_path / "istek.json"), str(tmp_path)],
                       capture_output=True, text=True)
    assert "AKIS_TAMAM" in s.stdout, s.stderr[-1500:]
    z = q.npz_oku((tmp_path / "ozellik.npz").read_bytes())
    assert z["h3"].shape == (48, 1536) and z["kv"].shape == (48, 2048)
    assert q.sekiz_deger(z["h3"], z["kv"]).shape == (48, 8)


def test_gpu_yoksa_gercek_kip_durur(m, tmp_path, monkeypatch):
    monkeypatch.setattr(m.subprocess, "run", lambda *a, **k: (_ for _ in ()).throw(FileNotFoundError()))
    with pytest.raises(m.Durdur, match="T4"):
        m.ana("GERCEK_T4", "H", "H", kok=tmp_path)
    assert not list(tmp_path.rglob("K*"))


def test_kilitli_tohum_provada_acilmaz(m, tmp_path):
    with pytest.raises(m.Durdur):
        m.ana("PROVA_CPU", "H", "H", kok=tmp_path, tohumlar=(431,))


# ───────── Kayıt, kesinti, kilit ─────────
def test_kesinti_devam_bozuk_dosya_ve_bitmis_kosu(m, tmp_path, monkeypatch, capsys):
    asil, say = m.kol_olc, []

    def kesilen(*a):
        say.append(a[:3])
        if len(say) == 6:
            raise KeyboardInterrupt
        return asil(*a)
    monkeypatch.setattr(m, "kol_olc", kesilen)
    k = dict(KIP="PROVA_CPU", DRIVE="H", GITHUB_YAYIN="H", kok=tmp_path, tohumlar=(9001,))
    with pytest.raises(KeyboardInterrupt):
        m.ana(**k)
    d = next(tmp_path.glob("prova/*/K*"))
    assert not (d / "TAMAM.json").exists() and not (tmp_path / "kilit.json").exists()
    bozuk = d / "kollar" / "9001_TAM_KAYIT.json"
    bozuk.write_bytes(bozuk.read_bytes()[:-9])               # yarım yazılmış dosya
    say.clear(); say.extend([0] * 6)
    monkeypatch.setattr(m, "yasa", lambda *a: pytest.fail("Tamam yaşam yeniden koştu"))
    r = m.ana(**k)
    assert Path(r["dizin"]) == d and len(say) - 6 == 10      # bozulan 1 kol + eksik 4 kol, ikişer dünya
    assert list(d.glob("kollar/*.bozuk-*")) and (d / "TAMAM.json").exists()
    monkeypatch.setattr(m, "deneyi_yap", lambda *a: pytest.fail("Bitmiş deney tekrarlandı"))
    rapor = (d / "rapor.md").read_bytes()
    (d / "rapor.md").unlink()
    m.ana(**k)
    assert (d / "rapor.md").read_bytes() == rapor and "eğitim tekrarlanmadı" in capsys.readouterr().out
    (d / "TEST001.json").write_text("{}")
    with pytest.raises(m.Durdur, match="bozuk"):
        m.ana(**k)
    assert (d / "TEST001.json").read_text() == "{}"


def test_bozuk_durum_onceki_kopyadan_okunur(m, tmp_path):
    kl = m.Kilit(tmp_path).al()
    k = m.Kosu(tmp_path / "K0001-00000000", kl)
    k.parca_yaz("bir", {"a.txt": b"1"}); k.parca_yaz("iki", {"b.txt": b"2"})
    (k.d / "durum.json").write_bytes(b"{yar")
    y = m.Kosu(k.d, kl)
    assert y.durum_oku() and y.parca_saglam("bir") and not y.parca_saglam("iki")
    kl.birak()


def test_farkli_dosya_ezilmez_ve_farkli_ortam_karismaz(m, tmp_path):
    m.guvenli_yaz(tmp_path / "x", b"1")
    with pytest.raises(m.Durdur):
        m.guvenli_yaz(tmp_path / "x", b"2")
    assert (tmp_path / "x").read_bytes() == b"1" and not list(tmp_path.glob("*.gecici-*"))
    kl = m.Kilit(tmp_path).al()
    k = m.Kosu(tmp_path / "K0001-00000000", kl)
    k.parca_yaz("baslangic", {"ortam.json": m.guzel({"numpy": "0.0"})})
    with pytest.raises(m.Durdur, match="farklı bir ortam"):
        m.deneyi_yap(k, "PROVA_CPU", (9001,), "0" * 16)
    kl.birak()


def test_kilit_cift_baslatma(m, tmp_path):
    a = m.Kilit(tmp_path).al()
    with pytest.raises(m.Durdur, match="başka bir oturum"):
        m.Kilit(tmp_path).al()
    a.birak()
    y = tmp_path / "kilit.json"
    y.write_bytes(m.guzel({"im": "x", "makine": "baska", "pid": 1, "zaman": m.time.time()}))
    with pytest.raises(m.Durdur):
        m.Kilit(tmp_path).al()
    y.write_bytes(m.guzel({"im": "x", "makine": "baska", "pid": 1, "zaman": m.time.time() - 1000}))
    b = m.Kilit(tmp_path).al()                               # ölü kilit devralınır
    y.write_bytes(m.guzel({"im": "calan"}))
    with pytest.raises(m.Durdur, match="başka bir oturuma"):
        b.yenile()


def test_kimlik_secimlerden_bagimsiz(m):
    assert m.deney_kimligi("PROVA_CPU", (1,)) == m.deney_kimligi("PROVA_CPU", (1,)) != m.deney_kimligi("GERCEK_T4", (1,))
    assert not set(inspect.signature(m.deney_kimligi).parameters) - {"kip", "tohumlar"}


def test_drive_baglanmazsa_yerele_gecmez_ve_paylasilan_hedef(m, monkeypatch, tmp_path):
    with pytest.raises(m.Durdur, match="Drive bağlanamadı"):
        m.kok_sec("E")
    hedef = tmp_path / ".shortcut-targets-by-id" / "x"
    hedef.mkdir(parents=True)
    (tmp_path / "bag").symlink_to(hedef)
    with pytest.raises(m.Durdur, match="paylaşılan"):
        m.paylasim_denetle(tmp_path / "bag")
    monkeypatch.setattr(m, "etkilesimli", lambda: False)
    assert m.sor("?") == "H" and m.kok_sec("SOR")[1] == "YEREL"


# ───────── GitHub (bellekte sahte servis) ─────────
class SahteGitHub:
    def __init__(self, m, dosyalar=None, bos=False, ad=None):
        self.m, self.b, self.t, self.c, self.uc_, self.yaz = m, {}, {}, {}, None, []
        self.ad, self.araya, self.kaybet, self.kod = ad or m.DEPO_AD, None, None, None
        if not bos:
            self.uc_ = self.commit({k: self.blob(v) for k, v in (dosyalar or {}).items()}, None)

    def blob(self, v):
        i = self.m.git_kimligi(v); self.b[i] = v; return i

    def commit(self, agac, ata):
        a = self.m.sha(json.dumps(agac, sort_keys=True).encode())[:40]; self.t[a] = dict(agac)
        i = self.m.sha((a + str(ata) + str(len(self.c))).encode())[:40]; self.c[i] = (a, ata); return i

    def dosya(self, k):
        return self.b[self.t[self.c[self.uc_][0]][k]]

    def __call__(self, yontem, adres, g):
        import base64 as b64
        assert adres.startswith(self.m.API), adres
        y = adres[len(self.m.API):]
        if self.kod:
            return self.kod, {}
        if yontem != "GET":
            self.yaz.append((yontem, y))
        if y == "": return 200, {"full_name": self.ad, "private": False, "default_branch": "main", "size": 0 if self.uc_ is None else 1}
        if y == "/git/ref/heads/main": return (409, {}) if self.uc_ is None else (200, {"object": {"sha": self.uc_}})
        if y == "/contents/README.md": self.uc_ = self.commit({"README.md": self.blob(b64.b64decode(g["content"]))}, None); return 201, {}
        if y.startswith("/git/trees/"):
            return 200, {"truncated": False, "tree": [{"path": k, "sha": v, "type": "blob"} for k, v in self.t[self.c[y[11:].split("?")[0]][0]].items()]}
        if yontem == "GET" and y.startswith("/git/blobs/"): return 200, {"content": b64.encodebytes(self.b[y[11:]]).decode()}
        if yontem == "GET" and y.startswith("/git/commits/"): return 200, {"tree": {"sha": self.c[y[13:]][0]}}
        if y == "/git/blobs": return 201, {"sha": self.blob(b64.b64decode(g["content"]))}
        if y == "/git/trees":
            a = {**self.t[g["base_tree"]], **{x["path"]: x["sha"] for x in g["tree"]}}
            i = self.m.sha(json.dumps(a, sort_keys=True).encode())[:40]; self.t[i] = a; return 201, {"sha": i}
        if y == "/git/commits":
            i = self.commit(self.t[g["tree"]], g["parents"][0])
            if self.araya: self.araya()
            return 201, {"sha": i}
        if yontem == "PATCH":
            assert g["force"] is False
            if self.kaybet == "once": self.kaybet = None; raise self.m.BaglantiKoptu("koptu")
            if self.c[g["sha"]][1] != self.uc_: return 422, {}
            self.uc_ = g["sha"]
            if self.kaybet == "sonra": self.kaybet = None; raise self.m.BaglantiKoptu("koptu")
            return 200, {}
        return 404, {}


@pytest.fixture
def bitmis(m, tmp_path, monkeypatch):
    """Sahte tepkiyle 'gerçek kip' yolu. Kilitli tohumlar yerine prova tohumu; sonuç hiçbir yere taşınmaz."""
    monkeypatch.setattr(m, "KILITLI_TOHUMLAR", (9001,))
    monkeypatch.setattr(m, "IZINLI_AD", re.compile(m.IZINLI_AD.pattern.replace("431", "9001")))
    monkeypatch.setattr(m, "gpu_denetle", lambda: "SAHTE T4")
    k = dict(KIP="GERCEK_T4", DRIVE="H", kok=tmp_path / "kok")
    r = m.ana(GITHUB_YAYIN="H", tepki_kaynagi=sahte_tepki, **k)
    assert r["makbuz"]["durum"] == "KAPALI"
    for ad in ("gpu_denetle", "qwen_tablosu", "deneyi_yap", "kitaplik_kur"):
        monkeypatch.setattr(m, ad, lambda *a, _a=ad, **k: pytest.fail("Yayın kipinde çağrıldı: " + _a))
    return m, k, Path(r["dizin"])


def yayimla(m, k, g, **ek):
    return m.ana(SADECE_GITHUB="E", baglayici=lambda: g and m.GitHub("ghp" + "_" + "Z" * 36, g), **{**k, **ek})["makbuz"]


def test_yayin_tam_akis_tekrar_ve_readme_koruma(bitmis, capsys):
    m, k, d = bitmis
    once = {y: y.read_bytes() for y in d.rglob("*") if y.is_file() and "yayin" not in y.parts and y.name != "oturum.json"}
    g = SahteGitHub(m, {"README.md": "# Benim başlığım\n\nMetnim.\n".encode(), "baska.txt": b"dokunma"})
    b = yayimla(m, k, g)
    assert b["durum"] == "YAYIMLANDI" and b["commit"] == g.uc_ and b["url"].startswith(m.DEPO_URL + "/tree/")
    r = g.dosya("README.md").decode()
    assert r.startswith("# Benim başlığım\n\nMetnim.\n") and r.count(m.BAS) == 1 and g.dosya("baska.txt") == b"dokunma"
    n = len(g.c)
    b2 = yayimla(m, k, g)
    assert b2["durum"] == "ZATEN_YAYINDA" and len(g.c) == n   # aynı içerik yeni commit üretmez
    b3 = yayimla(m, k, g, TEMIZ_AG_YAYIN="E")
    adlar = [x for x in g.t[g.c[g.uc_][0]] if "temiz_ag" in x]
    assert b3["durum"] == "YAYIMLANDI" and len(adlar) == 12 + 2
    tum = b"".join(g.dosya(x) for x in g.t[g.c[g.uc_][0]])
    for yasak in (b"ozel/", b"oturum.json\"", b"gunluk"):
        assert not any(yasak in x.encode() for x in g.t[g.c[g.uc_][0]])
    assert b"Z" * 36 not in tum and "Z" * 36 not in capsys.readouterr().out
    assert all(y.read_bytes() == v for y, v in once.items())  # eğitim kaydı değişmedi
    assert not any(b"Z" * 36 in y.read_bytes() for y in d.rglob("*") if y.is_file())


def test_yayin_bos_depo_ve_kayip_yanit(bitmis):
    m, k, d = bitmis
    g = SahteGitHub(m, bos=True); g.kaybet = "sonra"
    assert yayimla(m, k, g)["durum"] == "YAYIMLANDI" and g.dosya("README.md").startswith(b"# Qwen-H3-Memory-\n")
    n = len(g.c)
    assert yayimla(m, k, g)["durum"] == "ZATEN_YAYINDA" and len(g.c) == n
    g2 = SahteGitHub(m, {"README.md": b"# x\n"}); g2.kaybet = "once"; uc = g2.uc_
    assert yayimla(m, k, g2)["durum"] == "GITHUB_HATA" and g2.uc_ == uc
    assert yayimla(m, k, g2)["durum"] == "YAYIMLANDI"


def test_yayin_cakisma_yetki_yanlis_hedef_anahtarsiz(bitmis):
    m, k, d = bitmis
    g = SahteGitHub(m, {"README.md": b"# x\n"})

    def baskasi():
        g.uc_ = g.commit({"README.md": g.blob(b"# baskasi yazdi\n")}, g.uc_)
    g.araya = baskasi
    assert yayimla(m, k, g)["durum"] == "CAKISMA" and g.dosya("README.md") == b"# baskasi yazdi\n"
    bozuk = SahteGitHub(m, {"README.md": ("# x\n" + m.BAS + "\n").encode()})
    assert yayimla(m, k, bozuk)["durum"] == "GITHUB_HATA" and not bozuk.yaz
    yanlis = SahteGitHub(m, {}, ad="ceceli33/Dibekgoz")
    assert yayimla(m, k, yanlis)["durum"] == "GITHUB_HATA" and not yanlis.yaz
    y403 = SahteGitHub(m, {}); y403.kod = 403
    assert yayimla(m, k, y403)["durum"] == "GITHUB_HATA"
    assert yayimla(m, k, None)["durum"] == "GITHUB_BEKLIYOR" and (d / "TAMAM.json").exists()
    assert (d / "yayin" / "QHM_TEST001_acik.zip").exists()


def test_kaynakta_baska_yazma_hedefi_yok():
    kod = (BURASI / "QHM_TEST001_T4.py").read_text("utf-8")
    assert set(re.findall(r"api\.github\.com/repos/[\w\-]+/[\w\-]+", kod)) == {"api.github.com/repos/ceceli33/Qwen-H3-Memory-"}
    assert '"force": True' not in kod and "DIBEKGOZ_TOKEN" not in kod and "pickle" not in kod.replace("allow_pickle", "")


def test_yayin_taramasi_yetkisiz_dosya_anahtar_ve_bag(tmp_path):
    q.tarama("SONUC.md", b"temiz")
    for ad, v in (("ozel/tepki.npz", b""), ("sonuc.json", b'{"y":"/content/drive/x"}'), ("SONUC.md", ("ghp" + "_" + "a" * 36).encode()),
                  ("SONUC.md", ("h" + "f_" + "a" * 34).encode()), ("SONUC.md", ("/ho" + "me/ali").encode()), ("SONUC.md", b"ali@" + b"ornek.com"),
                  ("SONUC.md", b"\xff\xfe"), ("../SONUC.md", b"x"), ("temiz_ag/431_A_EN_IYI.npz", b"")):
        with pytest.raises(q.Durdur):
            q.tarama(ad, v)
    (tmp_path / "SONUC.md").symlink_to(BURASI / "requirements.txt")
    with pytest.raises(q.Durdur, match="sembolik"):
        q.paket_oku(tmp_path)


def test_prova_ve_gecersiz_sonuc_yayimlanmaz(m, tmp_path, bitmis):
    _, _, d = bitmis
    s = json.loads((d / "TEST001.json").read_text("utf-8"))
    q.acik_sonuc(s)
    for ek in ({"kip": "PROVA_CPU"}, {"gecersizlik": ["x"]}, {"model": None}):
        with pytest.raises(q.Durdur):
            q.acik_sonuc({**s, **ek})
    with pytest.raises(m.Durdur):
        m.ana("PROVA_CPU", "H", "H", SADECE_GITHUB="E", kok=tmp_path)


# ───────── Hüküm ─────────
def yapay(pp, sifir=.5, cev=1., temiz=True, donuk=20, guclu=20):
    d = {"sifirlama": sifir, "cevirme": cev, "temiz_eslesme": temiz, "geri_takma": True}
    return {str(t): {"persistent_pair": p, "pp_donuk": donuk, "pp_guclu": guclu, "A": d, "B": d} for t, p in zip((1, 2, 3), pp)}


def test_hukum_1():
    h = lambda **k: q.hukum1(yapay(**k), (1, 2, 3))
    assert h(pp=(48, 50, 64)) ["hukum"] == "OLUMLU"
    assert h(pp=(47, 64, 64))["hukum"] == h(pp=(64,) * 3, sifir=.51)["hukum"] == h(pp=(64,) * 3, cev=.74)["hukum"] == \
        h(pp=(64,) * 3, temiz=False)["hukum"] == "ESIK_ALTI"
    assert h(pp=(50,) * 3)["ic_temsil_gerekli"] is True
    assert h(pp=(50,) * 3, donuk=50)["ic_temsil_gerekli"] is h(pp=(50, 60, 64), guclu=50)["ic_temsil_gerekli"] is False


def test_hukum_2():
    f = lambda qt, **k: q.hukum2({**{c: yapay((50, 50, 50)) for c in q.KOLLAR}, "Q_TEPKI": yapay(qt), **k}, (1, 2, 3))
    assert f((54, 55, 60))["hukum"] == "PILOT_OLCUTU_GECTI"
    assert f((54, 53, 60))["hukum"] == "EK_YARAR_GOSTERILMEDI"
    x = f((64,) * 3, BASIT_SONUC=yapay((64, 64, 61)))
    assert x["hukum"] == "EK_YARAR_GOSTERILMEDI" and len(x["tavan"]) == 3
    assert f((50,) * 3)["basit_sonuc_en_az_esit"]


def test_teknik_gecersizlik(bitmis):
    m, _, d = bitmis
    k = json.loads((d / "TEST001.json").read_text("utf-8"))["kollar"]
    assert m.butunluk(k, (9001,)) == []
    k["KIMLIK"]["9001"]["A"]["guncelleme"] += 1
    k["Q_TEPKI"]["9001"]["B"]["temiz_eslesme"] = False
    assert len(m.butunluk(k, (9001,))) == 2


# ───────── Teslim ─────────
def test_defter_tek_kaynaktan_ve_temiz():
    d = {n: (BURASI / n).read_text("utf-8") for n in (q.DOSYA_PY, q.DOSYA_TEST, q.DOSYA_REQ, q.DOSYA_OKU)}
    metin = (BURASI / q.DOSYA_NB).read_text("utf-8")
    assert metin == q.defter_uret(d) and (BURASI / q.DOSYA_PLAN).read_text("utf-8") == q.PLAN_METNI
    kod = [h for h in json.loads(metin)["cells"] if h["cell_type"] == "code"]
    assert len(kod) == 1 and kod[0]["outputs"] == [] and kod[0]["execution_count"] is None
    ad = {}
    exec(compile("".join(kod[0]["source"]).rsplit("\nimport hashlib, importlib.util", 1)[0], "defter", "exec"), ad)
    assert ad["_D"] == d and (ad["KIP"], ad["DRIVE"], ad["GITHUB_YAYIN"]) == ("GERCEK_T4", "SOR", "SOR")


def test_defter_hucresi_calisir(tmp_path):
    """Hücreyi yeni süreçte çalıştırır; gömülü kaynağa dokunmaz, yalnız ayarı ve bütçeyi kısar."""
    kod = "".join(next(h for h in json.loads((BURASI / q.DOSYA_NB).read_text("utf-8"))["cells"] if h["cell_type"] == "code")["source"])
    ayrac = "\nimport hashlib, importlib.util"
    govde, son = kod.replace('KIP = "GERCEK_T4"', 'KIP = "PROVA_CPU"', 1).rsplit(ayrac, 1)
    son = son.replace("'/content' if pathlib.Path('/content').is_dir() else '.'", "'.'").replace(
        "\ntry:\n", "\nqhm.AYAR.update(deneme_sayisi=4, deneme_adim=1, pekistirme_adim=2)\n"
        "qhm.PROVA_TOHUMLARI, qhm.YEREL_KOK = (9001,), 'kayit'\ntry:\n")
    (tmp_path / "hucre.py").write_text(govde + ayrac + son, "utf-8")
    s = subprocess.run([sys.executable, "hucre.py"], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert "Test hükmü" in s.stdout and "DURDU" not in s.stdout, s.stdout[-800:] + s.stderr[-1500:]
    k = next(tmp_path.glob("**/prova/*/K*"))
    assert (k / "TAMAM.json").exists() and {y.name for y in (k / "kod").iterdir()} == set(q.KAYNAK_ACIK)
    (tmp_path / "bozuk.py").write_text(govde.replace("SURUM = ", "SURUM  = ", 1) + ayrac + son, "utf-8")
    s = subprocess.run([sys.executable, "bozuk.py"], cwd=tmp_path, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    assert "Gömülü kaynak değişmiş" in s.stderr
