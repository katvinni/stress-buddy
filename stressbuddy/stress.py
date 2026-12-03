"""stress.py - the stress-testing loop.

check_input() tests ONE input. find_failure() calls it on random inputs.
The shrinker (Step 5) will reuse check_input() on edited inputs.
"""
import random
import signal
from dataclasses import dataclass

from .runner import run_binary


class BruteForceError(Exception):
    """The brute force crashed or timed out. That is not a bug in your
    solution, so we stop and say so instead of blaming the solution."""


@dataclass
class Verdict:
    kind: str       # "wrong_answer", "runtime_error" or "timeout"
    detail: str     # human-readable explanation
    sol_out: str
    sol_err: str    # solution's stderr (hints may use it later)
    brute_out: str


@dataclass
class Failure:
    iteration: int
    seed: int
    input_text: str
    verdict: Verdict


def same_output(a, b):
    """Equal if the whitespace-separated tokens match."""
    return a.split() == b.split()


def describe_exit(returncode):
    """Turn a return code into words. Negative means killed by a signal."""
    if returncode is None:
        return "no exit code"
    if returncode < 0:
        try:
            name = signal.Signals(-returncode).name
        except ValueError:
            name = f"signal {-returncode}"
        return f"killed by {name}"
    return f"exited with code {returncode}"


def check_input(sol_bin, brute_bin, text, timeout=2.0):
    """Run both programs on one input.
    Returns None if the solution agrees with the brute force,
    otherwise a Verdict. Raises BruteForceError if the brute fails."""
    brute = run_binary(brute_bin, text, timeout)   # brute first: if it is
    if brute.status != "ok":                       # broken, nothing else matters
        raise BruteForceError(
            f"brute force {brute.status} ({describe_exit(brute.returncode)})")

    sol = run_binary(sol_bin, text, timeout)
    if sol.status == "timeout":
        return Verdict("timeout", f"no answer within {timeout}s",
                       "", "", brute.stdout)
    if sol.status == "runtime_error":
        return Verdict("runtime_error", describe_exit(sol.returncode),
                       sol.stdout, sol.stderr, brute.stdout)
    if not same_output(sol.stdout, brute.stdout):
        return Verdict("wrong_answer", "outputs differ",
                       sol.stdout, sol.stderr, brute.stdout)
    return None


def find_failure(sol_bin, brute_bin, gen, iterations=1000, seed=0,
                 timeout=2.0, on_progress=None):
    """Try up to `iterations` random inputs. Return the first Failure or None."""
    for i in range(iterations):
        test_seed = seed + i
        text = gen(random.Random(test_seed))
        verdict = check_input(sol_bin, brute_bin, text, timeout)
        if verdict is not None:
            return Failure(i, test_seed, text, verdict)
        if on_progress and (i + 1) % 100 == 0:
            on_progress(i + 1)
    return None
