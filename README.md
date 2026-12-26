# outreach-lab

[![CI](https://github.com/Moranetz/outreach-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Moranetz/outreach-lab/actions/workflows/ci.yml)

For a founder writing their first sales emails. You describe one company and yourself. It drafts five emails, each built on a different persuasion technique. You send them by hand and log what came back.

## What it will not do

- It has no send button.
- The prompts tell the model to leave a `<verify before sending>` gap wherever a fact is missing. Models still slip, so read every line before you send it.
- `data/seller.yaml` has a `never_say` list. The example founder has three clinics on a free pilot, and the emails may not call them customers.

## Run it

```bash
git clone https://github.com/Moranetz/outreach-lab.git
cd outreach-lab
python -m venv .venv && source .venv/bin/activate
pip install -e .
export ANTHROPIC_API_KEY=sk-ant-...

outreach-lab all harbor-physio
```

That writes `brief.md` and `emails.md` to `outputs/harbor-physio/`. Harbor Physio and the founder writing to it are made up. Put yourself in `data/seller.yaml`, then add a real company:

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

`analyze` counts opens, replies and meetings per technique. A few dozen emails will not tell you which technique is better. They will tell you whether anyone answers.

No results are published here. The rows in `dashboard/sample_log.csv` are made up so the dashboard has something to draw.

## Where the numbers come from

`data/techniques.json` lists 39 sales techniques from [closing-evidence-atlas](https://github.com/Moranetz/closing-evidence-atlas). None has an effect size here: the study withdrew them in December 2026. For eight, two searches found no direct test. The Atlas covers persuasion in general, including charity appeals and voter turnout, so read an effect size as a reason to try something in an email.

`outreach-lab techniques` prints the list.

## Tests

```bash
pip install pytest ruff
pytest
```

They check that no withdrawn effect size comes back, that an unknown technique is rejected, and that the sender's limits reach the prompt. The model's writing is not tested.

## License

MIT
