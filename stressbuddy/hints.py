"""hints.py - rule-based hints from a (minimal) failing case.

get_hints() is a pure function: no C++, no files. Every hint is a suspicion
produced by a simple rule, never a diagnosis.
"""

INT32_MAX = 2**31 - 1
MULTI_GENS = {"multi", "multistr", "triple"}   # inputs made of several test cases


def _flat(gen, values):
    """All items in one flat list (test cases are concatenated)."""
    if gen in MULTI_GENS:
        return [x for test in values for x in test]
    return list(values)


def _to_int(tok):
    try:
        return int(tok)
    except ValueError:
        return None


def _crash_hints(detail, stderr, flat):
    out = []
    err = stderr.lower()
    if "SIGSEGV" in detail:
        out.append("Memory access problem: an index is out of range "
                   "(check a[i+1], a[i-1], a[n]), a pointer is unset, or "
                   "recursion is too deep.")
    elif "SIGFPE" in detail:
        out.append("Arithmetic crash: division or modulo by zero. Check every "
                   "'/' and '%' for a divisor that can be 0 on this input.")
    elif "SIGABRT" in detail:
        out.append("Program aborted: a failed assert, an uncaught exception, "
                   "or a memory error.")
    elif "exited with code" in detail:
        out.append("Program exited with a non-zero code: check that main "
                   "returns 0, and look for exit() or an uncaught exception.")
    if "out_of_range" in err or "_m_range_check" in err:
        out.append("An out_of_range exception: a .at() call or a stoi/substr "
                   "with a bad index.")
    if "bad_alloc" in err:
        out.append("bad_alloc: you allocated a huge or negative-sized "
                   "vector/array. Check the size you pass.")
    if len(flat) <= 1:
        out.append("It crashes on a tiny input, so look at loops and indices "
                   "when the size is 1.")
    return out


def _timeout_hints(flat):
    if len(flat) <= 10:
        return ["It hangs on a tiny input, so this is almost certainly an "
                "infinite loop (not slow complexity). Check that every while "
                "condition can become false and that the loop variable changes."]
    return ["It is slow on a larger input: suspect time complexity "
            "(a loop inside a loop). The input was not shrunk, so an "
            "infinite loop is also possible."]


def _wa_hints(gen, values, sol_out, brute_out, minimal):
    out = []
    flat = _flat(gen, values)
    tests = len(values) if gen in MULTI_GENS else 1
    s_tok, b_tok = sol_out.split(), brute_out.split()

    # --- output shape ---
    if not s_tok and b_tok:
        out.append("Your solution printed nothing. Check that you print at all "
                   "on every path.")
    elif len(s_tok) != len(b_tok):
        out.append(f"Your solution printed {len(s_tok)} token(s) but "
                   f"{len(b_tok)} were expected: a missing or extra print. "
                   "In multi-test problems print exactly once per test.")

    # --- input shape (only meaningful on a minimal input) ---
    if minimal:
        if tests >= 2:
            out.append("The failure needs at least 2 test cases: removing any "
                       "one makes it pass. Some state is probably not reset "
                       "between test cases (a variable or array declared "
                       "outside the loop).")
        if len(flat) == 1 and tests == 1:
            out.append("It fails with a single element, so check the n=1 edge "
                       "case (loops that start at 1 or compare a[i+1]).")
        elif len(flat) >= 2 and len(set(flat)) == 1 and gen != "perm":
            out.append("All values in the minimal input are equal: check how "
                       "you handle ties and duplicates (< versus <=).")

    # --- the first differing output token ---
    for s, b in zip(s_tok, b_tok):
        if s == b:
            continue
        si, bi = _to_int(s), _to_int(b)
        if si is not None and bi is not None:
            if abs(bi) > INT32_MAX:
                out.append("The correct answer does not fit in 32 bits: "
                           "suspect int overflow. Use long long for sums, "
                           "products and counters.")
            if abs(si - bi) == 1 and not (si == 0 and bi < 0):
                out.append("Your answer differs by exactly 1: a classic "
                           "off-by-one in a loop bound, a count, or 0- vs "
                           "1-based indexing.")
            if si == 0 and bi < 0:
                out.append("You print 0 but the answer is negative: an "
                           "initial value of 0 for a max/best variable "
                           "(use -infinity or the first element).")
            elif si == 0 and bi != 0:
                out.append("You print 0 but the answer is not 0: the result "
                           "is probably never updated (a skipped branch or "
                           "wrong initial value).")
            if si == -bi and si != 0:
                out.append("Your answer is the correct one with the sign "
                           "flipped: check subtraction order and signs.")
        elif s.lower() == b.lower():
            out.append("Your answer differs only in letter case "
                       "(e.g. 'yes' versus 'YES').")
        elif s.isalpha() and b.isalpha():
            out.append(f"You print {s} but the answer is {b} on this tiny "
                       "input: check the boundary of the condition "
                       "(< versus <=, off-by-one in the range).")
        break   # only look at the first difference
    return out


def _get_hints_raw(kind, gen, values, sol_out="", brute_out="",
              sol_err="", detail="", minimal=True):
    """Return a list of hint strings (possibly just the generic fallback)."""
    flat = _flat(gen, values)
    if kind == "runtime_error":
        hints = _crash_hints(detail, sol_err, flat)
    elif kind == "timeout":
        hints = _timeout_hints(flat)
    else:
        hints = _wa_hints(gen, values, sol_out, brute_out, minimal)
    if not hints:
        hints = ["No rule matched. The minimal input is small enough to trace "
                 "by hand: write down what each variable holds after every "
                 "line and compare with the brute force's answer."]
    return hints


# ---------- Weak hints ----------
# The benchmark showed these three rules fire on tiny minimal inputs by
# coincidence (cases 01-04). They are shown only when no stronger rule fired,
# and are labelled as low confidence.
WEAK_MARKERS = (
    "Your answer differs by exactly 1",
    "All values in the minimal input are equal",
    "on this tiny input: check the boundary",
)


def _is_weak(hint):
    return any(m in hint for m in WEAK_MARKERS)


def get_hints(*args, **kwargs):
    """Rule-based hints. Weak rules appear only if nothing stronger fired."""
    hints = _get_hints_raw(*args, **kwargs)
    strong = [h for h in hints if not _is_weak(h)]
    if strong:
        return strong
    # Only weak hints (or none): label them and drop the unsupported "< versus <=" claim.
    cleaned = [h.replace(" (< versus <=, off-by-one in the range)", "")
                .replace(" (< versus <=)", "") for h in hints]
    return ["Weak guess (low confidence): " + h for h in cleaned]
