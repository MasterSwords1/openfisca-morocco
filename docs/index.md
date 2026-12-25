# OpenFisca Morocco

Moroccan tax and benefit rules as code: an [OpenFisca](https://openfisca.org)
model of income tax, corporate tax, VAT, social contributions, family
allowances, direct social assistance, labour-code benefits and registration
duties, with a Web API and a Legislation Explorer.

## Quick start

```sh
git clone https://github.com/MasterSwords1/openfisca-morocco.git
cd openfisca-morocco
uv sync --locked --all-extras --dev
uv run openfisca test --country-package openfisca_morocco openfisca_morocco/tests
```

Simulate a household:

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
print(simulation.calculate("impot_sur_le_revenu", "2025"))  # [7218.72]
```

## What is here

| Section | Content |
|---|---|
| [Getting started](guides/development.md) | Install, run the tests, the period conventions. |
| [Coverage](legislation/coverage.md) | What the model covers, article by article, and its limits. |
| [Coverage matrix](legislation/coverage-matrix.md) | What is modeled, planned or excluded, instrument by instrument. |
| [Legislation Explorer](explorer/explorer.md) | The parameters website, self-hosted or public. |
| [API](api/api.md) | The OpenFisca Web API endpoints. |
| [Roadmap](project/roadmap.md) | Milestones and the definition of done. |

The package is licensed AGPL-3.0-or-later. It is published on PyPI as
[`openfisca-morocco`](https://pypi.org/project/openfisca-morocco/); the 1.0
release is tracked in the [roadmap](project/roadmap.md).
