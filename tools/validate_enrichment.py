#!/usr/bin/env python3
"""Negative control for VISOR's relative enrichment over plasma.

Runs the same procedure as the web page on the neat-serum and crude-pellet (P100)
measurements of Morales-Sanfrutos et al. 2026 (Supplementary Table 7, in data/morales2026),
with the Human Protein Atlas extract in data/. Neat serum is, by definition, not enriched,
so a correct procedure should return about 1-fold there.

    pip install openpyxl
    python tools/validate_enrichment.py

Classes come from Table 7 itself (EV -> sEV, NV -> soluble anchor; lipoproteins and the
proteins clotting or platelet release changes between plasma and serum are left out of
the anchor), so this check does not depend on how VISOR assembles its reference."""
import csv, math, os, statistics as st, sys
import openpyxl

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
L2 = math.log2(10)
SKIP = set("FGA FGB FGG F2 F5 F8 F13A1 F13B VWF PLG SERPINC1 KNG1 PF4 PF4V1 PPBP THBS1 SPARC "
           "TGFB1 PDGFA PDGFB SELP CXCL12 TAGLN2".split())

def hpa():
    out = {}
    with open(os.path.join(ROOT, "data", "hpa_plasma_concentrations.tsv"), encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            v = r["plasma_conc_ms_pgL"] or ""
            if v:
                out[r["Gene"].strip().upper()] = float(v)
    return out

def curve(anchor, w):
    """median d of soluble proteins per step of w decades (>=3 per step), linear between steps"""
    bw, bins = w * L2, {}
    for x, d in anchor:
        bins.setdefault(math.floor(x / bw), []).append(d)
    pts = sorted(((k + 0.5) * bw, st.median(v)) for k, v in bins.items() if len(v) >= 3)
    if not pts:
        return None
    lo, hi = pts[0][0] - bw / 2, pts[-1][0] + bw / 2
    def at(x):
        if x < lo or x > hi: return None
        if x <= pts[0][0]: return pts[0][1]
        if x >= pts[-1][0]: return pts[-1][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x <= x1: return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return at

def estimate(rows, w):
    anchor = [(x, d) for c, g, x, d in rows if c == "NV" and g not in SKIP]
    at = curve(anchor, w)
    if not at: return None
    e = [d - at(x) for c, g, x, d in rows if c == "EV" and at(x) is not None]
    return (2 ** st.median(e), len(e)) if len(e) >= 5 else None

def fixed(rows):
    nv = [d for c, g, x, d in rows if c == "NV" and g not in SKIP]
    ev = [d for c, g, x, d in rows if c == "EV"]
    return 2 ** (st.median(ev) - st.median(nv))

def main():
    conc = hpa()
    wb = openpyxl.load_workbook(os.path.join(ROOT, "data", "morales2026", "41556_2026_1878_MOESM10_ESM.xlsx"), read_only=True)
    it = wb["Serum"].iter_rows(values_only=True)
    h = list(next(it))
    gi, ci = h.index("Genes"), h.index("Classification")
    cols = {"neat serum (expected 1)": h.index("Raw serum (log10 intensity)"), "P100 crude pellet": h.index("P100 (log10 intensity)")}
    runs = {k: [] for k in cols}
    for r in it:
        g = str(r[gi] or "").split(";")[0].strip().upper()
        if g not in conc: continue
        c = {"EV": "EV", "NV": "NV"}.get(str(r[ci] or "").strip(), "other")
        for k, i in cols.items():
            try: v = float(r[i])
            except (TypeError, ValueError): continue
            if v > 0:
                x = math.log2(conc[g])
                runs[k].append((c, g, x, v * L2 - x))
    print(f"{'sample':26s}{'fixed line':>12s}{'half decade':>16s}{'one decade':>16s}{'two decades':>16s}")
    for k, rows in runs.items():
        cells = [f"x{fixed(rows):.2f}"]
        for w in (0.5, 1, 2):
            e = estimate(rows, w)
            cells.append(f"x{e[0]:.2f} (n={e[1]})" if e else "-")
        print(f"{k:26s}{cells[0]:>12s}" + "".join(f"{c:>16s}" for c in cells[1:]))

if __name__ == "__main__":
    sys.exit(main())
