"""generators.py - random input generators, plus parse/render for shrinking.

Each generator takes a random.Random and returns the input as text.
Using a passed-in Random (not the global one) makes tests reproducible.
"""


def render_array(values):
    """List of ints -> input text: n on the first line, then the values."""
    return f"{len(values)}\n{' '.join(map(str, values))}\n"


def parse_array(text):
    """Input text -> list of ints (inverse of render_array)."""
    tokens = text.split()
    n = int(tokens[0])
    return [int(t) for t in tokens[1:1 + n]]


def gen_array(rng, max_n=6, lo=-5, hi=5):
    """n, then n integers. Small on purpose: small failing cases are easy to read."""
    n = rng.randint(1, max_n)
    return render_array([rng.randint(lo, hi) for _ in range(n)])


GENERATORS = {
    "array": gen_array,
}

# For each generator: how to turn its text into shrinkable values and back.
FORMATS = {
    "array": (parse_array, render_array),
}
