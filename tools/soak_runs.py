"""Coordinator only, Edit mode: run the 2-player soak (Tests/ServerSoakTest via StudioTestService) N times in a row and
save each JSON report to qa/soak/run_<HHMM>_<n>.json (player names scrubbed to Player1/Player2).
    python tools/soak_runs.py [N=3]       prints one summary line per run; exit 1 if any run failed"""
import json, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import studio  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "qa" / "soak"
N = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    bad = 0
    for i in range(1, N + 1):
        raw = studio.run('return game:GetService("StudioTestService"):ExecuteMultiplayerTestAsync(2, "Soak")', "Edit")
        m = re.search(r"\{.*\}", raw, re.S)
        try:
            rep = json.loads(m.group(0)) if m else {"raw": raw[-600:]}
        except Exception as e:
            rep = {"parseError": str(e), "raw": raw[-600:]}
        txt = re.sub(r"Players\.[A-Za-z0-9_]+\.", "Players.<player>.", json.dumps(rep, indent=1))
        (OUT / f"run_{time.strftime('%H%M')}_{i}.json").write_text(txt, encoding="utf-8")
        fl = rep.get("Flights", [])
        ok = rep.get("Result") == "PASS"
        okn = sum(1 for f in fl if f.get("Ok"))
        print(f"run {i}: pass={ok} {rep.get('Seconds')} s flights {okn}/{len(fl)} errors {rep.get('Errors')} "
              f"warnings {rep.get('Warnings')} perf {json.dumps(rep.get('Perf'))} shadow {json.dumps(rep.get('ShadowScore'))} failures {rep.get('Failures')}", flush=True)
        if not ok or okn != len(fl) or rep.get("Errors"):
            bad += 1
        time.sleep(3)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
