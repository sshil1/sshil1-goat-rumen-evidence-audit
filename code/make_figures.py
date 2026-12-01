"""Figure 7 (null model) and Figure 8 (assay ladder from automated cues, S27)."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence_audit import write_csv, safe_path
tables, figs, handover = map(Path, sys.argv[1:4])
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
# Fig 7
null = np.loadtxt(tables/"null_model/null_gradeA_overlap_draws.csv", skiprows=1)
nm = json.load(open(tables/"null_model/null_model_results.json"))["gradeA_vs_core"]
fig, ax = plt.subplots(figsize=(6, 3.6))
v, c = np.unique(null, return_counts=True)
ax.bar(v, c/c.sum(), color="#9fb6cd", edgecolor="#1f4e79", width=0.8, label="Random 48-record subsets of core (5,000)")
ax.axvline(nm["observed"], color="#b03a2e", lw=2, label=f"Grade A observed = {nm['observed']}/20")
ax.set_xlabel("Top-20 DE-term overlap with full core (n = 145)"); ax.set_ylabel("Proportion of draws")
ax.set_title(f"Null mean {nm['null_mean']:.1f}; 95% interval {nm['null_p2.5']:.0f}-{nm['null_p97.5']:.0f}; P(null <= obs) = {nm['P_null_le_observed']:.3f}", fontsize=8.5)
ax.spines[["top","right"]].set_visible(False); ax.legend(frameon=False, fontsize=7.5, loc="upper right")
fig.tight_layout(); fig.savefig(figs/"Figure_7_null_model.png", dpi=300); fig.savefig(figs/"Figure_7_null_model.pdf")
# Fig 8
d = pd.read_csv(safe_path(handover/"02_Supplementary_analysis", "S27_reviewer_compact_study_matrix.csv"), dtype=str).fillna("")
def cues(s): return {x.strip() for x in s.split(";") if x.strip()}
def tier(r):
    a, f = cues(r.Assay_cue_types), cues(r.Functional_cue_types)
    if {"microbial_RNA","metaproteome"} & a or {"microbial_RNA","metaproteome","enzyme_activity"} & f: return "3 Activity (microbial RNA/protein/enzyme cue)"
    if "shotgun" in a: return "2 Genetic potential (shotgun cue)"
    if a - {"NOT_LOCATED"}: return "1 Composition only (amplicon/qPCR/culture)"
    return "0 Assay not located"
d["tier"] = d.apply(tier, axis=1)
d["phenotype"] = d.Phenotype_cue_types.apply(lambda s: "phenotype cue" if cues(s)-{"NOT_LOCATED"} else "no phenotype cue")
d["metab"] = d.Functional_cue_types.str.contains("metabolite_measurement")
tab = pd.crosstab(d.tier, d.phenotype)
rows = [{"assay_tier": t, "n": int(tab.loc[t].sum()), "with_phenotype_cue": int(tab.loc[t].get("phenotype cue", 0)),
         "with_metabolite_cue": int(d[d.tier==t].metab.sum()),
         "caveat": "automated S27 cues; 121/145 not case-adjudicated; RNA_to_cDNA cue excluded (often host RT-qPCR)"} for t in sorted(tab.index)]
write_csv(rows, tables/"S37_assay_tier_from_automated_cues.csv")
fig, ax = plt.subplots(figsize=(7.2, 3.6))
lab = [r["assay_tier"] for r in rows]; y = np.arange(len(lab))
wp = [r["with_phenotype_cue"] for r in rows]; np_ = [r["n"]-r["with_phenotype_cue"] for r in rows]
ax.barh(y, wp, color="#1f4e79", label="with phenotype cue"); ax.barh(y, np_, left=wp, color="#c9d6e3", label="no phenotype cue")
for i, r in enumerate(rows): ax.text(r["n"]+1, i, str(r["n"]), va="center", fontsize=8)
ax.set_yticks(y, lab); ax.set_xlabel("Core records (n = 145)")
ax.set_title("Highest assay tier per record\n(automated cues; not perturbation-validated)", fontsize=8.5, loc="left")
ax.spines[["top","right"]].set_visible(False); ax.legend(frameon=False, fontsize=8, loc="lower right")
fig.tight_layout(); fig.savefig(figs/"Figure_8_assay_ladder.png", dpi=300); fig.savefig(figs/"Figure_8_assay_ladder.pdf")
print(rows)
