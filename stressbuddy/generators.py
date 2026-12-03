"""generators.py - random input generators.

Each generator takes a random.Random and returns the input as text.
Using a passed-in Random (not the global one) makes tests reproducible.
"""


def gen_array(rng, max_n=6, lo=-5, hi=5):
    """n, then n integers. Small on purpose: small failing cases are easy to read."""
    n = rng.randint(1, max_n)
    arr = [rng.randint(lo, hi) for _ in range(n)]
    return f"{n}\n{' '.join(map(str, arr))}\n"


GENERATORS = {
    "array": gen_array,
}
