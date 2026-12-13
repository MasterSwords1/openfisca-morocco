"""Shape of every parameter file, independent of where its links point.

`test_parameter_references.py` owns the link policy (allowed hosts, corpus
ban, ordering). This module owns the structure OpenFisca and the Explorer rely
on: a description, a unit, dated values or brackets, and well-formed
references.
"""

import re
from datetime import date
from pathlib import Path
from urllib.parse import urlparse

import yaml

PARAMETERS = Path(__file__).parents[1] / "parameters"
ISO_DATE = re.compile(r"\A\d{4}-\d{2}-\d{2}\Z")


def _parameters(node, path=()):
    """Yield (path, leaf) for every parameter that holds values or brackets."""
    if not isinstance(node, dict):
        return
    if "values" in node or "brackets" in node:
        yield path, node
        return
    for key, child in node.items():
        yield from _parameters(child, (*path, str(key)))


def _assert_dates(mapping, where):
    assert isinstance(mapping, dict), where
    for key in mapping:
        if isinstance(key, date):
            continue
        assert isinstance(key, str) and ISO_DATE.match(key), (where, key)


def _references(node):
    metadata = node.get("metadata") or {}
    reference = metadata.get("reference")
    if reference is None:
        return []
    items = reference if isinstance(reference, list) else [reference]
    assert items, "an empty reference list is not a citation"
    for item in items:
        assert isinstance(item, dict), item
        assert item.get("title"), item
        href = item.get("href")
        assert isinstance(href, str) and href, item
        parsed = urlparse(href)
        assert parsed.scheme == "https" and parsed.hostname, href
    return items


def test_every_parameter_is_well_formed():
    checked = 0
    for path in PARAMETERS.rglob("*.yaml"):
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        for location, parameter in _parameters(document):
            where = f"{path.name}:{'.'.join(location)}"
            assert parameter.get("description"), where

            metadata = parameter.get("metadata") or {}
            if "values" in parameter:
                assert parameter.get("unit"), where
                _assert_dates(parameter["values"], where)
                for start, value in parameter["values"].items():
                    assert isinstance(value, dict) and "value" in value, (
                        where,
                        start,
                    )
            else:
                brackets = parameter["brackets"]
                assert isinstance(brackets, list) and brackets, where
                assert (
                    parameter.get("threshold_unit") or metadata.get("threshold_unit")
                ), where
                assert parameter.get("rate_unit") or metadata.get("rate_unit"), where
                for bracket in brackets:
                    assert isinstance(bracket, dict), where
                    assert "threshold" in bracket, where
                    assert "rate" in bracket or "amount" in bracket, where
                    for key in ("threshold", "rate", "amount"):
                        if key in bracket:
                            _assert_dates(bracket[key], f"{where}:{key}")

            _references(parameter)
            checked += 1

    assert checked > 0
