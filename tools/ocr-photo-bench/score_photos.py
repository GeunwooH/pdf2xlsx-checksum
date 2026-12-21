"""Score demo OCR xlsx files against truth xlsx made from the same page's text layer.
Numbers: every numeric token in truth tables; a hit when the same token string appears in the OCR workbook
(table sheets, any cell, as multiset). Cells: truth non-empty cells whose exact text (spaces removed) appears
as a whole cell anywhere in the OCR tables (multiset, position ignored); tables: truth tables with an OCR
table of the same rows x columns.
usage: python score_photos.py <out dir> <truth dir> <tag>   (reads <out>/<tag>-<page>-<kind>.xlsx)"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

from openpyxl import load_workbook

NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?")


def tables(path):
    wb = load_workbook(path)
    out = []
    for n in wb.sheetnames:
        if n in ("검산", "Checks", "checks"):
            continue
        g = [["" if v is None else str(v).replace(" ", "") for v in r] for r in wb[n].iter_rows(values_only=True)]
        out.append(g)
    return out


def nums(ts):
    c = Counter()
    for g in ts:
        for r in g:
            for v in r:
                for m in NUM.findall(v):
                    m = m.replace(",", "")
                    if m.endswith(".0"):
                        m = m[:-2]
                    if len(m.strip("-")) >= 2:
                        c[m] += 1
    return c


out, truth, tag = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
rep = []
for t in sorted(truth.glob("*.xlsx")):
    T = tables(t)
    for x in sorted(out.glob(f"{tag}-{t.stem}-*.xlsx")):
        kind = x.stem[len(f"{tag}-{t.stem}-"):]
        O = tables(x)
        tn, on = nums(T), nums(O)
        hit = sum(min(v, on[k]) for k, v in tn.items())
        extra = sum(on.values()) - hit
        tc = Counter(v for g in T for r in g for v in r if v)
        oc = Counter(v for g in O for r in g for v in r if v)
        cells = sum(tc.values())
        cell_ok = sum(min(v, oc[k]) for k, v in tc.items())
        shape_ok = sum(any(len(h) == len(g) and all(len(a) == len(b) for a, b in zip(h, g)) for h in O) for g in T)
        rep.append({"page": t.stem, "kind": kind, "tables": f"{shape_ok}/{len(T)} same shape (ocr found {len(O)})",
                    "numbers": f"{hit}/{sum(tn.values())}", "wrong_or_extra_numbers": extra, "cells": f"{cell_ok}/{cells}"})
print(json.dumps(rep, ensure_ascii=False, indent=1))
