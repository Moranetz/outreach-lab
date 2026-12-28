"""Tests for the track module."""

from __future__ import annotations

import csv
from pathlib import Path

import pytest

from outreach_lab import track


def test_validate_known_technique_passes():
    track.validate_technique("gain-framing")
    track.validate_technique("assumptive")


def test_validate_unknown_technique_rejects():
    with pytest.raises(ValueError) as exc:
        track.validate_technique("not-a-real-technique")
    assert "Unknown technique id" in str(exc.value)


def test_append_validates_technique(monkeypatch, tmp_path):
    log = tmp_path / "log.csv"
    monkeypatch.setattr(track, "LOG_PATH", log)
    with pytest.raises(ValueError):
        track.append({"technique_id": "fake-id", "slug": "x", "subject": "test"})


def test_append_writes_row(monkeypatch, tmp_path):
    log = tmp_path / "log.csv"
    monkeypatch.setattr(track, "LOG_PATH", log)
    track.append({
        "technique_id": "gain-framing",
        "slug": "harbor-physio",
        "company": "Harbor Physio",
        "variant_id": "v1",
        "subject": "test",
        "response": "opened",
    })
    rows = list(csv.DictReader(log.open()))
    assert len(rows) == 1
    assert rows[0]["technique_id"] == "gain-framing"
    assert rows[0]["response"] == "opened"
    assert rows[0]["sent_date"]  # auto-filled


def test_analyze_empty_log(monkeypatch, tmp_path):
    log = tmp_path / "nope.csv"
    monkeypatch.setattr(track, "LOG_PATH", log)
    out = track.analyze()
    assert "No log yet" in out


def test_analyze_aggregates_by_technique(monkeypatch, tmp_path):
    log = tmp_path / "log.csv"
    monkeypatch.setattr(track, "LOG_PATH", log)
    for n, response in enumerate(("opened", "replied", "none", "meeting-booked")):
        track.append({
            "technique_id": "gain-framing",
            "slug": f"x{n}", "subject": "s", "variant_id": "v1",
            "response": response,
        })
    out = track.analyze(rich_output=False)
    assert "gain-framing" in out
    assert "Total sends: 4" in out


def test_a_reply_updates_the_email_it_answers(monkeypatch, tmp_path):
    log = tmp_path / "log.csv"
    monkeypatch.setattr(track, "LOG_PATH", log)
    sent = {"slug": "x", "technique_id": "gain-framing", "variant_id": "v1", "subject": "Hi", "notes": "Tuesday"}
    assert track.append({**sent, "response": "none", "sent_date": "2026-01-05"}) is False
    assert track.append({**sent, "recipient_role": "Owner", "response": "none"}) is False
    assert track.append({**sent, "notes": "", "response": "replied"}) is True
    rows = list(csv.DictReader(log.open()))
    assert [r["response"] for r in rows] == ["replied", "none"]
    assert (rows[0]["sent_date"], rows[0]["notes"]) == ("2026-01-05", "Tuesday")
    assert "can easily be luck" in track.analyze(rich_output=False)


def test_a_later_outcome_keeps_the_meeting_already_logged(tmp_path, monkeypatch):
    monkeypatch.setattr(track, "LOG_PATH", tmp_path / "log.csv")
    email = {"slug": "acme", "variant_id": "v1", "subject": "Hi", "channel": "email"}
    track.append({**email, "response": "meeting-booked", "outcome": None})
    assert track.append({**email, "response": None, "outcome": "closed-won"})
    with (tmp_path / "log.csv").open(newline="") as f:
        (row,) = csv.DictReader(f)
    assert (row["response"], row["outcome"]) == ("meeting-booked", "closed-won")


def test_a_new_line_starts_as_none_and_pending(tmp_path, monkeypatch):
    monkeypatch.setattr(track, "LOG_PATH", tmp_path / "log.csv")
    track.append({"slug": "acme", "variant_id": "v1", "response": None, "outcome": None})
    with (tmp_path / "log.csv").open(newline="") as f:
        (row,) = csv.DictReader(f)
    assert (row["response"], row["outcome"]) == ("none", "pending")
