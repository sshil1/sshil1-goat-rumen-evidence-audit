"""Phase 10 evidence-layer audit utilities (goat-rumen evidence map).

Pure functions + a CLI. Inputs are the frozen metadata projections; nothing is
written back to them. Run with `python3 -I evidence_audit.py <handover_dir> <out_dir>`.
"""
from __future__ import annotations
import csv, hashlib, json, sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact

PROJ = {
    "core": "04_AI_FINAL_CORE_Bibliometrix_METADATA_PROJECTION.csv",
    "gradeA": "08_Higher_Source_Evidence_Core_METADATA_PROJECTION.csv",
    "baseline260": "00_LOCKED_260_ORIGINAL_METADATA_PROJECTION.csv",
    "expanded282": "00B_282_SENSITIVITY_ORIGINAL_METADATA_PROJECTION.csv",
}
REQUIRED_COLS = {"id_oa", "DI", "TI", "PY", "DT", "TC", "AU", "AU_CO", "DE", "SO"}
SYNONYMS = {"RUMEN MICROBIOTA": "RUMEN MICROBIOME"}
SEED = 20261130
MAX_BYTES = 50_000_000
_FORMULA_PREFIX = ("=", "+", "-", "@", "\t", "\r")


def safe_path(base: Path, name: str) -> Path:
    """Resolve name under base and refuse traversal / symlink escape."""
    base = base.resolve()
    p = (base / name).resolve()
    if base not in p.parents and p != base:
        raise ValueError(f"path escapes base: {name}")
    return p


def load_projection(handover: Path, key: str) -> pd.DataFrame:
    p = safe_path(Path(handover) / "04_Metadata_projections", PROJ[key])
    if p.stat().st_size > MAX_BYTES:
        raise ValueError("input too large")
    df = pd.read_csv(p, dtype=str, keep_default_na=False)
    missing = REQUIRED_COLS - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    if df.id_oa.duplicated().any():
        raise ValueError("duplicate id_oa")
    return df


def terms(s: str) -> frozenset:
    if s is None or s.strip() in ("", "NA"):
        return frozenset()
    t = {x.strip().upper() for x in s.split(";") if x.strip()}
    return frozenset(SYNONYMS.get(x, x) for x in t)


def top_n(term_sets, n: int = 20) -> list:
    c: dict = {}
    for t in term_sets:
        for x in t:
            c[x] = c.get(x, 0) + 1
    return [k for k, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def overlap(a, b) -> int:
    return len(set(a) & set(b))


def subset_null(term_sets: list, k: int, reps: int, seed: int = SEED):
    """Overlap of top-20 of random k-subsets with the full-set top-20."""
    ref = top_n(term_sets)
    rng = np.random.default_rng(seed)
    n = len(term_sets)
    out = np.empty(reps, dtype=int)
    for i in range(reps):
        idx = rng.choice(n, k, replace=False)
        out[i] = overlap(ref, top_n([term_sets[j] for j in idx]))
    return ref, out


def summarize_null(obs: int, null: np.ndarray) -> dict:
    return {
        "observed": int(obs),
        "null_mean": round(float(null.mean()), 3),
        "null_p2.5": float(np.percentile(null, 2.5)),
        "null_p97.5": float(np.percentile(null, 97.5)),
        "P_null_le_observed": round(float((null <= obs).mean()), 4),
        "reps": int(null.size),
    }


def prevalence_test(term_sets: list, in_group: list, term: str) -> dict:
    has = [term in t for t in term_sets]
    a = sum(h and g for h, g in zip(has, in_group))
    b = sum(in_group) - a
    c = sum(h and not g for h, g in zip(has, in_group))
    d = (len(in_group) - sum(in_group)) - c
    orr, p = fisher_exact([[a, b], [c, d]])
    return {"term": term, "gradeA": f"{a}/{a+b}", "rest": f"{c}/{c+d}",
            "odds_ratio": round(float(orr), 3), "fisher_p": round(float(p), 4)}


def csv_safe(v):
    """Neutralise spreadsheet formula injection in exported text cells."""
    if isinstance(v, str) and v.startswith(_FORMULA_PREFIX):
        return "'" + v
    return v


def write_csv(rows: list, path: Path) -> None:
    if not rows:
        raise ValueError("no rows")
    cols = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: csv_safe(r.get(k, "")) for k in cols})


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def run(handover: Path, out: Path, reps: int = 5000) -> dict:
    core = load_projection(handover, "core")
    ga = load_projection(handover, "gradeA")
    T = [terms(s) for s in core.DE]
    g = core.id_oa.isin(set(ga.id_oa)).tolist()
    if not set(ga.id_oa) <= set(core.id_oa):
        raise ValueError("Grade A not a subset of core")
    ref, null = subset_null(T, sum(g), reps)
    obs = overlap(ref, top_n([t for t, x in zip(T, g) if x]))
    res = {"gradeA_vs_core": summarize_null(obs, null)}
    rng = np.random.default_rng(SEED + 1)
    d1 = np.array([overlap(ref, top_n([t for j, t in enumerate(T) if j != i]))
                   for i in rng.integers(len(T), size=1000)])
    res["drop1_null"] = {int(k): int(v) for k, v in zip(*np.unique(d1, return_counts=True))}
    py = pd.to_numeric(core.PY)
    win = ((py >= 2011) & (py <= 2025)).tolist()
    Tw = [t for t, w in zip(T, win) if w]
    gw = [x for x, w in zip(g, win) if w]
    wref, wnull = subset_null(Tw, sum(gw), reps, SEED + 2)
    wobs = overlap(wref, top_n([t for t, x in zip(Tw, gw) if x]))
    res["window_2011_2025"] = {"n_core": len(Tw), "n_gradeA": sum(gw), **summarize_null(wobs, wnull)}
    res["prevalence"] = [prevalence_test(T, g, t) for t in ("RUMEN MICROBIOME", "RUMEN FERMENTATION")]
    res["seed"] = SEED
    out.mkdir(parents=True, exist_ok=True)
    np.savetxt(out / "null_gradeA_overlap_draws.csv", null, fmt="%d", header="overlap", comments="")
    with open(out / "null_model_results.json", "w") as fh:
        json.dump(res, fh, indent=1)
    return res


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("usage: evidence_audit.py <handover_dir> <out_dir>")
    print(json.dumps(run(Path(sys.argv[1]), Path(sys.argv[2])), indent=1))
