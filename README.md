# outreach-lab

[![CI](https://github.com/Moranetz/outreach-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Moranetz/outreach-lab/actions/workflows/ci.yml)

The riskiest sentence in a cold email is the one that's nearly true.

Dana, the made-up founder in the example, has three clinics using her software in a free pilot. "We work with three clinics" would be easy to write. So would "our customers". The settings include a list of things the emails may never say, and customer names are on it.

You describe one company and yourself, and it drafts five emails, each built on a persuasion technique its own notes don't warn against in a first email. Where a fact is missing, the AI is told to leave a visible gap for you to check. It can still slip, so there's no send button. You read each email and send it by hand.

You can also practise the call with an invented buyer at that company, who knows only what you wrote down. That tends to show how little it was.

Then you log what came back. A few dozen emails can't tell you which technique is better. They can tell you whether anybody answers, and for a first attempt that's the question.

## What it will not do

- The prompts tell the model to leave a `<verify before sending>` gap wherever a fact is missing. Models still slip, so read every line before you send it.
- `data/seller.yaml` has a `never_say` list.

## Run it

```bash
git clone https://github.com/Moranetz/outreach-lab.git
cd outreach-lab
python -m venv .venv && source .venv/bin/activate
pip install -e .
export ANTHROPIC_API_KEY=sk-ant-...

outreach-lab all harbor-physio
```

That writes `brief.md` and `emails.md` to `outputs/harbor-physio/`. Harbor Physio and the founder writing to it are made up. Put yourself in `data/seller.yaml`, then add a real company and fill in its file. Nothing is written for a real company while the file is blank or the sender is still made up:

```bash
outreach-lab init acme --company "Acme" --url https://acme.example --category other
```

## Check an email you wrote

```bash
outreach-lab score my_email.txt
```

It names the techniques in your email, says how much research there is on each, and rewrites the weakest sentence.

## Practise the call

```bash
outreach-lab call harbor-physio
```

You type, and a made-up buyer at that company answers. It only knows what you wrote in the target file, and it won't start until you've filled in who the buyer is and what they use today. Three written buyers work without a target file: `seed-founder`, `series-a-cto` and `series-b-cfo`. You get the transcript and a review. A good score here doesn't mean a real buyer would say yes.

## Log what happened

```bash
outreach-lab track acme --variant v1 --technique gain-framing \
  --subject "Your Tuesday cancellations" --recipient "Operations manager" --response replied
outreach-lab analyze
```

Run the same `track` command again when a reply comes in, with the new `--response`. It updates that email instead of adding a second one. Writing to two people in the same role? Give each a different `--recipient`.

`analyze` counts opens, replies and meetings per technique. To see how many emails you would need before a difference means anything, use the calculator in [sales-instrument](https://github.com/Moranetz/sales-instrument).

No results are published here. The rows in `dashboard/sample_log.csv` are made up so the dashboard has something to draw.

## Where the numbers come from

`data/techniques.json` lists 39 sales techniques from [closing-evidence-atlas](https://github.com/Moranetz/closing-evidence-atlas). None has an effect size here: the study withdrew them in December 2026. For eight, two searches found no direct test. The Atlas covers persuasion in general, including charity appeals and voter turnout, so treat a technique as something to try.

`outreach-lab techniques` prints the list.

## Tests

```bash
pip install pytest ruff
pytest
```

They check that no withdrawn effect size comes back, that an unknown technique is rejected, and that the sender's limits reach the prompt. The model's writing is not tested.

## License

MIT
