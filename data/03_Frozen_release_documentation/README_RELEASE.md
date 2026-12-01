# Goat Rumen Microbiome Evidence Corpus — AI-adjudicated v1.0
Release label: 2026-11-30. **Analytical freeze, AI-only; not human approval, systematic-review certification, or a claim of exhaustive retrieval.**

## Release decision
The primary analysis is frozen at **145 publications**, not 145 independent experiments. The complete decision register covers **2,727 identifiable records** (2,725 original plus two external). The additional unverified Chinese-language lead in the Phase 6N source register is not in that denominator: its bibliographic identity has not been authenticated. It is neither included nor excluded. The baseline and earlier sensitivity set are immutable comparators.

| Disposition | Count |
|---|---:|
| Core direct microbial evidence | 145 |
| Secondary evidence, separate from primary analysis | 50 |
| AI rule/source-based exclusion from primary scope | 836 |
| Unresolved, not analyzed and not counted as excluded | 1,696 |
| Total | 2,727 |

The core comprises 118 earlier baseline records, 25 additional records from the original discovery universe (seven previously excluded and 18 held), and two new external studies. All 22 Phase 6J candidates are retained. Three other original hold records enter the core. The 260 baseline breaks down into 118 core, 22 secondary, one review excluded, and 119 unresolved. Reduction in size reflects an evidence threshold and primary-scope restriction rather than 115 proven ineligible papers. The earlier 282 scenario remains available as a broad sensitivity set.

## Frozen decision rules and precedence
The eligibility policy requires original research with directly measured goat-rumen microorganisms. Microbial counts/culture and molecular assays qualify; fermentation chemistry alone and non-ruminal microbial endpoints do not. Resource, isolate, ex-vivo or reanalysis publications are retained separately. Non-original publication formats and explicit wrong-host studies are excluded from primary scope. Insufficient evidence (including inaccessible full text, missing abstract or unlinked host/assay/sampling/result) is abstention, not exclusion. The coded decision rules and precedence are in 19_Rebuild_AI_Adjudicated_Corpus.py; historical rule events are in 03. The policy was applied iteratively in this turn, including checking borderline titles and loosening same-sentence restrictions when source-linked methods/result cues supported scope. It was not prospectively registered or independently validated. It is a deterministic computational release policy, not a calibrated classifier probability threshold.

Core evidence grades: **A=48** targeted source assessments (including publisher/abstract and archived XML reviews; not all independently reread full texts); **B=72** rule-supported archived XML host, sampling, microbial assay and outcome anchors with title/context inspection; **C=25** explicit title/abstract-positive rule. These are evidence-source grades, not a risk-of-bias scale. B anchors are retrieval cues and may not prove that a specific sample underwent a specific assay; the 48-record A subset is a more conservative sensitivity analysis, not a gold standard. Exclusions include title/abstract-level evidence of non-goat experimental hosts and explicit publication type, and prior source-based scope decisions; not all excluded papers underwent full-text verification. The 478 XML DOI/checksum matches establish source identity, not automatic eligibility. Prior AI judgments are not independent human judgments.

## Study independence and coverage
Both external research candidates now qualify: 10.1038/s41598-023-39953-2 and 10.1371/journal.pone.0160198. The former likely shares a 32-goat trial with 10.3389/fmicb.2022.942848; the latter has an unresolved accession conflict involving PRJNA290544. No fabricated SRR/SAMN/animal keys; exact animal-level authentication remains unestablished. The Phase6N crosswalk/lineage registers and four indexed BioSample examples are preserved as prior source evidence. A shared accession alone does not establish identical animals, and unmatched publications cannot be presumed independent. The core biological crosswalk joins earlier evidence only where a unique DOI is available. A missing evidence field is unassessed, not a negative. No aggregate independent animal count or meta-analysis is authorized by this freeze.

The original fixed 200 exclusion sample contains 88 rule-excluded and 112 unresolved records in this release. These decisions use the same AI pipeline; they do not establish an independent reference standard. Do not calculate sensitivity or missed-eligibility prevalence from them. The two external discoveries establish that the search universe is incomplete; the primary analysis cannot support a claim of exhaustive coverage or absence of research.

## Use of the release
- 04_AI_FINAL_CORE_56col_Bibliometrix.csv: authoritative frozen 145-row bibliometric dataset.
- 04_AI_FINAL_CORE_Decision_Records.csv and 22_Final_Core_Biological_Evidence_Crosswalk.csv: source/lineage-aware companion tables.
- 02_Full_2727_Eligibility_Decision_Register.csv: all decisions with grades, rule identifiers, sources and provenance.
- 05–07: separate secondary, exclusion and unresolved registers.
- 08: conservative A-source sensitivity set (48).
- 13–16: recalculated descriptive summaries, annual counts, term/source frequencies and unweighted document-pair edge counts. Name strings are not disambiguated identities; DE is transformed metadata, not verified author keywords. Counts are publication-level. Citation counts for two external records are unavailable and excluded from citation summaries; the external metadata are less complete, so comparisons must use the available denominators. 2026 is an incomplete publication year.
- 11: documented article-type correction for the 2022 selenium study; original snapshots unchanged.
- 18: source input file hashes. 19: reproducible adjudication script. 23: optional R import script (not executed here). The CSV, not the optional RDS, is authoritative.
- SOURCE_Phase6N files: earlier verified accession statements, unresolved sample-key template, and external discovery register. These are source artifacts and retain their historical status.

## Reproduction
The separate reproducibility-input ZIP contains the exact input files, preserving relative paths in 18. Extract it to a directory named inputs. From a Python environment with pandas and lxml installed, run `python 19_Rebuild_AI_Adjudicated_Corpus.py inputs rebuilt`. Use a fresh output folder. The script replays computational classification, source checks and statistics using the versioned prior source assessments and embedded external metadata; it does not redo independent literature screening or live repository verification. Supplementary release-level crosswalk and summary checks are generated by the packaging script. All release artifacts are hashed; change decisions by a new version rather than overwriting this release.

## Manuscript methods disclosure (proposed text)
Eligibility decisions were finalized computationally using AI-assisted screening protocols, targeted source checks and a categorical source-evidence hierarchy. Archived Methods and Results sections and bibliographic metadata were used to distinguish directly measured goat-rumen microorganisms from adjacent gastrointestinal, fermentation-only and secondary resource studies. Records without decisive evidence were retained in a separate unresolved register and excluded from quantitative analysis without being declared ineligible. The resulting evidence-qualified subset of 145 publications was frozen for reproducible exploratory bibliometric analysis; higher-source and prior broader datasets were retained for sensitivity analyses. AI screening passes were not independent human reviews and no independent reference-standard screening accuracy was estimated. Publication-level bibliometrics did not establish independence of experimental animals or sequencing samples. The authors must accurately disclose AI use and remain responsible for any submitted work.

## Claim limits
Final **computational** decisions are locked for this version. No human screening, certification or approval is asserted. The 145 core records represent a selected evidence-qualified subset and not a validated complete inventory. Biological causal claims require study-specific experimental appraisal; this release does not establish a causal microbiome effect or study independence. The unresolved 1,696 records and third discovery remain available for future versioned investigation without reopening the frozen snapshot.
