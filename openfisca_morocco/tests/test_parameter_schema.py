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
UNITS = Path(__file__).parents[1] / "units.yaml"
ISO_DATE = re.compile(r"\A\d{4}-\d{2}-\d{2}\Z")


def _parameter_units(node):
    """Yield every unit declared on a parameter, scale or metadata node."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("unit", "threshold_unit", "rate_unit") and isinstance(
                value, str
            ):
                yield value
            yield from _parameter_units(value)
    elif isinstance(node, list):
        for item in node:
            yield from _parameter_units(item)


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
    if isinstance(reference, dict) and not (
        "title" in reference or "href" in reference
    ):
        # Date-keyed form: {<date>: [entries]}.
        items = []
        for instant, dated in reference.items():
            assert ISO_DATE.match(str(instant)), instant
            dated = dated if isinstance(dated, list) else [dated]
            assert dated, f"an empty reference list at {instant} is not a citation"
            items.extend(dated)
    else:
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
                assert parameter.get("threshold_unit") or metadata.get(
                    "threshold_unit"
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


def test_units_file_matches_parameter_units():
    entries = yaml.safe_load(UNITS.read_text(encoding="utf-8"))
    names = [entry["name"] for entry in entries]
    assert len(names) == len(set(names))
    for entry in entries:
        assert entry.get("label"), entry.get("name")

    used = set()
    for path in PARAMETERS.rglob("*.yaml"):
        if path.name == "index.yaml":
            continue
        document = yaml.safe_load(path.read_text(encoding="utf-8"))
        used.update(_parameter_units(document))

    assert used == set(names), (
        f"missing from units.yaml: {sorted(used - set(names))}; "
        f"declared but unused: {sorted(set(names) - used)}"
    )


def test_every_parameter_directory_has_an_index_description():
    directories = sorted(path for path in PARAMETERS.rglob("*") if path.is_dir())
    assert directories
    for directory in directories:
        index = directory / "index.yaml"
        assert index.exists(), f"missing {index.relative_to(PARAMETERS)}"
        content = yaml.safe_load(index.read_text(encoding="utf-8"))
        assert isinstance(content, dict), index
        assert str(content.get("description", "")).strip(), index
