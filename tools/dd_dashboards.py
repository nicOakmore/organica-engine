"""Build the Ops DD and IT DD dashboards from a data room, without a browser.

    python3 tools/dd_dashboards.py                       # the Valdane sample room into out/dd/
    python3 tools/dd_dashboards.py <room dir or zip> <out dir> [ops|it]

Writes, per domain, the delivered report (PPTX) and the checks (CSV), and
exits 1 if the room cannot be read. A failed cross-reference check does not stop the run: it is a
finding and it is on the page.
"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "app")]
import ddroom as R, ddreport as D, ddexport as E, ddexport_ey as EY  # noqa: E402

src = sys.argv[1] if len(sys.argv) > 1 else R.sample_dir()
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "out", "dd")
doms = [sys.argv[3]] if len(sys.argv) > 3 else ["ops", "it"]
room = R.from_zip(open(src, "rb").read(), os.path.basename(src)) if src.endswith(".zip") else (R.sample() if src == R.sample_dir() else R.from_dir(src))
if not room.tables:
    print("no readable files in", src); sys.exit(1)
os.makedirs(out, exist_ok=True)
print(f"{room.label}: {len(room.tables)} files read; missing: {', '.join(room.missing) or 'none'}")
for d in doms:
    run = D.build(room, d)
    base = os.path.join(out, f"Organica_{'ODD' if d == 'ops' else 'ITDD'}_report_{run['company'].replace(' ', '_')}")
    open(base + ".pptx", "wb").write(EY.to_pptx_ey(run))   # the delivered report, EY report format
    run["ties"].to_csv(base + "_checks.csv", index=False)
    t = run["ties"]
    print(f"{d}: {len(run['panels'])} panels, {int((t.result == 'PASS').sum())}/{len(t)} checks pass, "
          f"{sum(len(p['na']) for p in run['panels'])} n.a. flags -> {base}.pptx")
