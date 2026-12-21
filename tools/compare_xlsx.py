"""Compare two .xlsx files cell by cell: the browser demo's download and the CLI output.

usage: python tools/compare_xlsx.py browser.xlsx cli.xlsx
Prints sheet names, cell count, differing cells and merged ranges; exit code 1 on any difference.
"""
import sys

from openpyxl import load_workbook


def cells(path):
    wb = load_workbook(path)
    values = {(n, c.coordinate): c.value for n in wb.sheetnames for row in wb[n].iter_rows() for c in row
              if c.value is not None}
    merges = sorted((n, str(m)) for n in wb.sheetnames for m in wb[n].merged_cells.ranges)
    return wb.sheetnames, values, merges


def main(a, b):
    (sa, ca, ma), (sb, cb, mb) = cells(a), cells(b)
    diff = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
    print(f"sheets same={sa == sb} ({len(sa)})  cells={len(ca)}  diff={len(diff)}  merges same={ma == mb}")
    for k in diff[:10]:
        print(f"  {k[0]}!{k[1]}: {ca.get(k)!r} != {cb.get(k)!r}")
    return 0 if sa == sb and not diff and ma == mb else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
