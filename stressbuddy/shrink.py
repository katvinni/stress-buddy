"""shrink.py - automatic input shrinking (delta-debugging style).

Idea: repeatedly try a smaller/simpler input. Keep the change only if the
SAME kind of failure still happens. Stop when nothing smaller still fails.
"""
from dataclasses import dataclass

from .stress import BruteForceError, check_input


@dataclass
class ShrinkResult:
    values: list    # the minimal failing values
    text: str       # the minimal failing input, ready to run
    steps: int      # how many reductions were kept
    checks: int     # how many candidates we actually ran


def chunk_removals(values, min_len):
    """Candidates with a chunk deleted. Big chunks first (half, quarter, ...,
    single elements), because one successful big cut saves many small ones."""
    n = len(values)
    size = n // 2
    while size >= 1:
        for start in range(0, n, size):
            cand = values[:start] + values[start + size:]
            if min_len <= len(cand) < n:
                yield f"removed {min(size, n - start)} element(s) at position {start}", cand
        size //= 2


def value_reductions(values):
    """Candidates where one value moves closer to zero: 0, half, one step."""
    for i, v in enumerate(values):
        if v == 0:
            continue
        half = abs(v) // 2 * (1 if v > 0 else -1)
        step = v - 1 if v > 0 else v + 1
        tried = set()
        for new in (0, half, step):
            if new != v and new not in tried:
                tried.add(new)
                yield f"changed value at position {i}: {v} -> {new}", values[:i] + [new] + values[i + 1:]


def candidates(values, min_len=1):
    """All one-step reductions of `values`, in the order we try them."""
    yield from chunk_removals(values, min_len)
    yield from value_reductions(values)


def shrink(sol_bin, brute_bin, values, kind, render,
           timeout=2.0, min_len=1, on_step=None):
    """Shrink `values` while the solution keeps failing with `kind`
    ("wrong_answer", "runtime_error" or "timeout")."""
    cache = {}          # input text -> does it still fail the same way?
    checks = 0

    def still_fails(vals):
        nonlocal checks
        text = render(vals)
        if text in cache:
            return cache[text]
        checks += 1
        try:
            verdict = check_input(sol_bin, brute_bin, text, timeout)
            ok = verdict is not None and verdict.kind == kind
        except BruteForceError:
            ok = False  # brute broke on this candidate: not a usable test
        cache[text] = ok
        return ok

    current = list(values)
    steps = 0
    progress = True
    while progress:
        progress = False
        for label, cand in candidates(current, min_len):
            if still_fails(cand):
                current = cand
                steps += 1
                progress = True
                if on_step:
                    on_step(label, current)
                break   # restart the scan from the smaller input
    return ShrinkResult(current, render(current), steps, checks)
