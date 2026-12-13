"""Report numbering gaps and malformed evidence names without modifying files."""

import argparse
import os
from pathlib import Path
import re
import sys


SEPARATOR = "=" * 20


def children(directory, *, directories):
    with os.scandir(directory) as entries:
        return sorted(
            Path(entry.path)
            for entry in entries
            if not entry.name.startswith(".")
            and (
                entry.is_dir(follow_symlinks=False)
                if directories
                else entry.is_file(follow_symlinks=False)
            )
        )


def missing_prefixes(numbers, widths, series, *, minimum=False):
    ordered = sorted(numbers)
    if not ordered:
        return
    if not minimum:
        for n in range(1, ordered[0]):
            yield f"{n:03d}-{series}-1"
    for lower, upper in zip(ordered, ordered[1:]):
        for n in range(lower + 1, upper):
            yield f"{n:0{widths[lower]}d}-{series}-1"


def missing_suffixes(numbers, widths, series):
    for n in sorted(numbers):
        following = 1
        for suffix in sorted(numbers[n]):
            for gap in range(following, suffix):
                yield f"{n:0{widths[n]}d}-{series}-{gap}"
            following = suffix + 1


def scan_device(device, *, minimum=False):
    series = device.parent.name
    pattern = re.compile(
        r"([0-9]{3,4})-" + re.escape(series) + r"-([1-9][0-9]*)\.[^.]+"
    )
    numbers = {}
    widths = {}
    invalid = []
    for path in children(device, directories=False):
        match = pattern.fullmatch(path.name)
        if not match:
            invalid.append(path.name)
            continue
        prefix, suffix = match.groups()
        n = int(prefix)
        numbers.setdefault(n, set()).add(int(suffix))
        widths[n] = max(widths.get(n, 0), len(prefix))

    found = False
    for heading, names in (
        ("先頭番号の欠番", missing_prefixes(numbers, widths, series, minimum=minimum)),
        ("末尾番号の欠番", missing_suffixes(numbers, widths, series)),
        ("ファイル名誤り", invalid),
    ):
        for index, name in enumerate(names):
            if index == 0:
                found = True
                print(SEPARATOR, heading, device, sep="\n")
            print(name)
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--minimum", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("case_dir", metavar="ABS_CASE_DIR", type=Path)
    args = parser.parse_args()
    case = args.case_dir
    if not case.is_absolute() or case.is_symlink() or not case.is_dir():
        parser.error("ABS_CASE_DIR must be an absolute path to a non-symlink directory")
    evidence = case / "evidence"
    if evidence.is_symlink() or not evidence.is_dir():
        parser.error(f"missing or invalid evidence directory: {evidence}")

    found = False
    try:
        for category in children(evidence, directories=True):
            for series in children(category, directories=True):
                for device in children(series, directories=True):
                    if scan_device(device, minimum=args.minimum):
                        found = True
        if found:
            print(SEPARATOR)
    except OSError as exc:
        print(f"scan.py: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
