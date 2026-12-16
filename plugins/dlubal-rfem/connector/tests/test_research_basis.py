import json
from pathlib import Path


def select_basis(records, **scope):
    return [
        row
        for row in records
        if row["approved"]
        and not row["expired"]
        and all(row[k] == v for k, v in scope.items())
    ]


def test_basis_scope():
    record = {
        "region": "fixture",
        "edition": "1",
        "system": "frame",
        "topic": "test",
        "approved": True,
        "expired": False,
    }
    assert select_basis(
        [record, dict(record, expired=True), dict(record, approved=False)],
        region="fixture",
    ) == [record]
    assert not select_basis([record], region="elsewhere")
    text = (
        Path(__file__).resolve().parents[2]
        / "skills/structural-analysis/references/research-basis.md"
    ).read_text("utf8")
    for row in json.loads(text.split("```json")[1].split("```")[0]):
        assert all(
            row.get(k)
            for k in (
                "id",
                "source",
                "unit",
                "domain",
                "reviewer",
                "rights",
                "example",
                "rejection",
                "edition",
                "region",
                "system",
                "topic",
            )
        )
        assert row["approved"] and not row["expired"]
