"""Check that the words a review puts in quotes were really said.

The model is asked for verbatim quotes and sometimes paraphrases. Anything it
labels as an original line is looked up, and the misses are listed at the end.
"""

from __future__ import annotations

import re

_LABELLED = re.compile(r"^[\s>*-]*\**(original|best discovery question|worst pitchy moment)\**:\**\s*(.+)$", re.I)


def _plain(text: str) -> str:
    text = text.lower().replace("\u2019", "'").replace("\u2018", "'")
    return " ".join(re.findall(r"[^\W_]+(?:'[^\W_]+)*", text))


def was_said(quote: str, source: str) -> bool:
    """True when every part of the quote, split at any "...", is in the source in order."""
    haystack = f" {_plain(source)} "
    parts = [p for p in (_plain(x) for x in re.split(r"\.{3}|\u2026", quote)) if p]
    at = 0
    for part in parts:
        found = haystack.find(f" {part} ", at)
        if found < 0:
            return False
        at = found + len(part) + 1
    return bool(parts)


def _claimed(review: str) -> list[str]:
    """The lines a review presents as the person's own words."""
    out: list[str] = []
    span = None
    for line in review.splitlines():
        if line.lstrip().startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            heads = [c.lower() for c in cells]
            hit = next((i for i, c in enumerate(heads) if c.startswith("span")), None)
            if hit is not None:
                span = hit
            elif span is not None and span < len(cells) and set(cells[span]) - set("-: "):
                out.append(cells[span])
            continue
        span = None
        m = _LABELLED.match(line)
        if m:
            out.append(m.group(2))
    cleaned = (q.strip().strip("*_`").strip("\"'\u201c\u201d ") for q in out)
    return [q for q in dict.fromkeys(cleaned) if len(_plain(q).split()) >= 3]


def flag(review: str, source: str) -> str:
    """The review, plus a list of the quotes that aren't in the source word for word."""
    missing = [q for q in _claimed(review) if not was_said(q, source)]
    if not missing:
        return review
    lines = "\n".join(f"- {q}" for q in missing)
    return f"{review.rstrip()}\n\n## Not your exact words\n\nThe review quotes these, but they aren't in the text it was given:\n\n{lines}\n"
