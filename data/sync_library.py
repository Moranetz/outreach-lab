"""One technique library, copied into every sales tool that needs it.

  python3 data/sync_library.py --check PATH...   list what differs, exit 1 if anything does
  python3 data/sync_library.py PATH...           update those files from library.json

PATH is a techniques.ts, an evidence.ts or Techniques.swift. evidence.ts is written whole. Web tools take every shared field. The iPhone app
takes only the research label and the source, because its own warnings are more detailed.
"""
import json, pathlib, re, sys

LIB = {t["id"]: t for t in json.loads(pathlib.Path(__file__).with_name("library.json").read_text())["techniques"]}
SWIFT = {"well-studied": "wellStudied", "partially-studied": "partiallyStudied", "untested-in-database": "untested",
         "replication-failed": "replicationFailed", "low": "low", "low-medium": "lowMedium", "medium": "medium",
         "medium-high": "mediumHigh", "high": "high"}
FIELDS = ("name", "mechanism", "atlasVerdict", "folkloreRisk", "canonicalSource", "primaryFailureMode", "contraindication")
APP_FIELDS = ("atlasVerdict", "canonicalSource")


def evidence_ts():
    """How well each technique is supported. The study label only says how many papers there are."""
    rows = {i: {"support": t["support"], "text": t["evidence"], "source": t["evidenceSource"]} for i, t in LIB.items() if "support" in t}
    return ("// Written by outreach-lab/data/sync_library.py. Edit library.json there instead.\n"
            "export type Support = \"good\" | \"some\" | \"none\";\n"
            "export const EVIDENCE: Record<string, { support: Support; text: string; source: string }> = "
            + json.dumps(rows, indent=2, ensure_ascii=False) + ";\n")


def sync(text, swift):
    changes, seen = [], set()
    def line(m):
        row = m[0]
        tid = re.search(r'\bid:\s*"([^"]+)"', row)[1]
        if tid not in LIB:
            if not swift: changes.append(f"{tid}: not in the library")
            return row  # the app has two lessons of its own
        seen.add(tid)
        for f in APP_FIELDS if swift else FIELDS:
            enum = swift and f in ("atlasVerdict", "folkloreRisk")
            pat = rf"(\b{f}:\s*)(\.\w+)" if enum else rf'(\b{f}:\s*)("(?:[^"\\]|\\.)*")'
            want = "." + SWIFT[LIB[tid][f]] if enum else json.dumps(LIB[tid][f], ensure_ascii=False)
            got = re.search(pat, row)
            if not got:
                changes.append(f"{tid}.{f}: missing"); continue
            if got[2] != want:
                changes.append(f"{tid}.{f}: {got[2][:70]} -> {want[:70]}")
                row = row[:got.start(2)] + want + row[got.end(2):]
        return row
    out = re.sub(r"^.*atlasVerdict:\s*[\".].*$", line, text, flags=re.M)
    changes += [f"{t}: in the library, not in this file" for t in LIB if t not in seen]
    return out, changes


if __name__ == "__main__":
    check = "--check" in sys.argv
    bad = False
    for p in [a for a in sys.argv[1:] if a != "--check"]:
        path = pathlib.Path(p)
        old = path.read_text() if path.exists() else ""
        if path.name == "evidence.ts":
            new = evidence_ts(); changes = [] if new == old else ["evidence is out of date"]
        else:
            new, changes = sync(old, path.suffix == ".swift")
        bad |= bool(changes)
        print(f"{p}: {len(changes)} difference(s)"); print("".join(f"  {c}\n" for c in changes), end="")
        if not check: path.write_text(new)
    sys.exit(check and bad)
