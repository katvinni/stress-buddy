# Stress Buddy

A command-line tool for competitive programmers. When a C++ solution gets
Wrong Answer, give Stress Buddy the solution and a slow-but-correct brute
force. It finds an input where they disagree, **automatically shrinks** that
input, and prints the smallest failing case it can reach, with both outputs.

It runs fully offline. It makes no API calls and needs no third-party Python
packages.

## What it does

1. Compiles your solution and your brute force with g++.
2. Generates random small inputs (arrays, permutations, strings, multi-test
   inputs, triples of numbers).
3. Runs both programs and stops at the first mismatch, crash or timeout.
4. Shrinks the failing input (deletes test cases and elements, lowers
   values) and keeps a change only if the same kind of failure remains.
5. Prints the minimal input and both outputs.
6. Prints rule-based hints (simple if-rules, not AI). Treat them as guesses.
7. Optionally writes a prompt file (`--export`) that you can paste into a
   chat assistant yourself.

## Requirements

- Python 3.10 or newer (the code uses `X | None` type hints; standard library
  only). Developed and tested on Python 3.14 only.
- GCC. On a Mac: `brew install gcc`. The tool looks for `g++-16` down to
  `g++-13` first, then plain `g++`, because Apple's default `g++` is clang
  and has no `<bits/stdc++.h>`.
- Tested on macOS only.

## Usage

```bash
git clone https://github.com/katvinni/stress-buddy.git
cd stress-buddy
python3 -m stressbuddy SOLUTION.cpp BRUTE.cpp --gen multi
```

Run it from the repository root. Compiled programs are placed in `.stress_tmp/`
in the current folder (it is git-ignored).

Exit codes: 0 = no failure found, 1 = failure found, 2 = problem with the
tool, a compile error, or a broken brute force.

| Option | Meaning |
|---|---|
| `--gen NAME` | input shape (table below), default `array` |
| `-n`, `--iterations` | number of random tests, default 1000 |
| `--seed` | first seed; test i uses seed+i, so failures are reproducible |
| `--timeout` | seconds per program run, default 2 |
| `--max-n` | largest size the generator makes (for `triple`: most test cases) |
| `--min-val`, `--max-val` | value range (`array`, `multi`, `triple`) |
| `--values=-1,1` | allowed values instead of a range (`array`, `multi`, `triple`) |
| `--alphabet`, `--min-len` | letters and minimum length (`string`, `multistr`) |
| `--no-shrink`, `--quiet`, `--no-hints` | switch parts of the output off |
| `--export FILE`, `--problem FILE` | write a prompt file (optionally with the problem text) |

| `--gen` | Input format |
|---|---|
| `array` | `n`, then `n` integers |
| `perm` | `n`, then a permutation of 1..n |
| `string` | `n`, then a string of length n |
| `multi` | `t`, then `t` tests, each `n` and `n` integers |
| `multistr` | `t`, then `t` strings, one per line |
| `triple` | `t`, then `t` lines of exactly three integers |

If your problem's input looks different, the tool cannot test it yet.

Run the tool's own tests with `python3 -m unittest`.

## Example

One of the bundled examples: print the maximum of each test case. The solution
never resets `best` between test cases.

```text
$ python3 -m stressbuddy examples/maxeach_sol.cpp examples/maxeach_brute.cpp --gen multi --max-n 8
WRONG ANSWER on test #1 (seed 0), found in 0.5s

Shrinking the failing input (18 items)...
  - removed 2 test case(s) at position 0  [5 items left]
  - test 1: removed 1 element(s) at position 1  [4 items left]
  - test 1: changed value at position 0: 4 -> 0  [4 items left]
  - test 2: removed 1 element(s) at position 0  [3 items left]
  - test 2: removed 1 element(s) at position 0  [2 items left]
  - test 2: changed value at position 0: -4 -> -2  [2 items left]
  - test 2: changed value at position 0: -2 -> -1  [2 items left]
Shrunk 18 -> 2 items in 7 steps (17 runs, 0.3s)

Reason: outputs differ

Minimal input:
2
1
0
1
-1

Your solution printed:
0
0

Brute force printed:
0
-1

Hints (rule-based suspicions, not certainties):
  * The failure needs at least 2 test cases: removing any one makes it pass. Some state is probably not reset between test cases (a variable or array declared outside the loop).
  * You print 0 but the answer is negative: an initial value of 0 for a max/best variable (use -infinity or the first element).

Summary: the input above is a local minimum: no single deletion or value change keeps the failure. It is not guaranteed to be the smallest possible input.
```

This is a textbook bug, so the hints fit well. On real past submissions they
were much less reliable (see the benchmark results).

## How the shrinker works

A random failing input is usually big and noisy (18 numbers in the example
above). Shrinking finds a much smaller input that still fails, so you can
trace the bug by hand. The method is delta debugging:

1. Remember what *kind* of failure the original input caused: wrong answer,
   runtime error, or timeout.
2. Build smaller candidate inputs, biggest cuts first: delete half of the
   items, then a quarter, down to single items; then move each value toward a
   simpler one (0, or the smallest allowed value) in several step sizes.
3. Run each candidate. Keep it only if your solution still fails with the
   **same kind** of failure. A candidate that makes your solution crash is
   rejected when the original was a wrong answer, so shrinking cannot drift
   into a different failure. A candidate that makes the brute force crash or
   hang is also rejected.
4. After every kept change, restart from the smaller input.
5. Stop when no candidate still fails.

Each input shape has its own idea of "smaller", so shrunk inputs stay valid:

- `perm`: elements are relabelled after a deletion so it stays a permutation
  of 1..n, and "simpler" means fewer inversions.
- `string` and `multistr`: letters move toward the first letter of the
  alphabet, and strings never go below `--min-len`.
- `multi` and `multistr`: whole test cases are removed first, then items
  inside each remaining test.
- `triple`: every test keeps exactly three numbers; only values are simplified.

The same candidate is never run twice (results are cached).

In one bundled example (the sum of an array, with a bug that skips a 5 that is
not first), an 8-element failing input shrank to `0 5` in 4 kept steps and 14
program runs.

### What the shrinker does not promise

- **A local minimum, not the smallest possible input.** It guarantees that no
  single candidate step keeps the failure. In benchmark case 04 an earlier
  version stopped at `2 10` although `2 6` also failed; the value-reduction
  step was improved because of that, and it can still miss reductions that
  need two changes at once.
- **The same kind of failure, not the same cause.** If a program has two bugs,
  shrinking can end at whichever one is easier to keep.
- **It only knows the constraints you give it.** `--min-val`, `--max-val`,
  `--values`, `--alphabet` and `--min-len` keep the input inside the problem's
  limits. Other constraints (for example "n must be at least 2") are not
  known, so a shrunk input can be invalid for such a problem. There is no
  `--min-n` option yet.
- **Slow when many candidates time out.** Each candidate that still hangs
  costs the full `--timeout`. A bundled hang example took about 4 seconds to
  shrink with a 1-second timeout.

## Benchmark: six of my own past Codeforces submissions

Folder: `benchmark/`. Each case holds my submission as it got a bad verdict
(`sol.cpp`), a brute force I wrote (`brute.cpp`), the problem's sample, and
`meta.txt` with my one-line description of the real bug. I wrote that line and
committed it **before** running the tool; the git history shows the order.

Reproduce: `python3 benchmark/run_all.py`. It prints what the tool found. The
hint grades below were judged by me by hand; the script does not grade.

| # | Problem | Verdict | Tool result | Minimal input found | Hints |
|---|---------|---------|-------------|---------------------|-------|
| 01 | CF 2237C | WA | found, 13 -> 2 items | one test, `1 1` | partial |
| 02 | CF 2247A | WA | found, 10 -> 2 items | one test, `1 1` | none useful |
| 03 | CF 2276B | WA | found, 31 -> 4 items | one string, `0101` | partial |
| 04 | CF 2259B | WA | found, 13 -> 2 items | one test, `2 6` | partial |
| 05 | CF 2283A | TLE | **not tested** | - | - |
| 06 | CF 2256A | WA | found, 12 -> 3 items | one test, `1 1 3` | partial |

Full notes, including a discarded run, are in `benchmark/results.md`.

### How far to trust this

- **The tool was tuned on these problems.** Several options exist because a
  case needed them: value ranges (01), allowed values (02), alphabet and
  minimum length (03), a stronger shrinking step (04), the `triple` shape (06).
  Finding the bug in 5 of 5 runnable cases is therefore not evidence about
  problems I have not seen.
- **Six cases, all mine, all small bugs.** Five were wrong answers that a tiny
  input exposes. No real runtime error was tested, and no overflow bug was
  tested.
- **The hints were mostly not helpful.** None of the five hint sets was
  graded as clearly pointing at the real cause. Three weak rules ("differs by
  exactly 1", "all values equal", a boundary guess) fired by coincidence on tiny
  inputs, so they are now shown only when no stronger rule fires, and labelled
  as weak guesses. That change was made after looking at these same cases.
  Hints about crashes, hangs, unreset state, overflow and a zero initial value
  exist and have unit tests, but only the "zero" rule fired on a real case.
- **A brute force is also my code.** Case 06's brute force prunes states and
  was only checked against an unpruned search on values 0 to 10, yet it was used
  with values up to 10^9.

### Limits the benchmark showed

- **Slow-complexity bugs (case 05).** A timeout needs an input large enough to
  be slow *and* a reference that stays fast on it. A brute force is exponential
  there, so the tool cannot judge it. Case 05 is recorded as skipped. My own
  worst-case input (10,000 tests of the widest board) took 11.5 s on my Mac;
  that is not Codeforces test data.
- **Bugs that need large values.** Brute forces only run on small inputs.
- **Unsupported input shapes** (graphs, queries, `n k` headers) have no
  generator, so such problems cannot be tested.
- **Shrinking can be slow.** Case 06 once took 77 s when the brute force and
  values were large and shrinking started from numbers near 10^9.

## How Claude was used

I used the free claude.ai chat (model shown in the app: claude-sonnet-5-5),
in one conversation, as a assistant. I did not use any
other AI tool.

**What Claude did:** proposed the build order, explained and taught new ideas (subprocess,
timeouts, delta debugging), and helped me with Python code :
the runner, stress loop, shrinker, generators, hint rules, prompt export,
benchmark script and this README's text.

**What I did:** set up the repo and GitHub, ran every command on my Mac , wrote all the brute
force solutions, picked the benchmark problems, and wrote the one-line bug
description for each case before running the tool. I also noticed problems
Claude missed: a wrong `sol.cpp` in case 06 and leftover placeholder text in
`meta.txt`. I also checked every step and suggested changes and ideas as required.

**Mistakes made along the way** (found by running things, not assumed): a
shell command that hung because of a missing terminator, a made-up example
problem id that got copied into a file, a real submission briefly labelled
synthetic, a `.gitignore` rule that silently skipped the `sample.out` files,
and a brute force with an unproven pruning rule.

**The tool itself uses no AI and makes no API calls.** The optional `--export`
option only writes a text file. I tried that file in Claude.ai on one case
(the bundled max-subarray example), not on any benchmark case, so I have no
real evidence yet about how useful it is beyond that single try.
