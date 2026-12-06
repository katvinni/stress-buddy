"""style.py - optional terminal colours.
Colours appear only when stdout is a real terminal and NO_COLOR is not set,
so piped output (and the benchmark script that parses it) stays plain."""
import os
import sys


def _on():
    return sys.stdout.isatty() and "NO_COLOR" not in os.environ


def _wrap(code, text):
    return f"\033[{code}m{text}\033[0m" if _on() else text


def bold(text):
    return _wrap("1", text)


def red(text):
    return _wrap("31", text)


def green(text):
    return _wrap("32", text)
