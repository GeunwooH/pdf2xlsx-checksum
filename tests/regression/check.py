"""Regression check: default output of this checkout vs the previous release, cell by cell.

usage: python tests/regression/check.py [--baseline REF] [--downloads DIR]

For every PDF in tests/regression/files.json, converts it with the current pdf2xlsx.py and with
pdf2xlsx.py from REF (default: the latest v* tag), both with default options, and compares sheet
names, cell values and merged ranges (tools/compare_xlsx.py). Files under "download" are fetched
into DIR (default: tests/regression/.cache), checked against their sha256, and skipped with a note
when the host cannot be reached. Exit code 1 on any cell difference or checksum mismatch.

If a change is meant to alter the default output, say so in the pull request; this check will fail
on purpose and the reviewer decides.
"""
import argparse
import hashlib
import json
import runpy
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
cells = runpy.run_path(str(ROOT / "tools" / "compare_xlsx.py"))["cells"]


def latest_tag():
    tags = subprocess.run(["git", "tag", "--list", "v*", "--sort=-v:refname"], cwd=ROOT,
                          capture_output=True, text=True, check=True).stdout.split()
    if not tags:
        sys.exit("no v* tag found; fetch tags (actions/checkout with fetch-depth: 0)")
    return tags[0]


def fetch(item, cache):
    path = cache / item["file"]
    if not path.exists():
        cache.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(item["url"], headers={"User-Agent": "Mozilla/5.0"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                path.write_bytes(r.read())
        except OSError as e:
            print(f"SKIP {item['file']}: download failed ({e})")
            return None
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    if digest != item["sha256"]:
        print(f"FAIL {item['file']}: sha256 {digest} != {item['sha256']}")
        return False
    return path


def convert(script, pdf, out):
    r = subprocess.run([sys.executable, str(script), str(pdf), str(out)], capture_output=True, text=True)
    return r.returncode, (r.stderr or r.stdout).strip().splitlines()[-1:] if r.returncode else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--baseline", help="git ref of the previous release (default: latest v* tag)")
    ap.add_argument("--downloads", type=Path, default=ROOT / "tests/regression/.cache")
    a = ap.parse_args()
    ref = a.baseline or latest_tag()
    spec = json.loads((ROOT / "tests/regression/files.json").read_text())
    failed = False
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        old = tmp / "baseline_pdf2xlsx.py"
        old.write_bytes(subprocess.run(["git", "show", f"{ref}:pdf2xlsx.py"], cwd=ROOT,
                                       capture_output=True, check=True).stdout)
        pdfs = [ROOT / i["file"] for i in spec["committed"]]
        for p in pdfs:
            if not p.exists():
                print(f"FAIL {p.name}: missing file")
                failed = True
        pdfs = [p for p in pdfs if p.exists()]
        for item in spec["download"]:
            p = fetch(item, a.downloads)
            failed |= p is False
            if p:
                pdfs.append(p)
        print(f"baseline {ref}, {len(pdfs)} files")
        for pdf in pdfs:
            outs = []
            for tag, script in (("old", old), ("new", ROOT / "pdf2xlsx.py")):
                out = tmp / f"{pdf.stem}-{tag}.xlsx"
                code, err = convert(script, pdf, out)
                outs.append((code, err, out))
            (c_old, e_old, x_old), (c_new, e_new, x_new) = outs
            if c_old or c_new:
                same = c_old == c_new and e_old == e_new
                print(f"{'ok  ' if same else 'FAIL'} {pdf.name}: exit {c_old} -> {c_new} {e_new or e_old}")
                failed |= not same
                continue
            (sa, ca, ma), (sb, cb, mb) = cells(x_old), cells(x_new)
            diff = sorted(k for k in set(ca) | set(cb) if ca.get(k) != cb.get(k))
            ok = sa == sb and not diff and ma == mb
            print(f"{'ok  ' if ok else 'FAIL'} {pdf.name}: sheets {len(sb)}, cells {len(cb)}, diff {len(diff)}"
                  + ("" if ma == mb else ", merged ranges differ") + ("" if sa == sb else f", sheets {sa} -> {sb}"))
            for k in diff[:10]:
                print(f"     {k[0]}!{k[1]}: {ca.get(k)!r} -> {cb.get(k)!r}")
            failed |= not ok
    print("FAILED" if failed else "PASSED")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
