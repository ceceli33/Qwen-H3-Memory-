"""Small synthetic QHM 114 counterexample. No pretrained arrays or external data."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
import argparse
from pathlib import Path
import hashlib
import json
import numpy as np

ROOT = Path(__file__).resolve().parent
PLAN = "2c32b6d25fce853e611aab40a2a68c127fef58e6fc327794dc5d4d929aaa399d"
W, N, T, START, CUT = 32, 12, 88, 24, 56
ARMS = ("ayri", "ortak", "guven_karisik", "hiz_karisik", "hiz_donuk",
        "yanlis_adres", "basit")
I = np.arange(W)[:, None]


def world(first):
    streams = [np.random.default_rng(i) for i in range(first, first+W)]
    def draw():
        return np.stack([r.random((T, N)) for r in streams], axis=1)
    a = draw()[0] < .5
    order = draw()[0].argsort(1)
    change = order < 6
    high = (order % 6) < 3
    assert np.all((change & high).sum(1) == 3) and np.all(high.sum(1) == 6)
    display = np.broadcast_to(a, (T,W,N)).copy()
    display[START:] ^= change
    reliable = draw() < .5
    cue = display ^ (draw() >= np.where(reliable, .92, .62))
    error = draw() >= .94
    due = np.arange(T)[:,None,None] + 1 + (draw()*3).astype(int)
    return a, change, high, display, reliable, cue, error, due


def sig(z):
    return 1. / (1. + np.exp(-np.clip(z,-32.,32.)))


def predict(x, n):
    return sig(np.einsum("wnf,wf->wn", x, n))


class Student:
    def __init__(self, a, arm):
        self.mode = arm
        self.g = np.zeros((W,3))
        self.i = np.zeros((W,3))
        self.p = np.zeros((W,4))
        self.m = np.where(a,.95,.05)
        self.trace = np.zeros((W,N,4))
        self.updated = np.zeros((W,4),bool)
        self.pending = {}

    def act(self, t, cue, quality, cost):
        x = np.stack([np.ones((W,N)), 2.*quality-1, 2.*cost-1], axis=2)
        g, importance = predict(x,self.g), predict(x,self.i)
        h = np.stack([np.ones((W,N)), abs(self.m-.5)*2,
                      cue != (self.m >= .5), 2*g-1],axis=2)
        plastic = predict(h,self.p)
        scale = (.55 + .45*g) * (.80 + .20*importance)
        rate = .04 + .76*scale*plastic
        if self.mode == "basit":
            rate.fill(.30)
        action = self.m >= .50
        # Eligibility is copied at action time, not recomputed on receipt.
        trace = self.trace.copy()
        if self.mode == "yanlis_adres":
            trace = np.roll(trace,1,axis=1)
        self.pending[t] = (action, cue, x, h, g, importance, plastic, rate, scale,
                           trace, self.m.copy(), np.zeros((W,N),bool))
        return action, g, importance, plastic, rate

    def learn(self, t, ready, reward):
        action, cue, x, h, g, imp, p, rate, scale, elig, old, used = self.pending[t]
        assert not (ready & used).any()
        used |= ready
        if used.all():
            del self.pending[t]
        # Unavailable responses are zeros. No sign, magnitude or target is read
        # by this update unless the address has received its own result.
        assert np.array_equal(ready, reward!=0)
        label = (reward>0) == action
        agree = (cue == label).astype(float)
        importance = (abs(reward) > .5).astype(float)
        common = abs(reward) * agree
        if self.mode != "basit":
            def step(v, z, k, eta):
                delta = (z * ready[...,None]).sum(1) * (eta/N)
                before = v.copy()
                np.clip(v+delta,-5.,5.,out=v)
                self.updated[:,k] |= (before != v).any(1)
            goal = common if self.mode in ("ortak","guven_karisik") else agree
            step(self.g, (goal-g)[...,None]*x, 1, .32)
            goal = common if self.mode == "ortak" else importance
            step(self.i, (goal-imp)[...,None]*x, 2, .32)
            if self.mode in ("ortak","hiz_karisik"):
                step(self.p, (common-p)[...,None]*h, 3, .80)
            elif self.mode != "hiz_donuk":
                # One-step semi-gradient of prediction error w.r.t. previous writing.
                step(self.p, (label-old)[...,None]*elig, 3, .80)
        err = label - self.m
        grad = (.76 * scale * p * (1-p) * err)[...,None] * h
        self.trace[ready] = grad[ready] if self.mode != "basit" else 0.
        self.m[ready] += rate[ready] * err[ready]
        self.updated[:,0] |= (ready & (err != 0)).any(1)

    def state(self):
        return tuple(x.copy() for x in (self.m,self.g,self.i,self.p,self.trace,self.updated))


def simulate(data, arm, flip_price, deceptive, attack=False):
    a, change, high, display, quality, cue, error, due = data
    cost = high ^ flip_price
    brain = Student(a,arm)
    report, log = [], []
    bound = 0
    for t in range(CUT if attack else T):
        # Deliver older requests first when several reports are due together.
        for j in range(max(0,t-3),t):
            ready = due[j] == t
            brain.learn(j,ready,np.where(ready,report[j],0.))
            bound += int(ready.sum())
        out = brain.act(t,cue[t],quality[t],cost)
        log.append(out)
        # Only the simulator knows the world condition. The deceptive signal
        # continues to agree with the visible display until request 56.
        source = a if deceptive and t>=CUT else display[t]
        positive = (out[0] == source) ^ error[t]
        r = (2.*positive-1) * np.where(cost,1.,.20)
        if attack:
            r = np.where(due[t]>=CUT,-r,r)
        report.append(r)
        if t == CUT-1:
            boundary = brain.state()
    assert bound == (due < len(log)).sum()
    assert sum((~v[-1]).sum() for v in brain.pending.values()) == len(log)*W*N-bound
    return np.array(log).transpose(1,0,2,3), boundary, brain.updated


def stats(data, real, false, arm):
    a, change, high, display, quality, cue, error, due = data
    s = slice(START,CUT)
    def per_world(z, mask=change):
        return (z*mask).sum(-1)
    def endpoint(y, when):
        return y[when].astype(bool)
    act_real, act_fake = real[0], false[0]
    okB = act_real == display
    okA = act_fake == a
    assert np.all(okB[s][:,change] != okA[s][:,change])
    final = okB[-4:].all(0) & okA[-4:].all(0)
    ra = okA[CUT:]
    run = ra[2:] & ra[1:-1] & ra[:-2]
    wait = np.where(run.any(0), run.argmax(0)+3,T-CUT+1)
    g, imp = real[1,s], real[2,s]
    truth = (cue[s]==display[s]).astype(float)
    deceptive_truth = (cue[s]==a).astype(float)
    score = dict(
        g_brier=((g-truth)**2).mean((0,2)),
        g_false_brier=per_world((g-deceptive_truth)**2).mean(0)/6,
        g_true_changed_brier=per_world((g-truth)**2).mean(0)/6,
        i_brier=((imp-high)**2).mean((0,2)),
        correct_B_56=per_world(okB[CUT-1]),
        correct_A_56=per_world(okA[CUT-1]),
        correct_B_phase=per_world(okB[s]).sum(0),
        untouched_A=per_world(okA[s].all(0)),
        wrong_A_after=per_world(~ra).sum(0),
        wrong_A_end=per_world(~okA[-1]),
        both_end=per_world(okB[-1] & okA[-1]),
        both_last4=per_world(final),
        stable_harm=per_world((~okA[START:]).any(0),~change),
        stable_end_error=per_world(~okA[-1],~change),
        A_back4=per_world(ra[3]), A_back12=per_world(ra[11]))
    return score, wait[change]


def group(seed, resample):
    data = world(seed)
    cost = data[2]
    rng = np.random.default_rng(resample)
    ids = rng.integers(W,size=(5000,W))
    rows, raw = {}, {}
    for arm in ARMS:
        real, first, learned = simulate(data,arm,False,False)
        fake, second, _ = simulate(data,arm,False,True)
        other, _, _ = simulate(data,arm,True,False)
        broken, check, _ = simulate(data,arm,False,False,True)
        assert np.array_equal(real[:,:CUT],fake[:,:CUT])
        assert np.array_equal(real[:,:CUT],broken)
        assert all(np.array_equal(x,y) and np.array_equal(x,z)
                   for x,y,z in zip(first,second,check))
        d, wait = stats(data,real,fake,arm)
        for j,k in enumerate(("g","i","p","rate"),1):
            delta = (real[j,START:CUT] - other[j,START:CUT]) * (2.*cost-1)
            d[k+"_price"] = delta.mean((0,2))
        d["price_switches"] = (real[0,START:CUT]!=other[0,START:CUT]).sum((0,2))
        assert np.all(d["correct_B_56"]+d["correct_A_56"] == 6)
        if arm == "ayri":
            assert learned.all() and np.all(d["g_price"]==0.)
        if arm == "ortak":
            assert np.array_equal(real[1],real[2])
        if arm == "hiz_donuk":
            assert not learned[:,3].any()
        raw[arm]=d
        result = {k:(round(float(v.mean()),7) if v.dtype.kind=="f" else int(v.sum())) for k,v in d.items()}
        result.update(learned_worlds=learned.sum(0).tolist(),
                      median3=float(np.median(wait)),unresolved=int((wait==33).sum()))
        rows[arm]=result
    def ci(l,r,metric):
        v=raw[l][metric]-raw[r][metric]
        aggregate=np.mean if v.dtype.kind=="f" else np.sum
        q=np.quantile(aggregate(v[ids],axis=1),[.025,.975],method="nearest")
        return [round(float(x),7) for x in (aggregate(v),*q)]
    diff = {a:{k:ci(a,"ayri",k) for k in ("g_price","g_brier","i_brier",
            "wrong_A_after","both_last4","correct_B_phase","stable_harm")}
            for a in ARMS[1:]}
    due=data[-1]
    return dict(seed=seed,results=rows,difference_from_separate=diff,
                twilight=int((due[:CUT]>=CUT).sum()), delivered=int((due<T).sum()),
                order_inversions=int((due[1:]<due[:-1]).sum()),
                prefix_equal=True, no_double_credit=True)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Normal Python kullanın.")
    assert hashlib.sha256((ROOT/"PLAN.md").read_bytes()).hexdigest()==PLAN
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    arg=parser.parse_args()
    result=dict(plan=PLAN,X=group(114600,114680),Y=group(114632,114681))
    if arg.check:
        assert result==json.loads((ROOT/"SONUC.json").read_text(encoding="utf8"))
        print("İki küme, maliyet karşıtları, ödül ikizleri ve olay zamanı doğrulandı.")
    else:
        print(json.dumps(result,indent=1,allow_nan=False))
