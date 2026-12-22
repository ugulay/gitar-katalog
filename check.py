#!/usr/bin/env python3
"""Checks the pieces and writes index.json, which the app reads. Needs Python 3.11 only.

  python3 check.py            checks every piece
  python3 check.py --write    also writes index.json

The rules are those of the app (crates/concert/src/score.rs), which refuses what breaks them.
"""

import hashlib
import json
import re
import sys
import tomllib
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).parent
FORM = 1
GENRES = (
    "rock metal blues jazz funk pop country folk classical children holiday".split()
)
DRIVES = {"soft", "groove", "full", "end"}
OPEN = {6: 40, 5: 45, 4: 50, 3: 55, 2: 59, 1: 64}
PITCH = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
MOST_BYTES = 64 << 10
MOST_BARS = 400
REQUIRED = {"id", "title", "genre", "level", "bpm", "beats", "form", "parts"}
OPTIONAL = {"composer", "by", "source"}


class Problem(Exception):
    pass


def need(right, what):
    if not right:
        raise Problem(what)


def chord_shape(name, frets):
    frets = frets.split()
    need(len(frets) == 6, f"chord {name}: six frets are needed")
    shape = []
    for string, fret in zip(range(6, 0, -1), frets):
        if fret != "x":
            need(re.fullmatch(r"\d{1,2}", fret), f"chord {name}: {fret}")
            shape.append((string, int(fret)))
    return shape


def places(item, chords):
    """The string and the fret of every note."""
    if item in chords:
        found = chords[item]
    elif "." in item:
        found = []
        for place in item.split("+"):
            match = re.fullmatch(r"([1-6])\.(\d{1,2})", place)
            need(match, f"{item}: a place is written as string.fret")
            found.append((int(match[1]), int(match[2])))
    else:
        match = re.fullmatch(r"([A-G])(#?)([2-4])", item)
        need(match, f"{item}: neither a note, a place nor a chord")
        pitch = PITCH[match[1]] + len(match[2]) + 12 * (int(match[3]) + 1)
        string = next((s for s in range(1, 7) if pitch >= OPEN[s]), None)
        need(string, f"{item}: too low for a guitar")
        fret = pitch - OPEN[string]
        need(fret <= 5, f"{item}: too high; write its place, such as 1.7")
        found = [(string, fret)]
    need(found, f"{item}: no notes")
    need(len({s for s, _ in found}) == len(found), f"{item}: a string is used twice")
    need(all(f <= 24 for _, f in found), f"{item}: no guitar has this fret")
    names = {(OPEN[s] + f) % 12 for s, f in found}
    need(len(found) == 1 or len(names) > 1, f"{item}: one note on more strings")
    return found


def read_part(name, part, beats, chords):
    """How many bars it has, the size of each step, and whether it starts with `_` and rings
    at its end."""
    need(set(part) == {"band", "play"}, f"{name}: band and play are needed")
    band = part["band"].split("|")
    for bar in band:
        need(bar.split(), f"{name}: a bar without a chord; write - for only drums")
        for chord in bar.split():
            known = chord == "-" or re.fullmatch(r"[A-G]#?(m|7|m7|maj7)?", chord)
            need(known, f"{name}: the band does not know {chord}")
    play = part["play"].split("|")
    need(len(play) == len(band), f"{name}: {len(band)} bars in band, {len(play)} in play")
    steps, ringing, tied = [], False, False
    for number, bar in enumerate(play, 1):
        total = Fraction(0)
        for item in bar.split():
            what, _, long = item.partition("*")
            need(
                not long or re.fullmatch(r"\d{0,2}(\.\d{1,3})?", long),
                f"{name}, bar {number}: {item}",
            )
            long = float(long or 1)
            need(0.125 <= long <= 64, f"{name}, bar {number}: the length of {item}")
            total += Fraction(long)
            if what == "_":
                # The part before may ring on into this one.
                tied = tied or not (steps or ringing)
                need(tied or ringing, f"{name}, bar {number}: nothing rings before {item}")
                ringing = True
            elif what == "-":
                ringing = False
            else:
                try:
                    steps.append(len(places(what, chords)))
                except Problem as problem:
                    raise Problem(f"{name}, bar {number}: {problem}") from None
                ringing = True
        need(total == beats, f"{name}, bar {number}: {float(total)} beats, not {beats}")
    return len(band), steps, tied, ringing


def read_piece(path):
    data = path.read_bytes()
    need(len(data) <= MOST_BYTES, "the file is too large")
    try:
        file = tomllib.loads(data.decode())
    except (UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise Problem(f"not TOML: {error}") from None
    need(set(file) <= {"chords", "tune"}, "only [chords] and [[tune]] are allowed")
    need(len(file.get("tune", [])) == 1, "one [[tune]] is needed")
    tune = file["tune"][0]
    need(REQUIRED <= set(tune), f"missing: {', '.join(REQUIRED - set(tune))}")
    unknown = set(tune) - REQUIRED - OPTIONAL
    need(not unknown, f"unknown: {', '.join(unknown)}")
    need(re.fullmatch(r"[a-z][a-z0-9_]{0,59}", tune["id"]), "id: use a-z, 0-9 and _")
    need(path.name == f"{tune['id']}.toml", "the file must have the name of its id")
    for key in ("title", "composer", "by", "source"):
        text = tune.get(key, "")
        need(isinstance(text, str) and len(text) <= 80, f"{key}: at most 80 letters")
        need(text.isprintable(), f"{key}: only letters that can be seen")
    need(tune["title"].strip(), "title: it needs a name")
    need(tune["genre"] in GENRES, f"genre: one of {', '.join(GENRES)}")
    need(tune["level"] in (1, 2, 3), "level: 1, 2 or 3")
    need(tune["beats"] in (3, 4), "beats: 3 or 4")
    bpm = tune["bpm"]
    need(type(bpm) in (int, float) and 30 <= bpm <= 240, "bpm: from 30 to 240")
    chords = {n: chord_shape(n, f) for n, f in file.get("chords", {}).items()}

    parts = {n: read_part(n, p, tune["beats"], chords) for n, p in tune["parts"].items()}
    bars, steps, ringing = 1, [], False
    for item in tune["form"].split():
        name, _, drive = item.partition(":")
        need(name in parts and drive in DRIVES, f"form: {item}")
        more, sizes, tied, rings = parts[name]
        need(ringing or not tied, f"form: nothing rings before {item}")
        bars, steps, ringing = bars + more, steps + sizes, rings
    need(steps, "no notes")
    need(bars <= MOST_BARS, "too long")
    return {
        "form": FORM,
        "id": tune["id"],
        "title": tune["title"],
        "composer": tune.get("composer", ""),
        "by": tune.get("by", ""),
        "genre": tune["genre"],
        "level": tune["level"],
        "bpm": bpm,
        "seconds": round(bars * tune["beats"] * 60 / bpm, 1),
        "chords": any(size > 2 for size in steps),
        "sha256": hashlib.sha256(data).hexdigest(),
    }


def main():
    cards, problems = [], 0
    for path in sorted((HERE / "pieces").iterdir()):
        try:
            need(path.suffix == ".toml" and path.is_file(), "only .toml files belong here")
            cards.append(read_piece(path))
        except (Problem, TypeError, AttributeError) as problem:
            problems += 1
            print(f"{path.name}: {problem}")
    print(f"{len(cards)} pieces are right, {problems} are not")
    if problems:
        sys.exit(1)
    if "--write" in sys.argv:
        lines = ",\n".join(json.dumps(card, ensure_ascii=False) for card in cards)
        (HERE / "index.json").write_text(f'{{"pieces": [\n{lines}\n]}}\n', "utf-8")


if __name__ == "__main__":
    main()
