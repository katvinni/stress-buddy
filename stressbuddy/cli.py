"""cli.py - command-line interface for Stress Buddy.
Exit codes: 0 = no failure found, 1 = failure found, 2 = tool/usage problem."""
import argparse
import sys
import time

from .generators import GENERATORS
from .runner import compile_cpp
from .stress import BruteForceError, find_failure

TITLES = {
    "wrong_answer": "WRONG ANSWER",
    "runtime_error": "RUNTIME ERROR in your solution",
    "timeout": "TIMEOUT in your solution",
}


def main(argv=None):
    p = argparse.ArgumentParser(prog="stressbuddy",
                                description="Stress-test a C++ solution against a brute force.")
    p.add_argument("solution", help="your (possibly wrong) .cpp solution")
    p.add_argument("brute", help="your slow-but-correct .cpp brute force")
    p.add_argument("--gen", default="array", choices=sorted(GENERATORS))
    p.add_argument("-n", "--iterations", type=int, default=1000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--timeout", type=float, default=2.0)
    args = p.parse_args(argv)

    sol = compile_cpp(args.solution, out_name="sol")
    if not sol.ok:
        print("Your solution failed to compile:\n" + sol.error)
        return 2
    brute = compile_cpp(args.brute, out_name="brute")
    if not brute.ok:
        print("Your brute force failed to compile:\n" + brute.error)
        return 2

    start = time.perf_counter()
    try:
        f = find_failure(sol.binary, brute.binary, GENERATORS[args.gen],
                         args.iterations, args.seed, args.timeout,
                         on_progress=lambda k: print(f"  ...{k} tests passed"))
    except BruteForceError as e:
        print(f"Problem with your BRUTE FORCE, not your solution: {e}")
        print("Fix the brute, or make the generated inputs smaller.")
        return 2
    secs = time.perf_counter() - start

    if f is None:
        print(f"No failure in {args.iterations} tests ({secs:.1f}s).")
        return 0

    v = f.verdict
    print(f"{TITLES[v.kind]} on test #{f.iteration + 1} "
          f"(seed {f.seed}), found in {secs:.1f}s")
    print(f"Reason: {v.detail}\n")
    print("Input:\n" + f.input_text)
    if v.kind == "wrong_answer":
        print("Your solution printed:\n" + v.sol_out)
        print("Brute force printed:\n" + v.brute_out)
    elif v.kind == "runtime_error":
        print("Brute force printed:\n" + v.brute_out)
        if v.sol_err.strip():
            print("Your stderr:\n" + v.sol_err)
    else:
        print("Brute force printed:\n" + v.brute_out)
    return 1


if __name__ == "__main__":
    sys.exit(main())
