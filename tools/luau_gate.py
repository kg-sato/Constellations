"""Runs gates of tools/gates on this PC without Studio, with the game's own files from src (tools/econ_local.py puts them into one):
    python tools/luau_gate.py flight_aim tunnel_test
A gate asks for a module of Flight as Flight.<Name>, for the rest as RS.Config.<Name> and RS.Shared.<Name>; and
NUMBER("<file>", "<text>") is the number that follows the text in that file."""
import os, re, subprocess, sys, tempfile  # noqa: E401
import econ_local as E

FLIGHT = ("FlightAim", "TunnelRules")


def number(m):
    return re.search(re.escape(m[2]) + r"([\d.]+)", (E.ROOT / m[1]).read_text(encoding="utf-8"))[1]


def run(gate):
    gate = re.sub(r'NUMBER\(("[^"]+"|\w+), "([^"]+)"\)', lambda m: number((0, m[1].strip('"') if m[1][0] == '"' else re.search(rf'local {m[1]} = "([^"]+)"', gate)[1], m[2])), gate)
    mods = "local Flight = node('Flight')\n"
    for n in FLIGHT:
        text = (E.ROOT / "src/client/Flight" / f"{n}.luau").read_text(encoding="utf-8")
        mods += f"MODULES.{n} = function(script)\n" + re.sub(r"(?m)^export type ", "type ", text) + "\nend\n"
    f = tempfile.NamedTemporaryFile("w", suffix=".luau", delete=False, encoding="utf-8", newline="\n")
    f.write(E.bundle(mods + gate))
    f.close()
    try:
        return subprocess.run([str(E.LUAU), "-O2", f.name], creationflags=0x4000).returncode
    finally:
        os.unlink(f.name)


if __name__ == "__main__":
    bad = [g for g in sys.argv[1:] or ("flight_aim", "tunnel_test") if run((E.ROOT / "tools/gates" / f"{g}.luau").read_text(encoding="utf-8"))]
    sys.exit("failed: " + ", ".join(bad) if bad else 0)
