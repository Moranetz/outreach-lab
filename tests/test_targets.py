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


FACTS = {"company_name": "Acme: Health", "buyer_persona": "Owner", "product_one_liner": "Clinics", "known_alternatives": ["paper"]}


def test_nothing_is_written_from_a_blank_template(monkeypatch):
    monkeypatch.setattr(targets, "load_target", lambda slug: {**FACTS, "buyer_persona": "<verify>"})
    with pytest.raises(ValueError, match="buyer_persona"):
        targets.ready_to_write("acme")


def test_the_made_up_sender_never_writes_to_a_real_company(monkeypatch):
    monkeypatch.setattr(targets, "load_target", lambda slug: FACTS)
    with pytest.raises(ValueError, match="made up"):
        targets.ready_to_write("acme")
    monkeypatch.setattr(targets, "load_seller", lambda: {"name": "Me", "company": "Mine"})
    assert targets.ready_to_write("acme")[0] is FACTS


def test_the_example_is_ready_to_write():
    assert targets.ready_to_write("harbor-physio")[1]["company"] == "Clearbay"
