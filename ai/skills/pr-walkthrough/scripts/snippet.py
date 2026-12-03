#!/usr/bin/env python3
"""Print numbered, diff-marked snippets of a file at the head revision.

Usage:
  snippet.py --repo PATH --base SHA --head SHA FILE RANGE [RANGE ...]

RANGE is START-END in head-revision line numbers (e.g. 43-66). Each output
line is "<head line number> <marker> <code>", where the marker is "+" for an
added line and blank for an unchanged one. Removed lines are printed with "-"
and no number, immediately before the head line that replaced them. Files the
change does not touch are printed unmarked. Ranges are separated by "~~~".
"""
import argparse
import re
import subprocess
import sys


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True, check=True).stdout


def rows(repo, base, head, path):
    """Return [(head_line_number or None, marker, text)] for the whole file."""
    diff = git(repo, "diff", "-U1000000", base, head, "--", path)
    if not diff.strip():
        text = git(repo, "show", f"{head}:{path}").split("\n")
        return [(i + 1, " ", line) for i, line in enumerate(text)]
    out, number, started = [], 0, False
    for line in diff.split("\n"):
        if line.startswith("@@"):
            number = int(re.match(r"@@ -\d+(?:,\d+)? \+(\d+)", line).group(1)) - 1
            started = True
            continue
        if not started or line.startswith("\\"):
            continue
        marker, text = line[:1], line[1:]
        if marker in (" ", "+"):
            number += 1
            out.append((number, marker, text))
        elif marker == "-":
            out.append((None, "-", text))
    return out


def select(all_rows, start, end):
    """Keep head lines in range, plus removed lines whose replacement is in range."""
    picked = []
    for i, (number, marker, text) in enumerate(all_rows):
        if number is not None:
            if start <= number <= end:
                picked.append((number, marker, text))
            continue
        following = next((n for n, _, _ in all_rows[i + 1:] if n is not None), None)
        previous = next((n for n, _, _ in reversed(all_rows[:i]) if n is not None), None)
        if (following is not None and start <= following <= end) or (following is None and previous == end):
            picked.append((number, marker, text))
    return picked


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", required=True)
    parser.add_argument("--base", required=True, help="merge-base or left endpoint")
    parser.add_argument("--head", required=True)
    parser.add_argument("path")
    parser.add_argument("ranges", nargs="+")
    args = parser.parse_args()
    all_rows = rows(args.repo, args.base, args.head, args.path)
    width = len(str(max((n for n, _, _ in all_rows if n), default=1)))
    blocks = []
    for spec in args.ranges:
        start, end = (int(part) for part in spec.split("-"))
        blocks.append("\n".join(
            f"{'' if n is None else n:>{width}} {m} {t}".rstrip() for n, m, t in select(all_rows, start, end)))
    print("\n~~~\n".join(blocks))


if __name__ == "__main__":
    sys.exit(main())
