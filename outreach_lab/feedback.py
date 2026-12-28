"""Post-call feedback — score the transcript against the Closing Evidence Atlas."""

from __future__ import annotations

from . import atlas, llm, quotes

SYSTEM = """You are reviewing a sales-call transcript for a founder practising.

Your job: give honest, specific, useful feedback. Not generic encouragement.

# Output format — strict markdown

# Post-Call Review

## What happened

<2-3 sentences: did the call end in WON / LOST / TIME-OUT, and why>

## Technique log (the seller's moves only)

| Turn | Span | Technique attempted | Worked? |
|------|------|--------------------|---------|

Include every meaningful seller turn. For technique, use exact id from the Atlas library if present, or "no recognizable technique" if there wasn't one. Worked = yes/no based on what the buyer did next.

## Discovery quality

- Discovery-to-pitch ratio: <X% discovery, Y% pitch>
- Best discovery question: "<verbatim>"
- Worst pitchy moment: "<verbatim>"

## Fit

Did each technique suit what the buyer had just said? Did the seller rely on any technique with no direct test found (summary close, Ben Franklin close, etc.)? Cite specifics.

## 3 things to do better next time

1. <specific, actionable>
2. <specific, actionable>
3. <specific, actionable>

## Rewrite the worst moment

> Original: "<verbatim seller line that died>"
> Rewrite: "<your version>"

## Score: <X/100>

Be honest. Most first-attempt practice calls score 40-60. That's normal. The score isn't the point — the rewrites are.
"""


def review(transcript: str) -> str:
    user = f"""# Atlas technique library (reference)

{atlas.catalog_for_scoring()}

# Transcript

{transcript}

# Task

Review the transcript using the system-prompt format.
"""
    return quotes.flag(llm.complete(SYSTEM, user, max_tokens=4096), transcript)
