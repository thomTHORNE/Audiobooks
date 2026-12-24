#!/usr/bin/env python3
"""Prove that no word is lost between the EPUB, the chapter text and the chunks.

    python verify_text.py book.txt                       # chapters vs chunks
    python verify_text.py book.txt --epub book.epub \\
        --files part2_split_000 ... --stop "Appendix I:"  # also EPUB vs text

Exits with status 1 if a chapter does not rejoin exactly, a chunk is over the
limit, or text sits before the first chapter heading (it would never be read).
Word differences against the EPUB are printed for a person to judge, because
some are intended (a spoken title, "Book 1" read as "Book One").
"""
import argparse
import difflib
import re
import sys
import warnings
import zipfile
from pathlib import Path

from fish_render import chunk_text, split_chapters


def squash(s):
    return re.sub(r"\s+", " ", s).strip()


def words(s):
    return [w.lower() for w in re.findall(r"[^\W_]+", s)]


def epub_text(path, files, stop):
    from bs4 import BeautifulSoup
    warnings.filterwarnings("ignore")  # XHTML read with the HTML parser is fine here
    z = zipfile.ZipFile(path)
    parts = []
    for f in files:
        name = next(n for n in z.namelist() if Path(n).stem == f)
        parts.append(BeautifulSoup(z.read(name).decode("utf-8"), "lxml").body.get_text(" "))
    text = " ".join(parts)
    return text[: text.index(stop)] if stop else text


def word_diff(a, b, window=400):
    """Yield (tag, removed, added). Skips equal runs fast, then diffs locally."""
    i = j = 0
    while i < len(a) or j < len(b):
        if i < len(a) and j < len(b) and a[i] == b[j]:
            i, j = i + 1, j + 1
            continue
        A, B = a[i:i + window], b[j:j + window]
        ops = difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes()
        tag, i1, i2, j1, j2 = next(o for o in ops if o[0] != "equal")
        yield tag, a[i + i1:i + i2], b[j + j1:j + j2]
        i, j = i + i2, j + j2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("book")
    ap.add_argument("--max-chars", type=int, default=1500)
    ap.add_argument("--epub")
    ap.add_argument("--files", nargs="*", default=[])
    ap.add_argument("--stop")
    args = ap.parse_args()

    raw = Path(args.book).read_text(encoding="utf-8")
    failed = False

    before = re.split(r"^## ", raw, maxsplit=1, flags=re.M)[0].strip()
    if before:
        failed = True
        print(f"FAIL text before the first chapter would be skipped: {before[:80]!r}")

    chapters = split_chapters(raw)
    total = 0
    for n, (title, body) in enumerate(chapters, 1):
        chunks = chunk_text(body, args.max_chars)
        total += len(chunks)
        if squash(" ".join(chunks)) != squash(body):
            failed = True
            print(f"FAIL chapter {n} ({title}) does not rejoin to its source text")
        for k, c in enumerate(chunks, 1):
            if len(c) > args.max_chars:
                failed = True
                print(f"FAIL chapter {n} chunk {k} is {len(c)} characters")
    print(f"{len(chapters)} chapters, {total} chunks checked")

    if args.epub:
        a = words(epub_text(args.epub, args.files, args.stop))
        b = words(re.sub(r"^## .*$", "", raw, flags=re.M))
        print(f"words: EPUB {len(a):,}, text {len(b):,}")
        for tag, gone, new in word_diff(a, b):
            print(f"  {tag}: EPUB {' '.join(gone)!r} -> text {' '.join(new)!r}")

    print("FAILED" if failed else "OK")
    sys.exit(failed)


if __name__ == "__main__":
    main()
