"""One-page brief on a company, to read before writing to it."""

from __future__ import annotations

import yaml

from . import llm
from .targets import ready_to_write

SYSTEM = """You brief a founder on one company they are thinking of selling to.

Use only the config you are given. Mark anything missing as `<verify>`.

Output, in markdown, about 300 words:

# Brief: <Company name>

## In one sentence

## Who decides, and what they answer for

## Why they might need this

## Reasons to skip them

## What to ask on the first call

<five questions about what they do today and what it costs them; none that pitch>
"""


def run(slug: str) -> str:
    facts, sender = ready_to_write(slug)
    seller = yaml.safe_dump(sender, sort_keys=False)
    target = yaml.safe_dump(facts, sort_keys=False)
    user = f"# Who is selling\n\n{seller}\n# The company\n\n{target}\nWrite the brief."
    return llm.complete(SYSTEM, user, model=llm.MODEL_FAST, max_tokens=2048)
