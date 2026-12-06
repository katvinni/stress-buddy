"""run_all.py - run Stress Buddy on every case folder in benchmark/.

Each case folder has sol.cpp, brute.cpp, meta.txt (input_shape) and an
optional run_args.txt (extra command-line options for that case).
Run from the repo root:  python3 benchmark/run_all.py
It only reports what the tool printed. Hint grades are judged by hand
and live in benchmark/results.md.
"""
import shlex
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
REPO = HERE.parent


def read_meta(path):
    """key: value lines -> dict. Tolerates a missing space after the colon."""
    meta = {}
    for line in path.read_text().splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            meta.setdefault(key.strip(), value.strip())   # first occurrence wins
    return meta


def summarize(out):
    """Pull the interesting parts out of the tool's printed output."""
    lines = out.splitlines()
    shrink = next((l for l in lines if l.startswith(("Shrunk", "Simplified"))), "-")
    minimal = "-"
    if "Minimal input:" in lines:
        i = lines.index("Minimal input:") + 1
        body = []
        while i < len(lines) and not lines[i].startswith(
                ("Your solution printed", "Brute force printed", "Your stderr")):
            body.append(lines[i])
            i += 1
        minimal = " / ".join(x for x in body if x.strip())
    hints = [l.strip()[2:] for l in lines if l.startswith("  * ")]
    return shrink, minimal, hints


def run_case(folder):
    meta = read_meta(folder / "meta.txt")
    bug = meta.get("real_bug", "")
    if not bug or bug.upper().startswith("TODO"):
        return "skipped (real_bug not recorded yet)", "-", "-", []
    shape = meta.get("input_shape", "NONE")
    if shape == "NONE":
        return "skipped (no supported input shape)", "-", "-", []
    args_file = folder / "run_args.txt"
    extra = shlex.split(args_file.read_text()) if args_file.exists() else []
    cmd = [sys.executable, "-m", "stressbuddy",
           str(folder / "sol.cpp"), str(folder / "brute.cpp"),
           "--gen", shape, *extra]
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True,
                              cwd=REPO, timeout=600)
    except subprocess.TimeoutExpired:
        return "tool timed out", "-", "-", []
    if proc.returncode == 0:
        return "no failure found", "-", "-", []
    if proc.returncode == 2:
        return "tool problem: " + proc.stdout.strip().splitlines()[0], "-", "-", []
    shrink, minimal, hints = summarize(proc.stdout)
    return "failure found", shrink, minimal, hints


def main():
    folders = sorted(p for p in HERE.iterdir() if (p / "meta.txt").exists())
    if not folders:
        print("No case folders found.")
        return 2
    rows, all_hints = [], []
    for folder in folders:
        print(f"running {folder.name} ...", flush=True)
        result, shrink, minimal, hints = run_case(folder)
        rows.append((folder.name, result, shrink, minimal))
        all_hints.append((folder.name, hints))

    print("\n| case | result | shrinking | minimal input |")
    print("|------|--------|-----------|---------------|")
    for name, result, shrink, minimal in rows:
        print(f"| {name} | {result} | {shrink} | {minimal} |")
    print("\nHints printed by the tool (grade these by hand):")
    for name, hints in all_hints:
        print(f"  {name}:")
        for h in hints or ["(none)"]:
            print(f"    - {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
