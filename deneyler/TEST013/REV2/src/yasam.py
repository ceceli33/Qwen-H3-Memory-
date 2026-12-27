"""QHM TEST013. Yaşam sürücüsü: çevre ile öğrenci arasındaki tek kapı. Öğrenciye yalnız m, z, x, kendi eylemi ve toplu sonuç geçer; gizli çevre bilgisi 'cevre' tarafında kalır."""
import json
import time
import numpy as np
import kayit
import veri as V
from ogrenci import Ogrenci

q = V.q
OLAY = ("D", "U", "v", "u", "kesif", "m", "z", "x")                  # bir devrenin dış olayları; v ve u öğrenciye geçmez
_saat = time.process_time


def dilim(b, a, s=None):
    return {k: b[k][a:s] for k in OLAY}


class Hat:
    """Bir öğrencinin yaşam hattı. İki adımlı devre: karar (eylem beklemede) ve sonuç. İki adımın arasında da kaydedilebilir."""

    def __init__(self, N, d, stok=None, dogum=None):
        self.N, self.d, self.cv = N, d, q.q6.Cevre6(16)
        if stok is not None:
            self.cv.stok[:], self.cv.dogum[:] = stok, dogum
        self.no, self.odul, self.olum, self.eylem, self.cpu, self.iz = 0, [], 0, None, 0., []

    def karar(self, b, r):
        t = _saat()
        v = self.N.karar(b["m"][r], b["z"][r], b["x"][r])
        self.cpu += _saat() - t
        self.eylem = V.sec(b, r, v)
        return v

    def sonuc(self, b, r, izin=True):
        y, k = V.yasat(self.cv, b, r, self.d, self.eylem)
        e, self.eylem = 2. * self.eylem - 1, None
        t = _saat()
        self.N.sonuc(e, y) if izin else self.N.sonuc(e, y, False)
        self.cpu += _saat() - t
        self.no += 1
        self.olum += k
        self.odul.append(float(y.mean()))
        return e, y

    def yasa(self, b, bas=0, son=None, olc=None, izin=None, iz=False):
        """olc(r): r. devreden önce dış ölçü. izin: öğrenmeye izin verilen devreler (yalnız sabit çizelge denetimi)."""
        for r in range(bas, len(b["m"]) if son is None else son):
            if olc:
                olc(r)
            if self.eylem is None:
                v = self.karar(b, r)
            else:
                v = None                                             # karar kesintiden önce verilmişti, sonuç bekliyordu
            a = self.eylem
            e, y = self.sonuc(b, r, izin is None or r in izin)
            if iz:
                self.iz.append(self.ornek(a, y))
        return self

    def ornek(self, a, y):
        """Kesintisiz ve devam eden kopyayı devre devre karşılaştırmak için: ayrık alanlar ve sürekli alanlar."""
        N = self.N
        ay = {"eylem": a.tolist(), "sonuc": y.tolist(), "stok": self.cv.stok.tolist(), "dogum": self.cv.dogum.tolist(), "olum": self.olum, "say": dict(N.say), "olay": len(N.olay), "son_olay": N.olay[-1:], "kid": N.k.kid.tolist(), "bekleyen": [b["no"] for b in N.Q],
              "deneme": N.deneme is not None, "tanik": N.tanik["t"] if N.tanik else None, "baglam": N.kapi.etkin.no, "kapi_sayisi": len(N.kapi.L), "alarm": bool(N.kapi.etkin.pi[0] < .5), "kalici_kapi": len(N.kk), "rastgele": kayit.sha(json.dumps(N.r.bit_generator.state, sort_keys=True).encode())[:16]}
        su = {"w": N.k.w, "Piz": N.k.P.diagonal(), "wc": N.c.w, "pi": N.kapi.etkin.pi, "g": N.kapi.etkin.g.ravel(), "c": np.array([N.kapi.etkin.c, N.kapi.etkin.cp]), "L": np.array([N.deneme["L"] if N.deneme else 0., N.tanik["L"] if N.tanik else 0., *N.kapi.etkin.S])}
        return ay, {k: np.array(v) for k, v in su.items()}

    # ── tam durum ──
    def durum(self, okur, imlec):
        """imlec: akıştaki yer; tohum, bölüm ve devre. Rastgele üreteç: çevre akışları önceden üretilmiştir, öğrencinin üreteci kendi durumundadır."""
        d = {"ogrenci/" + k: v for k, v in self.N.durum().items()}
        d.update({"okur/" + k: v for k, v in okur.durum().items()})
        d.update({"cevre/stok": self.cv.stok, "cevre/dogum": self.cv.dogum, "cevre/odul": np.array(self.odul, float), "cevre/eylem": np.zeros((0, 3), np.int64) if self.eylem is None else self.eylem,
                  "cevre/sayac": np.array([self.no, self.olum], np.int64), "cevre/imlec": np.frombuffer(json.dumps(imlec, sort_keys=True).encode(), np.uint8)})
        return {k: np.array(v) for k, v in d.items()}

    @classmethod
    def durumdan(cls, d, dunya):
        c = kayit.parca(d, "cevre/")
        for k in ("stok", "dogum", "odul", "eylem", "sayac", "imlec"):
            V.kontrol(k in c, "Çevre durumunda eksik alan " + k)
        h = cls(Ogrenci.durumdan(kayit.parca(d, "ogrenci/")), dunya, c["stok"], c["dogum"])
        h.no, h.olum = (int(v) for v in c["sayac"])
        h.odul, h.eylem = c["odul"].tolist(), c["eylem"].copy() if len(c["eylem"]) else None
        V.kontrol((h.eylem is None) == (h.N.bekleyen is None), "Bekleyen karar ile çevre uyuşmuyor")
        return h, json.loads(c["imlec"].tobytes())


def kopya(h):
    """Bellek paylaşmayan tam kopya: aynı durum dosyası yolundan geçer."""
    y = object.__new__(Hat)
    y.N, y.d, y.cv = Ogrenci.durumdan({k: np.array(v) for k, v in h.N.durum().items()}), h.d, q.q6.Cevre6(16)
    y.cv.stok[:], y.cv.dogum[:] = h.cv.stok, h.cv.dogum
    y.no, y.odul, y.olum, y.eylem, y.cpu, y.iz = h.no, list(h.odul), h.olum, None if h.eylem is None else h.eylem.copy(), 0., []
    return y


def okur_kur(w, d):
    """Kaydedilmiş dönüşümlerle okur; ölçekleme akışı yeniden yaşanmaz."""
    o = object.__new__(V.Okur)
    o.w, o.mu, o.B, o.P4, o.P0 = w, d["ort"], d["donusum"], (d["ort4"], d["eksen4"]), (d["ort0"], d["eksen0"])
    return o
