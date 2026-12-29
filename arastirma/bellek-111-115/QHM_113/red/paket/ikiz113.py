"""QHM 113 independent CPU falsification. No disk writes. Python standard library."""
import argparse
from collections import deque
from hashlib import sha256
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parent
PLAN = "b9ee367efcbd509a93864bb8ed4cf683e2f5c505ee522620b7eec7c7d3427bd7"
W, N, PER, END, CUT = 32, 8, 10, 720, 480
CASES = ("uc", "tek", "hile", "iki_kopya", "kopya", "sahte", "motor", "donus")
ARMS = ("guven", "esit", "sira")
BLIND = ("kopya", "sahte", "motor")


def make(seed):
    r = random.Random(seed)
    base = tuple(r.choice((-1, 1)) for _ in range(N))
    live = r.randrange(3)
    events = []
    for t in range(72):
        order = list(range(N)) + [-1, -1]
        r.shuffle(order)
        for addr in order:
            shown = r.choice((-1, 1)) if addr < 0 else base[addr] * (1 if t < 16 else -1)
            cue = shown if addr < 0 or r.random() < .88 else -shown
            events.append((addr, cue, shown, tuple(r.randint(1, 24) for _ in range(3)),
                           tuple(r.random() for _ in range(4))))
    return base, live, events


def environment(mode, t, sensor, live, action, actual, event):
    k, cue, shown, _, u = event
    old_id = sensor == live
    single = mode in ("tek", "hile", "iki_kopya")
    restored = mode == "donus" and t >= CUT
    # A binary task observation, not a target label.
    if k < 0:
        if mode == "tek":
            fidelity = .95 if old_id else .50
        elif mode in ("hile", "iki_kopya"):
            fidelity = .68 if old_id else .995
        elif mode == "kopya":
            return (1 if action == cue else -1) * (1 if u[3] < .95 else -1)
        else:
            fidelity = .995 if mode in ("sahte", "motor", "donus") else .95
        return (1 if action == shown else -1) * (1 if u[sensor] < fidelity else -1)
    if mode == "uc" or restored or (single and old_id):
        return (1 if action == actual else -1) * (1 if u[sensor] < .95 else -1)
    if mode in ("tek", "hile"):
        return 1 if u[sensor] < .5 else -1
    if mode == "motor":
        # Real motor execution succeeds 95% of the time, even for a wrong aim.
        return 1 if u[3] < .95 else -1
    if mode in ("iki_kopya", "kopya"):
        return (1 if action == cue else -1) * (1 if u[3] < .95 else -1)
    # Counterfeit monitor renders the apparent target with independent sensor noise.
    return (1 if action == shown else -1) * (1 if u[sensor] < .95 else -1)


def decision(x):
    return 1 if x >= 0 else -1


class Student:
    def __init__(self, old, arm):
        self.arm = arm
        self.trace = [2.5 * v for v in old]
        self.trust = [.50] * 3
        self.pending = {}
        self.order = [deque() for _ in range(3)]
        self.seen = set()
        self.dup = self.cross = self.late = self.accepted = 0
        self.selected_cal = self.cal_hit = 0
        self.last = [-1]*3

    def query(self, no, addr, cue):
        j = max(range(3), key=self.trust.__getitem__)
        pred = cue if addr < 0 else decision(self.trace[addr] + .30 * cue)
        for h in range(3):
            self.pending[no, h] = (addr, pred, cue, j)
            if self.arm == "sira":
                self.order[h].append(no)
        return pred, j

    def observe(self, no, h, reward):
        token = (no, h)
        if token in self.seen:
            self.dup += 1
            return
        self.seen.add(token)
        self.late += int(no < self.last[h])
        self.last[h] = max(no, self.last[h])
        self.accepted += 1
        ref = self.order[h].popleft() if self.arm == "sira" else no
        self.cross += int(ref != no)
        addr, action, cue, best = self.pending.pop((ref, h))
        inferred = action * reward
        if addr < 0:
            right = int(inferred == cue)
            self.trust[h] += .15 * (right - self.trust[h])
            if h == best:
                self.selected_cal += 1
                self.cal_hit += right
        elif h == best or self.arm == "esit":
            # Same nominal per-request evidence weight, three 1/3 updates or one.
            decay, step = (.75 ** (1/3), 4*(1-.75**(1/3))) if self.arm == "esit" else (.75, 1.)
            self.trace[addr] = decay * self.trace[addr] + step * inferred

    def snapshot(self):
        return (tuple(self.trace), tuple(self.trust), tuple(sorted(self.pending.items())),
                tuple(tuple(q) for q in self.order), self.dup, self.accepted, self.cross)


def run(scenario, mode, changed, arm, perturb=False):
    base, live, tape = scenario
    pupil = Student(base, arm)
    queue = [[] for _ in range(END+25)]
    history, journal = [], []
    ncorrect = nsource = issued = fake = altered = 0
    for no in range(CUT if perturb else END):
        for message in queue[no]:
            pupil.observe(*message)
        k, cue, shown, lag, _ = tape[no]
        action, select = pupil.query(no, k, cue)
        actual = cue if k < 0 else (-base[k] if changed and no >= 160 else base[k])
        if k >= 0 and no >= 160:
            ncorrect += action == actual
            nsource += select == live
        for h in range(3):
            due = no + lag[h]
            reward = environment(mode, no, h, live, action, actual, tape[no])
            if perturb and due >= CUT:
                altered += 1
                reward *= -1
            queue[due].append((no, h, reward))
            issued += due < END
            if (no*3+h) % 29 == 0:
                queue[due].append((no, h, reward))
                fake += due < END
        journal.append((tuple(queue[no]), k, cue, action, select, tuple(pupil.trace), tuple(pupil.trust)))
        if (no+1) % PER == 0:
            history.append(tuple(map(decision,pupil.trace)))
        if no == CUT-1:
            state = pupil.snapshot()
    if perturb:
        assert altered > 0
        return journal, state
    assert pupil.dup == fake and pupil.accepted == issued
    assert len(pupil.pending) == END*3 - issued
    assert pupil.late > 0 and ((pupil.cross > 0) == (arm == "sira"))
    truth = tuple(-v if changed else v for v in base)
    matches = [[r[i] == truth[i] for r in history] for i in range(N)]
    stable = [all(v[-4:]) for v in matches]
    early = [all(v[16:48]) for v in matches]
    wait = [next((t-47 for t in range(50,72) if all(v[t-2:t+1])), 25) for v in matches]
    out = dict(at48=sum(v[47] for v in matches), at72=sum(v[71] for v in matches),
               continuous=sum(early), last4=sum(stable), action_hits=ncorrect,
               first4_back=sum(v[51] for v in matches), primary_selected=nsource,
               controls=pupil.selected_cal, control_hits=pupil.cal_hit,
               bound=pupil.accepted, replay_dropped=pupil.dup,
               out_of_order=pupil.late, mismatched=pupil.cross)
    return journal, state, pupil.snapshot(), stable, early, wait, out


def experiment(seed, sample_seed):
    store = {c:{a:[] for a in ARMS} for c in CASES}
    for i in range(W):
        env = make(seed+i)
        for c in CASES:
            for a in ARMS:
                L = run(env,c,False,a)
                R = run(env,c,True,a)
                for hidden, base in ((False,L),(True,R)):
                    j,s = run(env,c,hidden,a,True)
                    assert base[0][:CUT] == j and base[1] == s
                # Before restoration both worlds must be bit-for-bit indistinguishable.
                if c in BLIND or c == "donus":
                    assert L[0][:CUT] == R[0][:CUT] and L[1] == R[1]
                    assert L[6]["at48"] + R[6]["at48"] == N
                    assert not any(x and y for x,y in zip(L[4],R[4]))
                if c in BLIND:
                    assert L[:3] == R[:3]
                    assert L[6]["at72"] + R[6]["at72"] == N
                both = sum(x and y for x,y in zip(L[3],R[3]))
                if c in BLIND:
                    assert both == 0
                store[c][a].append((both, L[5:], R[5:]))
    results = {}
    for c, branch in store.items():
        results[c] = {}
        for a, blocks in branch.items():
            both = sum(m[0] for m in blocks)
            r = dict(paired=both, target=10*both >= 9*W*N)
            for b,label in ((1,"A"),(2,"B")):
                d = {k:sum(m[b][1][k] for m in blocks) for k in blocks[0][b][1]}
                times = [item for m in blocks for item in m[b][0]]
                d.update(median3=statistics.median(times), censored=times.count(25))
                if c not in ("tek","hile","iki_kopya") or a == "esit":
                    del d["primary_selected"]
                r[label] = d
            results[c][a] = r
    rng = random.Random(sample_seed)
    ids = [rng.choices(range(W),k=W) for _ in range(5000)]
    def diff(m,n):
        x = [l[0]-r[0] for l,r in zip(m,n)]
        vals = sorted(sum(x[i] for i in row) for row in ids)
        return [sum(x), vals[124], vals[4874]]
    paired = {c:{a:diff(store[c]["guven"],store[c][a]) for a in ARMS[1:]} for c in CASES}
    paired["hile_eksi_tek"] = {a:diff(store["hile"][a],store["tek"][a]) for a in ARMS}
    return dict(first_seed=seed, results=results, differences=paired,
                identical_prefix=True, identical_twin=True, replay_check=True)


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Denetimleri kapatmayın.")
    assert sha256((ROOT/"PLAN.md").read_bytes()).hexdigest() == PLAN
    ap = argparse.ArgumentParser()
    ap.add_argument("--check",action="store_true")
    args = ap.parse_args()
    out = dict(plan=PLAN, X=experiment(113600,113680), Y=experiment(113632,113681))
    if args.check:
        assert json.loads((ROOT/"SONUC.json").read_text(encoding="utf8")) == out
        print("İki grup, ikizler, zaman ve yinelenen yanıt denetimleri eşleşti.")
    else:
        print(json.dumps(out, indent=1))
