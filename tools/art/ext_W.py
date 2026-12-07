"""ext_W (S4 batch W): audit_models.py with each model's own spec budget.

  python tools/art/ext_W.py ArchGate_1 Egg_1 Shrine ...

audit_models.BUDGET is keyed by folder and predates Wave 2 (CorridorProps / Props / Eggs = 500), but the batch brief
budgets gates and hub props at 2,500 and eggs at 1,500. This runs the unchanged audit checks (COLOR_0, no PBR maps,
triangles only, baked pivot rule) per model with the budget recorded in build_info.json by the spec, then merges the
rows into assets/models/audit_tris.json under the shared lock exactly like audit_models.py does.
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_models as AM  # noqa: E402
import jsonlock  # noqa: E402

if __name__ == "__main__":
    names = sys.argv[1:]
    with open(os.path.join(AM.MODELS, "build_info.json"), encoding="utf-8") as f:
        info = json.load(f)
    rows, fails = [], 0
    for n in names:
        b = info[n]
        AM.BUDGET[b["folder"]] = b["budget"]  # shortcut: per-call override; the shared table stays as it is on disk
        r, k = AM.audit([os.path.join(AM.ROOT, b["file"])])
        rows += r
        fails += k
    out = os.path.join(AM.MODELS, "audit_tris.json")

    def merge(d):
        old = {r["name"]: r for r in d.get("models", [])}
        for r in rows:
            old[r["name"]] = r
        return {"generated": time.strftime("%Y-%m-%d %H:%M"), "budgets": d.get("budgets", AM.BUDGET),
                "models": sorted(old.values(), key=lambda r: (r["folder"], r["name"]))}
    jsonlock.update(out, merge, {})
    print("%d model(s), %d FAIL" % (len(rows), fails))
    sys.exit(1 if fails else 0)
