#!/usr/bin/env python3
"""Extract plasma protein concentrations from the Human Protein Atlas table.

    python tools/build_hpa.py proteinatlas.tsv.zip data/hpa_plasma_concentrations.tsv [data/build_info.json]

Writes four columns: Gene, Uniprot, plasma_conc_ms_pgL, plasma_conc_im_pgL, from the HPA
columns "Blood concentration - Conc. blood MS [pg/L]" and "... IM [pg/L]". VISOR adds
them to its reference in the browser. Source: https://www.proteinatlas.org/download/proteinatlas.tsv.zip
(Human Protein Atlas, CC BY-SA; MS estimates derived from PeptideAtlas)."""
import csv, datetime, io, json, re, sys, zipfile

def open_hpa(path):
    if path.endswith(".zip"):
        z = zipfile.ZipFile(path)
        return io.TextIOWrapper(z.open(next(n for n in z.namelist() if n.endswith(".tsv"))), encoding="utf-8")
    return open(path, encoding="utf-8")

def num(v):
    try:
        x = float(str(v).replace(",", "").strip())
        return f"{x:.6g}" if x > 0 else ""
    except ValueError:
        return ""

def main(hpa_path, out_path, info_path=None):
    t = csv.DictReader(open_hpa(hpa_path), delimiter="\t")
    find = lambda rx: next((c for c in t.fieldnames if re.search(rx, c, re.I)), None)
    gene, acc = find(r"^Gene$"), find(r"^Uniprot$")
    ms, im = find(r"conc.*blood.*\bMS\b"), find(r"conc.*blood.*\bIM\b")
    if not gene or not (ms or im):
        sys.exit(f"HPA table lacks gene or blood-concentration columns: {t.fieldnames[:15]}")
    n_ms = n_im = n = 0
    with open(out_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(["Gene", "Uniprot", "plasma_conc_ms_pgL", "plasma_conc_im_pgL"])
        for r in t:
            a, b = num(r.get(ms, "")) if ms else "", num(r.get(im, "")) if im else ""
            if not (a or b):
                continue
            w.writerow([r[gene].strip(), (r.get(acc) or "").strip() if acc else "", a, b])
            n += 1; n_ms += bool(a); n_im += bool(b)
    print(f"{n} genes with a plasma concentration (MS {n_ms}, immunoassay {n_im}) -> {out_path}")
    if info_path:
        json.dump({"hpa": {"source": "https://www.proteinatlas.org/download/proteinatlas.tsv.zip",
                           "downloaded": datetime.date.today().isoformat(), "columns": [ms, im],
                           "n_ms": n_ms, "n_im": n_im}}, open(info_path, "w"), indent=1)

if __name__ == "__main__":
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    main(*sys.argv[1:])
