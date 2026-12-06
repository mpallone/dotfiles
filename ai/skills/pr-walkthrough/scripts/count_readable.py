#!/usr/bin/env python3
"""Count the characters a reader actually reads in a drafted message.

Usage:
  count_readable.py [--width N] [FILE]   # reads stdin when FILE is omitted

Excluded from the count:
  - IDE citation tags such as <ref_snippet ... /> and <ref_file ... />
  - The URL part of Markdown links: [text](url) counts as "text"
  - Everything from a to-do footer line ("Remaining to-dos:") onward
Exits 1 when the readable count exceeds 2,000, so drafts can be checked in a loop.

With --width N, also lists every line inside a fenced code block wider than N
columns (tabs expand to 4-column stops) and exits 2 when there are any and the
count is within the limit.
"""
import argparse
import re
import sys

LIMIT = 2000
TAB = 4
FENCE = re.compile(r"^\s*(`{3,}|~{3,})")


def readable(text):
    text = text.split("Remaining to-dos:")[0]
    text = re.sub(r"<ref_(?:snippet|file)\b[^>]*/>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.rstrip()


def wide_code_lines(text, width):
    """Return [(draft line number, columns, line)] for over-wide fenced lines."""
    wide, fence, indent = [], None, 0
    for number, line in enumerate(text.split("\n"), 1):
        match = FENCE.match(line)
        if fence is None:
            if match:
                fence, indent = match.group(1), len(line) - len(line.lstrip())
            continue
        closing = match and match.group(1)[0] == fence[0] and len(match.group(1)) >= len(fence)
        if closing and not line.strip()[len(match.group(1)):].strip():
            fence = None
            continue
        # Strip the fence's own indentation (e.g. inside a list item).
        body = line[min(indent, len(line) - len(line.lstrip(" "))):]
        columns = len(body.expandtabs(TAB))
        if columns > width:
            wide.append((number, columns, body))
    return wide


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--width", type=int, help="report fenced code lines wider than this")
    parser.add_argument("file", nargs="?")
    args = parser.parse_args()
    source = open(args.file, encoding="utf-8") if args.file else sys.stdin
    text = source.read()
    count = len(readable(text))
    print(f"{count} readable characters (limit {LIMIT})")
    status = 1 if count > LIMIT else 0
    if args.width is not None:
        wide = wide_code_lines(text, args.width)
        for number, columns, body in wide:
            preview = body if len(body) <= 60 else body[:57] + "..."
            print(f"line {number}: {columns} columns (width {args.width}): {preview}")
        if wide and status == 0:
            status = 2
    return status


if __name__ == "__main__":
    sys.exit(main())
