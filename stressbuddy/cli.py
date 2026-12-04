"""cli.py - command-line interface for Stress Buddy.
Exit codes: 0 = no failure found, 1 = failure found, 2 = tool/usage problem."""
import argparse
import sys
import time
from functools import partial

from .generators import FORMATS, GENERATORS
from .hints import get_hints
from .runner import compile_cpp
from .shrink import shrink, size
from .stress import BruteForceError, check_input, find_failure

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
    p.add_argument("--max-n", type=int, default=6,
                   help="largest array/string size the generator may produce")
    p.add_argument("--no-shrink", action="store_true", help="skip shrinking")
    p.add_argument("--quiet", action="store_true", help="don't print each shrink step")
    p.add_argument("--no-hints", action="store_true", help="don't print hints")
    args = p.parse_args(argv)

    sol = compile_cpp(args.solution, out_name="sol")
    if not sol.ok:
        print("Your solution failed to compile:\n" + sol.error)
        return 2
    brute = compile_cpp(args.brute, out_name="brute")
    if not brute.ok:
        print("Your brute force failed to compile:\n" + brute.error)
        return 2

    gen = partial(GENERATORS[args.gen], max_n=args.max_n)
    start = time.perf_counter()
    try:
        f = find_failure(sol.binary, brute.binary, gen,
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
    text = f.input_text
    parse, render, cands = FORMATS[args.gen]
    values = parse(f.input_text)
    print(f"{TITLES[v.kind]} on test #{f.iteration + 1} "
          f"(seed {f.seed}), found in {secs:.1f}s")

    if not args.no_shrink:
        before = size(values)
        print(f"\nShrinking the failing input ({before} items)...")
        on_step = None if args.quiet else (
            lambda label, vals: print(f"  - {label}  [{size(vals)} items left]"))
        t0 = time.perf_counter()
        r = shrink(sol.binary, brute.binary, values, v.kind, render,
                   args.timeout, on_step=on_step, candidates_fn=cands)
        after = size(r.values)
        what = (f"Simplified values ({after} items)" if after == before
                else f"Shrunk {before} -> {after} items")
        print(f"{what} in {r.steps} steps ({r.checks} runs, "
              f"{time.perf_counter() - t0:.1f}s)")
        values, text = r.values, r.text
        v = check_input(sol.binary, brute.binary, text, args.timeout) or v

    print(f"\nReason: {v.detail}\n")
    print(("Minimal input:\n" if not args.no_shrink else "Input:\n") + text)
    if v.kind == "wrong_answer":
        print("Your solution printed:\n" + v.sol_out)
        print("Brute force printed:\n" + v.brute_out)
    elif v.kind == "runtime_error":
        print("Brute force printed:\n" + v.brute_out)
        if v.sol_err.strip():
            print("Your stderr:\n" + v.sol_err)
    else:
        print("Brute force printed:\n" + v.brute_out)

    if not args.no_hints:
        print("Hints (rule-based suspicions, not certainties):")
        for h in get_hints(v.kind, args.gen, values, v.sol_out, v.brute_out,
                           v.sol_err, v.detail, minimal=not args.no_shrink):
            print("  * " + h)
    return 1


if __name__ == "__main__":
    sys.exit(main())
