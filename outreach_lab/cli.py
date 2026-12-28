"""CLI entrypoint."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path

import click

from . import atlas, brief, buyers, compose, feedback, llm, score, track

OUTPUTS = Path(__file__).resolve().parent.parent / "outputs"
TARGETS_DIR = Path(__file__).resolve().parent.parent / "targets"


def _write(slug: str, filename: str, content: str) -> Path:
    out_dir = OUTPUTS / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / filename
    if path.exists() and path.read_text() != content:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        older = path.with_name(f"{path.stem}-{stamp}{path.suffix}")
        path.rename(older)
        click.echo(f"Your earlier version is now {older}")
    path.write_text(content)
    return path


def _run(module, slug: str) -> str:
    try:
        return module.run(slug)
    except (FileNotFoundError, ValueError) as e:
        raise click.ClickException(str(e)) from e


@click.group()
@click.version_option()
def cli() -> None:
    """outreach-lab — technique-tagged cold-outreach generator backed by the Closing Evidence Atlas."""


@cli.command("init")
@click.argument("slug")
@click.option("--company", "company_name", required=True, help="Company display name")
@click.option("--url", "company_url", required=True, help="Company homepage URL")
@click.option("--category", default="ai-infra", type=click.Choice(["ai-infra", "dev-tools", "fintech", "sales-tools", "other"]))
def cmd_init(slug: str, company_name: str, company_url: str, category: str) -> None:
    """Scaffold a new target YAML config."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", slug):
        raise click.ClickException("Use a short name with letters, numbers and dashes, such as acme.")
    path = TARGETS_DIR / f"{slug}.yaml"
    if path.exists():
        click.echo(f"Target {path} already exists. Edit it directly, or remove it first.")
        raise SystemExit(1)
    template = f"""slug: {slug}
company_name: {json.dumps(company_name, ensure_ascii=False)}
company_url: {json.dumps(company_url)}
category: {category}
size_band: <verify — e.g. 50-100 people>
buyer_persona: |
  <verify — who signs the contract; what role, decision speed, what they read>
product_one_liner: <verify — one sentence from their landing page>
pricing_summary: <verify — actual pricing tiers from their /pricing page>
known_alternatives: [<verify: what they use today>]
why_them: |
  <fill in: why this company, in one sentence>
ideal_first_contact: |
  <verify — LinkedIn search query to find the right person>
"""
    path.write_text(template)
    click.echo(f"Created {path}")
    click.echo("Next: edit the <verify> placeholders with sourced specifics, then:")
    click.echo(f"  outreach-lab all {slug}")


@cli.command("brief")
@click.argument("slug")
def cmd_brief(slug: str) -> None:
    """One-page company brief."""
    content = _run(brief, slug)
    path = _write(slug, "brief.md", content)
    click.echo(f"Wrote {path}")


@cli.command("compose")
@click.argument("slug")
def cmd_compose(slug: str) -> None:
    """Generate 5 technique-tagged cold emails."""
    content = _run(compose, slug)
    path = _write(slug, "emails.md", content)
    click.echo(f"Wrote {path}")


@cli.command("techniques")
@click.option("--cluster", default=None, help="Filter by cluster (framing, compliance, etc.)")
def cmd_techniques(cluster: str | None) -> None:
    """List every technique in the Atlas catalog and its evidence status."""
    raw = atlas._load_raw()

    def _show(label: str, items: list[dict]) -> None:
        rows = [t for t in items if not cluster or t.get("cluster") == cluster]
        if not rows:
            return
        click.echo(f"\n## {label} ({len(rows)})\n")
        for t in rows:
            click.echo(f"  {t['id']:<28}  {t.get('cluster', '-')}")

    _show("Studied, with writing guidance", raw["techniques"])
    _show("Studied", raw.get("techniques_without_posteriors", []))
    _show("Fragile (<5 studies)", raw.get("fragile_techniques", []))
    _show("Second search: some evidence", raw.get("found_in_second_search", []))
    _show("No direct test found yet",
          raw.get("empirical_deserts", []))


@cli.command("track")
@click.argument("slug")
@click.option("--variant", "variant_id", required=True, help="Variant id you sent (e.g. v3)")
@click.option("--technique", "technique_id", required=True, help="Technique id from the Atlas")
@click.option("--subject", required=True)
@click.option("--recipient", "recipient_role", default="", help="Role of recipient")
@click.option("--channel", default="email", type=click.Choice(["email", "linkedin", "twitter"]))
@click.option("--response", default=None, type=click.Choice(["none", "opened", "replied", "meeting-booked", "bounced"]))
@click.option("--outcome", default=None, type=click.Choice(["pending", "dead", "qualified", "closed-won", "closed-lost"]))
@click.option("--notes", default="")
def cmd_track(slug: str, **kwargs) -> None:
    """Log a send + outcome to outreach_log.csv."""
    from .targets import load_target

    try:
        target = load_target(slug)
        updated = track.append({"slug": slug, "company": target.get("company_name", ""), **kwargs})
    except (FileNotFoundError, ValueError) as e:
        click.echo(str(e), err=True)
        raise SystemExit(1) from e
    click.echo("Updated the email you logged earlier." if updated else "Logged.")


@cli.command("analyze")
@click.option("--plain/--rich", default=False, help="Plain-text output instead of rich table")
def cmd_analyze(plain: bool) -> None:
    """Cohort response rate by technique."""
    click.echo(track.analyze(rich_output=not plain))


@cli.command("all")
@click.argument("slug")
def cmd_all(slug: str) -> None:
    """Run brief + compose in one shot."""
    for name, mod in [
        ("brief", brief),
        ("compose", compose),
    ]:
        click.echo(f"Running {name}...")
        content = _run(mod, slug)
        ext = {
            "brief": "brief.md",
            "compose": "emails.md",
        }[name]
        path = _write(slug, ext, content)
        click.echo(f"  → {path}")
    click.echo(f"\nDone. See outputs/{slug}/")


@cli.command("score")
@click.argument("file", type=click.File("r"))
def cmd_score(file) -> None:
    """Check an email you wrote. Use - to paste it in."""
    text = file.read().strip()
    if not text:
        raise click.ClickException("Nothing to score.")
    click.echo(score.run(text))


@cli.command("call")
@click.argument("buyer")
@click.option("--max-turns", default=15, help="Your turns before time runs out")
def cmd_call(buyer: str, max_turns: int) -> None:
    """Practise a call with a written buyer, or with a company in targets/."""
    from .targets import load_target

    try:
        persona = buyers.load(buyer) if buyer in buyers.list_personas() else buyers.from_target(load_target(buyer))
    except (FileNotFoundError, ValueError) as e:
        raise click.ClickException(f"{e} Written buyers: {', '.join(buyers.list_personas())}") from e

    click.echo(f"You're on a call with {persona['name']}, {persona['role'].rstrip('.')}. This buyer is made up.")
    click.echo("Type your line and press Enter. /end finishes, /quit throws the call away.")
    system, history, lines = buyers.render_system_prompt(persona), [], []
    for _ in range(max_turns):
        line = click.prompt("\nYou", prompt_suffix="\n> ").strip()
        if line == "/quit":
            click.echo("Call thrown away.")
            return
        if line == "/end":
            break
        try:
            reply = llm.complete(system, line, max_tokens=600, history=history)
        except Exception as e:
            click.echo(f"\nThe buyer stopped answering: {e}")
            if lines:
                lines.append(f"**Seller:** {line}\n\n(The call was cut off here.)")
            break
        history += [{"role": "user", "content": line}, {"role": "assistant", "content": reply}]
        lines += [f"**Seller:** {line}", f"**Buyer:** {reply}"]
        click.echo(f"\n{persona['name']}: {reply}")
        if "[CALL ENDED]" in reply:
            break
    if not lines:
        click.echo("Nothing said, nothing saved.")
        return
    transcript = "\n\n".join(lines)
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    click.echo(f"\nSaved {_write(buyer, f'call-{stamp}.md', transcript)}")
    try:
        review = feedback.review(transcript)
    except Exception as e:
        raise click.ClickException(f"The review failed, but the call above is saved. {e}") from e
    path = _write(buyer, f"call-{stamp}-review.md", review)
    click.echo(f"Saved {path}")


if __name__ == "__main__":
    cli()
