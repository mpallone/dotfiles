#!/usr/bin/env python3
"""Count the characters a reader actually reads in a drafted message.

Usage:
  count_readable.py [FILE]          # reads stdin when FILE is omitted

Excluded from the count:
  - IDE citation tags such as <ref_snippet ... /> and <ref_file ... />
  - The URL part of Markdown links: [text](url) counts as "text"
  - Everything from a to-do footer line ("Remaining to-dos:") onward
Exits 1 when the readable count exceeds 2,000, so drafts can be checked in a loop.
"""
import re
import sys

LIMIT = 2000


def readable(text):
    text = text.split("Remaining to-dos:")[0]
    text = re.sub(r"<ref_(?:snippet|file)\b[^>]*/>", "", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text.rstrip()


def main():
    source = open(sys.argv[1], encoding="utf-8") if len(sys.argv) > 1 else sys.stdin
    count = len(readable(source.read()))
    print(f"{count} readable characters (limit {LIMIT})")
    return 1 if count > LIMIT else 0


if __name__ == "__main__":
    sys.exit(main())
