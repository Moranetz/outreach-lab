"""Quotes in a review have to be in the text that was reviewed."""

from outreach_lab import feedback, quotes

CALL = """AE: How do you track change orders today?
BUYER: Spreadsheets. It's painful.
AE: We're a platform that fixes that. Can I show you on Thursday?"""

REVIEW = """## Technique log

| Turn | Span | Technique attempted | Worked? |
|------|------|---------------------|---------|
| 1 | "How do you track change orders today?" | none | yes |
| 2 | "We are the leading platform worldwide" | none | no |

- Best discovery question: "How do you track change orders today?"
- Worst pitchy moment: "We\u2019re a platform ... on Thursday"

## 3 things to do better next time

1. Ask "What did the last late change order cost you?"

> Original: "Let me tell you about our platform"
> Rewrite: "What did the last one cost you?"
"""


def test_only_the_invented_quotes_are_listed():
    note = quotes.flag(REVIEW, CALL).split("## Not your exact words")[1]
    listed = [line[2:] for line in note.splitlines() if line.startswith("- ")]
    assert listed == ["We are the leading platform worldwide", "Let me tell you about our platform"]


def test_a_faithful_review_is_left_alone():
    fine = '- Best discovery question: "how do you track change orders today"'
    assert quotes.flag(fine, CALL) == fine


def test_parts_have_to_be_in_order():
    assert quotes.was_said("track change orders ... Thursday", CALL)
    assert not quotes.was_said("Thursday ... track change orders", CALL)


def test_the_practice_review_is_checked(monkeypatch):
    monkeypatch.setattr(feedback.llm, "complete", lambda *a, **k: REVIEW)
    assert "Not your exact words" in feedback.review(CALL)
