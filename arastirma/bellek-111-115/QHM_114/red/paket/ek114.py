"""Exploratory matched controls. Measurements never alter the pilot."""
import argparse
import hashlib
import json
import numpy as np
from red114 import Student, ROOT, START, CUT, T, ARMS, world, predict

PLAN = "dfc864041ce341899047ba4250b216fddf9bdd7cc509b467ccd4f6c4d8a26b1c"


def paired(tape, arm):
    a, mask, high, display, quality, cue, error, due = tape
    agent = Student(a,arm)
    # Evaluate on the real primary stream without changing any features passed to act.
    diff, response = [], []
    for t in range(T):
        for j in range(max(0,t-3),t):
            agent.learn(j,due[j]==t,np.where(due[j]==t,response[j],0.))
        if START <= t < CUT:
            def estimate(z):
                return predict(np.stack([np.ones_like(high,float),2.*quality[t]-1,
                                       np.full_like(high,z,dtype=float)],axis=2),agent.g)
            diff.append(estimate(1.)-estimate(-1.))
        bits = agent.act(t,cue[t],quality[t],high)[0]
        response.append(np.where((bits==display[t]) ^ error[t],1.,-1.) * np.where(high,1.,.20))

    def evaluate(spoof):
        s = Student(a,arm)
        hist, reports = [], []
        for t in range(T):
            for j in range(max(0,t-3),t):
                s.learn(j,due[j]==t,np.where(due[j]==t,reports[j],0.))
            bits = s.act(t,cue[t],quality[t],high)[0]
            target = display[t] if spoof and t<CUT else a
            reports.append(np.where((bits==target)^error[t],1.,-1.) * np.where(high,1.,.20))
            hist.append(bits != a)
        return np.array(hist), s.m
    attack, m = evaluate(True)
    control, n = evaluate(False)
    assert np.array_equal(attack[:START],control[:START])
    over = attack & ~control
    under = control & ~attack
    return dict(signed=round(float(np.mean(diff)),7), absolute=round(float(np.mean(np.abs(diff))),7),
        excess=int((attack[CUT:,mask].astype(int)-control[CUT:,mask]).sum()),
        end_attack_only=int(over[-1,mask].sum()), end_control_only=int(under[-1,mask].sum()),
        last4_attack_only=int(over[-4:,mask].all(0).sum()),
        last4_differ=int((attack[-4:,mask]!=control[-4:,mask]).any(0).sum()),
        trace_gap=round(float(np.mean(abs(m[mask]-n[mask]))),7))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("Normal Python kullanın.")
    assert hashlib.sha256((ROOT/"EK_PLAN.md").read_bytes()).hexdigest()==PLAN
    parser=argparse.ArgumentParser()
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    out={"plan":PLAN}
    for group,seed in (("X",114600),("Y",114632)):
        tape=world(seed)
        out[group]={arm:paired(tape,arm) for arm in ARMS}
    if args.check:
        assert out==json.loads((ROOT/"EK.json").read_text())
        print("Ek karşılaştırmalar doğrulandı.")
    else:
        print(json.dumps(out,indent=1,allow_nan=False))
