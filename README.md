# V.I.S.O.R — Vesicular Intensity Separation and Origin Reporting

**Use it here: https://matyasbukva.github.io/visor/**

VISOR tells you how much of the protein mass measured in an extracellular vesicle (EV) preparation is vesicular. It assigns every detected protein to a vesicular or non-vesicular origin using the density-gradient classification of Morales-Sanfrutos et al. (*Nat Cell Biol* 2026), separately for cell-culture medium, serum/plasma and urine, and shows the arithmetic behind every number.

It does **not** count vesicles, size them or judge their integrity, and it is not a purity assay in itself: it reports what published evidence says about the proteins you detected.

## What you get

- **Composition of the measured protein mass**: sEV, NV-dual, NV, unclassified and unmatched shares, weighted by intensity or counted per protein, with the provenance of every call (classified in your matrix, or transferred from conditioned medium).
- **Relative enrichment of vesicle-associated over soluble plasma proteins, matched by plasma abundance** (serum/plasma samples): how many times more vesicle cargo the preparation holds relative to soluble plasma protein than whole plasma does, with a bootstrap interval, the same estimate at two other matching widths, and the lipoprotein markers APOB (LDL/VLDL) and APOA1 (HDL). See *Validation and limitations* below.
- **Group comparison corrected for purity**: tests every protein between two groups of samples as measured and at equal purity, and flags differences that only reflect how clean the preparations were.
- **Cellular component over-representation** (Gene Ontology), the **MISEV2023** marker check, per-protein attribution, figures as SVG or 300-dpi PNG, CSV/JSON exports and a methods paragraph.

## Validation and limitations of the enrichment estimate

**Why matching.** Mass spectrometry compresses the dynamic range: on the neat-serum run of Morales-Sanfrutos et al. the slope of log intensity on log plasma concentration lies between 0.53 and 0.95 rather than 1. Vesicle proteins are three to four orders of magnitude rarer in plasma than the soluble proteins they are compared with, so comparing them across that gap inflates the estimate. VISOR therefore compares each sEV protein only with soluble NV proteins of the same plasma abundance (median per tenfold step, at least three per step, interpolated between steps) and reports the median over sEV proteins, with a bootstrap interval over proteins.

**Negative control.** Neat serum is not enriched, so a correct procedure must return about ×1 there. `tools/validate_enrichment.py` reproduces the check from the files in this repository:

| Sample (Morales-Sanfrutos et al., Suppl. Table 7) | fixed proportional line | half-decade steps | one decade (default) | two decades |
|---|---|---|---|---|
| Neat serum (expected ×1) | ×3.17 | ×1.27 | ×1.19 | ×1.04 |
| P100 crude pellet | ×23.8 | ×1.15 | ×0.99 | ×0.82 |

**Assumptions and limitations.**
1. Within a concentration step, mass-spectrometric response does not differ systematically between vesicle-associated and soluble proteins. A tenfold step still leaves some abundance difference inside it; wider steps drift upward, so the page also reports the half-decade and two-decade values and flags a spread of more than twofold.
2. Human Protein Atlas concentrations are accurate to about an order of magnitude, so some proteins fall into the wrong step; medians limit, but do not remove, the effect.
3. Near the detection limit both classes are truncated alike, which pulls the estimate toward ×1: it is conservative.
4. Estimates resting on fewer than 20 sEV proteins are marked as indicative only.
5. The result depends on the Morales-Sanfrutos classification applying to the sample; misclassification also pulls toward ×1.
6. Only a negative control is available here. A positive control with known enrichment (the same plasma before and after isolation, or purified EVs added to plasma at known ratios), or agreement with independent purity measures across samples, is still needed.

## Use

Open the page, drop or paste your table (MaxQuant, DIA-NN, FragPipe or any gene × intensity table), pick the sample matrix and press **Score**. The reference data are built in; nothing has to be uploaded. Your own tables are processed in your browser and never leave your computer.

## Data in this repository

| File | Content | Source and licence |
|---|---|---|
| `data/morales2026/*.xlsx` | Supplementary Tables 1 and 7, unchanged | Morales-Sanfrutos J. et al., *Nat Cell Biol* 28, 622–639 (2026); CC BY-NC-ND 4.0 |
| `data/hpa_plasma_concentrations.tsv` | plasma concentrations per gene (MS and immunoassay, pg/L) | Human Protein Atlas blood resource, proteinatlas.org (MS estimates derived from PeptideAtlas); CC BY-SA |
| `data/go_cc_annotation.csv`, `data/go_cc_hierarchy.csv` | GO cellular component annotation and term hierarchy | Gene Ontology Consortium; CC BY 4.0 |
| `vendor/xlsx.full.min.js` | spreadsheet reader | SheetJS Community Edition; Apache-2.0 |

The classification is assembled from the two supplementary tables in the visitor's browser: one row per gene, the consensus cell-line class (Supplementary Table 1) and the serum and urine classes (Supplementary Table 7). Proteins analysed but without a consensus call are *Unclassified*; when a gene sits in several protein groups, a definite class outranks *Unclassified*. In serum, APOE, APOA1, APOA5, APOF, APOL1 and CLU are counted with the lipoprotein cluster, a VISOR curation choice stated on the page.

On every push, `.github/workflows/deploy.yml` downloads the current Human Protein Atlas table, extracts the plasma concentrations (`tools/build_hpa.py`), commits the extract if it changed, and publishes the site. `data/build_info.json` records the download date.

## Cite

If you use VISOR, please cite Morales-Sanfrutos et al. 2026 for the classification, the Human Protein Atlas (proteinatlas.org) for plasma concentrations, and the Gene Ontology for the cellular component analysis.
