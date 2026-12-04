"""prompt_export.py - build a prompt to paste into a chat assistant.

Pure function: text in, text out. The tool never contacts any service.
"""

INSTRUCTIONS = """\
Act as a Socratic competitive-programming mentor.
- Do NOT write corrected code and do NOT state the full solution.
- Give hints in three levels. Give ONLY Level 1 now, then wait for me to ask for the next level.
  Level 1: a question that points me to the right area of my code.
  Level 2: narrower: name the variable, loop or condition to look at.
  Level 3: say in words exactly what is wrong (still no code).
- The expected output comes from my brute-force solution, which I believe is correct. \
If my input or expected output looks inconsistent with the problem, tell me.
"""


def build_prompt(problem, code, input_text, verdict, hints, minimal=True):
    problem = problem.strip() or "(I did not provide the problem statement.)"
    kind = {"wrong_answer": "Wrong Answer",
            "runtime_error": "Runtime Error",
            "timeout": "Time Limit Exceeded (no answer within the limit)"}[verdict.kind]
    size_note = "smallest failing input found" if minimal else "failing input (not shrunk)"

    parts = [
        INSTRUCTIONS,
        "## Problem\n" + problem,
        "## My C++ solution\n```cpp\n" + code.rstrip() + "\n```",
        f"## Failure: {kind}\nReason: {verdict.detail}",
        f"## The {size_note}\n```\n" + input_text.rstrip() + "\n```",
    ]
    if verdict.kind == "wrong_answer":
        parts.append("## Output comparison\nMy solution printed:\n```\n"
                     + verdict.sol_out.rstrip() + "\n```\nExpected (brute force):\n```\n"
                     + verdict.brute_out.rstrip() + "\n```")
    else:
        parts.append("## Expected output (brute force)\n```\n"
                     + verdict.brute_out.rstrip() + "\n```")
        if verdict.sol_err.strip():
            parts.append("## My program's stderr\n```\n" + verdict.sol_err.rstrip() + "\n```")
    if hints:
        parts.append("## Automatic suspicions from my testing tool (rule-based, may be wrong)\n"
                     + "\n".join("- " + h for h in hints))
    return "\n\n".join(parts) + "\n"
