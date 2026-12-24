#!/usr/bin/env python3
"""Render a book to per-chunk MP3 files with the Fish Audio API.

Input text file: chapters start with a line beginning with "## " (the title).
Everything else is narrated. Paragraphs are separated by blank lines.

Setup:
    pip install httpx
    export FISH_API_KEY="your_key"

Examples:
    # free test model, chapter 1 only
    python fish_render.py book.txt --voice YOUR_VOICE_ID --model s3-pro-free --chapters 1

    # paid model, whole book (re-running skips chunks that already exist)
    python fish_render.py book.txt --voice YOUR_VOICE_ID --model s3-pro
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import httpx

API_URL = "https://api.fish.audio/v1/tts"
MAX_WORKERS = 5          # pay-as-you-go concurrency limit
RETRIES = 6


def load_subs(path):
    if not path:
        return {}
    return json.loads(Path(path).read_text(encoding="utf-8"))


def apply_subs(text, subs):
    # longest keys first so "Muad'Dib" wins over a shorter overlapping key
    for k in sorted(subs, key=len, reverse=True):
        text = re.sub(rf"\b{re.escape(k)}\b", subs[k], text)
    return text


def split_chapters(raw):
    chapters, title, buf = [], None, []
    for line in raw.splitlines():
        if line.startswith("## "):
            if title is not None:
                chapters.append((title, "\n".join(buf)))
            title, buf = line[3:].strip(), []
        else:
            buf.append(line)
    if title is not None:
        chapters.append((title, "\n".join(buf)))
    return chapters


def chunk_text(body, max_chars):
    paras = [p.strip() for p in re.split(r"\n\s*\n", body) if p.strip()]
    pieces = []
    for p in paras:
        if len(p) <= max_chars:
            pieces.append(p)
        else:  # split an overlong paragraph on sentence boundaries
            sents = re.split(r"(?<=[.!?\u201d\"])\s+", p)
            cur = ""
            for s in sents:
                if cur and len(cur) + 1 + len(s) > max_chars:
                    pieces.append(cur)
                    cur = s
                else:
                    cur = f"{cur} {s}".strip()
            if cur:
                pieces.append(cur)
    chunks, cur = [], ""
    for p in pieces:  # merge short paragraphs up to max_chars
        if cur and len(cur) + 2 + len(p) > max_chars:
            chunks.append(cur)
            cur = p
        else:
            cur = f"{cur}\n\n{p}".strip()
    if cur:
        chunks.append(cur)
    return chunks


class FatalError(Exception):
    pass


def render(client, headers, voice, text, out_path):
    payload = {
        "text": text,
        "reference_id": voice,
        "format": "mp3",
        "mp3_bitrate": 192,
        "latency": "normal",  # best-quality setting
    }
    delay = 2.0
    for attempt in range(RETRIES):
        try:
            r = client.post(API_URL, headers=headers, json=payload, timeout=180)
        except httpx.HTTPError:
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code == 200:
            out_path.write_bytes(r.content)
            return
        if r.status_code in (402, 400, 401, 403):
            raise FatalError(f"HTTP {r.status_code}: {r.text[:300]}")
        time.sleep(delay)  # 429 / 5xx: back off and retry
        delay *= 2
    raise RuntimeError(f"gave up on {out_path.name} after {RETRIES} tries")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("book")
    ap.add_argument("--voice", required=True, help="voice model id (reference_id)")
    ap.add_argument("--model", default="s3-pro-free")
    ap.add_argument("--out", default="chunks")
    ap.add_argument("--subs", help="JSON file of {word: respelling}")
    ap.add_argument("--max-chars", type=int, default=1500)
    ap.add_argument("--chapters", help="e.g. 1 or 1-3 or 1,4,7 (1-based)")
    args = ap.parse_args()

    key = os.environ.get("FISH_API_KEY")
    if not key:
        sys.exit("Set FISH_API_KEY first.")
    headers = {"Authorization": f"Bearer {key}", "model": args.model}

    chapters = split_chapters(Path(args.book).read_text(encoding="utf-8"))
    if not chapters:
        sys.exit('No chapters found. Start each chapter with a line like "## Chapter 1".')
    wanted = set(range(1, len(chapters) + 1))
    if args.chapters:
        wanted = set()
        for part in args.chapters.split(","):
            a, _, b = part.partition("-")
            wanted.update(range(int(a), int(b or a) + 1))

    subs = load_subs(args.subs)
    jobs = []
    for i, (title, body) in enumerate(chapters, 1):
        if i not in wanted:
            continue
        d = Path(args.out) / f"ch{i:02d}"
        d.mkdir(parents=True, exist_ok=True)
        (d / "title.txt").write_text(title, encoding="utf-8")
        for n, c in enumerate(chunk_text(body, args.max_chars), 1):
            (d / f"{n:04d}.txt").write_text(c, encoding="utf-8")  # original text, for QA
            mp3 = d / f"{n:04d}.mp3"
            if mp3.exists() and mp3.stat().st_size > 0:
                continue  # already rendered, resume
            jobs.append((apply_subs(c, subs), mp3))

    total_bytes = sum(len(t.encode("utf-8")) for t, _ in jobs)
    print(f"{len(jobs)} chunks to render, {total_bytes:,} UTF-8 bytes "
          f"(about ${total_bytes / 1e6 * 15:.2f} on a $15/1M-byte model).")

    done = 0
    with httpx.Client() as client, ThreadPoolExecutor(MAX_WORKERS) as pool:
        futs = {pool.submit(render, client, headers, args.voice, t, p): p for t, p in jobs}
        try:
            for f in as_completed(futs):
                f.result()
                done += 1
                if done % 10 == 0 or done == len(jobs):
                    print(f"  {done}/{len(jobs)} done")
        except FatalError as e:
            for f in futs:
                f.cancel()
            sys.exit(f"Stopped: {e}")
        except Exception as e:
            print(f"Problem: {e}  (re-run to retry missing chunks)")


if __name__ == "__main__":
    main()
