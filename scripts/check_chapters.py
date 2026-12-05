#!/usr/bin/env python3
"""Check numbered UTF-8 Markdown chapters against a minimum Han count."""
import argparse
import re
import unicodedata
from pathlib import Path


def han_count(text):
    return sum(
        unicodedata.name(char, "").startswith("CJK UNIFIED IDEOGRAPH-")
        or unicodedata.name(char, "").startswith("CJK COMPATIBILITY IDEOGRAPH-")
        for char in text
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--end", type=int, required=True)
    parser.add_argument("--minimum", type=int, default=5000)
    args = parser.parse_args()
    if not args.directory.is_dir() or not 1 <= args.start <= args.end or args.minimum < 1:
        parser.error("provide a chapter directory, a valid interval and a positive minimum")

    chapters = {}
    valid = True
    for path in sorted(args.directory.glob("*.md")):
        title, _, body = path.read_text(encoding="utf-8-sig").partition("\n")
        match = re.fullmatch(r"# 第([0-9]+)章\s+\S.*", title.strip())
        if not match:
            print(f"INVALID TITLE {path.name}")
            valid = False
            continue
        number = int(match.group(1))
        if number in chapters:
            print(f"DUPLICATE {number}: {path.name}")
            valid = False
            continue
        chapters[number] = han_count(body)
        if not args.start <= number <= args.end:
            print(f"OUTSIDE RANGE {number}: {path.name}")
            valid = False

    for number in range(args.start, args.end + 1):
        if number not in chapters:
            print(f"MISSING {number}")
            valid = False
            continue
        count = chapters[number]
        print(f"{number:03} {count:5} {'OK' if count >= args.minimum else 'SHORT'}")
        valid &= count >= args.minimum
    return 0 if valid else 1


if __name__ == "__main__":
    raise SystemExit(main())
