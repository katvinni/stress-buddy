"""runner.py - compile and run C++ programs safely from Python.

Two public functions:
    compile_cpp(source)            -> CompileResult
    run_binary(binary, text, secs) -> RunResult
"""
import shutil
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

# Compiled binaries go here. It is listed in .gitignore.
WORK_DIR = Path(".stress_tmp")

# Real GCC first. On a Mac, plain "g++" is usually Apple clang,
# which lacks <bits/stdc++.h>.
COMPILER_CANDIDATES = ["g++-16", "g++-15", "g++-14", "g++-13", "g++"]


def find_compiler(preferred=None):
    """Return the path of a usable C++ compiler, or None if none is found."""
    names = ([preferred] if preferred else []) + COMPILER_CANDIDATES
    for name in names:
        path = shutil.which(name)
        if path:
            return path
    return None


@dataclass
class CompileResult:
    ok: bool                 # True if compilation succeeded
    binary: Path | None      # path of the compiled program (None on failure)
    error: str               # compiler's error text (empty on success)


@dataclass
class RunResult:
    status: str              # "ok", "timeout" or "runtime_error"
    stdout: str
    stderr: str
    returncode: int | None   # None if we killed it for timeout
    seconds: float           # wall-clock time taken


def compile_cpp(source, compiler=None, out_name=None):
    """Compile a .cpp file into WORK_DIR/<name>. Never raises on bad code."""
    source = Path(source)
    if not source.exists():
        return CompileResult(False, None, f"File not found: {source}")

    exe = find_compiler(compiler)
    if exe is None:
        return CompileResult(False, None, "No C++ compiler found on PATH.")

    WORK_DIR.mkdir(exist_ok=True)
    binary = WORK_DIR / (out_name or source.stem)
    cmd = [exe, "-std=c++17", "-O2", str(source), "-o", str(binary)]
    proc = subprocess.run(cmd, capture_output=True, text=True)

    if proc.returncode != 0:
        return CompileResult(False, None, proc.stderr)
    return CompileResult(True, binary, "")


def run_binary(binary, input_text, timeout=2.0):
    """Run a compiled program with input_text on stdin, killing it after
    `timeout` seconds. Never raises on a bad program."""
    start = time.perf_counter()
    try:
        proc = subprocess.run(
            [str(binary)],
            input=input_text,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return RunResult("timeout", "", "", None, time.perf_counter() - start)

    elapsed = time.perf_counter() - start
    status = "ok" if proc.returncode == 0 else "runtime_error"
    return RunResult(status, proc.stdout, proc.stderr, proc.returncode, elapsed)
