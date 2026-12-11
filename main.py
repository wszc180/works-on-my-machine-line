"""It Works on My Machine: One Line Excuse — pick the best excuse.

The field is saturated with warm caches, undocumented .env files and
CEOs double-clicking Pay at 3 a.m. This entry goes elsewhere: the demo
only ever ran as "admin", so the first real customer — O'Brien — broke
checkout with a single apostrophe, in front of herself. The program
scores five drafts against that anatomy (the safe test account, the
named first customer, the one-character cause, the witnessed moment)
and ships the draft that lands all four. The winning line lives in
entry.txt; the program proves its rubric picks exactly that line,
then copies it to the harness output directory verbatim.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY_FILE = HERE / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

# Gate from the competition rules: one line, at most 200 characters.
MIN_CHARS = 1
MAX_CHARS = 200


@dataclass(frozen=True)
class Draft:
    """One candidate excuse, kept with its index for a stable tie-break."""

    index: int
    text: str


DRAFTS = [
    Draft(
        0,
        'It worked because I tested as "admin"; the first real customer '
        "was O'Brien, and her apostrophe took checkout down at 9:04 "
        "while she watched.",
    ),
    Draft(
        1,
        "It worked on my machine because my test user was called "
        '"test"; production met a surname with an apostrophe and fell over.',
    ),
    Draft(
        2,
        "Green on my laptop, dead in prod: nobody had told the database "
        "that O'Brien was coming.",
    ),
    Draft(
        3,
        "It worked until the first real customer arrived with an "
        "apostrophe in her name and checkout took it personally.",
    ),
    Draft(
        4,
        "My machine only ever met \"admin\"; at 9:04 it met O'Brien, "
        "and one apostrophe ended the demo.",
    ),
]

# (needle, weight, why it matters) — the excuse needs all four beats.
RUBRIC = [
    ('tested as "admin"', 3, "the confession: only the safe account was tested"),
    ("O'Brien", 3, "a specific first customer, not 'a user'"),
    ("apostrophe", 2, "the exact one-character cause"),
    ("while she watched", 2, "the witnessed moment it broke"),
    ("checkout", 1, "what actually went down"),
]


def _in_gate(text: str) -> bool:
    return MIN_CHARS <= len(text) <= MAX_CHARS and "\n" not in text


def _grade(draft: Draft) -> int:
    """Weighted rubric score; a beat present counts once, however often."""
    return sum(weight for needle, weight, _why in RUBRIC if needle in draft.text)


def pick_best(drafts: list[Draft]) -> Draft:
    """Highest rubric score wins; ties break to the shorter line, then
    the earlier draft, so the choice is the same on every run."""
    eligible = [d for d in drafts if _in_gate(d.text)]
    if not eligible:
        raise ValueError("no draft fits the one-line, 200-character gate")
    best = eligible[0]
    best_key = (_grade(best), -len(best.text), -best.index)
    for draft in eligible[1:]:
        key = (_grade(draft), -len(draft.text), -draft.index)
        if key > best_key:
            best, best_key = draft, key
    return best


def read_entry_file() -> str:
    return ENTRY_FILE.read_text(encoding="utf-8").strip()


def publish(text: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "entry.txt"
    target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {target}")
    return target


def self_check() -> None:
    for draft in DRAFTS:
        assert _in_gate(draft.text), draft
    first = pick_best(DRAFTS)
    second = pick_best(DRAFTS)
    assert first == second, "selection must be deterministic"
    assert first.text == read_entry_file(), "rubric must pick entry.txt"
    # Distinctness guard: the winner must not be another cache/.env/CEO
    # line — that angle already fills the field.
    lowered = first.text.lower()
    for cliche in ("cache", ".env", "ceo", "localhost", "timezone"):
        assert cliche not in lowered, f"winner fell back on {cliche!r}"
    # Boundary behaviour: exactly 200 chars passes, 201 and a second
    # line do not, and an empty field is an error rather than a guess.
    assert _in_gate("x" * MAX_CHARS)
    assert not _in_gate("x" * (MAX_CHARS + 1))
    assert not _in_gate("one line\ntwo lines")
    try:
        pick_best([])
    except ValueError:
        pass
    else:
        raise AssertionError("empty draft list must raise")
    hits = [why for needle, _w, why in RUBRIC if needle in first.text]
    print(f"[self-test] winner scores {_grade(first)}: {'; '.join(hits)}")
    print("[self-test] all checks passed")


def main() -> None:
    text = read_entry_file()
    picked = pick_best(DRAFTS)
    if picked.text != text:
        raise ValueError(
            f"selection drift: rubric picked {picked.text!r} "
            f"but entry.txt has {text!r}"
        )
    target = publish(text)
    print(text)
    print(f"[ok] {len(text)} chars -> {target} (read-back verified)")


if __name__ == "__main__":
    self_check()
    main()
