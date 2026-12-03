"""stress.py - the stress-testing loop."""
import random
from dataclasses import dataclass

from .runner import run_binary


class StressError(Exception):
    """Raised when a program fails in a way we can't compare (crash, timeout)."""


@dataclass
class Mismatch:
    iteration: int
    seed: int
    input_text: str
    sol_out: str
    brute_out: str


def same_output(a, b):
    """Equal if the whitespace-separated tokens match."""
    return a.split() == b.split()


def find_mismatch(sol_bin, brute_bin, gen, iterations=1000, seed=0,
                  timeout=2.0, on_progress=None):
    """Run up to `iterations` random tests. Return the first Mismatch, or None."""
    for i in range(iterations):
        test_seed = seed + i
        text = gen(random.Random(test_seed))

        sol = run_binary(sol_bin, text, timeout)
        brute = run_binary(brute_bin, text, timeout)

        # Step 4 will handle these properly. For now, just stop loudly.
        if sol.status != "ok":
            raise StressError(f"solution {sol.status} on seed {test_seed}")
        if brute.status != "ok":
            raise StressError(f"brute force {brute.status} on seed {test_seed}")

        if not same_output(sol.stdout, brute.stdout):
            return Mismatch(i, test_seed, text, sol.stdout, brute.stdout)

        if on_progress and (i + 1) % 100 == 0:
            on_progress(i + 1)
    return None
