# OpenFisca Morocco

Moroccan tax and benefit rules as code, built on [OpenFisca](https://openfisca.org)
and verified against official Moroccan primary sources (*Bulletin officiel* and
CGI).

- **Package on PyPI:** [`openfisca-morocco`](https://pypi.org/project/openfisca-morocco/)
- **Live Parameters Explorer:** <https://parameters.ma.tax-benefit.org/>
- **Source repository:** [MasterSwords1/openfisca-morocco](https://github.com/MasterSwords1/openfisca-morocco)

## Quick start

Install the package (Python 3.11+):

```sh
pip install openfisca-morocco
```

Simulate a salaried taxpayer in Python:

```python
from openfisca_core.simulations import SimulationBuilder
from openfisca_morocco import CountryTaxBenefitSystem

simulation = SimulationBuilder().build_from_dict(
    CountryTaxBenefitSystem(),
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

Or run the OpenFisca Web API locally:

```sh
openfisca serve --country-package openfisca_morocco
```

## Sections

| Section | Contents |
|---|---|
| [Legislation](legislation/coverage-matrix.md) | Instrument-level coverage matrix, legal sources, formulas and limits by domain. |
| [API](api/api.md) | Web API endpoints, request format and API versioning policy. |
| [Explorer](explorer/explorer.md) | Self-hosted Legislation Explorer, reference-link policy and accessibility audit. |
| [Guides](guides/development.md) | Local setup, period conventions, annual finance-law updates, benchmarks and releases. |
| [Project](project/contributing.md) | Contributing guide, licence notes and microsimulation assessments. |

Work in progress and planned domains are tracked in
[GitHub Issues](https://github.com/MasterSwords1/openfisca-morocco/issues) and
[Milestones](https://github.com/MasterSwords1/openfisca-morocco/milestones).
