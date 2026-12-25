# OpenFisca Maroc

[![CI](https://github.com/MasterSwords1/openfisca-morocco/actions/workflows/ci.yaml/badge.svg)](https://github.com/MasterSwords1/openfisca-morocco/actions/workflows/ci.yaml)
[![PyPI](https://img.shields.io/pypi/v/openfisca-morocco)](https://pypi.org/project/openfisca-morocco/)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Docs](https://img.shields.io/badge/docs-mkdocs-teal.svg)](https://masterswords1.github.io/openfisca-morocco/)
[![Licence : AGPL-3.0-or-later](https://img.shields.io/badge/licence-AGPL--3.0--or--later-blue.svg)](https://github.com/MasterSwords1/openfisca-morocco/blob/main/LICENSE)

[English](README.md) · **Français**

Modèle [OpenFisca](https://openfisca.org) du système socio-fiscal marocain,
fondé sur les sources primaires officielles (*Bulletin officiel* et CGI).

- **Documentation :** <https://masterswords1.github.io/openfisca-morocco/>
- **Explorateur des paramètres :** <https://parameters.ma.tax-benefit.org/>

## Législation couverte

| Domaine | Périmètre | Depuis | Référence |
|---|---|---|---|
| **Impôt sur le revenu (IR)** | Salaires (barème progressif, frais professionnels, charges de famille, retenue mensuelle) ; revenus professionnels (RNR, RNS, CPU, auto-entrepreneur), fonciers, capitaux mobiliers, profits fonciers et pensions | 2010 / 2026 | [Catégories IR](docs/legislation/impot-revenu-categories.md) |
| **Impôt sur les sociétés (IS)** | Taux progressifs et trajectoire de convergence (2023–2026), cotisation minimale | 2023 / 2026 | [IS](docs/legislation/impot-societes.md) |
| **TVA** | Déclaration mensuelle, taux datés et régimes transitoires, prorata annuel de déduction (art. 104) | 2004 | [Prorata TVA](docs/legislation/tva-prorata.md) |
| **Cotisations CNSS & AMO** | Parts salariale et patronale, plafonds, coût employeur ; cotisations forfaitaires TNS | 2002 / 2016 | [Couverture](docs/legislation/coverage.md) |
| **Prestations court terme & AMO** | IJM, indemnité de maternité (IJMat), allocation au décès CNSS ; remboursement AMO plafonné au TNR | 1972 / 2005 | [Matrice de couverture](docs/legislation/coverage-matrix.md) |
| **Allocations familiales & ASD** | Allocations familiales CNSS (plafond 6 enfants, seuil 60 % SMIG) ; Aide sociale directe (mensuelle, rentrée scolaire, enfants placés, prime exceptionnelle) | 2008 / 2023 | [ASD](docs/legislation/aide-sociale-directe.md) |
| **Chômage & retraites** | Indemnité pour perte d'emploi (IPE) ; pensions CNSS (dont loi 02-24) et RCAR régime général | 1972 / 2014 | [IPE](docs/legislation/indemnite-perte-emploi.md) · [Retraite](docs/legislation/retraite.md) |
| **Taxes locales** | Taxe d'habitation, TSC, taxe professionnelle, TNB, taxe de séjour, taxe sur les débits de boissons | 2008 / 2021 | [Taxes locales](docs/legislation/taxes-locales.md) |
| **Enregistrement, timbre & accises** | Droits d'enregistrement, conservation foncière, timbre, taxe sur les assurances, TIC et compensation | 2026 | [Enregistrement](docs/legislation/enregistrement.md) · [Autres droits](docs/legislation/autres-droits.md) · [Accises](docs/legislation/accises.md) |
| **Code du travail** | SMIG/SMAG, heures supplémentaires, congé payé, prime d'ancienneté, indemnité de licenciement | 2004 | [Code du travail](docs/legislation/code-travail.md) |

Entités : `Person`, `Household`, `Company`. Consulter la
[matrice de couverture](docs/legislation/coverage-matrix.md) pour le détail des
règles modélisées et des exclusions.

## Installation

Python 3.11+ requis :

```sh
pip install openfisca-morocco
# ou avec uv :
uv add openfisca-morocco
```

Installation pour le développement :

```sh
git clone https://github.com/MasterSwords1/openfisca-morocco.git
cd openfisca-morocco
uv sync --locked --all-extras --dev
```

## Démarrage rapide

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

Lancer l'API Web OpenFisca en local :

```sh
openfisca serve --country-package openfisca_morocco
```

Les tutoriels, notebooks et endpoints de l'API sont décrits dans la
[documentation](https://masterswords1.github.io/openfisca-morocco/) et dans
[`docs/guides/notebooks/`](docs/guides/notebooks/).

## Tests

```sh
make test
```

## Explorateur de législation (auto-hébergé)

```sh
docker compose -f explorer/docker-compose.yml up --build -d
```

L'interface est accessible sur `http://localhost:2020` et la spécification de
l'API sur `http://localhost:5000/spec`. Voir
[`explorer/README.md`](explorer/README.md) pour le déploiement.

## Contribuer

Les contributions sont bienvenues. Consulter [CONTRIBUTING.fr.md](CONTRIBUTING.fr.md),
puis exécuter `make test` et `uv run pre-commit run --all-files` avant d'ouvrir
une pull request. Le travail prévu est suivi dans les
[issues](https://github.com/MasterSwords1/openfisca-morocco/issues) et
[jalons GitHub](https://github.com/MasterSwords1/openfisca-morocco/milestones).

## Licence

[AGPL-3.0-or-later](LICENSE). Voir [CHANGELOG.md](CHANGELOG.md) pour
l'historique des versions.
