"""Build Phase 10 tables (CSV + XLSX). All values transcribed from verified sources
in this session; 'not reported/not verified' used where unknown (never zero)."""
import sys, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence_audit import write_csv, csv_safe
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
NR = "not reported/not verified"
GA = {1,2,4,5,7,8,9,10,11,16,19,21,23,24,30,31,32,33}
OUTSIDE = {6,12,15,34,35}
NOT_S20 = {7,8,9,11,32,33}
refs = [
 (1,"Wang LZ 2016","10.1371/journal.pone.0160198","PLoS One 2016;11:e0160198","Red yeast rice lowers CH4 and alters archaea","Complete","none found",""),
 (2,"Li L 2023","10.1038/s41598-023-39953-2","Sci Rep 2023;13:13134","Selenohomolanthionine and rumen eukaryotes","Add vol/article no.","none found",""),
 (3,"Fan PF 2024","10.1093/jas/skae019.095","J Anim Sci 2024;102(Suppl 1):84-85","Cottonseed and rumen microbiota (parasite challenge)","Conference abstract; label as such","none found","Only conference abstract in core; drives 144 sensitivity"),
 (4,"Rios de Alvarez 2025","10.1093/jas/skaf094","J Anim Sci 2025;103:skaf094","Cottonseed performance under H. contortus","Indexed title lacks 'goats' - retain [sic]","none found",""),
 (5,"Lei Y 2025","10.1186/s13059-025-03788-z","Genome Biol 2025;26:311","P. bryantii and milk fat","Claim correction: 160 samples = 123 new + 37 public; HH/LL 10 vs 10 extremes of 177; PB14 trial n=5/group pen-confounded, 17 d","none found","PMC12476046 full text checked"),
 (6,"Bowers RM 2017","10.1038/nbt.3893","Nat Biotechnol 2017;35(8):725-731","MIMAG standard","Complete title '(MISAG) and ... (MIMAG) of bacteria and archaea'","none found","Methods reference"),
 (7,"Li LP 2022","10.3389/fmicb.2022.942848","Front Microbiol 2022;13:942848","Selenohomolanthionine growth and bacteria","Add vol/article no.","none found","Cited but not in S20"),
 (8,"Jiao J 2015","10.1128/AEM.00203-15","Appl Environ Microbiol 2015;81(10):3502-3509","Epithelial bacteria during development","Add vol/pages","none found","Cited but not in S20"),
 (9,"Mao SY 2016","10.1111/1462-2920.12724","Environ Microbiol 2016;18(2):525-541 (epub 2015-02-03)","Grain feeding microbiome-metabolome","Date convention: frozen PY 2014 vs issue 2016 vs epub 2015; state rule","none found","PMID 25471302; cited but not in S20"),
 (10,"Chen J 2024","10.3389/fmicb.2024.1445223","Front Microbiol 2024;15:1445223","Host-microbe interactions and growth","Add vol/article no.","none found",""),
 (11,"Wang D 2023","10.1186/s40168-023-01652-5","Microbiome 2023;11:215","Keystone bacteria and lactation","Add vol/article no.","none found","Cited but not in S20"),
 (12,"Gloor GB 2017","10.3389/fmicb.2017.02224","Front Microbiol 2017;8:2224","Compositionality","Complete","none found","Methods reference"),
 (13,"Xu J 2025","10.1186/s13059-025-03789-y","Genome Biol 2025;26:345","SARA tolerance epithelium","Claim correction: 47 goats; 15 susceptible vs 21 tolerant post hoc; many analyses n=5/group; RMT arms n=3","none found","PMC12509349 checked"),
 (14,"Chen X 2025","10.1186/s40168-025-02202-x","Microbiome 2025;13:215","Tryptophan/IAA and SARA inflammation","Note shared 47-goat cohort with ref 13; RMT 3 donors->8 recipients","Correction published (ref 15)","PMC12548289 checked"),
 (15,"Chen X 2025 correction","10.1186/s40168-025-02305-5","Microbiome 2025;13:252","Published erratum to ref 14","Cite as correction notice","is correction",""),
 (16,"Zhang X 2025","10.1186/s40168-025-02112-y","Microbiome 2025;13:118","Diet selection and fibre utilisation","Complete","none found",""),
 (17,"Zhang X 2026","10.1186/s40168-025-02275-8","Microbiome 2026;14:13 (epub 2025-12-02)","Biochanin A and N efficiency","Pooled metaproteomics (2 goats/pool; control and BH only); frozen PY 2025 vs issue 2026","none found","PMC12777280 checked"),
 (18,"Xu Q 2023","10.3389/fmicb.2023.1101849","Front Microbiol 2023;14:1101849","Biochanin A lactation","Complete; parent design of ref 17","none found",""),
 (19,"Rabee AE 2025","10.3389/fmicb.2025.1492742","Front Microbiol 2025;16:1492742","Feed efficiency, breeds, host genome","Add vol/article no.","none found",""),
 (20,"Li M 2024","10.5713/ab.24.0120","Anim Biosci 2024;37(12):2081-2090","Heat stress rumen microbiome","Add issue","none found",""),
 (21,"Denman SE 2015","10.3389/fmicb.2015.01087","Front Microbiol 2015;6:1087","Halogenated methane analog metagenome","Add vol/article no.","none found",""),
 (22,"Candyrine SCL 2018","10.1371/journal.pone.0199840","PLoS One 2018;13(7):e0199840","Lovastatin CH4","Claim correction: 3 doses (2/4/6 mg/kg BW); CH4/kg DMI -7.8%, -20.4%, -21.0% (Results); 16S V3-V4 amplicon not shotgun; methanogen reduction only a trend","none found","PMC6033401 checked; internal 11.4% figure in source Discussion"),
 (23,"Andersen TO 2023","10.1038/s41396-023-01407-y","ISME J 2023;17(7):1128-1140","Ciliate metabolism","4 cows + 4 goats Latin square; 32 samples; goat proteomic n not verified","none found","PMC10284877 checked"),
 (24,"Corral-Jara KF 2026","10.3389/fmicb.2026.1852812","Front Microbiol 2026;17:1852812 (epub 2026-09-04)","Species-specific methanogenesis inhibition","Same animals as ref 23 / Martin 2021; not independent replication","none found","PMC13585762 checked"),
 (25,"Xu J 2026","10.1002/exp2.70142","Exploration 2026;6(2):70142","Mycobiome thiamine and SARA","Shared cohort with refs 13-14","none found",""),
 (26,"Zhao Y 2026","10.1186/s40168-026-02398-6",NR,"Gastrointestinal N metabolism","Volume/article no. not verified","none found",""),
 (27,"Ma J 2026","10.1038/s41522-026-01031-6",NR,"L. plantarum silage and milk fat","Volume/article no. not verified","none found",""),
 (28,"Liu H 2026","10.1038/s41522-026-01125-1",NR,"Nano-Se and ARGs in Hainan Black goats","Volume/article no. not verified","none found",""),
 (29,"Wang W 2026","10.1186/s12866-026-05563-x",NR,"Dissolved H2 with age","Volume/article no. not verified","none found",""),
 (30,"Li J 2026","10.1093/jas/skag294",NR,"GABA and buck semen","Reproduction endpoint; microbial link indirect","none found",""),
 (31,"Du H 2025","10.3390/microorganisms13020394","Microorganisms 2025;13(2):394","Roughage source, dams and offspring","Animals are 36 Inner Mongolia cashmere goats although title says 'ewes'/'lambs' - keep, note [sic]","none found","PMID 40005760"),
 (32,"Wang C 2026","10.3389/fmicb.2026.1734810",NR,"Dietary CP and performance","Volume not verified","none found","Cited but not in S20"),
 (33,"Su Z 2026","10.3390/antiox15010011","Antioxidants 2026;15(1):11 (epub 2025-12-21)","Melatonin, gut microbiota, muscle","Gut not rumen compartment; frozen PY 2025 vs cited 2026","none found","Cited but not in S20"),
 (34,"Kelliher JM 2025","10.1038/s41564-025-02186-2","Nat Microbiol 2025;10(12):3059-3068","STREAMS reporting","Add issue","none found","Methods reference"),
 (35,"Tricco AC 2018","10.7326/M18-0850","Ann Intern Med 2018;169(7):467-473","PRISMA-ScR","Complete; PMID 30178033","none found","Methods reference"),
]
rows=[]
for n,a,doi,loc,claim,act,ret,note in refs:
    stratum = "outside corpus" if n in OUTSIDE else ("core: Grade A" if n in GA else "core: Grade B/C")
    rows.append({"ref":n,"short":a,"DOI":doi,"verified_locator":loc,"claim_supported_in_V10":claim,
      "verification_source":"PubMed metadata" + ("; PMC full text" if "checked" in note else ""),
      "correction_or_retraction":ret,"corpus_stratum":stratum,"in_S20":"no" if n in NOT_S20 or n in OUTSIDE else "yes",
      "action_V10":act,"notes":note})
write_csv(rows, OUT/"S30_claim_to_source_verification.csv")

new = [
 ("NE01","10.1186/s42523-026-00605-1","PMC13681919","Animal Microbiome 2026","Frothy bloat","40 Nubian goats; 6 high-bloat vs 6 no-bloat extremes","rumen fluid (oral tube, single time)","metatranscriptome (activity); DNase/rRNA depletion "+NR,"bloat score (3 scorers, 8-d mean), foam, viscosity, pH","case-extreme, observational","separate pens; extreme selection inflates effects","activity-level association"),
 ("NE02","10.3389/fmicb.2024.1416883","PMC11322510","Front Microbiol 2024","High-concentrate diet","12 Da'er goats (6M/6F), n=6/diet","rumen content","metatranscriptome (TRIzol); DNase/rRNA depletion "+NR,"ADG 139 vs 169 g/d","diet contrast, individually housed, 60 d","sex balance not analysed as factor","activity-level association"),
 ("NE03","10.1186/s40168-023-01733-5","PMC10801991","Microbiome 2024","Early-life resistome","48 Laiwu black kids, 6/age x 8 ages; 43 metagenomes after QC","rumen","shotgun metagenome (potential)","ARG abundance","serial slaughter cross-sectional","not within-animal trajectories; farm antibiotic use; milk source untested","potential; age association"),
 ("NE04","10.1093/ismejo/wrae002","PMC10872696","ISME J 2024","Early-life GI MAG atlas","60 Xiangdong kids, 12/timepoint x 5","rumen, ileum, colon (124 samples)","shotgun; 1,002 HQ MAGs (>=90%/<=5%)","development","serial slaughter","phytobiotic analysis uses ileal data from parallel study","potential; reference genomes"),
 ("NE05","10.3389/fmicb.2025.1595924","PMC12277267","Front Microbiol 2025","Quebracho tannin and CH4","8 goats, 2x 4x4 Latin square, 0-6% CT","rumen","16S + archaeal/fungal/protozoal amplicons (composition)","CH4 by individual open-circuit chambers","randomised crossover","companion of Battelli 2024 (shared animals)","measured phenotype + composition"),
 ("NE06","10.3389/fmicb.2022.950587","PMC9453810","Front Microbiol 2022","peNDF and CH4","30 Lezhi black goats, 5 diets n=6; CH4 n=3/diet; microbiome n=3/diet","rumen (post-mortem)","16S (composition)","CH4 in 4 chambers","diet trial, subset measured","n=3 per diet for key endpoints; part of larger project","measured phenotype, low power"),
 ("NE07","10.1038/s41598-024-83017-y","PMC11682336","Sci Rep 2024","Heat stress (season)","10 Korean native goats, within-animal May vs Aug","rumen","16S + NMR metabolomics","THI 57.1 vs 80.3","before-after, no concurrent control","season/age/time confounded; feed intake not measured","association"),
 ("NE08","10.3389/fmicb.2019.00847","PMC6479175","Front Microbiol 2019","Dietary energy","24 Boer x YRD goats, 3 diets n=8, tie-stalls","rumen (single post-mortem, 6 h)","shotgun gene abundance (potential)","MCP via urinary purine derivatives (indirect)","diet trial","single timepoint","potential + indirect phenotype"),
 ("NE09","10.3389/fmicb.2020.596681","PMC7782429","Front Microbiol 2020","Urea and nickel","12 goats, n=6, isonitrogenous","rumen","shotgun; CONCOCT bins >60% completeness (below MIMAG HQ)","urease activity (kit) + Ni (AAS)","diet trial","bins below HQ threshold","direct enzyme activity"),
 ("NE10","10.3390/fermentation11080450",NR,"Fermentation 2025",NR,NR,NR,NR,NR,NR,"no PMC full text; not appraised","not appraised"),
]
cols=["new_id","DOI","PMCID","journal_year","topic","animals_and_design_n","compartment","assay_and_level","phenotype_measured","design","key_limitation","evidence_level"]
write_csv([dict(zip(cols,r))|{"register_version":"V10-NEW-1 (separate from frozen core)"} for r in new], OUT/"S31_new_evidence_register_V10.csv")

corr=[
 ("Lei 2025 (ref 5)","160 goat rumen metagenomes from 8 breeds","123 newly sampled + 37 public; 5,514 MAGs at 99% ANI","Cohort provenance; not all new samples"),
 ("Lei 2025 (ref 5)","177 phenotyped goats support milk-fat association","10 HH vs 10 LL selected at +/-0.5 SD extremes of 177 Saanen; LEfSe treated samples as independent; serum NAM HH 9 vs LL 7","Extreme-phenotype selection; effect sizes inflated"),
 ("Lei 2025 (ref 5)","P. bryantii supplementation causal for milk fat","10 Guanzhong goats, n=5/group, groups housed in separate pens, 17 d","Pen fully confounded with treatment; pilot only"),
 ("Xu 2025 (ref 13)","SARA susceptible vs tolerant cohort","47 tie-stalled goats; 15 vs 21 classified post hoc on day 35 pH; many omics n=5/group; RMT arms n=3","Phenotype not randomised; very small transfer arms"),
 ("Chen 2025 (ref 14)","Independent support for epithelial resilience","Same 47-goat program as ref 13 (and ref 25)","Cohort dependency: count as one evidence lineage"),
 ("Zhang 2026 biochanin (ref 17)","Metaproteome across groups","Pools of 2 goats; control and BH only; parent design Xu 2023 (ref 18)","Pool is unit of analysis; dose arm absent"),
 ("Candyrine 2018 (ref 22)","11% and 20.4% CH4 reduction at two levels; deep metagenome","Three doses: -7.8%, -20.4%, -21.0% CH4/kg DMI; 16S V3-V4 amplicon; methanogen decrease only a trend (P>0.05)","Numerical and assay-level error"),
 ("Andersen 2023 / Corral-Jara 2026 (refs 23-24)","Two studies support ciliate/methanogenesis response","Same 4 cows + 4 goats Latin squares (32 samples)","Not independent replication; goat n=4"),
 ("Du 2025 (ref 31)","Ewe/lamb study","36 Inner Mongolia cashmere goats; title uses ewe/lamb","Species terminology; eligible"),
]
write_csv([dict(zip(["study","V9_statement_or_assumption","verified_design_fact","consequence"],c)) for c in corr], OUT/"S32_cohort_assay_corrections.csv")

recon=[("Core",145,"2 external + 7 original-excluded + 118 selected + 18 unresolved-263"),
 ("Secondary",50,"8 + 22 + 20"),("Excluded",836,"818 + 2 + 16"),("Unresolved",1696,"1368 + 119 + 209"),
 ("Total",2727,"2 + 2201 + 261 + 263"),("Grade A",48,"subset of core"),("Grade B",72,"all ARCHIVED_XML"),
 ("Baseline 260",260,"118 core + 22 secondary + 1 review exclusion + 119 unresolved"),
 ("Source depth",145,"ARCHIVED_XML 112 + MASTER_ABSTRACT 31 + PRIOR_ASSESSMENT_ONLY 2"),
 ("XML by period",145,"2020+: 95/113 XML; pre-2020: 17/32 XML")]
write_csv([{"set":a,"n":b,"decomposition":c,"status":"reproduced from frozen documentation/projections"} for a,b,c in recon], OUT/"S33_count_reconciliation.csv")

nm=json.load(open(sys.argv[2]))
nrows=[{"analysis":"Grade A (48) vs core top-20",**{k:v for k,v in nm["gradeA_vs_core"].items()}},
       {"analysis":"Window 2011-2025 Grade A (42) vs core (119)",**{k:v for k,v in nm["window_2011_2025"].items() if k not in("n_core","n_gradeA")}}]
write_csv(nrows, OUT/"S34_null_model_summary.csv")
write_csv([{"term":p["term"],"gradeA":p["gradeA"],"rest_of_core":p["rest"],"odds_ratio":p["odds_ratio"],"fisher_p_two_sided":p["fisher_p"]} for p in nm["prevalence"]], OUT/"S35_term_prevalence_tests.csv")
write_csv([{"records_retained":145-1,"top20_overlap":k,"count_of_1000":v} for k,v in nm["drop1_null"].items()], OUT/"S36_drop1_null.csv")

# workbook
wb=openpyxl.Workbook(); wb.remove(wb.active)
import csv as _c
for f in sorted(OUT.glob("S3*.csv")):
    ws=wb.create_sheet(f.stem[:31])
    with open(f,encoding="utf-8") as fh:
        for i,r in enumerate(_c.reader(fh)):
            ws.append([csv_safe(x) for x in r])
    for c in ws[1]: c.font=Font(bold=True,color="FFFFFF"); c.fill=PatternFill("solid",fgColor="1F4E79")
    for col in ws.columns: ws.column_dimensions[col[0].column_letter].width=min(60,max(10,max(len(str(c.value or "")) for c in col)//2))
    for row in ws.iter_rows(min_row=2):
        for c in row: c.alignment=Alignment(wrap_text=True,vertical="top")
    ws.freeze_panes="A2"
wb.save(OUT/"Phase10_Supplementary_Tables_S30-S36.xlsx")
print("ok", [p.name for p in OUT.iterdir()])
