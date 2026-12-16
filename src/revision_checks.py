"""Additional checks added in response to the peer reviews (Task 5 -> final paper).

Steps (run one, or `all`):

    env           CPU, RAM, OS, Python/NumPy versions, BLAS and thread settings
                  -> data/processed/environment.json
    speedup-ci    95% bootstrap CI of the speed-up S and of the p95 difference,
                  absolute peak memory per load (from the existing raw log; no re-measurement)
                  -> data/processed/speedup_ci.csv
    equivalence   both bootstrap implementations on IDENTICAL resamples:
                  maximum absolute coefficient difference
                  -> data/processed/equivalence_check.csv
    real          benchmark protocol (5 warm-up + 50 evaluation runs, B = 200) on the design
                  matrices of the four survey models (N = 115)
                  -> data/processed/real_data_benchmark.csv
    bstab         stability of the survey bootstrap intervals for B = 200, 1000, 2000, 5000
                  -> data/processed/b_stability.csv

Usage (from the repository root):
    python src/revision_checks.py all
    python src/revision_checks.py speedup-ci

The existing benchmark and analysis code is imported, not modified.
"""
import argparse
import ctypes
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import benchmark as survey  # noqa: E402  (survey analysis pipeline)
import run_experiment as bench  # noqa: E402  (synthetic benchmark)

SEED = 42
N_BOOT = 2000
OUT = Path("data/processed")
RAW = Path("data/raw/test_run.jsonl")
CONFIG = Path("configs/config.yaml")


# ----------------------------------------------------------------------------- helpers
def survey_matrices():
    """Design matrices (with intercept) and outcomes of the four survey models, as in benchmark.py."""
    with open(CONFIG, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    df = pd.read_csv(cfg["paths"]["data"])
    scores = survey.build_scores(df, cfg).dropna()
    z = scores.apply(survey.zscore)
    out = {}
    for name, spec in cfg["models"].items():
        X = survey.design(z, list(spec["predictors"]) + list(cfg["controls"]))
        Xc = np.column_stack([np.ones(len(X)), X.values])
        out[name] = (Xc, z[spec["dv"]].values)
    return out, cfg


def baseline_from_idx(Xc, y, idx):
    """Baseline: one least-squares fit per resample (same call as run_experiment.bootstrap_baseline)."""
    return np.array([np.linalg.lstsq(Xc[i], y[i], rcond=None)[0] for i in idx])


def proposed_from_idx(Xc, y, idx):
    """Proposed: resample counts + batched normal equations.

    The last four lines are the same computation as run_experiment.bootstrap_proposed; only the
    counts come from the given indices instead of a fresh multinomial draw, so that both
    implementations see identical resamples.
    """
    n, k = Xc.shape
    counts = np.stack([np.bincount(i, minlength=n) for i in idx]).astype(float)
    outer = (Xc[:, :, None] * Xc[:, None, :]).reshape(n, k * k)
    xtx = (counts @ outer).reshape(len(idx), k, k)
    xty = counts @ (Xc * y[:, None])
    return np.linalg.solve(xtx, xty[..., None])[..., 0]


# ----------------------------------------------------------------------------- steps
def step_env():
    def sh(cmd):
        try:
            return subprocess.check_output(cmd, text=True, stderr=subprocess.DEVNULL, timeout=20).strip()
        except Exception:
            return None

    cpu = None
    if platform.system() == "Windows":
        cpu = sh(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor).Name"])
    cpu = cpu or platform.processor() or "unknown"

    ram_gb = None
    if platform.system() == "Windows":
        class MEM(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong),
                        ("total_phys", ctypes.c_ulonglong), ("avail_phys", ctypes.c_ulonglong),
                        ("total_page", ctypes.c_ulonglong), ("avail_page", ctypes.c_ulonglong),
                        ("total_virt", ctypes.c_ulonglong), ("avail_virt", ctypes.c_ulonglong),
                        ("avail_ext", ctypes.c_ulonglong)]
        m = MEM()
        m.length = ctypes.sizeof(MEM)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        ram_gb = round(m.total_phys / 1024 ** 3, 1)
    else:
        try:
            ram_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1024 ** 3, 1)
        except Exception:
            pass

    blas = None
    try:
        cfgd = np.show_config(mode="dicts")
        b = cfgd.get("Build Dependencies", {}).get("blas", {})
        blas = {"name": b.get("name"), "version": b.get("version")}
    except Exception:
        pass

    info = {
        "cpu": cpu,
        "logical_cores": os.cpu_count(),
        "ram_gb": ram_gb,
        "os": platform.platform(),
        "python": platform.python_version(),
        "numpy": np.__version__,
        "blas": blas,
        "thread_env": {k: os.environ.get(k) for k in
                       ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")},
        "note": "Describes the machine that ran this script. The synthetic benchmark log "
                "(data/raw/test_run.jsonl) is described by this file only if it was recorded on "
                "the same machine.",
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "environment.json").write_text(json.dumps(info, indent=2), encoding="utf-8")
    print(json.dumps(info, indent=2))


def step_speedup_ci():
    raw = pd.read_json(RAW, lines=True)
    ev = raw[(raw["phase"] == "evaluation") & (~raw["error"])]
    rng = np.random.default_rng(SEED)
    rows = []
    for n, g in ev.groupby("n_respondents"):
        xb = g[g["method"] == "baseline"]["latency_ms"].to_numpy(float)
        xp = g[g["method"] == "proposed"]["latency_ms"].to_numpy(float)
        ib = rng.integers(0, len(xb), (N_BOOT, len(xb)))
        ip = rng.integers(0, len(xp), (N_BOOT, len(xp)))
        s_boot = np.median(xb[ib], axis=1) / np.median(xp[ip], axis=1)
        d95_boot = np.percentile(xb[ib], 95, axis=1) - np.percentile(xp[ip], 95, axis=1)
        mem = g.groupby("method")["peak_mem_mb"].median()
        rows.append({
            "n_respondents": int(n),
            "median_baseline_ms": np.median(xb), "median_proposed_ms": np.median(xp),
            "speedup_S": np.median(xb) / np.median(xp),
            "S_ci_low": np.percentile(s_boot, 2.5), "S_ci_high": np.percentile(s_boot, 97.5),
            "p95_baseline_ms": np.percentile(xb, 95), "p95_proposed_ms": np.percentile(xp, 95),
            "p95_diff_ms(base-prop)": np.percentile(xb, 95) - np.percentile(xp, 95),
            "p95_diff_ci_low": np.percentile(d95_boot, 2.5), "p95_diff_ci_high": np.percentile(d95_boot, 97.5),
            "peak_mem_baseline_mb": mem["baseline"], "peak_mem_proposed_mb": mem["proposed"],
            "mem_ratio": mem["proposed"] / mem["baseline"],
        })
    res = pd.DataFrame(rows).round(4)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "speedup_ci.csv", index=False)
    print(res.to_string(index=False))


def step_equivalence(tol=1e-8, n_resamples=200):
    cases = []
    for n in (100, 1000, 5000):  # synthetic loads, same generator as the benchmark
        Xc, y = bench.make_data(n, bench.N_PREDICTORS, np.random.default_rng(SEED + n))
        cases.append((f"synthetic n={n}", Xc, y, True))
    mats, _ = survey_matrices()
    for name, (Xc, y) in mats.items():
        cases.append((f"survey {name} (N={len(y)})", Xc, y, True))
    # stress tests: expected to expose the weakness of normal equations
    Xc, y = bench.make_data(1000, bench.N_PREDICTORS, np.random.default_rng(SEED))
    near = Xc.copy()
    near[:, -1] = near[:, -2] + 1e-6 * np.random.default_rng(1).normal(size=len(y))
    cases.append(("stress: nearly collinear columns (1e-6)", near, y, False))
    dup = Xc.copy()
    dup[:, -1] = dup[:, -2]
    cases.append(("stress: exactly duplicated column", dup, y, False))

    rows = []
    for label, Xc, y, must_pass in cases:
        idx = np.random.default_rng(SEED).integers(0, len(y), (n_resamples, len(y)))
        base = baseline_from_idx(Xc, y, idx)
        try:
            prop = proposed_from_idx(Xc, y, idx)
            diff = float(np.max(np.abs(base - prop)))
            status = "ok" if diff < tol else "DIFFERENT"
        except np.linalg.LinAlgError as e:
            diff, status = float("nan"), f"solver error: {e}"
        rows.append({"case": label, "p_incl_intercept": Xc.shape[1],
                     "cond_X": float(np.linalg.cond(Xc)), "max_abs_diff": diff,
                     "tolerance": tol, "status": status, "expected_to_pass": must_pass})
    res = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "equivalence_check.csv", index=False)
    pd.set_option("display.width", 200)
    print(res.to_string(index=False))


def step_real():
    mats, _ = survey_matrices()
    rows = []
    for name, (Xc, y) in mats.items():
        res = {}
        for method, func in bench.METHODS.items():
            lat, mem = [], []
            run_id = 0
            for phase, count in (("warmup", bench.N_WARMUP), ("evaluation", bench.N_EVAL)):
                for _ in range(count):
                    run_id += 1
                    l, m, e = bench.one_run(func, Xc, y, SEED + run_id)
                    if phase == "evaluation" and not e:
                        lat.append(l)
                        mem.append(m)
            res[method] = (np.array(lat), np.median(mem))
        b, p = res["baseline"], res["proposed"]
        rows.append({
            "model": name, "n": len(y), "p_incl_intercept": Xc.shape[1],
            "median_baseline_ms": np.median(b[0]), "median_proposed_ms": np.median(p[0]),
            "speedup_S": np.median(b[0]) / np.median(p[0]),
            "p95_baseline_ms": np.percentile(b[0], 95), "p95_proposed_ms": np.percentile(p[0], 95),
            "peak_mem_baseline_mb": b[1], "peak_mem_proposed_mb": p[1],
            "mem_ratio": p[1] / b[1],
        })
    res = pd.DataFrame(rows).round(4)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "real_data_benchmark.csv", index=False)
    pd.set_option("display.width", 200)
    print(res.to_string(index=False))


def step_bstab():
    with open(CONFIG, encoding="utf-8") as f:
        cfg = yaml.safe_load(f)
    df = pd.read_csv(cfg["paths"]["data"])
    scores = survey.build_scores(df, cfg).dropna()
    z = scores.apply(survey.zscore)
    alpha = cfg["alpha"]
    rows = []
    for name, spec in cfg["models"].items():
        terms = list(spec["predictors"])
        X = survey.design(z, terms + list(cfg["controls"]))
        y = z[spec["dv"]]
        key = [t for t in terms if ":" in t] or [terms[0]]
        for B in (200, 1000, 2000, 5000):
            lo, hi = survey.bootstrap_ci(y, X, B, alpha, np.random.default_rng(cfg["seed"]))
            ci = dict(zip(X.columns, zip(lo, hi)))
            for t in key:
                rows.append({"hypothesis": name, "term": t, "B": B,
                             "ci_low": ci[t][0], "ci_high": ci[t][1]})
    res = pd.DataFrame(rows)
    ref = res[res["B"] == 5000].set_index(["hypothesis", "term"])
    res["max_limit_change_vs_B5000"] = [
        max(abs(r.ci_low - ref.loc[(r.hypothesis, r.term), "ci_low"]),
            abs(r.ci_high - ref.loc[(r.hypothesis, r.term), "ci_high"])) for r in res.itertuples()]
    res = res.round(4)
    OUT.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT / "b_stability.csv", index=False)
    pd.set_option("display.width", 200)
    print(res.to_string(index=False))


STEPS = {"env": step_env, "speedup-ci": step_speedup_ci, "equivalence": step_equivalence,
         "real": step_real, "bstab": step_bstab}


def main():
    ap = argparse.ArgumentParser(description="Revision checks requested by the peer reviewers")
    ap.add_argument("step", choices=list(STEPS) + ["all"])
    args = ap.parse_args()
    for name in (STEPS if args.step == "all" else [args.step]):
        print(f"\n===== {name} =====")
        STEPS[name]()


if __name__ == "__main__":
    main()
