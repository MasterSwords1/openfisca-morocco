"""Keep the Explorer's variable categories in sync with the tax and benefit system.

The Explorer groups variables by domain with a map embedded in the pinned
patch, because the OpenFisca API exposes no directory for variables. This test
reads that map back and fails when a variable is missing or a category is
unknown, so a new variable cannot land unclassified.
"""

import re
from pathlib import Path

import pytest

from openfisca_morocco import CountryTaxBenefitSystem

PATCH = (
    Path(__file__).parents[2] / "explorer" / "patches" / "legislation-explorer.patch"
)
CATEGORIES = {
    "impot_revenu",
    "impot_societes",
    "tva",
    "prestations_sociales",
    "code_travail",
    "enregistrement",
    "taxes_locales",
    "demographie",
    "autres_droits",
}
ENTRY = re.compile(r"^\s+'([a-z0-9_]+)': '([a-z0-9_]+)',$")


def _documented_categories():
    """Parse the VARIABLE_CATEGORIES object out of the Explorer patch."""
    if not PATCH.is_file():
        pytest.skip("The Explorer patch is not shipped in an installed package")
    lines = PATCH.read_text(encoding="utf-8").splitlines()
    try:
        start = next(
            index
            for index, line in enumerate(lines)
            if line.startswith("+const VARIABLE_CATEGORIES = {")
        )
    except StopIteration:
        pytest.fail("VARIABLE_CATEGORIES not found in the Explorer patch")
    result = {}
    for line in lines[start + 1 :]:
        if not line.startswith("+"):
            break
        match = ENTRY.match(line[1:])
        if not match:
            continue
        name, category = match.groups()
        assert name not in result, f"{name} is listed twice"
        result[name] = category
    return result


def test_every_variable_has_a_category():
    documented = _documented_categories()
    variables = set(CountryTaxBenefitSystem().variables)
    assert variables, "no variables loaded"
    assert not variables - set(documented), sorted(variables - set(documented))
    assert not set(documented) - variables, sorted(set(documented) - variables)
    unknown = {category for category in documented.values()} - CATEGORIES
    assert not unknown, sorted(unknown)
