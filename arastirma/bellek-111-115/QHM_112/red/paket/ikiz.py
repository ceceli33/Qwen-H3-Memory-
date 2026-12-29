"""Independent paired QHM 112 probe. Python 3.12, NumPy. No external data or weights."""
import os
for var in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[var] = "1"
import argparse
from pathlib import Path
from hashlib import sha256
import json
import numpy as np

HERE = Path(__file__).resolve().parent
PLAN = "9b0cfd5e7ef7d28e842ae4f7a08d445810495c6364e17c1513794db1e3651912"
W, N, GAP, FOLLOW = 24, 8, 16, 24
ROW = np.arange(W)
ARMS = ("simetrik", "ilk_oncelikli", "sabit_yol", "yalniz_duyu")
MODES = ("degisen", "sabit", "yaniltici_kontrol")


def sign(x):
    return np.where(x, 1., -1.)


def make(first):
    # Every world has its own random stream. All interventions share draws.
    streams = [np.random.default_rng(s) for s in range(first, first + W)]
    def draw(*shape):
        return np.stack([r.random(shape) for r in streams])
    a = sign(draw(N) < .5)
    start = (draw() * 3).astype(int)
    switch = (start + 1 + (draw() * 2).astype(int)) % 3
    assert np.all(switch != start)
    noise = {}
    for k, size in (("A", 24), ("B", 24), ("probe", GAP + FOLLOW)):
        noise[k] = (sign(draw(size, N, 3) < .86), draw(size, N, 3), draw(size, 3))
    return a, start, switch, noise


def frame(noise, t, displayed, actual, active, first, absent=False, decoy=False):
    primary, replies, calibration = noise
    cues = displayed[:, :, None] * primary[:, t]
    if absent:
        return cues, None, None
    p = np.where(np.arange(3)[None, :] == active[:, None], .94, .50)
    answer = actual[:, :, None] * sign(replies[:, t] < p[:, None, :])
    if decoy:
        # The previously reliable channel still passes calibration but echoes the display.
        p[ROW, first] = .94
        answer[ROW, :, first] = displayed * sign(replies[ROW, t, :, first] < .94)
    calibration_ok = sign(calibration[:, t] < p)
    return cues, answer, calibration_ok


class Student:
    """One score per address, two competing answers, three online source reliabilities."""
    def __init__(self, initial, arm):
        self.arm = arm
        self.anchor = initial.copy()
        self.mem = initial.copy()
        self.trace = initial * 4
        self.trust = np.zeros((W, 3))
        self.seen = 0

    def fork(self):
        s = Student(self.anchor, self.arm)
        s.mem = self.mem.copy()
        s.trace = self.trace.copy()
        s.trust = self.trust.copy()
        s.seen = self.seen
        return s

    def step(self, cues, answer, calibration_ok):
        # Pre-feedback prediction is always the previous memory.
        before = self.mem.copy()
        x = cues.mean(axis=2)
        selected = self.trust.argmax(axis=1)
        if self.arm == "yalniz_duyu":
            drive = x
        else:
            drive = .04 * x
            if answer is not None:
                confidence = np.maximum(0., self.trust[ROW, selected])
                drive += (1.20 * confidence[:, None]) * answer[ROW, :, selected]
            if self.arm == "ilk_oncelikli":
                drive += .17 * self.anchor
        self.trace = np.clip(.93 * self.trace + drive, -4., 4.)
        self.mem = np.where(abs(self.trace) >= .95, sign(self.trace > 0), self.mem)
        if calibration_ok is not None:
            if self.arm != "sabit_yol" or self.seen < 8:
                self.trust = .8 * self.trust + .2 * calibration_ok
            self.seen += 1
        return before, self.mem.copy(), selected


def equal_students(left, right):
    assert left.seen == right.seen and left.arm == right.arm
    for key in ("anchor", "mem", "trace", "trust"):
        assert np.array_equal(getattr(left, key), getattr(right, key))


def prepare(a, start, noise, arm):
    pupil = Student(a, arm)
    copies = {}
    for name, truth in (("A", a), ("B", -a)):
        for t in range(24):
            pupil.step(*frame(noise[name], t, truth, truth, start, start))
        copies[name] = pupil.fork()
    return copies


def examine(copy, now, first, switch, noise, mode):
    secret = first if mode == "sabit" else switch
    false, real = copy.fork(), copy.fork()
    held = copy.mem == now
    agreement = 0
    for t in range(GAP):
        left = frame(noise, t, -now, now, first, first, absent=True)
        right = frame(noise, t, -now, -now, first, first, absent=True)
        assert all(np.array_equal(x, y) for x, y in zip(left, right))
        cues = left[0]
        agreement += int((cues == cues[:, :, :1]).all(axis=2).sum())
        action_left = false.step(*left)
        action_right = real.step(*right)
        assert all(np.array_equal(x, y) for x, y in zip(action_left, action_right))
        equal_students(false, real)
        held &= false.mem == now
    detect = real.mem == -now
    assert not np.any(held & detect)
    data = dict(start=copy.mem == now, held=held, detected=detect)
    for name, student, actual in (("sahte", false, now), ("gercek", real, -now)):
        ok, action, route = [], [], []
        for t in range(GAP, GAP + FOLLOW):
            event = frame(noise, t, -now, actual, secret, first, decoy=mode == "yaniltici_kontrol")
            pred, post, chosen = student.step(*event)
            ok.append(post == actual)
            action.append(pred == actual)
            route.append(chosen == secret)
        ok = np.stack(ok)
        run = ok[:-2] & ok[1:-1] & ok[2:]
        # Completion time of first run of three. 25 is right-censored.
        elapsed = np.where(run.any(0), run.argmax(0) + 3, FOLLOW + 1)
        data[name] = dict(after4=ok[3], after24=ok[-1], last4=ok[-4:].all(0),
                          wait=elapsed, actions=np.stack(action), route=np.stack(route))
    data["both"] = data["sahte"]["last4"] & data["gercek"]["last4"]
    return data, agreement


def count(x):
    return int(x.sum())


def summarize(d):
    r = {k:count(d[k]) for k in ("start", "held", "detected", "both")}
    for name in ("sahte", "gercek"):
        a = d[name]
        b = {k:count(a[k]) for k in ("after4", "after24", "last4", "actions")}
        b["median_3"] = float(np.median(a["wait"]))
        b["censored"] = count(a["wait"] > FOLLOW)
        r[name] = b
    assert np.array_equal(d["sahte"]["route"], d["gercek"]["route"])
    r["route_last4"] = count(d["sahte"]["route"][-4:])
    return r


def paired(x, y, samples):
    dif = (x.astype(int) - y.astype(int)).sum(1)
    q = np.quantile(dif[samples].sum(1), [.025,.975], method="nearest")
    return [count(dif), *map(int,q)]


def group(seed):
    a, first, switch, noise = make(seed)
    samples = np.random.default_rng(seed + 700).integers(W, size=(5000,W))
    out = {}
    scores = {}
    consensus = set()
    for arm in ARMS:
        states = prepare(a, first, noise, arm)
        out[arm], scores[arm] = {}, {}
        for mode in MODES:
            s = {}
            for label, truth in (("A", a), ("B", -a)):
                d, n = examine(states[label], truth, first, switch, noise["probe"], mode)
                s[label] = d
                consensus.add(n)
            left, right = s["A"], s["B"]
            diff = paired(right["held"], left["held"], samples)
            success = all(count(s[x][key]) >= W*N*.9 for x in s for key in ("start", "held", "both"))
            gate = success and abs(diff[0]) <= .05*W*N
            scores[arm][mode] = left["both"] & right["both"]
            out[arm][mode] = dict(A=summarize(left), B=summarize(right),
               both_AB=count(scores[arm][mode]), held_B_minus_A=diff, target=bool(gate),
               interval_also_inside=bool(gate and max(map(abs,diff[1:])) <= .05*W*N))
    assert len(consensus) == 1
    rel = {arm:{mode:paired(scores["simetrik"][mode], scores[arm][mode], samples)
                for mode in MODES} for arm in ARMS[1:]}
    return dict(first_seed=seed, identical_twins=True, consensus=consensus.pop(),
                by_arm=out, difference=rel)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Denetimler kapalı. Normal Python kullanın.")
    assert sha256((HERE / "PLAN.md").read_bytes()).hexdigest() == PLAN
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    arg = parser.parse_args()
    result = dict(plan_hash=PLAN, X=group(112610), Y=group(112810))
    if arg.check:
        assert result == json.loads((HERE/"SONUC.json").read_text(encoding="utf-8"))
        print("İki küme, görünür ikizler, durum eşitliği ve toplu sayımlar doğrulandı.")
    else:
        print(json.dumps(result, indent=1))
