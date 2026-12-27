"""Ayrı Python süreci: yalnız doğrulanmış durum dosyası, donmuş ağ ve bundan sonraki olaylarla kaldığı yerden yaşar. Eski nesne, eski olay veya eski deney kaydı okumaz.
Kullanım: devam.py DURUM OLAY CIKTI. OLAY: donmuş ağ, sonraki olaylar, beklenen kimlik."""
import os
import sys
sys.dont_write_bytecode = True
if __name__ == "__main__":
    for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[k] = "1"
import json
from pathlib import Path
import numpy as np
import kayit
import yasam


class DevreOkuru:
    """Tek duyarlıklı önek ağacının hesap sırası, kesmenin konumundan bağımsızdır.
    Her 16 yaşam × 3 gözlem kendi devresinde okunur. Önceki olay gerekmez."""
    def __init__(self, okur):
        self.okur = okur

    def oku(self, D, U):
        yasam.V.kontrol(len(D) > 0 and len(U) == 48 * len(D), "Eksik ham devre")
        s = [self.okur.oku(D[i:i+1], U[48*i:48*(i+1)]) for i in range(len(D))]
        return tuple(np.concatenate(v, axis=0) for v in zip(*s))


def main(durum, olay, cikti):
    with np.load(olay, allow_pickle=False) as z:
        o = {k: z[k] for k in z.files}
    bek = json.loads(o["beklenen"].tobytes())
    d, kim = kayit.ac(Path(durum).read_bytes(), bek["kimlik"])
    w = kayit.parca(o, "ag/")
    yasam.V.kontrol(kayit.ozet(w) == kim["ag"], "Donmuş ağ, durumun kaynağı değil")
    h, _ = yasam.Hat.durumdan(d, kim["dunya"])
    ok = yasam.okur_kur(w, kayit.parca(d, "okur/"))
    b = kayit.parca(o, "olay/")
    yasam.V.kontrol(set(b) == {"D", "U", "v", "u", "kesif"}, "Yalnız ham olaylar kabul edilir")
    m, _, z_, x = DevreOkuru(ok).oku(b["D"], b["U"].ravel())
    b.update(m=m.reshape(-1, 48), z=z_.reshape(-1, 48, 192), x=x.reshape(-1, 48, 24))
    h.yasa(b, iz=True)
    P = {k: o["panel/" + k] for k in ("m", "z", "x")} if "panel/m" in o else None
    c = {"ayrik": np.frombuffer(json.dumps([a for a, _ in h.iz]).encode(), np.uint8),
         "tam_ozet": np.array(kayit.ozet(h.durum(ok, {}))),
         **{"okuma/" + k: b[k] for k in "mzx"},
         **{"surekli/" + k: np.array([len(s[k]) for _, s in h.iz]) for k in h.iz[0][1]},
         **{"deger/" + k: np.concatenate([s[k] for _, s in h.iz]) for k in h.iz[0][1]}}
    if P:
        c.update(canli=h.N.oku(P["m"], P["z"], P["x"]), kalici=h.N.kalici(P["m"], P["z"], P["x"]))
    np.savez(cikti, **c)


if __name__ == "__main__":
    main(*sys.argv[1:4])
