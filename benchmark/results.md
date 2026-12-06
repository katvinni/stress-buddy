# Benchmark results

Each case is a real Wrong Answer submission, kept exactly as submitted.
`real_bug` in each `meta.txt` was written and committed BEFORE running the tool.

| # | Problem | Failure found | Shrunk to | Hints | Notes |
|---|---------|---------------|-----------|-------|-------|
| 01 | CF 2237C | yes (test #1) | n=2, `1 1` (13 -> 2 items, 8 runs) | partial: ties hint relevant, off-by-one misleading | counterexample showed the solution never checks "already sorted" |
| 02 | CF 2247A | yes (test #2) | n=2, `1 1` (10 -> 2 items, 5 runs) | none useful: both hints misleading (ties, "< versus <=") | counterexample consistent with the recorded real_bug (parity rule); hints cannot reason about yes/no parity bugs |
| 03 | CF 2276B | yes (test #1) | one string `0101` (31 -> 4 items, 14 runs) | partial: "a count" is vaguely true, but off-by-one/loop-bound points at the wrong cause (real bug: duplicates counted twice) | local minimum under the problem's rules (alphabet 01, length >= 3) |
| 04 | CF 2259B | yes (test #1) | n=2, `2 10` (13 -> 2 items, 9 runs). Local minimum only: `2 6` also fails | partial (author grade); reviewer view: misleading, the differs-by-1 rule fired by coincidence | real_bug (too few operations considered) fits the counterexample; exposed that the shrinker tries too few replacement values |

## Changes made because of benchmark results

- After case 04: the shrinker only tried 3 replacement values per number, so it stopped at `2 10` although `2 6` also fails. It now also tries dropping by 1/2, 1/4, 1/8 of the distance. Cases 01-03 were re-run and gave identical counterexamples. Case 04 now shrinks to `2 6`.
- The shrinker still only guarantees a local minimum, not the smallest possible input.
| 05 | CF 2283A | not run (skipped) | - | - | real TLE verdict. No generator fits the `l r` input shape, and no usable reference exists: the correct brute (subset enumeration) cannot run on boards wide enough to make the solution slow. By hand: the solution took 11.5 s on 10,000 tests of `-100 100` (my own input, not Codeforces test data). |

## Limitations the benchmark showed

- Slow-complexity bugs (case 05): the tool needs a correct reference that stays fast on large inputs. A brute force is too slow there, so the tool cannot catch this kind of timeout without a fast reference.
- Bugs that need large values (up to 10^9) cannot be found, because the brute forces only run on small values.
- All real cases so far are wrong answers that a tiny input exposes. No real crash was tested.
- After cases 01-04: three hint rules (differs by 1, all values equal, boundary of the condition) fired on tiny minimal inputs by coincidence and never clearly pointed at the real bug. They are now shown only when no stronger rule fired, and are labelled as weak guesses. This changes the wording and when they appear, not how often they are right. Strong rules (crash, hang, state not reset, initial value 0, overflow) are unchanged and have not been exercised by the real cases.
| 06 | CF 2256A | yes (test #1) | one test, `1 1 3` (12 -> 3 items, 176 runs, 2.4 s; values up to 1e9 allowed) | partial: the printed 0 is true, but "never updated" is wrong (the value is updated to the wrong thing) | real_bug (replaced the largest with the middle number, not the sum) fits the counterexample. Failing Codeforces test number not known. |
- Case 06: the first run used the wrong sol.cpp (it was a different program and failed the sample), so that result was discarded. The case was briefly mislabelled synthetic, then corrected. The recorded real_bug and the committed files predate the valid run (commit a902055).
- Case 06 brute force: validated against exhaustive search on values 0-10 only, but used here with values up to 1e9 (it answered three large inputs quickly). It prunes states, so correctness on large values is not proven.
- Lesson: always check sol.cpp against the sample before running the tool. That check caught the wrong file.
