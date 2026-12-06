"""cli.py - command-line interface for Stress Buddy.
Exit codes: 0 = no failure found, 1 = failure found, 2 = tool/usage problem."""
import argparse
import sys
import time
from pathlib import Path
from functools import partial

from .generators import FORMATS, GENERATORS
from .hints import get_hints
from .prompt_export import build_prompt
from .runner import compile_cpp
from .style import bold, green, red
from .shrink import candidates, multi_candidates, shrink, size, string_candidates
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
    p.add_argument("--min-val", type=int, default=None,
                   help="smallest value to generate (array and multi only)")
    p.add_argument("--max-val", type=int, default=None,
                   help="largest value to generate (array and multi only)")
    p.add_argument("--values", default=None, metavar="LIST",
                   help="allowed values, e.g. --values=-1,1 (array and multi only)")
    p.add_argument("--alphabet", default=None, metavar="CHARS",
                   help="letters to use, e.g. 01 (string and multistr only)")
    p.add_argument("--min-len", type=int, default=1,
                   help="minimum string length (string and multistr only)")
    p.add_argument("--no-hints", action="store_true", help="don't print hints")
    p.add_argument("--export", metavar="FILE",
                   help="write a prompt (for pasting into a chat assistant) to FILE")
    p.add_argument("--problem", metavar="FILE",
                   help="text file with the problem statement (used by --export)")
    args = p.parse_args(argv)
    if args.problem and not Path(args.problem).is_file():
        print(f"Problem file not found: {args.problem}")
        return 2

    sol = compile_cpp(args.solution, out_name="sol")
    if not sol.ok:
        print("Your solution failed to compile:\n" + sol.error)
        return 2
    brute = compile_cpp(args.brute, out_name="brute")
    if not brute.ok:
        print("Your brute force failed to compile:\n" + brute.error)
        return 2

    gen_kwargs = {"max_n": args.max_n}
    target = 0   # value the shrinker moves numbers toward
    if args.min_val is not None or args.max_val is not None:
        if args.gen not in ("array", "multi", "triple"):
            print("--min-val/--max-val only work with --gen array or multi")
            return 2
        lo = -5 if args.min_val is None else args.min_val
        hi = 5 if args.max_val is None else args.max_val
        if lo > hi:
            print("--min-val must not be larger than --max-val")
            return 2
        gen_kwargs.update(lo=lo, hi=hi)
        target = max(lo, min(0, hi))   # legal value closest to 0
    if args.values is not None:
        if args.gen not in ("array", "multi", "triple"):
            print("--values only works with --gen array or multi")
            return 2
        if args.min_val is not None or args.max_val is not None:
            print("use either --values or --min-val/--max-val, not both")
            return 2
        try:
            allowed = sorted({int(x) for x in args.values.split(",")})
        except ValueError:
            print("--values must be comma-separated integers, e.g. --values=-1,1")
            return 2
        gen_kwargs["values"] = allowed
        target = allowed
    if args.alphabet is not None or args.min_len != 1:
        if args.gen not in ("string", "multistr"):
            print("--alphabet and --min-len only work with --gen string or multistr")
            return 2
    if args.alphabet is not None:
        if not args.alphabet or len(set(args.alphabet)) != len(args.alphabet):
            print("--alphabet must be non-empty with no repeated letters, e.g. 01")
            return 2
        gen_kwargs["alphabet"] = args.alphabet
        target = args.alphabet
    if args.min_len != 1:
        if args.min_len < 1 or args.min_len > args.max_n:
            print("--min-len must be between 1 and --max-n")
            return 2
        gen_kwargs["min_n"] = args.min_len
    gen = partial(GENERATORS[args.gen], **gen_kwargs)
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
        print(green(f"No failure in {args.iterations} tests ({secs:.1f}s)."))
        return 0

    v = f.verdict
    text = f.input_text
    parse, render, cands = FORMATS[args.gen]
    min_len = args.min_len
    inner = {"multi": candidates, "multistr": string_candidates}
    if args.gen in inner:   # multi-test: the minimum applies inside each test
        cands = multi_candidates(inner[args.gen], inner_min=args.min_len)
        min_len = 1
    values = parse(f.input_text)
    print(bold(red(f"{TITLES[v.kind]} on test #{f.iteration + 1} "
                   f"(seed {f.seed}), found in {secs:.1f}s")))

    if not args.no_shrink:
        before = size(values)
        print(f"\nShrinking the failing input ({before} items)...")
        on_step = None if args.quiet else (
            lambda label, vals: print(f"  - {label}  [{size(vals)} items left]"))
        t0 = time.perf_counter()
        r = shrink(sol.binary, brute.binary, values, v.kind, render,
                   args.timeout, on_step=on_step, candidates_fn=cands,
                   target=target, min_len=min_len)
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

    hints = get_hints(v.kind, args.gen, values, v.sol_out, v.brute_out,
                      v.sol_err, v.detail, minimal=not args.no_shrink)
    if not args.no_hints:
        print(bold("Hints (rule-based suspicions, not certainties):"))
        for h in hints:
            print("  * " + h)

    if not args.no_shrink:
        print("\nSummary: the input above is a local minimum: no single "
              "deletion or value change keeps the failure. It is not "
              "guaranteed to be the smallest possible input.")
    if args.export:
        problem = Path(args.problem).read_text() if args.problem else ""
        Path(args.export).write_text(build_prompt(
            problem, Path(args.solution).read_text(), text, v, hints,
            minimal=not args.no_shrink))
        print(f"\nPrompt written to {args.export}. Paste it into Claude.ai yourself.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
