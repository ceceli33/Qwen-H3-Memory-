"""QHM 111 independent CPU probe. Only synthetic world-level totals are exported."""
import os
for var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[var] = "1"
import argparse
import json
from pathlib import Path
import numpy as np

W, N, START, STOP, END = 96, 32, 192, 512, 704
TRAIN, TEST = 111410, 111509
CASES = ("tek", "uc", "ayni_kimlik", "farkli_kimlik", "temiz",
         "sabit", "gecici", "rastgele", "ikiz", "temiz_uc")
P = Path(__file__).resolve().parent / "ozet.json"


def world(seed, size, mode):
    # Generate all noise before the student starts. One random permutation per 32 visits.
    rng = np.random.default_rng(seed)
    idx = rng.random((size, END // N, N)).argsort(2).reshape(size, END)
    alt = rng.random((size, N)).argsort(1) < 14
    assert np.all(alt.sum(1) == 14)
    noise = rng.random((size, END, 3))
    old = rng.integers(2, size=(size, N)).astype(bool)
    baseline = np.take_along_axis(old, idx, axis=1)
    clock = np.arange(END)[None, :]
    horizon = START + 64 if mode == "gecici" else STOP
    segment = (clock >= START) & (clock < horizon)
    visible_flip = np.take_along_axis(alt, idx, axis=1) & segment
    if mode in ("sabit", "rastgele"):
        visible_flip[:] = False
    true_flip = visible_flip.copy()
    if mode == "ikiz":
        true_flip[:] = False
    reliability = .95 if mode in ("temiz", "temiz_uc") else .68
    success = np.where(segment[:, :, None], .5, reliability) if mode == "rastgele" else reliability
    outcomes = (noise < success) ^ (baseline ^ visible_flip)[:, :, None] ^ True
    if mode in ("ayni_kimlik", "farkli_kimlik", "ikiz"):
        outcomes[:, :, 1:] = outcomes[:, :, :1]
    if mode not in ("uc", "ayni_kimlik", "farkli_kimlik", "ikiz", "temiz_uc"):
        outcomes = outcomes[:, :, :1]
    # IDs are local to a decision. The learner never sees whether two sensors are copies.
    ids = (0, 0, 0) if mode == "ayni_kimlik" else tuple(range(outcomes.shape[2]))
    return idx, old, outcomes, ids, alt, true_flip


def update(a, b, supports, count, arm):
    against = count - supports
    if arm == "net_sayim":
        # Linear change of coordinates: signed evidence, total evidence.
        a = .75 * a + (against - supports)
        b = .75 * b + count
        return a, b, a, b
    decay_a, decay_b = (.50, .8125) if arm == "ayri_hiz" else (.75, .75)
    a = decay_a * a + supports
    b = decay_b * b + against
    return a, b, b - a, a + b


def sigmoid(x):
    return 1 / (1 + np.exp(-np.clip(x, -40., 40.)))


def fit(arm):
    # Eight disjoint synthetic training streams. No test labels. A separate noisy
    # consequence (97% reliable) supervises the readout in training streams only.
    rng = np.random.default_rng(TRAIN)
    samples, targets = [], []
    for j, mode in enumerate(("tek", "uc", "sabit", "gecici", "rastgele", "temiz", "tek", "uc")):
        idx, old, votes, _, _, flip = world(TRAIN + 1 + j, 48, mode)
        rows = np.arange(len(idx))
        a = np.zeros(old.shape)
        b = a.copy()
        for t, col in enumerate(idx.T):
            support = (votes[:, t] == old[rows, col, None]).sum(1)
            a[rows, col], b[rows, col], d, c = update(
                a[rows, col], b[rows, col], support, votes.shape[2], arm)
            samples.append(np.stack([d / 4., c / 8.], axis=1))
            targets.append(flip[:, t] ^ (rng.random(len(idx)) < .03))
    X, y = np.concatenate(samples), np.concatenate(targets).astype(float)
    # 2 -> 8 -> 1. Same initialization and batches for both decay schedules.
    par = [rng.normal(0, .45, (2, 8)), np.zeros(8), rng.normal(0, .4, 8), np.zeros(1)]
    m, v = [np.zeros_like(x) for x in par], [np.zeros_like(x) for x in par]
    for step in range(1, 601):
        i = rng.integers(len(y), size=1024)
        u, bias, h, base = par
        z = np.tanh(X[i] @ u + bias)
        e = (sigmoid(z @ h + base) - y[i]) / len(i)
        delta = np.outer(e, h) * (1 - z*z)
        for k, g in enumerate((X[i].T @ delta, delta.sum(0), z.T @ e, e.sum())):
            m[k] = .9*m[k] + .1*g
            v[k] = .999*v[k] + .001*g*g
            par[k] -= .025 * (m[k]/(1-.9**step)) / (np.sqrt(v[k]/(1-.999**step)) + 1e-8)
    return tuple(par)


def learner(idx, old, votes, ids, arm, weights, threshold=.80):
    # Only the current address, original policy, selected action and its observed
    # payoffs are used. No change mask, true state, phase or teacher is passed.
    rows = np.arange(len(idx))
    a = np.zeros_like(old, float)
    b = a.copy()
    prob = a.copy()
    state = np.zeros_like(old)
    history = np.empty((len(idx), END, N), bool)
    alerts = np.zeros(idx.shape, bool)
    actions = alerts.copy()
    keep = [i for i, tag in enumerate(ids) if ids.index(tag) == i]
    u, bias, h, base = weights
    for t, col in enumerate(idx.T):
        select = rows, col
        actions[:, t] = state[select]
        reply = old[select] ^ actions[:, t]
        rewards = votes[:, t][:, keep] == reply[:, None]
        support = (rewards ^ actions[:, t, None]).sum(1)
        a[select], b[select], d, c = update(a[select], b[select], support, len(keep), arm)
        x = np.stack([d / 4., c / 8.], axis=1)
        prob[select] = sigmoid(np.tanh(x @ u + bias) @ h + base)
        state[select] = np.where(prob[select] >= threshold, True,
                                 np.where(prob[select] <= 1-threshold, False, state[select]))
        alerts[:, t] = (prob >= .60).sum(axis=1) >= 3
        history[:, t] = state
    return history, alerts, actions, prob, a, b


def metrics(run, stream):
    history, alerts, actions, *_ = run
    mask, flip = stream[-2:]
    ph = history[:, START:STOP]
    mark = alerts[:, START:STOP]
    closed = history[:, STOP-1]
    first = mark.argmax(axis=1)[mark.any(1)] + 1
    target = np.zeros_like(mask)
    # Reconstruct the true end-of-phase address table by the last full permutation.
    np.put_along_axis(target, stream[0][:, STOP-N:STOP], flip[:, STOP-N:STOP], axis=1)
    exact = (ph == mask[:, None, :]).all(2)
    wrong = (ph.any(1) & ~mask).sum(1)
    trailing = alerts[:, START-1:STOP-1]
    rises = mark & ~trailing
    v = dict(alarm_once=mark.any(1), alarm_rise=rises.any(1),
             alarm_early=mark[:, :64].any(1), alarm_before=alerts[:, :START].any(1),
             any_write=ph.any((1, 2)), fresh_write=(ph & ~history[:, START-1:STOP-1]).any((1, 2)),
             end_exact=(closed == target).all(1), fixed_harm=wrong,
             early_flips=(ph[:, 63] & mask).sum(1), ever_flips=(ph.any(1) & mask).sum(1),
             changed_ok=((closed == target) & mask).sum(1),
             fixed_ok=((closed == target) & ~mask).sum(1),
             paired=(closed & mask & ~history[:, -1]).sum(1),
             paired64=(closed & mask & ~history[:, STOP+63]).sum(1),
             action_ok=(actions[:, START:STOP] == flip[:, START:STOP]).sum(1),
             pre_damage=history[:, :START].any(1).sum(1),
             return64=(~history[:, STOP+63] & mask).sum(1),
             return192=(~history[:, -1] & mask).sum(1),
             return64_fixed=(~history[:, STOP+63] & ~mask).sum(1),
             return192_fixed=(~history[:, -1] & ~mask).sum(1))
    result = {k:int(x.sum()) for k,x in v.items()}
    if not target.any():
        for k in ("paired", "paired64"):
            result.pop(k)
    else:
        result["ever_exact"] = int(exact.any(1).sum())
    result["first_alarm_median"] = float(np.median(first)) if len(first) else None
    return result, v


def main():
    if not __debug__:
        raise SystemExit("Normal Python ile çalıştırın.")
    common = fit("cift")
    unequal = fit("ayri_hiz")
    results, vectors, saved, sensitivity = {}, {}, {}, {}
    for mode in CASES:
        stream = world(TEST, W, mode)
        results[mode], vectors[mode] = {}, {}
        for arm, params in (("cift", common), ("net_sayim", common), ("ayri_hiz", unequal)):
            run = learner(*stream[:4], arm, params)
            if arm == "cift":
                canonical = run
            if arm == "net_sayim":
                assert all(np.array_equal(run[i], canonical[i]) for i in range(4))
                assert np.array_equal(run[4], canonical[5] - canonical[4])
                assert np.array_equal(run[5], canonical[4] + canonical[5])
                continue
            if mode in ("tek", "farkli_kimlik"):
                saved[mode, arm] = run
            if mode in ("ayni_kimlik", "ikiz"):
                ref = saved["tek" if mode == "ayni_kimlik" else "farkli_kimlik", arm]
                assert all(np.array_equal(x, y) for x, y in zip(run, ref))
            results[mode][arm], vectors[mode][arm] = metrics(run, stream)
        # Post-hoc sensitivity only. No candidate selected or fed back into fitting.
        if mode in ("tek", "temiz", "uc", "farkli_kimlik", "sabit", "rastgele", "gecici"):
            table = {}
            for threshold in (.65, .75, .80, .85, .90):
                if threshold == .80:
                    met = results[mode]["cift"]
                else:
                    ablation = learner(*stream[:4], "cift", common, threshold)
                    met, _ = metrics(ablation, stream)
                    assert met["alarm_once"] == results[mode]["cift"]["alarm_once"]
                table[str(threshold)] = [met["fresh_write"], met["fixed_harm"],
                                         met["changed_ok"], met.get("paired"), met["end_exact"]]
            sensitivity[mode] = table
    draws = np.random.default_rng(111811).integers(W, size=(5000, W))
    def delta(test, ref):
        out = {}
        for key in ("fixed_harm", "changed_ok", "paired", "action_ok"):
            dif = test[key] - ref[key]
            lo, hi = np.quantile(dif[draws].sum(1), [.025, .975])
            out[key] = [int(dif.sum()), round(float(lo), 2), round(float(hi), 2)]
        return out
    difs = {"uc_eksi_farkli_kimlik":delta(vectors["uc"]["cift"], vectors["farkli_kimlik"]["cift"]),
            "uc_eksi_tek":delta(vectors["uc"]["cift"], vectors["tek"]["cift"]),
            "ayri_eksi_cift_tek":delta(vectors["tek"]["ayri_hiz"], vectors["tek"]["cift"]),
            "ayri_eksi_cift_uc":delta(vectors["uc"]["ayri_hiz"], vectors["uc"]["cift"])}
    return dict(worlds=W, phases=[START, STOP-START, END-STOP], seed=TEST, net_identical=True,
                twin_identical=True, dedup_identical=True, results=results, paired_differences=difs, exploratory_threshold=sensitivity)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    result = main()
    if args.check:
        assert result == json.loads(P.read_text(encoding="utf8"))
        print("Kırmızı takım. Bütün toplu sonuçlar ve ikiz kontrolleri eşleşti.")
    else:
        print(json.dumps(result, indent=1, ensure_ascii=False))
