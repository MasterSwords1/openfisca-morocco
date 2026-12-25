# OpenFisca Morocco

[![CI](https://github.com/MasterSwords1/openfisca-morocco/actions/workflows/ci.yaml/badge.svg)](https://github.com/MasterSwords1/openfisca-morocco/actions/workflows/ci.yaml)
[![PyPI](https://img.shields.io/pypi/v/openfisca-morocco)](https://pypi.org/project/openfisca-morocco/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Docs](https://img.shields.io/badge/docs-mkdocs-teal.svg)](https://masterswords1.github.io/openfisca-morocco/)
[![Licence: AGPL-3.0-or-later](https://img.shields.io/badge/licence-AGPL--3.0--or--later-blue.svg)](https://github.com/MasterSwords1/openfisca-morocco/blob/main/LICENSE)

**English** · [Français](README.fr.md)

[OpenFisca](https://openfisca.org) rules-as-code model of the Moroccan tax and
benefit system, grounded in primary legal sources (*Bulletin officiel* and CGI).

- **Documentation:** <https://masterswords1.github.io/openfisca-morocco/>
- **Parameters Explorer:** <https://parameters.ma.tax-benefit.org/>

## Legislation covered

| Domain | Scope | From | Reference |
|---|---|---|---|
| **Income tax (IR)** | Salaries (progressive scale, professional expenses, family deductions, monthly withholding); professional (net réel, net simplifié, CPU, auto-entrepreneur), rental, capital, property and pension income | 2010 / 2026 | [IR categories](docs/legislation/impot-revenu-categories.md) |
| **Corporate tax (IS)** | Progressive/convergence rates (2023–2026) and minimum contribution (*cotisation minimale*) | 2023 / 2026 | [Corporate tax](docs/legislation/impot-societes.md) |
| **Value-added tax (TVA)** | Monthly declaration, dated rates and transitional schedules, annual Article 104 deduction prorata | 2004 | [TVA prorata](docs/legislation/tva-prorata.md) |
| **CNSS & AMO contributions** | Employee and employer contributions, ceilings, employer cost; TNS lump-sum contributions | 2002 / 2016 | [Coverage](docs/legislation/coverage.md) |
| **Short-term & health benefits** | CNSS IJM, maternity allowance (IJMat), death grant; bounded AMO reimbursement (TNR) | 1972 / 2005 | [Coverage matrix](docs/legislation/coverage-matrix.md) |
| **Family allowances & ASD** | CNSS family allowances (6-child cap, 60 % SMIG condition); Direct Social Assistance (monthly, school-return, placement, exceptional) | 2008 / 2023 | [ASD](docs/legislation/aide-sociale-directe.md) |
| **Unemployment & pensions** | Unemployment benefit (IPE); CNSS old-age (incl. Loi 02-24), invalidity & survivor pensions; RCAR general scheme | 1972 / 2014 | [IPE](docs/legislation/indemnite-perte-emploi.md) · [Retirement](docs/legislation/retraite.md) |
| **Local taxes** | *Taxe d'habitation*, *taxe de services communaux*, *taxe professionnelle*, TNB, *taxe de séjour*, *taxe sur les débits de boissons* | 2008 / 2021 | [Local taxes](docs/legislation/taxes-locales.md) |
| **Registration, stamp & excises** | Registration duties, land conservation fees, stamp duty, insurance tax, TIC & price compensation | 2026 | [Registration](docs/legislation/enregistrement.md) · [Other taxes](docs/legislation/autres-droits.md) · [Excises](docs/legislation/accises.md) |
| **Labour code** | SMIG/SMAG floors, overtime, paid leave, seniority bonus, severance pay | 2004 | [Labour code](docs/legislation/code-travail.md) |

Entities: `Person`, `Household`, `Company`. See the
[coverage matrix](docs/legislation/coverage-matrix.md) for exact scope and
exclusions.

## Install

Requires Python 3.11+:

```sh
pip install openfisca-morocco
# or with uv:
uv add openfisca-morocco
```

For development from source:

```sh
git clone https://github.com/MasterSwords1/openfisca-morocco.git
cd openfisca-morocco
uv sync --locked --all-extras --dev
```

## Quick start

```python
from openfisca_core.simulations import SimulationBuilder
from openfisca_morocco import CountryTaxBenefitSystem

tbs = CountryTaxBenefitSystem()
simulation = SimulationBuilder().build_from_dict(
    tbs,
    {
        "persons": {
            "Salarie": {
                "salaire_brut_global": {"2025": 120_000},
                "salaire_brut": {"2025": 120_000},
            }
        },
        "households": {"Menage": {"adults": ["Salarie"]}},
    },
)
print(simulation.calculate("impot_sur_le_revenu", "2025").round(2))  # [7218.72]
```

Run the OpenFisca Web API locally:

```sh
openfisca serve --country-package openfisca_morocco
```

More examples, notebooks and API endpoints live in the
[documentation](https://masterswords1.github.io/openfisca-morocco/) and
[`docs/guides/notebooks/`](docs/guides/notebooks/).

## Tests

```sh
make test
```

## Self-hosted Legislation Explorer

```sh
docker compose -f explorer/docker-compose.yml up --build -d
```

Opens the explorer at `http://localhost:2020` and the Web API at
`http://localhost:5000/spec`. See [`explorer/README.md`](explorer/README.md)
for configuration and deployment.

## Contributing

Contributions are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md), run
`make test` and `uv run pre-commit run --all-files` before opening a pull
request. Planned work is tracked in
[GitHub Issues](https://github.com/MasterSwords1/openfisca-morocco/issues) and
[Milestones](https://github.com/MasterSwords1/openfisca-morocco/milestones).

## Licence

[AGPL-3.0-or-later](LICENSE). See [CHANGELOG.md](CHANGELOG.md) for release
history.
