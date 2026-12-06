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


def value_reductions(values, target=0):
    """`target` is a number (move values toward it) or a list of allowed
    values (replace a value only by a simpler allowed one)."""
    if not isinstance(target, (list, tuple)):
        yield from _range_reductions(values, target)
        return
    key = lambda w: (abs(w), w < 0)   # simpler = smaller |w|, positive first
    ordered = sorted(target, key=key)
    for i, v in enumerate(values):
        for w in ordered:
            if key(w) < key(v):
                yield (f"changed value at position {i}: {v} -> {w}",
                       values[:i] + [w] + values[i + 1:])


def _range_reductions(values, target=0):
    """Candidates where one value moves closer to zero: 0, half, one step."""
    for i, v in enumerate(values):
        if v == target:
            continue
        sign = 1 if v > target else -1
        half = target + (abs(v - target) // 2) * sign
        step = v - sign
        tried = set()
        shrinks, d = [], abs(v - target) // 2
        while d >= 1:                      # v minus 1/2, 1/4, 1/8 ... of the distance
            shrinks.append(v - sign * d)
            d //= 2
        for new in [target, half, *shrinks, step]:
            if new != v and new not in tried:
                tried.add(new)
                yield f"changed value at position {i}: {v} -> {new}", values[:i] + [new] + values[i + 1:]


def candidates(values, min_len=1, target=0):
    """All one-step reductions of `values`, in the order we try them."""
    yield from chunk_removals(values, min_len)
    yield from value_reductions(values, target)


def shrink(sol_bin, brute_bin, values, kind, render,
           timeout=2.0, min_len=1, on_step=None, candidates_fn=None, target=0):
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
        for label, cand in (candidates_fn or candidates)(current, min_len, target):
            if still_fails(cand):
                current = cand
                steps += 1
                progress = True
                if on_step:
                    on_step(label, current)
                break   # restart the scan from the smaller input
    return ShrinkResult(current, render(current), steps, checks)


# ---------- Candidate generators for other input types ----------

def relabel(vals):
    """Replace values by their ranks, so [7, 2, 9] becomes [2, 1, 3].
    Turns what is left of a permutation after deletions into a permutation."""
    rank = {v: i + 1 for i, v in enumerate(sorted(vals))}
    return [rank[v] for v in vals]


def perm_candidates(values, min_len=1, target=0):
    """Reductions that keep a permutation of 1..n valid."""
    for label, cand in chunk_removals(values, min_len):
        yield label, relabel(cand)
    # Fewer inversions = closer to 1 2 3 ... n = "simpler".
    for i in range(len(values) - 1):
        if values[i] > values[i + 1]:
            cand = list(values)
            cand[i], cand[i + 1] = cand[i + 1], cand[i]
            yield f"swapped positions {i} and {i + 1} ({values[i]} and {values[i + 1]})", cand


def string_candidates(values, min_len=1, target=0):
    """`values` is a list of single characters."""
    yield from chunk_removals(values, min_len)
    if isinstance(target, str):      # target = the allowed alphabet
        yield from _alphabet_reductions(values, target)
        return
    for i, ch in enumerate(values):
        if ch <= "a":
            continue
        for new in dict.fromkeys(["a", chr(ord(ch) - 1)]):   # no duplicates
            if new != ch:
                yield f"changed character at position {i}: {ch} -> {new}", values[:i] + [new] + values[i + 1:]


# ---------- Multi-test inputs ----------

def multi_candidates(inner, inner_min=1):
    """Build a candidates function for 'a list of test cases', where each test
    case is itself shrunk with `inner`. Whole test cases go first (biggest cut)."""
    def fn(tests, min_len=1, target=0):
        for label, cand in chunk_removals(tests, min_len):
            yield label.replace("element(s)", "test case(s)"), cand
        for i, t in enumerate(tests):
            for label, cand in inner(t, inner_min, target):
                yield f"test {i + 1}: {label}", tests[:i] + [cand] + tests[i + 1:]
    return fn


def size(values):
    """Total number of items, for progress messages. Works for flat lists
    (arrays, strings) and for lists of test cases."""
    return sum(len(v) if isinstance(v, list) else 1 for v in values)


def _alphabet_reductions(values, alphabet):
    """Replace a letter by an earlier letter of the alphabet (simpler = earlier)."""
    order = sorted(set(alphabet))
    rank = {c: i for i, c in enumerate(order)}
    for i, ch in enumerate(values):
        r = rank.get(ch, 0)
        for new in dict.fromkeys([order[0], order[max(r - 1, 0)]]):
            if rank[new] < r:
                yield f"changed character at position {i}: {ch} -> {new}", values[:i] + [new] + values[i + 1:]
