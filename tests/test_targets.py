"""Tests for the targets module."""

from __future__ import annotations

import pytest

from outreach_lab import compose, targets


def test_load_example_target():
    cfg = targets.load_target("harbor-physio")
    assert cfg["slug"] == "harbor-physio"
    assert cfg["company_name"] == "Harbor Physio"
    assert "buyer_persona" in cfg


def test_load_unknown_target_raises():
    with pytest.raises(FileNotFoundError):
        targets.load_target("definitely-not-a-real-slug")


def test_example_seller_is_complete():
    seller = targets.load_seller()
    assert seller["true_facts"]
    assert seller["never_say"]


def test_prompt_carries_the_senders_limits():
    prompt = compose.render_user_prompt(targets.load_target("harbor-physio"), targets.load_seller())
    assert "None has paid yet" in prompt
    assert "Harbor Physio" in prompt
