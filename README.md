# V.I.S.O.R — Vesicular Intensity Separation and Origin Reporting

**Use it here: https://matyasbukva.github.io/visor/**

VISOR tells you how much of the protein mass measured in an extracellular vesicle (EV) preparation is vesicular. It assigns every detected protein to a vesicular or non-vesicular origin using the density-gradient classification of Morales-Sanfrutos et al. (*Nat Cell Biol* 2026), separately for cell-culture medium, serum/plasma and urine, and shows the arithmetic behind every number.

It does **not** count vesicles, size them or judge their integrity, and it is not a purity assay in itself: it reports what published evidence says about the proteins you detected.

## What you get

- **Composition of the measured protein mass**: sEV, NV-dual, NV, unclassified and unmatched shares, weighted by intensity or counted per protein, with the provenance of every call (classified in your matrix, or transferred from conditioned medium).
- **Enrichment over plasma** (serum/plasma samples): how many times more vesicle cargo the preparation holds relative to soluble plasma protein than whole plasma does, with a bootstrap interval, plus the lipoprotein markers APOB (LDL/VLDL) and APOA1 (HDL). Proteins are compared at equal plasma concentration, because mass spectrometry compresses the dynamic range and vesicle proteins are orders of magnitude rarer in plasma than soluble ones; on the neat-serum run of Morales-Sanfrutos et al. this gives ×1.2 (95% CI 0.4–2.1), where a fixed proportional comparison gives ×3.3. The reference is the Human Protein Atlas or, better, a neat plasma or serum sample measured with your own method in the same table. The estimate is conservative near the detection limit.
- **Group comparison corrected for purity**: tests every protein between two groups of samples as measured and at equal purity, and flags differences that only reflect how clean the preparations were.
- **Cellular component over-representation** (Gene Ontology), the **MISEV2023** marker check, per-protein attribution, figures as SVG or 300-dpi PNG, CSV/JSON exports and a methods paragraph.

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
