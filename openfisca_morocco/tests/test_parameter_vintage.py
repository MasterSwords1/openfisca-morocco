"""Every parameter file is dated against the latest finance law.

``openfisca_morocco/data/parameter_vintage.json`` records, for each parameter
file, the date it was last checked against its sources, and the effective date
of the latest finance law the package models. A file checked before that date
may miss an amendment, so it is reported as stale.

The procedure to refresh a file is in ``docs/guides/annual-update.md``.
"""

import json
from datetime import date
from pathlib import Path

MANIFEST = Path(__file__).parents[1] / "data" / "parameter_vintage.json"
PARAMETERS = Path(__file__).parents[1] / "parameters"


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def stale_files(manifest=None):
    if manifest is None:
        manifest = load_manifest()
    latest = date.fromisoformat(manifest["latest_finance_law"])
    return sorted(
        name
        for name, verified in manifest["verified"].items()
        if date.fromisoformat(verified) < latest
    )


def test_manifest_is_valid():
    manifest = load_manifest()
    date.fromisoformat(manifest["latest_finance_law"])
    assert manifest["latest_finance_law_source"], "the finance law must be named"
    for name, verified in manifest["verified"].items():
        assert name.endswith(".yaml"), name
        date.fromisoformat(verified)


def test_every_parameter_file_is_recorded():
    recorded = set(load_manifest()["verified"])
    # index.yaml files only title their directory: they hold no value to date.
    files = {
        str(path.relative_to(PARAMETERS))
        for path in PARAMETERS.rglob("*.yaml")
        if path.name != "index.yaml"
    }
    assert not files - recorded, f"not recorded: {sorted(files - recorded)}"
    assert not recorded - files, f"recorded but missing: {sorted(recorded - files)}"


def test_no_parameter_file_is_stale():
    stale = stale_files()
    assert not stale, (
        f"{len(stale)} parameter files were not checked since the latest "
        f"finance law: {stale}. Review them (docs/guides/annual-update.md) and update "
        "openfisca_morocco/data/parameter_vintage.json."
    )
