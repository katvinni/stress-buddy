"""generators.py - random input generators, plus parse/render for shrinking.

Each generator takes a random.Random and returns the input as text.
Using a passed-in Random (not the global one) makes tests reproducible.

FORMATS maps each generator to (parse, render, candidates):
    parse:      input text -> list of values the shrinker can edit
    render:     list of values -> valid input text
    candidates: how to make those values "smaller" while staying valid
"""
from .shrink import (candidates, multi_candidates, perm_candidates,
                     string_candidates, value_reductions)


# ---------- array: n, then n integers ----------

def render_array(values):
    return f"{len(values)}\n{' '.join(map(str, values))}\n"


def parse_array(text):
    tokens = text.split()
    n = int(tokens[0])
    return [int(t) for t in tokens[1:1 + n]]


def _val(rng, lo, hi, values):
    """One random value: from the list `values` if given, else lo..hi."""
    return rng.choice(values) if values else rng.randint(lo, hi)


def gen_array(rng, max_n=6, lo=-5, hi=5, values=None):
    """Small on purpose: small failing cases are easy to read."""
    n = rng.randint(1, max_n)
    return render_array([_val(rng, lo, hi, values) for _ in range(n)])


# ---------- permutation: n, then a permutation of 1..n ----------

def render_perm(values):
    return f"{len(values)}\n{' '.join(map(str, values))}\n"


def parse_perm(text):
    return parse_array(text)


def gen_perm(rng, max_n=6):
    n = rng.randint(1, max_n)
    p = list(range(1, n + 1))
    rng.shuffle(p)
    return render_perm(p)


# ---------- string: n, then a string of length n ----------

def render_string(values):
    s = "".join(values)
    return f"{len(s)}\n{s}\n"


def parse_string(text):
    tokens = text.split()
    return list(tokens[1]) if len(tokens) > 1 else []


def gen_string(rng, max_n=6, alphabet="abc", min_n=1):
    """Small alphabet on purpose: repeated letters expose more bugs."""
    n = rng.randint(min_n, max_n)
    return render_string([rng.choice(alphabet) for _ in range(n)])


GENERATORS = {
    "array": gen_array,
    "perm": gen_perm,
    "string": gen_string,
}

FORMATS = {
    "array": (parse_array, render_array, candidates),
    "perm": (parse_perm, render_perm, perm_candidates),
    "string": (parse_string, render_string, string_candidates),
}


# ---------- multi-test: t, then t test cases of (n, n integers) ----------

def render_multi(tests):
    return f"{len(tests)}\n" + "".join(render_array(t) for t in tests)


def parse_multi(text):
    tokens = text.split()
    t, pos, tests = int(tokens[0]), 1, []
    for _ in range(t):
        n = int(tokens[pos])
        tests.append([int(x) for x in tokens[pos + 1:pos + 1 + n]])
        pos += 1 + n
    return tests


def gen_multi(rng, max_n=5, max_t=4, lo=-5, hi=5, values=None):
    t = rng.randint(1, max_t)
    return render_multi([[_val(rng, lo, hi, values) for _ in range(rng.randint(1, max_n))]
                         for _ in range(t)])


GENERATORS["multi"] = gen_multi
FORMATS["multi"] = (parse_multi, render_multi, multi_candidates(candidates))


# ---------- multi-test strings: t, then t strings (one per line) ----------

def render_multistr(tests):
    return f"{len(tests)}\n" + "".join("".join(t) + "\n" for t in tests)


def parse_multistr(text):
    tokens = text.split()
    t = int(tokens[0])
    return [list(s) for s in tokens[1:1 + t]]


def gen_multistr(rng, max_n=5, max_t=4, alphabet="abc", min_n=1):
    t = rng.randint(1, max_t)
    return render_multistr([[rng.choice(alphabet) for _ in range(rng.randint(min_n, max_n))]
                            for _ in range(t)])


GENERATORS["multistr"] = gen_multistr
FORMATS["multistr"] = (parse_multistr, render_multistr, multi_candidates(string_candidates))


# ---------- triple: t, then t lines of exactly three integers ----------

def render_triples(tests):
    return f"{len(tests)}\n" + "".join(" ".join(map(str, t)) + "\n" for t in tests)


def parse_triples(text):
    tokens = [int(x) for x in text.split()]
    return [tokens[1 + 3 * i: 4 + 3 * i] for i in range(tokens[0])]


def gen_triples(rng, max_n=4, lo=0, hi=10, values=None):
    """max_n is the maximum number of test cases here (each test is 3 numbers)."""
    t = rng.randint(1, max_n)
    return render_triples([[_val(rng, lo, hi, values) for _ in range(3)]
                           for _ in range(t)])


def triple_candidates(values, min_len=3, target=0):
    """A test is exactly 3 numbers: only simplify values, never delete one."""
    yield from value_reductions(values, target)


GENERATORS["triple"] = gen_triples
FORMATS["triple"] = (parse_triples, render_triples, multi_candidates(triple_candidates))
