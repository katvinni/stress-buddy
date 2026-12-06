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

- Python 3.10 or newer (standard library only)
- GCC. On a Mac: `brew install gcc`. The tool looks for `g++-16` down to
  `g++-13` first, then plain `g++`, because Apple's default `g++` is clang
  and has no `<bits/stdc++.h>`.
- Tested on macOS only.

## Usage

```bash
python3 -m stressbuddy SOLUTION.cpp BRUTE.cpp --gen multi
```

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
