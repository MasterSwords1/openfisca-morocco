"""The public contract may only lose names on a breaking (minor) version bump.

``api_surface.json`` records the variables, parameter paths and endpoints at a
given package version (see ``docs/api/api-versioning.md``). Additions are always
allowed; a removal fails here until the version's ``major.minor`` changes and
the snapshot is regenerated with ``scripts/update_api_surface.py``.
"""

import json
from importlib.metadata import version
from pathlib import Path

from openfisca_morocco import CountryTaxBenefitSystem

SNAPSHOT = Path(__file__).parent / "api_surface.json"
ENDPOINTS = (
    "/calculate",
    "/entities",
    "/parameter/{parameterID}",
    "/parameters",
    "/spec",
    "/trace",
    "/variable/{variableID}",
    "/variables",
)


def current_surface():
    """The public surface of the installed package."""
    tax_benefit_system = CountryTaxBenefitSystem()
    return {
        "version": version("openfisca-morocco"),
        "endpoints": sorted(ENDPOINTS),
        "variables": sorted(tax_benefit_system.variables),
        "parameters": sorted(
            parameter.name
            for parameter in tax_benefit_system.parameters.get_descendants()
        ),
    }


def _major_minor(version_number):
    return ".".join(version_number.split(".")[:2])


def test_no_public_name_disappears_without_a_breaking_version():
    recorded = json.loads(SNAPSHOT.read_text(encoding="utf-8"))
    current = current_surface()

    removed = {
        key: sorted(set(recorded[key]) - set(current[key]))
        for key in ("variables", "parameters", "endpoints")
    }
    removed = {key: names for key, names in removed.items() if names}

    if not removed:
        return

    assert _major_minor(current["version"]) != _major_minor(recorded["version"]), (
        f"Public names were removed ({removed}) while the version stayed in "
        f"{_major_minor(recorded['version'])}: bump to a new minor version "
        "(breaking change), add a CHANGELOG entry, then run "
        "`uv run python scripts/update_api_surface.py`."
    )
