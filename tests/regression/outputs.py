"""Write the default output of every regression PDF to a folder, or compare two such folders.

usage: python tests/regression/outputs.py write DIR [--cmd EXE] [--downloads DIR] [--no-download]
       python tests/regression/outputs.py compare DIR_A DIR_B

`write` converts every PDF in tests/regression/files.json with default options, using pdf2xlsx.py
under this Python or, with --cmd, another build of the same CLI (e.g. the Windows pdf2xlsx.exe).
Each input gives <name>.xlsx plus <name>.exit (exit code and last error line). With --no-download only
PDFs already in the downloads folder are used, so a second job can reuse exactly the first job's set.
`compare` checks both folders file by file: exit codes, sheet names, cell values and merged ranges
(tools/compare_xlsx.py). Exit code 1 on any difference or on a file present in only one folder.
The windows-exe workflow uses it to show the .exe writes the same workbooks as the Linux CLI.
"""
import argparse
import json
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cells = runpy.run_path(str(ROOT / "tools" / "compare_xlsx.py"))["cells"]
fetch = runpy.run_path(str(ROOT / "tests" / "regression" / "check.py"))["fetch"]


def write(out, cmd, downloads, download=True):
    spec = json.loads((ROOT / "tests/regression/files.json").read_text(encoding="utf-8"))
    pdfs = [ROOT / i["file"] for i in spec["committed"]]
    for item in spec["download"]:
        if not download and not (downloads / item["file"]).exists():
            print(f"SKIP {item['file']}: not in {downloads}")
            continue
        p = fetch(item, downloads)
        if p is False:
            return 1
        if p:
            pdfs.append(p)
    out.mkdir(parents=True, exist_ok=True)
    base = cmd or [sys.executable, str(ROOT / "pdf2xlsx.py")]
    for pdf in pdfs:
        r = subprocess.run([*base, str(pdf), str(out / f"{pdf.stem}.xlsx")], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        last = (r.stderr or r.stdout).strip().splitlines()[-1:] if r.returncode else []
        (out / f"{pdf.stem}.exit").write_text(f"{r.returncode} {' '.join(last)}".strip() + "\n", encoding="utf-8")
        print(f"{pdf.name}: exit {r.returncode}")
    return 0


def compare(a, b):
    names = sorted({p.name for d in (a, b) for p in d.iterdir()})
    failed = False
    for n in names:
        pa, pb = a / n, b / n
        if not (pa.exists() and pb.exists()):
            print(f"FAIL {n}: only in {a if pa.exists() else b}")
            failed = True
        elif n.endswith(".exit"):
            same = pa.read_text(encoding="utf-8") == pb.read_text(encoding="utf-8")
            if not same:
                print(f"FAIL {n}: {pa.read_text(encoding='utf-8').strip()} != {pb.read_text(encoding='utf-8').strip()}")
            failed |= not same
        else:
            (sa, ca, ma), (sb, cb, mb) = cells(pa), cells(pb)
            diff = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
            ok = sa == sb and not diff and ma == mb
            print(f"{'ok  ' if ok else 'FAIL'} {n}: sheets {len(sb)}, cells {len(cb)}, diff {len(diff)}"
                  + ("" if ma == mb else ", merged ranges differ") + ("" if sa == sb else f", sheets {sa} -> {sb}"))
            for k in diff[:10]:
                print(f"     {k[0]}!{k[1]}: {ca.get(k)!r} -> {cb.get(k)!r}")
            failed |= not ok
    print(f"{len([n for n in names if n.endswith('.xlsx')])} workbooks, " + ("FAILED" if failed else "PASSED"))
    return 1 if failed or not names else 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="mode", required=True)
    w = sub.add_parser("write")
    w.add_argument("dir", type=Path)
    w.add_argument("--cmd", help="CLI to run instead of pdf2xlsx.py, e.g. dist/pdf2xlsx/pdf2xlsx.exe")
    w.add_argument("--downloads", type=Path, default=ROOT / "tests/regression/.cache")
    w.add_argument("--no-download", action="store_true", help="use only PDFs already in --downloads")
    c = sub.add_parser("compare")
    c.add_argument("a", type=Path)
    c.add_argument("b", type=Path)
    a = ap.parse_args()
    if a.mode == "write":
        return write(a.dir, [a.cmd] if a.cmd else None, a.downloads, download=not a.no_download)
    return compare(a.a, a.b)


if __name__ == "__main__":
    sys.exit(main())
