"""Scoring and practice calls, with a stand-in for the model."""

from __future__ import annotations

import pytest
from click.testing import CliRunner

from outreach_lab import atlas, buyers, cli, llm
from outreach_lab.targets import load_target


@pytest.fixture
def model(monkeypatch, tmp_path):
    calls = []

    def fake(system, user, *, model="", max_tokens=0, history=None):
        calls.append({"system": system, "user": user, "history": list(history or [])})
        return f"reply {len(calls)}"

    monkeypatch.setattr(llm, "complete", fake)
    monkeypatch.setattr(cli, "OUTPUTS", tmp_path)
    return calls


def run(*args, text=None):
    return CliRunner().invoke(cli.cli, list(args), input=text)


def test_catalog_lists_all_39_once():
    text = atlas.catalog_for_scoring()
    assert all(text.count(f"(id={i})") == 1 for i in atlas.all_technique_ids())
    assert text.index("No direct test found yet") < text.index("(id=summary-close)")
    assert text.index("(id=assumptive)") < text.index("No direct test found yet")


def test_buyer_comes_from_the_company_you_are_emailing(model, tmp_path):
    out = run("call", "harbor-physio", text="How do you fill cancellations?\nWhen did it last fail?\n/end\n")
    assert out.exit_code == 0, out.output
    assert "Harbor Physio" in model[0]["system"]
    assert "phone waitlist" in model[0]["system"]
    assert [m["content"] for m in model[1]["history"]] == ["How do you fill cancellations?", "reply 1"]
    review = model[-1]["user"]
    assert "**Seller:** When did it last fail?" in review and "**Buyer:** reply 2" in review
    assert len(list((tmp_path / "harbor-physio").glob("call-*.md"))) == 2


def test_quit_saves_nothing(model, tmp_path):
    assert run("call", "seed-founder", text="hello\n/quit\n").exit_code == 0
    assert not list(tmp_path.rglob("*.md"))


def test_missing_facts_are_refused_not_invented():
    target = dict(load_target("harbor-physio"), known_alternatives=["<verify: what they use today>"])
    with pytest.raises(ValueError, match="known_alternatives"):
        buyers.from_target(target)


def test_unknown_buyer_is_explained(model):
    out = run("call", "nobody")
    assert out.exit_code == 1 and "seed-founder" in out.output and not model


def test_score_reads_pasted_text(model):
    assert run("score", "-", text="Tuesday or Thursday?").exit_code == 0
    assert "Tuesday or Thursday?" in model[0]["user"]
    assert run("score", "-", text="  ").exit_code == 1


def test_all_written_buyers_load():
    for b in buyers.list_personas():
        assert "hidden objection" in buyers.render_system_prompt(buyers.load(b))


def test_a_call_that_breaks_off_is_kept(model, monkeypatch, tmp_path):
    real = llm.complete

    def flaky(system, user, **kw):
        if user == "second":
            raise RuntimeError("overloaded")
        return real(system, user, **kw)

    monkeypatch.setattr(llm, "complete", flaky)
    result = run("call", buyers.list_personas()[0], text="first\nsecond\n")
    assert "stopped answering" in result.output
    (saved,) = [p for p in tmp_path.rglob("call-*.md") if "review" not in p.name]
    assert "first" in saved.read_text() and "second" in saved.read_text()


def test_drafting_again_keeps_the_file_you_edited(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "OUTPUTS", tmp_path)
    cli._write("acme", "emails.md", "draft one, edited by me")
    cli._write("acme", "emails.md", "draft two")
    kept = sorted(p.read_text() for p in (tmp_path / "acme").iterdir())
    assert kept == ["draft one, edited by me", "draft two"]
