"""QHM TEST011 REV1. Dört mekanizmanın eşli deneyleri. Her iş = köken x dünya x takvim x mekanizma; bütün kollar aynı olayları, teslim şansını ve keşfi görür."""
import copy
import io
import json
import numpy as np
import deney10 as t10
import oruntu as o
import veri as V

q, kontrol = V.q, V.kontrol
TAKVIM = (0, 1, 2)
AKTARIM_T = ((96, 528, 512), (144, 640, 576), (192, 752, 640))      # O1, N1, uzun O2
BOZUK = 5                                                           # BOZ akışında N1'in son devreleri
DEGISIM_T, DEGISIM_AN, DEGISIM_N = ((96, 576), (144, 640), (192, 704)), (6, 10, 14), 40
BAG_T = ((96, 528, 352), (144, 640, 384), (192, 752, 416))
BUDAMA_T = ((96, 512, 768, 256), (144, 576, 768, 256), (192, 640, 768, 256))
SES11, SES10 = (.6, .4), (.55, .45)
ONAY = dict(demet=64, en_cok=6, A=2.5, geri=3., ara=2)
YON = dict(esik=3., pay=.05)
SIS = .25                                                           # kapı açılınca belirsizliğin ön değere göre artışı
ISLER = ["D0_sayilar", "D1_431_A_ILK", "D1_431_A_UYUM"] + [f"{m}_{a}_{t}" for t in TAKVIM for m in ("M3", "M4", "M2", "M1") for a in V.KOPYALAR]
JOBS = ISLER


def tohum(mek, kopya, takvim, panel=0):
    """A ve B aynı olayları paylaşır; köken, takvim ve panel ayrı akıştır."""
    return V.TOHUM + 1000 * mek + 100 * V.KOKENLER.index(int(kopya.split("_")[0])) + 10 * takvim + panel


class T10Kol:
    """TEST010 ağı değiştirilmeden: ACIK, IZ, BUYU, RAST çıpaları."""

    def __init__(self, ad, eslesme=()):
        self.g, self.t, self.eslesme = t10.Net(ad, 192), 0, set(eslesme)

    def oku(self, m, z, x):
        return self.g.read(m, z)

    def kalici(self, m, z, x):
        return self.g.read(m, z, True)

    def karar(self, m, z, x, stok):
        return self.g.read(m, z)

    def ogren10(self, b, r, eylem, y):
        self.g.update(b["z"][r], b["h"][r], self.g.read(b["m"][r], b["z"][r]), eylem, b["iz"][r], y, self.t, self.t in self.eslesme)
        self.t += 1


def oyna(net, S, d, T=None, hedef="N", olc=(), kayit=None, cv=None, ilk=None):
    """Bölümleri sırayla yaşat. olc: {(bölüm, devre)} canlı ölçü anları. Dönen: ölçüler ve yaşam özeti."""
    cv = cv or q.q6.Cevre6(16)
    e, odul, olum = {}, [], 0
    for i, b in enumerate(S):
        for r in range(len(b["m"])):
            m, z, x = b["m"][r], b["z"][r], b["x"][r]
            a = V.sec(b, r, net.karar(m, z, x, cv.stok))
            if ilk is not None and not odul:
                ilk.add(a.tobytes())
            y, k = V.yasat(cv, b, r, d, a)
            olum += k
            odul.append(float(y.mean()))
            if isinstance(net, T10Kol):
                net.ogren10(b, r, a, y)
            else:
                net.ogren(m, z, x, 2. * a - 1, y)
            if (i, r) in olc:
                e[f"{i}_{r + 1}"] = V.puan(net.oku, T, hedef)
        if T is not None:
            o_ = getattr(net, "kalici", net.oku)
            e["son%d" % i] = [V.puan(o_, T, hedef), V.puan(o_, T, "O")]
        if kayit:
            kayit(i, net)
    return {**e, "olum": olum, "odul": float(np.mean(odul)), "odul_son": float(np.mean(odul[-10:])), "tur": 16 * len(odul)}


ERKEN = {(1, r) for r in (0, 3, 7, 15)}


def erken(e):
    return float(np.mean([e[f"1_{r}"] for r in (1, 4, 8, 16)]))


def aktarim(w, okur, t, d, sira, takvim, T, durum):
    """M1. Kollar: TEST010 ACIK ve IZ; yeni ağda {doğrudan, doğrulanmış aktarım} x {iz okunur, okunmaz}; seçimsiz ve kapalı."""
    c = {}
    for p, ad in enumerate(("DUZ", "BOZ")):
        n = AKTARIM_T[takvim]
        ters = range(n[1] // 16 - BOZUK, n[1] // 16) if ad == "BOZ" else ()
        S = [V.bolum(okur, t, sira, 60 + i, "ONO"[i], n[i], ters=ters if i == 1 else ()) for i in range(3)]
        ilk, R, plan = set(), {}, None
        for kol in ("ACIK", "IZ", "DOGRUDAN", "DOGRUDAN_IZ", "ONERI", "ONERI_IZSIZ", "SECIMSIZ", "KAPALI"):
            N = T10Kol(kol) if kol in ("ACIK", "IZ") else o.Aktaran(kol.replace("_IZSIZ", ""), kol != "ONERI_IZSIZ", plan)
            ara = {}

            def kayit(i, net, ara=ara):
                if i == 0 and isinstance(net, o.Aktaran):
                    ara["geri"] = net.a.w.copy()
            R[kol] = e = oyna(N, S, d, T, "N", ERKEN, kayit, ilk=ilk)
            e["erken"] = erken(e)
            canli = N.oku if isinstance(N, T10Kol) else N.a.oku
            e["O2_canli"] = V.puan(canli, T, "N")
            if isinstance(N, o.Aktaran):
                e.update(devir=float(np.sum(N.devir)), ozdeslik=N.ozdes, hesap=N.a.hesap)
                if kol == "ONERI":
                    plan = N.devir
                    f = N.a.f
                    e["okuma"] = {"iz_acik": V.puan(N.a.oku, T, "N"), "iz_sifir": V.puan(N.kalici, T, "N"),
                                  "aktarim_geri": V.puan(lambda m, z, x: m + z @ ara["geri"], T, "N")}
                    e["okuma"]["temiz_surec"] = temiz_surec(okur, t, d, N.a.w, T)
                    N.a.f = 0 * f
                    kontrol(V.puan(N.a.oku, T, "N") == e["okuma"]["iz_sifir"], "İz silme okuması uyuşmadı")
                    N.a.f = f
                    sakla(durum, f"{ad}/ONERI", N.a)
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
        s = R["SECIMSIZ"]["devir"] / max(R["ONERI"]["devir"], 1e-12)
        R["ONERI"]["butce_orani"] = float(s)
        c[ad] = R
    return c


def temiz_surec(okur, t, d, w, T):
    """Yalnız kalıcı ağırlık, donmuş ağ ve ölçekleme yeni bir Python sürecinde diskten okunur; kararlar bit bit karşılaştırılır."""
    import subprocess, sys, tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as k:
        y = Path(k) / "durum.npz"
        np.savez(y, w=w, D=T["N"][4], **{"ag/" + a: b for a, b in okur.w.items()}, **{"ok/" + a: b for a, b in okur.durum().items()})
        s = subprocess.run([sys.executable, str(Path(__file__).with_name("temiz_oku.py")), str(y)], capture_output=True)
        kontrol(s.returncode == 0, "Temiz süreç açılamadı " + s.stderr.decode()[-300:])
    v = np.frombuffer(s.stdout, np.float64)
    m, z, x, dogru = T["N"][:4]
    kontrol(np.abs(v - (m + z @ w)).max() < 1e-9, "Temiz süreç okuması farklı")
    return float(100 * np.mean((v > 0) == dogru))


def sakla(durum, on, a, P=True, arsiv=()):
    """Yeniden kurulabilir ağ durumu: ağırlık, merkez, kimlik; belirsizliğin üst üçgeni (simetriktir); susturulmuş gruplar."""
    durum.update({f"{on}/{k}": v for k, v in a.durum().items() if k != "P"})
    if P:
        durum[on + "/P_ust"] = a.P[np.triu_indices(len(a.w))]
    for i, r in enumerate(arsiv):
        durum.update({f"{on}/arsiv{i}/{k}": v for k, v in r.items()})


def kur_durum(z, on):
    """sakla ile yazılan kaydı yeniden etkin ağa çevirir. Dönen: ağ, arşiv listesi."""
    a = o.Ag()
    a.C, a.kid, a.w = z[on + "/C"], z[on + "/kid"], z[on + "/w"]
    a.f, n = z.get(on + "/f"), len(a.w)
    a.P = np.zeros((n, n))
    a.P[np.triu_indices(n)] = z[on + "/P_ust"]
    a.P = np.triu(a.P) + np.triu(a.P, 1).T
    a.son_kid = int(a.kid.max(initial=-1)) + 1
    ars = []
    while f"{on}/arsiv{len(ars)}/kid" in z:
        ars.append({k: z[f"{on}/arsiv{len(ars)}/{k}"] for k in ("kid", "C", "w", "P", "A", "kalan", "sira")})
    return a, ars


def ac(a):
    """Kapı açıldı: bütün bağlar biraz daha öğrenmeye açık olur."""
    a.P = a.P + SIS * np.diag(np.r_[np.full(a.n, o.AYAR["p_dogrusal"]), np.full(len(a.w) - a.n, o.AYAR["p_hucre"])])


DEDEKTOR = [(k, s) for k in ("HATA", "SABIT", "UYAR", "YON") for s in (12, 48)]
DUNYA = {"sabit": (0, 0), "gurultu": (0, 1), "degisim": (1, 0), "degisim_gurultu": (1, 1)}


def degisim(w, okur, t, d, sira, takvim, T, durum):
    """M2. Aynı ön geçmişten dört dünya. Dedektör ve açık kalma süresi ayrı değişir. Dış kontroller: SUREKLI, DONUK, KAHIN (gerçek anı bilir) ve ESIT_BUTCE (YON'un açılış sayısı, rastgele anlar)."""
    n = DEGISIM_T[takvim]
    S = [V.bolum(okur, t, sira, 60 + i, "ON"[i], n[i]) for i in range(2)]
    N, cv0 = o.Buyur("RAST", demet=64, zaman=(10, 14, 18), son_buyume=18, tohum=sira), q.q6.Cevre6(16)
    on = oyna(N, S, d, T, "N", cv=cv0)
    ana, anahtar = N.a, durum_ozeti(N.a, cv0)
    R, r0 = {"on_gecmis": on["son1"], "an": DEGISIM_AN[takvim]}, np.random.default_rng([sira, 5])
    sakla(durum, "ON_GECMIS", ana)
    for dn, (deg, gur) in DUNYA.items():
        an = DEGISIM_AN[takvim]
        b = V.bolum(okur, t, sira, 62, "N", DEGISIM_N * 16, "UYUM" if deg else "", gurultu=SES11 if gur else None, an=an)
        esli = [V.q.sha(np.ascontiguousarray(b[k][:an] if k in ("u", "v") else b[k]).tobytes()) for k in ("D", "kesif", "iz", "u", "v")]
        kontrol(R.setdefault("esli", esli) == esli, "Dallar eşli değil")
        R[dn], ilk = {}, set()
        kollar = [(f"{k}{s}", o.Dedektor(k, s, **(YON if k == "YON" else {}))) for k, s in DEDEKTOR]
        kollar += [("SUREKLI", o.Dedektor("SUREKLI", 0)), ("DONUK", o.Dedektor("YOK", 0)), ("KAHIN48", o.Dedektor("PLAN", 48, plan=(an,) if deg else ())), ("ESIT_BUTCE", None)]
        for kol, D in kollar:
            if D is None:
                k = R[dn]["YON48"]["alarm"]
                D = o.Dedektor("PLAN", 48, plan=r0.choice(DEGISIM_N, len(k), replace=False).tolist())
            a, cv = ana.kopya(), copy.deepcopy(cv0)
            kontrol(durum_ozeti(a, cv) == anahtar, "Dal başlangıcı farklı")
            ort, acik, odul, olum, adim = on["odul_son"], [], [], 0, 0
            for r in range(DEGISIM_N):
                m, h, z, x = b["m"][r], b["h"][r], b["z"][r], b["x"][r]
                ey = V.sec(b, r, a.oku(m, z, x))
                if not r:
                    ilk.add(ey.tobytes())
                y, k = V.yasat(cv, b, r, d, ey)
                olum += k
                odul.append(float(y.mean()))
                e = 2. * ey - 1
                acik.append(D.acik())
                if acik[-1]:
                    a.ogren(m, z, x, e, y)
                    adim += 1
                if D.gor(a, m, h, z, x, b["iz"][r], e, y, ort):
                    ac(a)
                ort = .9 * ort + .1 * float(y.mean())
            al = [i for i in D.alarm if not deg or i >= an]
            R[dn][kol] = {"acik": 100 * float(np.mean(acik)), "alarm": D.alarm, "bin_turda": 1000 * len(D.alarm) / (16 * DEGISIM_N), "ilk_yanlis": None if deg or not al else 16 * (al[0] + 1), "erken_alarm": len(D.alarm) - len(al),
                          "yakaladi": bool(deg and al and al[0] < an + 20), "gecikme": 16 * (al[0] - an + 1) if deg and al and al[0] < an + 20 else None, "odul": float(np.mean(odul)), "olum": olum, "adim": adim,
                          "son": [V.puan(a.oku, T, "U" if deg else "N"), V.puan(a.oku, T, "O")]}
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
    return R


def durum_ozeti(a, cv):
    import hashlib
    h = hashlib.sha256()
    for v in (a.w, a.P, a.C, a.kid, cv.stok, cv.dogum):
        h.update(np.ascontiguousarray(v).tobytes())
    return h.hexdigest()


def bag_ozeti(N, T, hedef):
    k = [x for x in N.olay if x["tur"] in ("kabul", "ret")]
    c = {"dogan": N.dogan, "kabul": sum(x["bag"] for x in k if x["tur"] == "kabul"), "ret": sum(x["bag"] for x in k if x["tur"] == "ret"), "yasayan": len(N.a.kid), "olay": N.olay,
         "hesap": N.a.hesap + (N.d["a"].hesap - N.d["h0"] if N.d else 0), "bellek": int(len(N.a.w) ** 2 + len(N.a.w) + N.a.C.size)}
    c["sinanan_kalan"] = c["dogan"] - c["kabul"] - c["ret"]
    if len(N.a.kid):                                             # dış denetim: kabul edilen bağlar çıkarılsa
        a = N.a.kopya()
        a.sustur(a.kid.copy())
        c["cikarma"] = V.puan(N.a.oku, T, hedef) - V.puan(a.oku, T, hedef)
        b = N.a.kopya()
        b.w[b.n:] = 0
        c["kesme"] = V.puan(N.a.oku, T, hedef) - V.puan(b.oku, T, hedef)
        c["agirlik"] = float(np.abs(N.a.w[N.a.n:]).mean())
    return c


def bag(w, okur, t, d, sira, takvim, T, durum, wu):
    """M3. ILK ve UYUM öğrenme, SES yalnız gürültü (TEST010 düzeyi). BUYUMEZ, HEMEN (onaysız), ONAY, RAST (aynı devre ve sayı), SABIT (baştan eş kapasite), TEST010 BUYU ve RAST."""
    R, n = {}, BAG_T[takvim]
    for p, ad in enumerate(("ILK", "UYUM", "SES")):
        w_, ok, T_ = (w, okur, T) if ad == "ILK" else wu
        if ad == "SES":
            S = [V.bolum(ok, t, sira + p, 60 + i, "O", n[i], gurultu=SES10 if i == 1 else None) for i in range(3)]
        else:
            S = [V.bolum(ok, t, sira + p, 60 + i, "ONO"[i], n[i], ad) for i in range(3)]
        hedef, ilk, r = {"ILK": "N", "UYUM": "U", "SES": "O"}[ad], set(), {}

        def kos(kol, N):
            r[kol] = e = oyna(N, S, d, T_, hedef, ERKEN, ilk=ilk)
            e["erken"] = erken(e)
            if isinstance(N, T10Kol):
                e["bag"] = {"dogan": len(N.g.ids), "kabul": len(N.g.ids), "ret": 0, "yasayan": len(N.g.ids), "olay": N.g.when, "tavan": 16 * (N.g.when[11] + 1) if len(N.g.ids) >= 12 else None}
            else:
                e["bag"] = bag_ozeti(N, T_, hedef)
            return N
        kos("BUYUMEZ", o.Buyur("YOK", tohum=sira))
        N = kos("ONAY", o.Buyur("ONAY", tohum=sira, **ONAY))
        zaman, k = [x["devre"] for x in N.olay if x["tur"] == "kabul"], len(N.a.kid)
        sakla(durum, f"{ad}/ONAY", N.a)
        if k:
            kos("RAST", o.Buyur("RAST", demet=ONAY["demet"], zaman=zaman, tohum=sira))
            e = [V.bolum(ok, t, V.KAL_TOHUM + 1, 40 + i, a, 256) for i, a in enumerate("ON")]
            X = np.concatenate([b["x"].reshape(-1, 24) for b in e])
            kos("SABIT", o.Buyur("YOK", merkez=X[np.random.default_rng([sira, 4]).permutation(len(X))[:k]], tohum=sira))
            kontrol(r["RAST"]["bag"]["yasayan"] == k == r["SABIT"]["bag"]["yasayan"], "Büyüme bütçesi eşit değil")
        else:                                                    # hiç bağ yok: iki kapasite kontrolü BUYUMEZ ile aynı ağdır
            r["RAST"], r["SABIT"] = copy.deepcopy(r["BUYUMEZ"]), copy.deepcopy(r["BUYUMEZ"])
        r["ayirt_edici"] = bool(k)
        kos("HEMEN", o.Buyur("HEMEN", tohum=sira, demet=ONAY["demet"], en_cok=ONAY["en_cok"], ara=ONAY["ara"]))
        g = kos("BUYU10", T10Kol("BUYU"))
        kos("RAST10", T10Kol("RAST", g.g.when))
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
        R[ad] = r
    return R


def bag_yalniz_o(w, t, d, sira, takvim):
    """N ortamı ön maruziyeti denetimi: ölçekleme yalnız O örneklerinden. Aynı ILK akışı."""
    ok = V.Okur(w, t, "O")
    T, n = V.olcu(ok, t, d, V.TOHUM), BAG_T[takvim]
    S = [V.bolum(ok, t, sira, 60 + i, "ONO"[i], n[i], "ILK") for i in range(3)]
    return {k: oyna(o.Buyur(kip, tohum=sira, **kw), S, d, T, "N") for k, kip, kw in (("BUYUMEZ", "YOK", {}), ("ONAY", "ONAY", ONAY))}


def budama(w, okur, t, d, sira, takvim, T, durum):
    """M4. 2x2: {onaylı, onaysız büyüme} x {budamasız, ÖNERİ}; onaysız ağda eş sayılı RASTGELE, KUCUK, KULLANIM. O1, N1, uzun O2 (N hiç görülmez), nadir N dönüşü."""
    n, R, kapan = BUDAMA_T[takvim], {}, 40
    S = [V.bolum(okur, t, sira, 60 + i, "ONON"[i], n[i]) for i in range(4)]
    olc = {(3, r) for r in (0, 1, 3, 7, 15)}
    for buy in ("HEMEN", "ONAY"):
        kw = dict(demet=64, en_cok=4, ara=4) if buy == "HEMEN" else ONAY
        ilk, plan, R[buy] = set(), {}, {}
        for bak in ("YOK", "ONERI") + (("RASTGELE", "KUCUK", "KULLANIM") if buy == "HEMEN" else ()):
            N = o.Buyur(buy, tohum=sira, son_buyume=kapan, bakim=None if bak == "YOK" else bak, plan=plan, **kw)
            N.en_az = 64 if buy == "HEMEN" else 16             # onaylı ağ küçüktür; budanabilecek bir demet kalsın
            iz, kayitli = [], {}

            def kayit(i, net):
                kayitli[i] = net.a.kopya()
            ogr = N.ogren

            def ogren(*v, N=N, iz=iz, ogr=ogr):
                iz.append((len(N.a.w), len(N.d["a"].w) if N.d else 0, sum(a["P"].size + a["A"].size + a["C"].size + len(a["w"]) for a in N.arsiv), len(N.a.w) ** 2))
                ogr(*v)
            N.ogren = ogren
            e = R[buy][bak] = oyna(N, S, d, T, "N", olc, kayit, ilk=ilk)
            iz = np.array(iz)
            sus = [x for x in N.olay if x["tur"] in ("sustu", "sus_ret", "dondu", "don_ret")]
            if bak == "ONERI":
                plan = {}
                for x in sus:
                    if x["tur"] == "sustu":
                        plan[x["devre"]] = x["bag"]
                e["net_bag_farki"] = sum(x["bag"] for x in sus if x["tur"] == "dondu")
            e.update(bag_tur=int(16 * iz[kapan:, 0].sum()), golge_tur=int(16 * iz[kapan:, 1].sum()), arsiv_tepe=int(iz[:, 2].max()), etkin_bellek_son=int(iz[-1, 3]), arsiv_son=int(iz[-1, 2]),
                     hesap=N.a.hesap, etkin=len(N.a.kid), arsivde=sum(len(a["kid"]) for a in N.arsiv), olay=N.olay, bag_egri=iz[:, 0].tolist())
            taban = e["son1"][0] - 2
            c = [(r + 1) for r in (0, 1, 3, 7, 15) if e[f"3_{r + 1}"] >= taban]
            e["canlanma"] = 0 if e["son2"][0] >= taban else (16 * c[0] if c else None)
            if bak != "YOK":
                a = N.a.kopya()                                  # dış denetim: sonradan canlandırma (zaman geri sarılmaz)
                for ars in N.arsiv[::-1]:
                    a.geri_tak(ars)
                e["sonradan"] = [V.puan(a.oku, T, "N") - V.puan(N.a.oku, T, "N"), V.puan(a.oku, T, "O") - V.puan(N.a.oku, T, "O")]
                k, a = min(32, len(N.a.kid)), N.a.kopya()        # anlık kopya: sustur, hemen geri tak
                a.geri_tak(a.sustur(o.budama_sec(a, k, "RASTGELE", np.random.default_rng(0))))
                e["anlik"] = [float(np.abs(a.w - N.a.w).max()), float(np.abs(a.P - N.a.P).max()), bool(np.array_equal(a.kid, N.a.kid) and np.array_equal(a.C, N.a.C)),
                              bool(all(np.array_equal(a.oku(*T[p][:3]) > 0, N.a.oku(*T[p][:3]) > 0) for p in "NO"))]
            sakla(durum, f"{buy}/{bak}", N.a, bak == "ONERI", N.arsiv if bak == "ONERI" else ())
        kontrol(len(ilk) == 1, "İlk kararlar eşit değil")
    return R


# ───────── TEST010 denetimi ─────────
from arsiv import kaynak
BEKLENEN = {"IZ-ACIK erken": (1.35, 2.02), "IZ canlı-izsiz erken": (1.52, 1.73), "KORU-KARISIK O2": (4.86, .95), "BUYU-RAST N1": (.17, -1.00), "BIRLIKTE-ACIK O2": (-1.52, -2.02)}


def _kodla(v):
    return (json.dumps(v, ensure_ascii=False, sort_keys=True, allow_nan=False, indent=1) + "\n").encode()


def hazirla(proje):
    """TEST010'un doğrulanmış arşiv zinciri ve TEST010 gerçek koşu kaydı. Her bayt özetle eşlenir; eksik veya farklıysa durur."""
    from pathlib import Path
    k, ozet = kaynak("TEST010", "TAMAM.json", "kimlik.json")
    v = t10.hazirla(proje)
    tam, kim = (k / "TAMAM.json").read_bytes(), (k / "kimlik.json").read_bytes()
    kontrol(q.sha(tam) == ozet["TAMAM.json"] and q.sha(kim) == ozet["kimlik.json"], "TEST010 gerçek koşu damgası beklenenden farklı")
    t, sayi = json.loads(tam), (k / "TEST010.json").read_bytes()
    kontrol(t["deney"] == q.sha(kim) and q.sha(sayi) == t["ozetler"]["TEST010.json"], "TEST010 sayı dosyası değişmiş")
    kontrol({a: b for a, b in json.loads(kim)["kaynaklar"].items()} == {a: q.sha(b) for a, b in v.items()}, "TEST010 başka kaynak ağlarla koşulmuş")
    for ad, ozet in t["birimler"].items():
        b = (k / "birimler" / (ad + ".json")).read_bytes()
        kontrol(q.sha(b) == ozet, ad + " birimi değişmiş")
        b = json.loads(b)
        kontrol(b["sha256"] == q.sha(_kodla(b["icerik"])) and b["icerik"]["olcum"] == json.loads(sayi)["birimler"][ad], ad + " sayı dosyasıyla uyuşmuyor")
        if ad in ("431_A_ILK", "431_A_UYUM"):
            a = (k / "ozel" / (ad + ".npz")).read_bytes()
            kontrol(q.sha(a) == b["icerik"]["ag"], ad + " ağ dosyası değişmiş")
            v["t10_" + ad] = a
    v["t10_sayi"] = sayi
    return v


def denet_sayi(v):
    B = json.loads(v["t10_sayi"])["birimler"]
    kontrol(len(B) == 18 and sum(len(b["kollar"]) for b in B.values()) == 198, "TEST010 birim sayısı")

    def o_(p, kol, f):                                             # iki dünya -> köken -> ortalama
        return float(np.mean([np.mean([f(B[f"{t}_{d}_{p}"]["kollar"][kol]) for d in "AB"]) for t in t10.ORIGINS]))
    er = lambda i: lambda r: float(np.mean([r["olcum"][k][i] for k in ("erken16", "erken64", "erken128", "erken256")]))
    ol = lambda k, i=2: lambda r: r["olcum"][k][i]
    P = ("ILK", "UYUM")
    F = {"IZ-ACIK erken": [o_(p, "IZ", er(0)) - o_(p, "ACIK", er(0)) for p in P], "IZ canlı-izsiz erken": [o_(p, "IZ", er(0)) - o_(p, "IZ", er(2)) for p in P],
         "KORU-KARISIK O2": [o_(p, "KORU", ol("O2")) - o_(p, "KARISIK", ol("O2")) for p in P], "BUYU-RAST N1": [o_(p, "BUYU", ol("N1")) - o_(p, "RAST", ol("N1")) for p in P],
         "BIRLIKTE-ACIK O2": [o_(p, "BIRLIKTE", ol("O2")) - o_(p, "ACIK", ol("O2")) for p in P], "KORU-ACIK eski görev": [o_(p, "KORU", ol("O2", 3)) - o_(p, "ACIK", ol("O2", 3)) for p in P]}
    sap = [abs(a - b) for k, z in BEKLENEN.items() for a, b in zip(F[k], z)] + [abs(F["KORU-ACIK eski görev"][0] + 1.99)]
    g = {"UYAR_acik": o_("SES", "UYAR", lambda r: r["acik"]), "SABIT_acik": o_("SES", "SABIT", lambda r: r["acik"]), "BUYU_bag": o_("SES", "BUYU", lambda r: r["bag"]), "BUYU_bag_ikinci": o_("SES", "BUYU", lambda r: r["bag_ikinci"])}
    sap2 = [abs(g["UYAR_acik"] - 82), abs(g["SABIT_acik"] - 56.3), abs(g["BUYU_bag"] - 12), abs(g["BUYU_bag_ikinci"] - 6.2)]
    kontrol(max(sap) <= .0051 and sap2[0] <= .5 and max(sap2[1:]) <= .051, f"TEST010 sayıları talimatla uyuşmuyor {max(sap):.3f} {sap2}")
    return {"birim": 18, "kol": 198, "farklar": F, "gurultu": g, "en_buyuk_sapma": max(sap), "mutlak": {k: {p: [o_(p, k, ol(x)) for x in ("N1", "O2", "N2")] for p in P} for k in t10.ARMS},
            "sinir": "TEST010 arşivi son ağırlık, iz, bağ kimliği, kapı ve dönüşümü saklar; ödül ortalaması, kapı geçmişi, önem, son öneri ve yaşam stokları yoktur. Bu yüzden oradan eğitime devam edilmedi: aynı akış özgün motorla baştan oynatıldı, yeni deneyler ise açıkça yeni eşlenmiş başlangıçla kuruldu."}


def denet_tekrar(ad, v):
    """Özgün TEST010 motoru, aynı kaynak ve akış. Ölçüm, tekil karar ve ağırlık farkı ayrı raporlanır. Son ağ, kayıtlı ölçekleme ve bağlarla salt okunur N2 kontrolünden geçer."""
    veri = {k: x for k, x in v.items() if not k.startswith("t10_")}
    r, ag = t10.kos(ad, veri)
    eski, A, B = json.loads(v["t10_sayi"])["birimler"][ad], q.npz_oku(ag), q.npz_oku(v["t10_" + ad])
    yeni = json.loads(json.dumps(r))
    kontrol(set(A) == set(B) and all(A[k].shape == B[k].shape for k in A), ad + " durum biçimi farklı")
    t, d, p = ad.split("_")
    w = t10.network(f"{t}_{d}", p, veri)
    T = t10.probes(int(t), d, p, w, (B["ort"], B["donusum"]))
    ayni, farkli = True, 0
    for kol in t10.ARMS:
        n = t10.Net("DONUK", 192)
        x, y = copy.copy(n), copy.copy(n)
        for z, s in ((x, A), (y, B)):
            z.w, z.f, z.ids = s[kol + "/w"], s[kol + "/f"], s[kol + "/bag"].tolist()
        ayni &= all(t10.score(y, T[e], True) == eski["kollar"][kol]["olcum"]["N2"][i] for e, i in (("N", 2), ("O", 3)))
        farkli += int(sum(((x.read(*T[e][:2]) > 0) != (y.read(*T[e][:2]) > 0)).sum() for e in "NO"))
    f = [abs(a - b) for kol in t10.ARMS for k in eski["kollar"][kol]["olcum"] for a, b in zip(yeni["kollar"][kol]["olcum"][k], eski["kollar"][kol]["olcum"][k])]
    s = {"olcum_farki": float(max(f)), "kayit_ayni": yeni == eski, "farkli_karar": farkli, "karar_sayisi": int(sum(len(T[e][0]) for e in "NO") * len(t10.ARMS)), "agirlik_farki": float(max(np.abs(A[k] - B[k]).max() for k in A if A[k].size)),
         "kapi_bag_ayni": all(np.array_equal(A[k], B[k]) for k in A if k.endswith(("/kapi", "/bag"))), "son_okuma_ayni": bool(ayni)}
    kontrol(ayni, ad + " kayıtlı son ağ N2 ölçümünü vermedi")
    return s


# ───────── iş dağıtımı ─────────
def kos(ad, veriler):
    if ad == "D0_sayilar":
        r, durum = denet_sayi(veriler), {"bos": np.zeros(1)}
    elif ad.startswith("D1_"):
        r, durum = denet_tekrar(ad[3:], veriler), {"bos": np.zeros(1)}
    else:
        m, t, d, tk = ad.split("_")
        a, tk, mek, durum = f"{t}_{d}", int(tk), int(m[1]), {}
        w = V.ag_sec(a, "ILK", veriler)
        once = q.ag_ozeti(w)
        ok = V.Okur(w, int(t))
        T, sira = V.olcu(ok, int(t), d, V.TOHUM), tohum(mek, a, tk)
        if mek == 3:
            wu = V.ag_sec(a, "UYUM", veriler)
            ou = V.Okur(wu, int(t))
            r = bag(w, ok, int(t), d, sira, tk, T, durum, (wu, ou, V.olcu(ou, int(t), d, V.TOHUM)))
            if tk == 0:
                r["YALNIZ_O"] = bag_yalniz_o(w, int(t), d, sira, tk)
        else:
            r = {1: aktarim, 2: degisim, 4: budama}[mek](w, ok, int(t), d, sira, tk, T, durum)
        kontrol(q.ag_ozeti(w) == once, "Başlangıç ağı değişti")
        durum.update({"okur/" + k: x for k, x in ok.durum().items()})
    r = json.loads(json.dumps(r))
    return r, q.npz_bayt({k: np.asarray(x) for k, x in durum.items()})


def rapor(S, sureler, korundu=None):
    """Dönen: {dosya: bayt}. acik/ altı kimliksiz özettir ve yayımlanmaz."""
    import rapor as R
    from sozlesme import SOZLESME
    kontrol(set(S) == set(ISLER), "Eksik ölçümle rapor üretilmedi")
    H = R.degerlendir(S)
    sure = {"birikimli": float(sum(sureler.values())), "en_uzun": float(max(sureler.values())), "asamalar": sureler}
    a, b = R.csv_yaz(S, H)
    c = {"TEST011.json": _kodla({"surum": "TEST011 REV1", "sozlesme": SOZLESME, "hukumler": H, "sureler": sure, "kaynaklar_korundu": korundu, "birimler": S}), "rapor.md": R.metin(S, H, sure).encode(), "karsilastirma.csv": a, "olcumler.csv": b,
         "acik/ozet.json": _kodla(R.anonim(S, H)), **{"egriler/" + k: x for k, x in R.egriler(S).items()}}
    print("Hükümler")
    for m, h in H.items():
        print(f"  {R.AD[m]}: {h['hukum']}")
    return c
