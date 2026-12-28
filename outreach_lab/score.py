"""Score a piece of sales text against the Atlas."""

from __future__ import annotations

from . import atlas, llm, quotes

SYSTEM = """You are a senior persuasion researcher scoring a piece of sales text against the Closing Evidence Atlas.

Your task:
1. Identify every named persuasion technique that appears in the input text.
2. For each technique, extract the EXACT verbatim span that instantiates it.
3. For each technique, say which research group it is listed under. No effect sizes are available, so never give one.
4. Rate the text on three dimensions, 1-5:
   - **Specificity**: are the claims concrete (real numbers, real specifics) or vague?
   - **Proof**: does the text back its own claims with something the reader can check?
   - **Buyer-respect**: does it respect the reader's time, or is it pitchy / generic?

# Rules

- Be honest. If a sentence uses no recognizable technique, say so explicitly.
- Don't over-tag. A single sentence rarely uses more than one technique cleanly.
- For each tag, INCLUDE the verbatim span — quote it from the input.
- Penalize fabricated specifics. If a number or claim looks made up (no plausible source), flag it as "specificity penalty: appears fabricated."
- When the text uses a technique from "No direct test found yet", flag it: "no direct test found yet for technique X. That does not mean it fails."

# Output format — strict markdown

# Score — <one-line summary>

## Tagged techniques

| # | Technique | Span (verbatim) | Research | Notes |
|---|-----------|-----------------|-----------|-------|
| 1 | <name> | "<verbatim quote>" | <research group it is listed under> | <observation> |

## Dimensional scores

- **Specificity** (1-5): <score> — <justification>
- **Proof** (1-5): <score> — <justification>
- **Buyer-respect** (1-5): <score> — <justification>

## What to keep

<2-3 bullets — what's working>

## What to fix

<2-3 bullets — concrete suggestions>

## Suggested re-write of the weakest sentence

> Original: "<verbatim weak sentence>"
> Re-write: "<your improved version>"
"""


def run(text: str) -> str:
    user = f"""# Technique library (Closing Evidence Atlas)

{atlas.catalog_for_scoring()}

# Text to score

{text}

# Task

Score the text above. Use the exact format from the system prompt.
"""
    return quotes.flag(llm.complete(SYSTEM, user, max_tokens=4096), text)
