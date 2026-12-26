"""Load the Closing Evidence Atlas technique library.

Surfaces these groups:
  - six studied techniques with writing guidance
  - other techniques with likely studies
  - techniques a second search found studies for, or for a related idea
  - eight techniques with no direct test found yet (stored as 'empirical_deserts')

Output is consumed by compose/tailor/teardown prompts.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

_DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def _load_raw() -> dict[str, Any]:
    with (_DATA_DIR / "techniques.json").open() as f:
        return json.load(f)


def load_techniques() -> list[dict[str, Any]]:
    """Studied techniques that also have writing guidance. No effect sizes: see _meta."""
    return _load_raw()["techniques"]


def techniques_without_posteriors() -> list[dict[str, Any]]:
    """Other techniques with 5 or more likely studies."""
    return _load_raw().get("techniques_without_posteriors", [])


def fragile_techniques() -> list[dict[str, Any]]:
    """Techniques with <5 studies — high uncertainty."""
    return _load_raw().get("fragile_techniques", [])


def second_search() -> list[dict[str, Any]]:
    """Techniques the first search missed. No effect sizes yet."""
    return _load_raw().get("found_in_second_search", [])


def empirical_deserts() -> list[dict[str, Any]]:
    """The eight techniques with no direct test found in two searches."""
    return _load_raw().get("empirical_deserts", [])


def all_technique_ids() -> set[str]:
    raw = _load_raw()
    return (
        {t["id"] for t in raw["techniques"]}
        | {t["id"] for t in raw.get("techniques_without_posteriors", [])}
        | {t["id"] for t in raw.get("fragile_techniques", [])}
        | {t["id"] for t in raw.get("found_in_second_search", [])}
        | {t["id"] for t in raw.get("empirical_deserts", [])}
    )


def technique_summary() -> str:
    """Compact technique cheat-sheet for prompt injection.

    Carries guidance only. The Atlas withdrew its effect sizes in December 2026.
    """
    return "\n".join(
        f"- {t['name']} (id={t['id']}, cluster={t['cluster']}): {t['definition']} "
        f"USE WHEN: {t['when_to_use']} AVOID WHEN: {t['when_to_avoid']}"
        + (f" EVIDENCE: {t['evidence_note']}" if t.get("evidence_note") else "")
        for t in load_techniques()
    )


def get_technique(technique_id: str) -> dict[str, Any]:
    """Look up a single technique by id. Searches all populations."""
    for population in (
        load_techniques(),
        techniques_without_posteriors(),
        fragile_techniques(),
        second_search(),
        empirical_deserts(),
    ):
        for t in population:
            if t["id"] == technique_id:
                return t
    raise KeyError(f"Unknown technique id: {technique_id}")


def catalog_for_scoring() -> str:
    """Every technique, grouped by how much research the Atlas found."""
    raw = _load_raw()
    lines = ["## Studied, with writing guidance:"]
    lines += [f"- {t['name']} (id={t['id']}): {t['definition']}" for t in raw["techniques"]]
    for title, key in (
        ("Studied", "techniques_without_posteriors"),
        ("Fewer than 5 likely studies", "fragile_techniques"),
        ("Second search: some evidence", "found_in_second_search"),
        ("No direct test found yet", "empirical_deserts"),
    ):
        lines.append(f"\n## {title}:")
        lines += [f"- {t['name']} (id={t['id']})" for t in raw.get(key, [])]
    return "\n".join(lines)
