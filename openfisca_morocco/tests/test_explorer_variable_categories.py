"""Keep the Explorer's module-based variable categories in sync with the model.

The Explorer groups variables by domain using a map generated at Docker build
time from ``explorer/module_categories.json`` and the variable classes in
``openfisca_morocco/variables/*.py`` (via ``explorer/generate_variable_categories.js``).
This avoids maintaining a giant hardcoded variable list inside the unified diff
``explorer/patches/legislation-explorer.patch``.
"""

import json
import re
from pathlib import Path

import pytest

from openfisca_morocco import CountryTaxBenefitSystem

ROOT = Path(__file__).parents[2]
CONFIG = ROOT / "explorer" / "module_categories.json"
VARIABLES_DIR = Path(__file__).parents[1] / "variables"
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
CLASS_PATTERN = re.compile(
    r"^class\s+([a-z0-9_]+)\s*\(\s*Variable\s*\)\s*:", re.MULTILINE
)


def _generated_categories():
    """Mirror ``explorer/generate_variable_categories.js`` in Python."""
    if not CONFIG.is_file():
        pytest.skip("Explorer module categories config is not shipped in wheel")
    data = json.loads(CONFIG.read_text(encoding="utf-8"))
    modules = data.get("modules", {})
    overrides = data.get("overrides", {})

    stems = {
        path.stem for path in VARIABLES_DIR.glob("*.py") if path.name != "__init__.py"
    }
    assert not stems - set(modules), (
        f"unmapped variable modules: {sorted(stems - set(modules))}"
    )
    assert not set(modules) - stems, (
        f"stale module entries: {sorted(set(modules) - stems)}"
    )

    result = {}
    for path in sorted(VARIABLES_DIR.glob("*.py")):
        if path.name == "__init__.py":
            continue
        mod_cat = modules[path.stem]
        assert mod_cat in CATEGORIES, f"unknown category {mod_cat!r} for {path.stem}"
        for name in CLASS_PATTERN.findall(path.read_text(encoding="utf-8")):
            result[name] = overrides.get(name, mod_cat)

    unknown_override_cats = set(overrides.values()) - CATEGORIES
    assert not unknown_override_cats, sorted(unknown_override_cats)
    return result, set(overrides)


def test_every_variable_has_a_category():
    documented, override_names = _generated_categories()
    variables = set(CountryTaxBenefitSystem().variables)
    assert variables, "no variables loaded"
    assert not variables - set(documented), sorted(variables - set(documented))
    assert not set(documented) - variables, sorted(set(documented) - variables)
    assert not override_names - variables, sorted(override_names - variables)
    unknown = set(documented.values()) - CATEGORIES
    assert not unknown, sorted(unknown)
