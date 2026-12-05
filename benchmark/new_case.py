"""new_case.py - create an empty benchmark case folder.
Usage (from repo root):  python3 benchmark/new_case.py 04_short-name
"""
import sys
from pathlib import Path

if len(sys.argv) != 2:
    sys.exit("usage: python3 benchmark/new_case.py 04_short-name")
folder = Path(__file__).parent / sys.argv[1]
if folder.exists():
    sys.exit(f"{folder} already exists")
folder.mkdir()
for name in ("sol.cpp", "brute.cpp", "sample.in", "sample.out", "run_args.txt"):
    (folder / name).touch()
(folder / "meta.txt").write_text(
    "source: Codeforces XXXX\n"
    "input_shape: multi\n"
    "real_bug: TODO\n"
    "bug_kind: wrong_answer\n")
print(f"created {folder}. Fill in the files, then commit BEFORE running the tool.")
