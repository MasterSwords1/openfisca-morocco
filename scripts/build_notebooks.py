"""Generate the three tutorial notebooks (kept as a script so they are reproducible).

Run with ``--check`` to fail when a checked-in notebook no longer matches its
generator. The comparison ignores cell ids and code formatting (the notebooks
are ruff-formatted after generation), but not cell order, cell type, markdown
text or the AST of a code cell.
"""

import argparse
import ast
import json
import sys
from pathlib import Path

OUT = Path("docs/guides/notebooks")


def markdown(*lines):
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": [line + "\n" for line in lines[:-1]] + [lines[-1]],
    }


def code(*lines):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": [line + "\n" for line in lines[:-1]] + [lines[-1]],
    }


def notebook(*cells):
    return {
        "cells": list(cells),
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3",
            },
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


SIMULATE = notebook(
    markdown(
        "# Simulating a salaried household",
        "",
        "This notebook computes the annual income tax (IR) and the monthly payroll",
        "withholding for an employee earning 10 000 DH per month in 2025, then shows",
        "the parameters the calculation uses.",
        "",
        "Run it from a checkout with `uv run --with jupyter jupyter lab docs/guides/notebooks`,",
        "or open it in your editor.",
    ),
    code(
        "from openfisca_core.simulations import SimulationBuilder",
        "",
        "from openfisca_morocco import CountryTaxBenefitSystem",
        "",
        "tax_benefit_system = CountryTaxBenefitSystem()",
        'print(f"{len(tax_benefit_system.variables)} variables")',
    ),
    markdown(
        "The two gross salary inputs are distinct bases: `salaire_brut_global` feeds the",
        "income tax, `salaire_brut` feeds the CNSS/AMO contributions. Supply both.",
    ),
    code(
        'monthly_pay = {f"2025-{month:02d}": 10_000 for month in range(1, 13)}',
        "",
        "simulation = SimulationBuilder().build_from_dict(",
        "    tax_benefit_system,",
        "    {",
        '        "persons": {',
        '            "Salarie": {',
        '                "salaire_brut_global": monthly_pay,',
        '                "salaire_brut": monthly_pay,',
        '                "nombre_personnes_a_charge": {"2025": 0},',
        "            }",
        "        },",
        '        "households": {"Menage": {"adults": ["Salarie"]}},',
        "    },",
        ")",
    ),
    code(
        'annual_tax = simulation.calculate("impot_sur_le_revenu", "2025")[0]',
        'monthly_tax = simulation.calculate("ir_prelevement_source_mensuel", "2025-01")[0]',
        'net_pay = simulation.calculate("salaire_net_a_payer", "2025-01")[0]',
        'employer_cost = simulation.calculate("cout_employeur", "2025-01")[0]',
        "",
        'print(f"Annual IR:            {annual_tax:>10,.2f} DH")',
        'print(f"January withholding:  {monthly_tax:>10,.2f} DH")',
        'print(f"January net pay:      {net_pay:>10,.2f} DH")',
        'print(f"January employer cost:{employer_cost:>10,.2f} DH")',
    ),
    markdown("## The parameters behind the numbers"),
    code(
        'scale = tax_benefit_system.parameters("2025-01-01").impot_revenu.bareme',
        "for threshold, rate in zip(scale.thresholds, scale.rates):",
        '    print(f"above {threshold:>10,.0f} DH: {rate:>5.0%}")',
    ),
    markdown(
        "The annual scale is the article 73-I barème. The monthly withholding uses",
        "the annual scale divided by twelve. The annual tax remains the reference:",
        "no annual regularisation of the twelve withholdings is modelled.",
        "",
        "See `docs/legislation/coverage.md` for the modelled perimeter and its limits.",
    ),
)

REFORM = notebook(
    markdown(
        "# Comparing a reform",
        "",
        "The package ships two example reforms. `ReformeBaremeIR` restores the",
        "pre-2025 income-tax scale; this notebook compares it with the baseline on",
        "the same household and shows where the difference comes from.",
    ),
    code(
        "from openfisca_core.simulations import SimulationBuilder",
        "",
        "from openfisca_morocco import CountryTaxBenefitSystem",
        "from openfisca_morocco.reforms import ReformeBaremeIR",
        "",
        "baseline = CountryTaxBenefitSystem()",
        "reformed = ReformeBaremeIR(baseline)",
    ),
    code(
        "def annual_ir(system, income):",
        "    simulation = SimulationBuilder().build_from_dict(",
        "        system,",
        "        {",
        '            "persons": {"Contribuable": {"revenu_professionnel_net": {2026: income}}},',
        '            "households": {"Menage": {"adults": ["Contribuable"]}},',
        "        },",
        "    )",
        '    return float(simulation.calculate("impot_sur_le_revenu", "2026")[0])',
        "",
        "",
        "for income in (50_000, 100_000, 200_000):",
        "    before = annual_ir(baseline, income)",
        "    after = annual_ir(reformed, income)",
        '    print(f"{income:>8,} DH: {before:>10,.0f} -> {after:>10,.0f} ({after - before:+,.0f})")',
    ),
    markdown("## Where the difference comes from"),
    code(
        'for label, system in (("baseline", baseline), ("reformed", reformed)):',
        '    scale = system.parameters("2025-01-01").impot_revenu.bareme',
        '    rates = " / ".join(f"{rate:.0%}" for rate in scale.rates)',
        '    print(f"{label:>9}: {rates}")',
    ),
    markdown(
        "The reform only changes the scale parameters; the taxable base and the",
        "family deduction are untouched. A reform is the right place for a policy",
        "hypothesis: the package parameters stay as the law publishes them.",
    ),
)

API = notebook(
    markdown(
        "# Querying the Web API",
        "",
        "Start a local OpenFisca Web API, read its documentation endpoints and run a",
        "calculation. The server is started in a subprocess and stopped at the end,",
        "so the notebook runs from a clean checkout with the `web-api` extra installed.",
    ),
    code(
        "import json",
        "import subprocess",
        "import sys",
        "import time",
        "import urllib.request",
        "from pathlib import Path",
        "",
        "port = 5001",
        "api = Path(sys.executable).with_name('openfisca')",
        "server = subprocess.Popen(",
        "    [str(api), 'serve', '--country-package', 'openfisca_morocco', '--bind', f'127.0.0.1:{port}'],",
        "    stdout=subprocess.DEVNULL,",
        "    stderr=subprocess.DEVNULL,",
        ")",
        "",
        "",
        "def get(path):",
        "    with urllib.request.urlopen(f'http://127.0.0.1:{port}{path}', timeout=30) as response:",
        "        return json.load(response)",
        "",
        "",
        "for _ in range(60):",
        "    try:",
        "        spec = get('/spec')",
        "        break",
        "    except OSError:",
        "        time.sleep(1)",
        "else:",
        "    server.terminate()",
        "    raise RuntimeError('the API did not start')",
        "print('API title:', spec['info']['title'])",
    ),
    markdown("## Explore the legislation"),
    code(
        "parameters = get('/parameters')",
        "print(len(parameters), 'parameters')",
        "for name in ('impot_revenu.bareme', 'tva.taux.normal.taux'):",
        "    parameter = get(f'/parameter/{name}')",
        "    print(f'{name}: {parameter[\"description\"]}')",
    ),
    markdown("## Run a calculation"),
    code(
        "situation = {",
        "    'persons': {",
        "        'Salarie': {",
        "            'salaire_brut_global': {'2025': 120000},",
        "            'salaire_brut': {'2025': 120000},",
        "            'nombre_personnes_a_charge': {'2025': 0},",
        "            'impot_sur_le_revenu': {'2025': None},",
        "            'ir_prelevement_source_mensuel': {'2025-01': None},",
        "        }",
        "    },",
        "    'households': {'Menage': {'adults': ['Salarie']}},",
        "}",
        "request = urllib.request.Request(",
        "    f'http://127.0.0.1:{port}/calculate',",
        "    data=json.dumps(situation).encode(),",
        "    headers={'Content-Type': 'application/json'},",
        ")",
        "with urllib.request.urlopen(request, timeout=30) as response:",
        "    result = json.load(response)",
        "print(json.dumps(result['persons']['Salarie'], indent=2, ensure_ascii=False))",
    ),
    markdown("## Stop the server"),
    code(
        "server.terminate()",
        "server.wait(timeout=30)",
        "print('API stopped')",
    ),
)

NOTEBOOKS = (
    ("01-simulate.ipynb", SIMULATE),
    ("02-reform.ipynb", REFORM),
    ("03-api.ipynb", API),
)


def _cell_signature(cell):
    """What the check compares: cell type and source, ignoring ids and formatting."""
    source = "".join(cell["source"])
    if cell["cell_type"] == "code":
        source = ast.dump(ast.parse(source))
    return (cell["cell_type"], source)


def check():
    """Fail when a checked-in notebook differs from what the script generates."""
    errors = []
    for name, content in NOTEBOOKS:
        path = OUT / name
        if not path.is_file():
            errors.append(f"{path}: missing")
            continue
        expected = [_cell_signature(cell) for cell in content["cells"]]
        actual = [
            _cell_signature(cell)
            for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]
        ]
        for index, (attendu, trouve) in enumerate(zip(expected, actual, strict=False)):
            if attendu != trouve:
                errors.append(
                    f"{path}: cell {index} differs "
                    f"(expected {attendu[0]}, found {trouve[0]})"
                )
                break
        else:
            if len(expected) != len(actual):
                errors.append(
                    f"{path}: {len(expected)} cells expected, {len(actual)} found"
                )
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        print(
            "run `uv run python scripts/build_notebooks.py` and re-format the "
            "notebooks",
            file=sys.stderr,
        )
        raise SystemExit(1)
    print(f"{len(NOTEBOOKS)} notebooks are up to date")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail when a checked-in notebook differs from its generator",
    )
    args = parser.parse_args()
    if args.check:
        check()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in NOTEBOOKS:
        (OUT / name).write_text(
            json.dumps(content, ensure_ascii=False, indent=1) + "\n"
        )
        print("wrote", OUT / name)


if __name__ == "__main__":
    main()
