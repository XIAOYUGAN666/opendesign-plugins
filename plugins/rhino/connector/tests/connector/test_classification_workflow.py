"""Run the portable reconciliation example on a mixed, interrupted batch."""

from pathlib import Path
import re

import pytest


def _reconcile(*args):
    skill = Path(__file__).resolve().parents[3] / "skills" / "parametric-modeling"
    entry = (skill / "SKILL.md").read_text(encoding="utf-8")
    paths = re.findall(r"\]\((references/[^)]+\.md)\)", entry)
    examples = [
        code
        for path in paths
        for code in re.findall(
            r"~~~python\n(.+?)\n~~~", (skill / path).read_text(encoding="utf-8"), re.S
        )
        if "def reconcile(" in code
    ]
    assert examples, (
        "No executable classification readback example reachable from the installed entry"
    )
    scope = {}
    exec(examples[0], scope)
    return scope["reconcile"](*args)


def test_readback_keeps_ambiguous_objects_and_retries_only_unchanged_confirmed_members():
    base = {"path": "Original", "appearance": "oak", "geometry": "unchanged"}
    before = {"a": base, "b": base, "ambiguous": base}
    leaf = "02_Envelope::Window::ExteriorWindow::Fixed"
    planned = {key: {**base, "path": leaf, "name": key} for key in ("a", "b")}
    actual = {**before, "a": planned["a"]}
    assert _reconcile(before, planned, actual) == {
        "verified": ["a"],
        "pending": ["b"],
        "protected": ["ambiguous"],
        "conflicts": [],
    }
    actual["b"] = {**planned["b"], "appearance": "grey"}
    actual["ambiguous"] = {**base, "path": leaf}
    assert _reconcile(before, planned, actual)["conflicts"] == ["ambiguous", "b"]


def test_readback_rejects_missing_unexpected_and_out_of_scope_ids():
    state = {"path": "original"}
    report = _reconcile({"a": state}, {}, {"extra": state})
    assert report["conflicts"] == ["a", "extra"]
    with pytest.raises(ValueError):
        _reconcile({"a": state}, {"extra": state}, {"a": state})
