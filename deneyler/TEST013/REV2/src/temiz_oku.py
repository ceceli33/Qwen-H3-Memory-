"""Ayrı süreç: yalnız diskteki kalıcı ağırlık, hücre merkezi, donmuş ağ ve ölçekleme. Geçici ağ, banka, arşiv, belirsizlik ve geçmiş bu dosyada yoktur."""
import os
import sys
sys.dont_write_bytecode = True
for k in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
import numpy as np
import oruntu as o
import veri as V

with np.load(sys.argv[1], allow_pickle=False) as f:
    k = {a: f[a] for a in f.files}
ok = object.__new__(V.Okur)
ok.w = {a[3:]: v for a, v in k.items() if a.startswith("ag/")}
ok.mu, ok.B, ok.P4, ok.P0 = k["ok/ort"], k["ok/donusum"], (k["ok/ort4"], k["ok/eksen4"]), (k["ok/ort0"], k["ok/eksen0"])
m, _, z, x = ok.oku(k["D"], np.full(len(k["D"]), k["D"].shape[1]))
a = o.Ag()
a.ekle(k["C"])
a.w = k["w"]
sys.stdout.buffer.write(a.oku(m, z, x).astype(np.float64).tobytes())
