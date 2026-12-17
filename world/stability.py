"""Refit the archived hunger model on whole-economy resamples, on CPU or CUDA."""
import argparse
import json
from pathlib import Path
import time

import numpy as np
import torch

import context_data
import hunger
import replay

DRAWS = 512
SEED = 317
BUDGETS = (.2, .1, .3)
THRESHOLDS = (1, .5, 2)


def device_for(request):
    if request not in ("cpu", "gpu", "auto"):
        raise ValueError("Choose cpu, gpu or auto")
    if request == "gpu" and not torch.cuda.is_available():
        raise RuntimeError("GPU requested, but CUDA is unavailable. No CPU run was substituted.")
    return torch.device("cuda" if request != "cpu" and torch.cuda.is_available() else "cpu")


def resample(groups, n, seed):
    """First row reproduces the published fit. Each subsequent row is one refit."""
    if n < 1:
        raise ValueError("Need at least one resample")
    places, inverse = np.unique(groups, return_inverse=True)
    size = len(places)
    rng = np.random.default_rng(seed)
    count = np.ones((n + 1, size), dtype=np.int32)
    for row in count[1:]:
        row[:] = np.bincount(rng.integers(size, size=size), minlength=size)
    return count[:, inverse]


@torch.inference_mode()
def fit_batch(x, labels, weights, device):
    """Batched equivalent of replay.fit with integer multiplicities for training rows."""
    def tensor(a):
        return torch.as_tensor(a, dtype=torch.float64, device=device)

    x, y, w = map(tensor, (x, labels, weights))
    b = torch.zeros((len(w), x.shape[1]), dtype=x.dtype, device=device)
    penalty = torch.eye(x.shape[1], dtype=x.dtype, device=device) * 4
    penalty[-1, -1] = .01
    pos, neg = w @ y, w @ (1 - y)
    constant = (pos == 0) | (neg == 0)
    b[:, -1] = torch.where(constant, torch.log((pos + .5) / (neg + .5)), 0.)
    done = constant
    for _ in range(15):
        p = torch.sigmoid((b @ x.T).clamp(-30, 30))
        grad = (w * (p - y)) @ x + b @ penalty
        h = x.T @ ((w * p * (1 - p)).unsqueeze(-1) * x) + penalty
        step = torch.linalg.solve(h, grad.unsqueeze(-1)).squeeze(-1)
        b -= torch.where(done[:, None], 0., step)
        done = done | (step.abs().amax(dim=1) < 1e-8)
        if done.all():
            break
    if not done.all() or not torch.isfinite(b).all():
        raise ArithmeticError("A refit failed to converge")
    return b.cpu().numpy()


def refit(food, context, year, threshold, device, draws, batch, seed, verify_all):
    """No evaluation release is available to this function."""
    ids, now, train, changes, groups, _ = hunger.inputs(food, context, year)
    x, z = hunger.design(train), hunger.design(now[ids])
    labels = changes >= threshold - 1e-8
    weights = resample(groups, draws, [seed, year])
    coeff = np.concatenate([fit_batch(x, labels, weights[j:j+batch], device)
                            for j in range(0, draws + 1, batch)])
    # The reference expands rows explicitly, uses NumPy, and shares no batch solver.
    check = range(draws + 1) if verify_all else sorted({0, 1, draws})
    for j in check:
        rows = np.repeat(np.arange(len(groups)), weights[j])
        ref = replay.fit(x[rows], labels[rows])
        np.testing.assert_allclose(coeff[j], ref, rtol=1e-7, atol=1e-8)
    ref_ids, published, _ = hunger.scores(food, context, year, threshold)
    np.testing.assert_array_equal(ids, ref_ids)
    pct = np.stack([hunger.percentile(logits) for logits in coeff @ z.T])
    blend = .5 * pct + .5 * published[3]
    np.testing.assert_allclose(blend[0], published[5], rtol=0, atol=1e-10)
    return ids, blend


def decisions(blend, budget):
    flags = replay.allocate(blend, budget)
    original, frequency = flags[0], flags[1:].mean(axis=0)
    # Average the resampled scores, then enforce exactly the original review budget.
    bagged = replay.allocate(blend[1:].mean(axis=0, keepdims=True), budget)[0]
    moved = np.maximum(0, original - flags[1:]).sum(axis=1).mean()
    return original, frequency, bagged, moved


def counts(w, actual, threshold):
    hit = w @ (actual >= threshold - 1e-8)
    unknown = w @ ~np.isfinite(actual)
    return np.array([w.sum(), hit, w.sum() - hit - unknown, unknown])


def report(values):
    return {key: round(float(x), 4) for key, x in
            zip(("flags", "caught", "false", "unknown"), values)}


def revisions(saved, year, ids, threshold, base, bag):
    """Keep both sets of flags fixed and compare the same records across releases."""
    later = replay.outcome(saved[2026], year, 0)[ids]
    for vintage in range(year, 2026):
        earlier = replay.outcome(saved[vintage], year, 0)
        if np.isfinite(earlier).sum() < 100:
            continue
        matched = np.isfinite(earlier[ids]) & np.isfinite(later)
        first = matched & (earlier[ids] >= threshold - 1e-8)
        latest = matched & (later >= threshold - 1e-8)
        return dict(year=year, release=vintage, matched=int(matched.sum()),
                    removed=int((first & ~latest).sum()), added=int((~first & latest).sum()),
                    events=[int(first.sum()), int(latest.sum())],
                    original=[round(float(base @ a), 4) for a in (first, latest)],
                    ensemble=[round(float(bag @ a), 4) for a in (first, latest)])
    return None


def run(device, draws=DRAWS, batch=32, seed=SEED, verify_all=False):
    if batch < 1:
        raise ValueError("Batch size must be positive")
    names, _ = hunger.load()
    saved = replay.releases()
    scenarios = []
    for threshold in THRESHOLDS:
        results = {b: [] for b in BUDGETS}
        for year in hunger.LATE:
            context = context_data.read(year - 1, names)
            ids, blend = refit(saved[year-1], context, year, threshold, device,
                               draws, batch, seed, verify_all)
            for budget in BUDGETS:
                base, freq, bag, moved = decisions(blend, budget)
                actual = replay.outcome(saved[2026], year, 0)[ids]
                rows = [counts(w, actual, threshold) for w in (base, base * (freq >= .8), bag)]
                revision = revisions(saved, year, ids, threshold, base, bag)
                results[budget].append((np.stack(rows), moved, revision))
            print(f"{year} | rise {threshold:g} | {draws} resamples fitted", flush=True)
        for budget, years in results.items():
            base, steady, bag = np.sum([r[0] for r in years], axis=0)
            scenarios.append(dict(threshold=threshold, budget=budget,
                                  original=report(base), steady=report(steady),
                                  meanReplaced=round(float(sum(r[1] for r in years)), 3),
                                  ensemble=report(bag),
                                  revisions=[r[2] for r in years if r[2] is not None]))
    return dict(seed=seed, draws=draws, scenarios=scenarios)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--device", choices=["auto", "gpu", "cpu"], default="auto")
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--seed", type=int, default=SEED)
    parser.add_argument("--verify-all", action="store_true")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    device = device_for(args.device)
    torch.set_num_threads(1)
    label = torch.cuda.get_device_name(device) if device.type == "cuda" else "CPU only"
    print(f"Training on {label} | PyTorch {torch.__version__} | CUDA {torch.version.cuda}", flush=True)
    start = time.monotonic()
    result = run(device, args.draws, args.batch, args.seed, args.verify_all)
    checked = (args.draws + 1 if args.verify_all else min(3, args.draws + 1))
    print(f"{checked * len(hunger.LATE) * len(THRESHOLDS)} NumPy parity checks passed "
          f"in {time.monotonic() - start:.1f}s including training")
    print(json.dumps(result["scenarios"][0], indent=2))
    if args.out:
        args.out.write_text(json.dumps(result, indent=2, allow_nan=False)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
