"""Generate 5 technique-tagged cold emails from a founder to one company."""

from __future__ import annotations

import yaml

from . import atlas, llm
from .targets import ready_to_write

SYSTEM = """You write cold emails for a founder who is selling their own product to one company.

You are given a library of named persuasion techniques from the Closing Evidence Atlas.

# Hard rules

1. Never invent a specific: no amounts, dates, customer names, headcounts, launches, prices or quotes. If one is needed and missing from the input, write a placeholder such as `<verify before sending>`.
2. Say nothing about the target company that is not in its config.
3. Everything said about the sender must come from their `true_facts`. Obey `never_say`. Never make a pilot sound like a paying customer.

# Each of the 5 emails

- Uses a technique from the library whose "when to avoid" note does not describe a first cold email to this buyer. Repeat a suitable technique instead of using one that doesn't fit, and make the emails differ in their opening and their ask. Never say or imply that a technique is proven to work, and never give an effect size.
- Opens with something from the target config. If there is nothing usable, open plainly.
- Is 60 to 110 words, with a subject line under 50 characters.
- Ends with one ask.
- Reads like a founder typed it. No jargon and no filler praise.

# Output, in markdown

## Variant N: <technique_id>

**Why this one:** <one sentence on why it suits this buyer>
**Subject:** <subject line>

<body>

**Ask:** <the ask in one sentence>
"""


def render_user_prompt(target: dict, seller: dict) -> str:
    return f"""# Who is writing

{yaml.safe_dump(seller, sort_keys=False)}
# Who they are writing to

{yaml.safe_dump(target, sort_keys=False)}
# Technique library

{atlas.technique_summary()}

No effect sizes are available for any of these. Write the 5 emails.
"""


def run(slug: str) -> str:
    user = render_user_prompt(*ready_to_write(slug))
    return llm.complete(SYSTEM, user, model=llm.MODEL_FAST, max_tokens=4096)
