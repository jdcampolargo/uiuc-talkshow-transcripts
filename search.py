#!/usr/bin/env python3
"""Search The UIUC Talkshow transcripts locally with the Python standard library."""
import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BASE = "https://github.com/jdcampolargo/uiuc-talkshow-transcripts/blob/main/"


def label(episode):
    return "#" + episode["number"] + " · " + " & ".join(episode["participants"])


def show_chapter(episode, chapter):
    print(label(episode), "·", chapter["start"], "·", chapter["title"])
    print(chapter["url"])


def matches(episode, pattern):
    path = episode["transcript"]
    text = (ROOT / path).read_text(encoding="utf-8")
    header, body, _ = text.split("\n---\n")
    first = header.count("\n") + 3
    for number, line in enumerate(body.splitlines(), first):
        match = pattern.search(line)
        if match:
            start = max(0, match.start() - 85)
            end = min(len(line), match.end() + 105)
            snippet = ("…" if start else "") + line[start:end].strip()
            if end < len(line):
                snippet += "…"
            yield snippet, f"{BASE}{path}?plain=1#L{number}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phrase", nargs="?", help="literal phrase, case insensitive")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="list matching episodes once")
    mode.add_argument("--chapters", action="store_true", help="search chapter titles only")
    mode.add_argument("--random", action="store_true", help="pick a random chapter")
    args = parser.parse_args()
    episodes = json.loads((ROOT / "episodes.json").read_text(encoding="utf-8"))
    if args.random:
        if args.phrase is not None:
            parser.error("use --random without a phrase")
        show_chapter(*random.choice([(e, c) for e in episodes for c in e["chapters"]]))
        return
    if not args.phrase or not args.phrase.strip():
        parser.error("enter a phrase or use --random")
    pattern = re.compile(re.escape(args.phrase.strip()), re.IGNORECASE)
    found = False
    for episode in episodes:
        if args.chapters:
            for chapter in episode["chapters"]:
                if pattern.search(chapter["title"]):
                    show_chapter(episode, chapter)
                    found = True
            continue
        for snippet, url in matches(episode, pattern):
            found = True
            if args.list:
                print(label(episode), "·", episode["transcript"])
                break
            print(label(episode), "\n" + snippet, "\n" + url + "\n")
    if not found:
        print("No matches. Try a shorter phrase.")


if __name__ == "__main__":
    main()
