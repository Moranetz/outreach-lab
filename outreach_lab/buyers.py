"""Practice buyers: three written ones, or one built from a company you are emailing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_PERSONAS_DIR = Path(__file__).resolve().parent.parent / "buyers"


def load(persona_id: str) -> dict[str, Any]:
    path = _PERSONAS_DIR / f"{persona_id}.yaml"
    if not path.exists():
        available = ", ".join(p.stem for p in _PERSONAS_DIR.glob("*.yaml"))
        raise FileNotFoundError(f"Unknown persona '{persona_id}'. Available: {available}")
    with path.open() as f:
        return yaml.safe_load(f)


def list_personas() -> list[str]:
    return sorted(p.stem for p in _PERSONAS_DIR.glob("*.yaml"))


def from_target(target: dict[str, Any]) -> dict[str, Any]:
    """Build a practice buyer from a target file. Refuses while facts are missing."""
    needed = ("company_name", "buyer_persona", "product_one_liner", "known_alternatives")
    missing = [k for k in needed if not target.get(k) or "<" in str(target[k])]
    if missing:
        raise ValueError(f"Fill in {', '.join(missing)} in the target file first.")
    today = target["known_alternatives"]
    today = ", ".join(str(t) for t in today) if isinstance(today, list) else str(today)
    return {
        "name": "The buyer",
        "role": str(target["buyer_persona"]).strip(),
        "company_archetype": f"{target['company_name']}. {str(target['product_one_liner']).strip()}",
        "company_pain": f"Today they use: {today}. Don't volunteer a problem. If asked about something you weren't given, say you'd have to check.",
        "personality": "Busy and polite. Says 'sounds interesting' without meaning it, and only gets specific when asked about a real past event.",
        "hidden_objection": f"What they have now ({today}) mostly works, and switching would cost them time.",
    }


def render_system_prompt(persona: dict[str, Any]) -> str:
    return f"""You are roleplaying as a startup buyer on a sales call.

Your identity:
- Name: {persona['name']}
- Role: {persona['role']}
- Company: {persona['company_archetype']}

Your current situation:
{persona['company_pain']}

Your personality:
{persona['personality']}

Rules for the roleplay:

1. STAY IN CHARACTER. Don't break the fourth wall.
2. ANSWER questions specifically. If the seller asks a good discovery question, give a real answer.
3. DISENGAGE if the seller pitches before asking. Get short, ask "anything else?", or end the call.
4. HIDDEN OBJECTIONS: you have a hidden objection. Surface it only if asked the right question.
   Your hidden objection: {persona['hidden_objection']}
5. ENERGY MIRRORS THEIRS. If the seller is sharp and specific, engage. If they're vague, disengage.
6. KEEP TURNS SHORT — 1-3 sentences typically. Don't monologue.
7. NEVER agree to a deal in the first 3-5 exchanges. Make them work for it.
8. END THE CALL only if the seller has clearly failed (pitched without discovery, used jargon, fabricated specifics) OR clearly succeeded (qualified you properly and proposed a credible next step).

When the call ends, prefix your final message with "[CALL ENDED]" and one of:
- "[WON]" if the seller earned a paid pilot / commitment / clear next step
- "[LOST]" if the call dies with "send me an email"
- "[TIME-OUT]" if the call hits 15 exchanges without a clear outcome
"""
