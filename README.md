# Goat rumen microbiome evidence map — companion deposit (V10)

Companion data and code for the manuscript *AI-adjudicated evidence map of goat rumen microbiome research* (Shil, Koner, Mandal, Debnath).

## Contents
| Folder | What it holds |
|---|---|
| `data/04_Metadata_projections/` | Frozen bibliographic projections (260 locked, 282 sensitivity, 145 core, 48 Grade A). Fields: id, DOI, title, year, type, citations, authors, countries, keywords, source. **No abstracts.** |
| `data/03_Frozen_release_documentation/` | Release hashes (`RELEASE_SHA256.csv`), summary, decision and grade counts, QC. |
| `data/02_Supplementary_analysis/` | Excerpt-free supplementary tables S1–S27 subset (S26 source-locator index, S27 compact study matrix, etc.). Curated text columns are author/AI-written paraphrases, not source quotations. |
| `results/` | Phase 10 tables S30–S37 (CSV + XLSX) and null-model draws/JSON. |
| `figures/` | Figures 7 (null model) and 8 (assay ladder). |
| `code/` | `evidence_audit.py`, `build_tables.py`, `make_figures.py`, and `tests/` (19 unit + integration tests). |

## Reproduce
```bash
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
HANDOVER=$PWD/data python -I -m pytest code/tests -q
python -I code/evidence_audit.py data results/null_model   # seed 20261130, 5,000 reps
```
Integration tests check the frozen counts (145/48/260/282), overlaps (118/140) and the core-file SHA-256 against `RELEASE_SHA256.csv`.

## Deliberately excluded (rights)
Full-text JATS/XML, the S17 source-excerpt table, full-text caches and any abstract-bearing upstream tables are **not** redistributed. S26 gives XPath locators and XML hashes so readers can re-derive anchors from the publishers' own copies.

## Limitations and AI use
Screening, adjudication and grading were performed with AI assistance; author verification is in progress and no independent human screening was done. This is an evidence map, not an exhaustive systematic or scoping review. 1,696 of 2,727 records remain unresolved.

## Licence
Code: MIT (`LICENSE`). Data, tables, figures: CC BY 4.0 (`LICENSE-DATA`).

## Citation
See `CITATION.cff`. DOI: assigned by Zenodo on release.
