"""cli.py - command-line interface for Stress Buddy."""
import argparse
import sys
import time

from .generators import GENERATORS
from .runner import compile_cpp
from .stress import StressError, find_mismatch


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

    # Compile both programs. Fixed names so the two can never collide.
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
        m = find_mismatch(sol.binary, brute.binary, GENERATORS[args.gen],
                          args.iterations, args.seed, args.timeout,
                          on_progress=lambda k: print(f"  ...{k} tests passed"))
    except StressError as e:
        print(f"Stopped: {e}")
        return 2
    secs = time.perf_counter() - start

    if m is None:
        print(f"No mismatch in {args.iterations} tests ({secs:.1f}s).")
        return 0

    print(f"MISMATCH on test #{m.iteration + 1} (seed {m.seed}), found in {secs:.1f}s\n")
    print("Input:\n" + m.input_text)
    print("Your solution printed:\n" + m.sol_out)
    print("Brute force printed:\n" + m.brute_out)
    return 1


if __name__ == "__main__":
    sys.exit(main())
