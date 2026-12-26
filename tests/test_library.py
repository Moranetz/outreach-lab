"""The shared library, this tool's own list and the copy script have to agree."""
import importlib.util
import json
from pathlib import Path

from outreach_lab import atlas

DATA = Path(__file__).resolve().parent.parent / "data"
LIB = {t["id"]: t for t in json.loads((DATA / "library.json").read_text())["techniques"]}
spec = importlib.util.spec_from_file_location("sync_library", DATA / "sync_library.py")
sync_library = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sync_library)


def test_same_techniques():
    assert set(LIB) == atlas.all_technique_ids()


def test_untested_label_only_where_no_direct_test_was_found():
    no_test = {t["id"] for t in atlas.empirical_deserts()}
    related = {"alternative-choice", "trial-close", "accusation-audit", "reverse-objection"}
    untested = {i for i, t in LIB.items() if t["atlasVerdict"] == "untested-in-database"}
    assert untested == no_test | related


def _row(**change):
    t = {**LIB["fitd"], **change}
    return "{ " + ", ".join(f"{k}: {json.dumps(v)}" for k, v in t.items()) + " },"


def test_copy_script_catches_a_changed_label_and_fixes_it():
    new, changes = sync_library.sync(_row(atlasVerdict="replication-failed"), swift=False)
    assert any(c.startswith("fitd.atlasVerdict") for c in changes)
    assert new == _row()


def test_copy_script_leaves_a_correct_row_alone():
    new, changes = sync_library.sync(_row(), swift=False)
    assert new == _row() and not [c for c in changes if c.startswith("fitd")]


def test_support_always_has_a_source():
    import json
    import pathlib

    lib = json.loads((pathlib.Path(__file__).parents[1] / "data" / "library.json").read_text())["techniques"]
    for t in lib:
        if "support" in t:
            assert t["support"] in ("good", "some", "none") and t["evidence"]
            assert t["evidenceSource"].startswith("https://doi.org/")
