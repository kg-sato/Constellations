"""set_grade (coordinator): record a model's self-grade in assets/models/grades.json under the shared lock (parallel
batch builders must use this instead of editing grades.json by hand).
    python tools/art/set_grade.py <Name> <grade 0-10> <PASS|NEEDS_MESH_POLISH> "<one-line notes>"
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jsonlock  # noqa: E402

MODELS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "models")

if __name__ == "__main__":
    name, grade, status = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    notes = sys.argv[4] if len(sys.argv) > 4 else ""
    assert status in ("PASS", "NEEDS_MESH_POLISH"), status
    row = {"grade": grade, "status": status, "notes": notes, "grader": "self-grade", "time": time.strftime("%Y-%m-%d %H:%M")}

    def put(d):
        d.setdefault("models", {})[name] = {**d["models"].get(name, {}), **row}
        return d
    jsonlock.update(os.path.join(MODELS, "grades.json"), put, {})
    print("graded", name, grade, status)
