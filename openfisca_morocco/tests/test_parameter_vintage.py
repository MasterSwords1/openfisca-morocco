"""Every parameter file is dated against the latest finance law.

Verification dates may live either in the central manifest
``openfisca_morocco/data/parameter_vintage.json`` or directly in a parameter
file's top-level ``metadata.verified`` key. Prefer the manifest: openfisca-json-model,
which builds the parameter explorer, rejects ``metadata.verified`` ("Unexpected entry").

The procedure to refresh a file is in ``docs/guides/annual-update.md``.
"""

import json
from datetime import date
from pathlib import Path

import yaml

MANIFEST = Path(__file__).parents[1] / "data" / "parameter_vintage.json"
PARAMETERS = Path(__file__).parents[1] / "parameters"


def load_manifest():
    return json.loads(MANIFEST.read_text(encoding="utf-8"))


def _file_verified_dates():
    """Collect per-file ``metadata.verified`` ISO dates from parameter YAMLs."""
    per_file = {}
    for path in sorted(PARAMETERS.rglob("*.yaml")):
        if path.name == "index.yaml":
            continue
        rel = str(path.relative_to(PARAMETERS))
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(doc, dict):
            meta = doc.get("metadata")
            if isinstance(meta, dict) and meta.get("verified"):
                per_file[rel] = str(meta["verified"])
    return per_file


def resolved_verified_dates(manifest=None):
    """Merge manifest entries with per-file ``metadata.verified`` (per-file wins)."""
    if manifest is None:
        manifest = load_manifest()
    merged = dict(manifest["verified"])
    merged.update(_file_verified_dates())
    return merged


def stale_files(manifest=None):
    if manifest is None:
        manifest = load_manifest()
    latest = date.fromisoformat(manifest["latest_finance_law"])
    return sorted(
        name
        for name, verified in resolved_verified_dates(manifest).items()
        if date.fromisoformat(verified) < latest
    )


def test_manifest_is_valid():
    manifest = load_manifest()
    date.fromisoformat(manifest["latest_finance_law"])
    assert manifest["latest_finance_law_source"], "the finance law must be named"
    for name, verified in resolved_verified_dates(manifest).items():
        assert name.endswith(".yaml"), name
        date.fromisoformat(verified)


def test_every_parameter_file_is_recorded():
    recorded = set(resolved_verified_dates())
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
        "openfisca_morocco/data/parameter_vintage.json or metadata.verified."
    )
