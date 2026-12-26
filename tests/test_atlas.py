"""Tests for the atlas module."""

from __future__ import annotations

import json

import pytest

from outreach_lab import atlas


def test_load_techniques_returns_list():
    techs = atlas.load_techniques()
    assert isinstance(techs, list)
    assert len(techs) >= 1


def test_no_withdrawn_effect_size_comes_back():
    """The Atlas withdrew its pooled effects in December 2026 (Deviation 011)."""
    shown = atlas.technique_summary() + atlas.catalog_for_scoring() + json.dumps(atlas._load_raw())
    for old in ("atlas_posterior", "d_mu", "0.354", "0.327", "0.484", "0.435", "0.682", "0.59", "P(d>0)"):
        assert old not in shown, old


def test_full_catalog_covers_39_techniques():
    """Atlas catalogs 39 named techniques. The combined groups should cover all of them."""
    ids = atlas.all_technique_ids()
    assert len(ids) >= 39, f"Expected ≥39 catalog techniques, got {len(ids)}"


def test_empirical_deserts_present():
    """Eight techniques with no direct test found in two searches."""
    deserts = atlas.empirical_deserts()
    assert len(deserts) == 8, f"Expected 8 empirical-desert techniques, got {len(deserts)}"
    desert_ids = {d["id"] for d in deserts}
    for tid in ("ben-franklin", "summary-close", "sharp-angle"):
        assert tid in desert_ids, f"{tid} should be in empirical_deserts"


def test_second_search_techniques_are_not_called_untested():
    found = {t["id"] for t in atlas.second_search()}
    assert {"mirroring", "bracketing", "puppy-dog"} <= found
    assert not found & {t["id"] for t in atlas.empirical_deserts()}


def test_technique_summary_has_guidance():
    summary = atlas.technique_summary()
    assert "gain-framing" in summary
    assert "USE WHEN" in summary


def test_get_technique_searches_all_populations():
    assert atlas.get_technique("gain-framing")["name"] == "Gain framing"
    # from empirical deserts
    assert atlas.get_technique("assumptive")["name"] == "Assumptive close"
    with pytest.raises(KeyError):
        atlas.get_technique("not-a-real-technique")


def test_prompt_says_neither_framing_wins():
    lines = [x for x in atlas.technique_summary().splitlines() if "-framing, " in x]
    assert len(lines) == 2 and all("tiny difference or none" in x for x in lines)
