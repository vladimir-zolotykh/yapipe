#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
from typing import Iterator, TextIO
import os
import re
from pathlib import Path
import gzip
import bz2
import argparse
import argcomplete

IterPath = Iterator[str]
FileIO = TextIO
IterOpen = Iterator[FileIO]
Line = str
IterLine = Iterator[Line]


def iter_files(root: str, pat: str) -> IterPath:
    for dirpath, dirnames, filenames in os.walk(root):
        for file in filenames:
            if re.search(pat, file):
                yield os.path.join(dirpath, file)


def iter_open(paths: IterPath) -> IterOpen:
    for path in paths:
        if path.endswith(".gz"):
            fd = gzip.open(path, "rt")
        elif path.endswith(".bz2"):
            fd = bz2.open(path, "rt")
        else:
            fd = open(path)
        with fd:
            yield fd


def iter_join(files: Iterator[FileIO]) -> IterLine:
    for file in files:
        for line_no, line in enumerate(file, 1):
            try:
                name = file.name
            except AttributeError:
                try:
                    name = file._fp.name
                except AttributeError:
                    name = "<unknown>"
            yield f"{os.path.basename(name)}.{line_no}: {line}"


def iter_lines(lines: IterLine, pat: str) -> IterLine:
    for line in lines:
        if pat == "*":
            yield line
        elif re.search(pat, line):
            yield line


parser = argparse.ArgumentParser(
    description="Scan/select/print files",
    formatter_class=argparse.ArgumentDefaultsHelpFormatter,
)
parser.add_argument("--select-file", default="0108", help="Narrow files")
parser.add_argument("--select-line", default="NerdRanchEurope", help="Narrow lines")
parser.add_argument("--top-dir", default="REF/www", help="Root folder to scan")
parser.add_argument(
    "--action",
    choices=["print", "count-bytes"],
    default="print",
    help="Print selected line or sum bytes in them",
)

if __name__ == "__main__":
    argcomplete.autocomplete(parser)
    args = parser.parse_args()
    paths: IterPath = iter_files(args.top_dir, args.select_file)
    files: IterOpen = iter_open(paths)
    lines: IterLine = iter_join(files)
    if args.action == "print":
        for line in iter_lines(lines, args.select_line):
            print(line, end="")
    else:

        def to_int(s):
            try:
                return int(s)
            except ValueError:
                return 0

        print(
            sum(
                to_int(s.rsplit(None, 1)[-1])
                for s in iter_lines(lines, args.select_line)
            )
        )
