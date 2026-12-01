import json, os, sys
from pathlib import Path
import numpy as np, pandas as pd, pytest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import evidence_audit as ea

HANDOVER = Path(os.environ.get("HANDOVER", Path(__file__).resolve().parents[2] / "data"))
CORE_SHA = "4cf88ed956a4123d11d5dd7ab7a44b3148509156215466057787d60b49f0ad52"

# ---------- unit tests ----------
def test_terms_normalises_and_dedupes():
    assert ea.terms(" rumen microbiota; Goat;goat ;") == frozenset({"RUMEN MICROBIOME", "GOAT"})
    assert ea.terms("NA") == frozenset() and ea.terms("") == frozenset()

def test_top_n_tiebreak_lexicographic():
    sets = [frozenset({"B", "A"}), frozenset({"C"})]
    assert ea.top_n(sets, 2) == ["A", "B"]

def test_subset_null_full_size_is_identity():
    sets = [frozenset({f"T{i%7}", f"U{i%3}"}) for i in range(30)]
    ref, null = ea.subset_null(sets, 30, 10)
    assert (null == len(ref)).all()

def test_subset_null_reproducible():
    sets = [frozenset({f"T{i%11}"}) for i in range(40)]
    assert (ea.subset_null(sets, 10, 50, 1)[1] == ea.subset_null(sets, 10, 50, 1)[1]).all()

def test_prevalence_test_counts():
    T = [frozenset({"X"})] * 3 + [frozenset()] * 3
    r = ea.prevalence_test(T, [True, True, False, True, False, False], "X")
    assert r["gradeA"] == "2/3" and r["rest"] == "1/3"

@pytest.mark.parametrize("v", ["=HYPERLINK(1)", "+1", "-cmd", "@SUM(A1)", "\tx"])
def test_csv_safe_neutralises_formulas(v):
    assert ea.csv_safe(v).startswith("'")

def test_csv_safe_leaves_plain():
    assert ea.csv_safe("Lei 2025") == "Lei 2025" and ea.csv_safe(5) == 5

def test_safe_path_blocks_traversal(tmp_path):
    with pytest.raises(ValueError):
        ea.safe_path(tmp_path, "../../etc/passwd")

def test_load_rejects_missing_columns(tmp_path):
    d = tmp_path / "04_Metadata_projections"; d.mkdir()
    pd.DataFrame({"id_oa": ["1"]}).to_csv(d / ea.PROJ["core"], index=False)
    with pytest.raises(ValueError, match="missing columns"):
        ea.load_projection(tmp_path, "core")

def test_load_rejects_duplicate_ids(tmp_path):
    d = tmp_path / "04_Metadata_projections"; d.mkdir()
    pd.DataFrame({c: ["1", "1"] for c in ea.REQUIRED_COLS}).to_csv(d / ea.PROJ["core"], index=False)
    with pytest.raises(ValueError, match="duplicate"):
        ea.load_projection(tmp_path, "core")

def test_write_csv_injection_roundtrip(tmp_path):
    p = tmp_path / "o.csv"
    ea.write_csv([{"a": "=1+1", "b": "ok"}], p)
    assert p.read_text().splitlines()[1].startswith("'=1+1")

# ---------- integration tests on frozen projections ----------
needs_data = pytest.mark.skipif(not HANDOVER.exists(), reason="handover not present")

@needs_data
def test_frozen_counts():
    n = {k: len(ea.load_projection(HANDOVER, k)) for k in ea.PROJ}
    assert n == {"core": 145, "gradeA": 48, "baseline260": 260, "expanded282": 282}

@needs_data
def test_core_set_relations():
    c, g, b, e = (set(ea.load_projection(HANDOVER, k).id_oa) for k in ea.PROJ)
    assert g <= c and len(c & b) == 118 and len(c & e) == 140

@needs_data
def test_null_model_end_to_end(tmp_path):
    r = ea.run(HANDOVER, tmp_path, reps=5000)
    ga = r["gradeA_vs_core"]
    assert ga["observed"] == 12
    assert 13.5 < ga["null_mean"] < 15.5
    assert 0.03 < ga["P_null_le_observed"] < 0.12
    assert r["window_2011_2025"]["n_core"] == 119 and r["window_2011_2025"]["n_gradeA"] == 42
    pm = {x["term"]: x for x in r["prevalence"]}
    assert pm["RUMEN MICROBIOME"]["gradeA"] == "32/48" and pm["RUMEN MICROBIOME"]["rest"] == "84/97"
    assert json.loads((tmp_path / "null_model_results.json").read_text())["seed"] == ea.SEED

@needs_data
def test_frozen_core_hash_listed():
    rel = HANDOVER / "03_Frozen_release_documentation" / "RELEASE_SHA256.csv"
    assert CORE_SHA in rel.read_text()
