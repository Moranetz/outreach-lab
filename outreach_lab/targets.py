"""Load target-company configs from YAML."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

_TARGETS_DIR = Path(__file__).resolve().parent.parent / "targets"


def load_target(slug: str) -> dict[str, Any]:
    """Load a target's YAML config. Falls back to example.yaml for the demo slug."""
    candidate = _TARGETS_DIR / f"{slug}.yaml"
    if not candidate.exists():
        example = _TARGETS_DIR / "example.yaml"
        if example.exists():
            with example.open() as f:
                cfg = yaml.safe_load(f)
            if cfg.get("slug") == slug:
                return cfg
        raise FileNotFoundError(
            f"No config for slug='{slug}'. Create {candidate} (see targets/example.yaml)."
        )
    with candidate.open() as f:
        return yaml.safe_load(f)


_NEEDED = ("company_name", "buyer_persona", "product_one_liner", "known_alternatives")


def missing_facts(target: dict[str, Any]) -> list[str]:
    """The fields nothing useful can be written without, if they are blank or still a <placeholder>."""
    return [k for k in _NEEDED if not target.get(k) or "<" in str(target[k])]


def ready_to_write(slug: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """The company and the sender. Refuses a blank template, and the made-up sender for a real company."""
    target, seller = load_target(slug), load_seller()
    missing = missing_facts(target)
    if missing:
        raise ValueError(f"Fill in {', '.join(missing)} in targets/{slug}.yaml first.")
    if seller.get("company") == "Clearbay" and slug != "harbor-physio":
        raise ValueError("data/seller.yaml still describes Dana Reyes, who is made up. Put yourself in it first.")
    return target, seller


def load_seller() -> dict[str, Any]:
    """Load the person who is writing."""
    path = Path(__file__).resolve().parent.parent / "data" / "seller.yaml"
    with path.open() as f:
        return yaml.safe_load(f)
