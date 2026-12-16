# ENCDM prototype: microdata inventory and mapping

Prototype for
[#146](https://github.com/MasterSwords1/openfisca-morocco/issues/146),
run on 2026-12-16. It inventories the public ENCDM files and maps them to the
model's inputs. It does not create a data package: the outcome is the mapping
table and the documented gaps.

**Outcome: demographics and consumption map, income does not.** No survey
variable provides gross earnings, social contributions or property income, so
the direct-tax inputs (`salaire_brut_global`,
`cotisations_sociales_obligatoires`, `revenus_fonciers_bruts`,
`elements_exoneres`) cannot be filled from these files.

## Sources and integrity

Downloaded on 2026-12-16 from `hcp.ma`, no registration. SHA-256 is checked by
`scripts/encdm_prototype.py`; a different hash means a different distribution
and the inventory must be redone.

| File | URL | Size | SHA-256 |
|---|---|---|---|
| `menage.sav` | <https://www.hcp.ma/file/231078/> | 33 254 643 | `6a3d6bbbde529254baa09a8a6171ea32c05aed1ca7e9568a3056eb69b8987dca` |
| `individus.sav` | <https://www.hcp.ma/file/231079/> | 2 400 522 | `b0706767fafd2c077382258f9173653f88e8d8124f64925f654120c5894a64f3` |
| `encdm_metadata.xlsx` | <https://www.hcp.ma/file/231076/> | 147 148 | `765caa42a29e840be57d541a1aafafa676d3fa7049392af919694789b3243650` |

The data dictionary is the IHSN catalog entry
[`catalog/8571`](https://catalog.ihsn.org/catalog/8571)
(`MAR_2014_ENCDM_V01_M`). Access and licence terms are discussed in
[`microsimulation-assessment.md`](microsimulation-assessment.md). The raw
files are never committed: they stay outside the repository, and the script
reads them from a local directory. No fixture is committed.

## Survey year

The distributed SAV metadata carries **no survey year**: `pyreadstat` returns
no file label, no notes, and a creation timestamp of 2019-10-29 (household) and
2019-08-29 (individual). The year comes from the metadata distributed with the
files, not from a page title:

- the HCP technical note (`encdm_metadata.xlsx`) is titled *ENCDM 2014* and
  says the sample was surveyed in **2013/2014**;
- the IHSN DDI study description says **2013 - 2014**, and the value labels
  refer to the **2013/2014** school year.

The files are therefore the ENCDM 2013/2014, distributed as *ENCDM 2014*.
Fieldwork ran from 2013-07-01 to 2014-06-30 (IHSN DDI), so the age-based
derivation below uses 2014 as the reference year and is off by up to two years
for a person interviewed in 2013 or rounding a birthday.

## Variable inventory

**Individual file** (`individus.sav`, 75 691 rows, 16 variables): all
demographic or activity characteristics, no amount of any kind.

| # | Name | Label |
|---|---|---|
| V1 | `N_ménage` | Household number |
| V2 | `Nordre` | Individual order number |
| V3 | `Coef_individu` | Individual weight |
| V4 | `Milieu` | Residence area (urban/rural) |
| V5 | `Région_12` | Region |
| V6 | `Sexe` | Sex |
| V7 | `Age` | Age in completed years |
| V8 | `Age_quin` | Five-year age group |
| V9 | `Liendeparenté` | Relationship to household head |
| V10 | `Etat_matrimonial` | Marital status |
| V11 | `Niveau_scolaire_agreg` | Highest school level |
| V12 | `Diplôme_agregé` | Highest diploma |
| V13 | `Type_activité_dominante` | Usual activity in the last 12 months |
| V14 | `Profession_agreg` | Occupational category |
| V15 | `Secteur_activité_agreg` | Sector of activity |
| V16 | `Situation_profession_agreg` | Professional status |

**Household file** (`menage.sav`, 15 970 rows, 792 variables):

- 42 variables outside the `DAM_G*`/`DAP_G*` blocks: 15 household
  identification, weight and classification variables (household number,
  household and individual weights, area, region, size, poverty,
  vulnerability and quintile flags), the head's 11 characteristics, the
  annual totals `DAM` and `DAP`, and 14 functional aggregates (seven
  `DAM_*`, seven `DAP_*`, including `DAM_Autres_dépenses`);
- 375 `DAM_G*` sub-group expenditures (annual, per household, in DH) and their
  375 `DAP_G*` per-person counterparts, following the NABS 2014 nomenclature.

V numbers in this document are the IHSN data-dictionary identifiers: they run
across both files (individual file V1-V16, household file V17 onwards) and are
not SAV column positions (for example `Taille_agregée` is V23 but the 7th SAV
column, and `DAM` is V43 but the 27th).

There is no earnings, income, contribution, pension or rent-received
variable in either file.

## Mapping table

Model inputs are the ones defined in `openfisca_morocco/variables/`. Each row
records the survey variable, its label, the description distributed by HCP,
and the mapping quality.

| ID | Model input | Survey variable | Mapping | Notes |
|---|---|---|---|---|
| M1 | `birth` | `individus.sav` V7 `Age` (Age in completed years) | derived | No birth date: only age at interview. Fieldwork ran 2013-07-01 to 2014-06-30, so year of birth = 2014 - age is off by up to two years. |
| M2 | `nombre_personnes_a_charge` | `menage.sav` V23 `Taille_agregée` (household size) | derived | Household size is not the fiscal dependent count (CGI art. 74). A derivation needs `Liendeparenté`, `Age`, `Niveau_scolaire_agreg` and `Type_activité_dominante`; age limits and student status are only partly observable. |
| M3 | `salaire_brut_global` | none | not available | No earnings variable; activity, profession, sector and status (V13-V16) carry no amount. |
| M4 | `cotisations_sociales_obligatoires` | none | not available | No CNSS/AMO/retirement contribution. `DAM_G871` (health insurance) and `DAM_G923` (union/party/NGO dues) are expenditures, not contributions. |
| M5 | `revenus_fonciers_bruts` | none | not available | `DAM_G311` is rent **paid** for the main residence, not rent received. |
| M6 | `elements_exoneres` | none | not available | Without gross earnings there is nothing to split into exempt and taxable elements. |
| M7 | `chiffre_affaires_taux_normal` (Company) | `menage.sav` V43 `DAM` (annual consumption expenditure) | not available | No VAT rate per item: sub-groups follow NABS 2014, not CGI articles 91, 92 and 99. The model's TVA variables are company declaration inputs; a household-incidence use needs a separate NABS-to-rate crosswalk. |
| M8-M10 | `chiffre_affaires_taux_reduit_10/14/7` (Company) | `menage.sav` V43 `DAM` | not available | Same gap as M7. |

The full table with every field is written by the script
(`--mapping-out`); it is not committed because it is reproducible.

## Gaps

- **No income at all**: no wages, no business income, no property income, no
  pensions. IR and the CNSS/AMO contributions cannot be computed.
- **No social contributions**: the only insurance-like expenses are private
  premiums.
- **No physical quantities**: expenditures only, so specific rates in litres,
  hectolitres or grams (`article100`) cannot be applied.
- **No prices**: quantity × unit price cannot be recovered.
- **No VAT rate per item**: the 375 sub-groups must be classified against the
  CGI before any indirect-tax incidence exercise.
- **Taxes are one mixed aggregate**: `DAM_G911` is only "paiements fiscaux
  (impôts)", and `DAM_G9` mixes taxes, transfers and loan repayments.
- **Fiscal dependents and birth dates are not distributed**: M1 and M2 need a
  derivation with its own assumptions.
- **Anonymisation**: the broad-diffusion file is aggregated or stripped of
  identifying detail, and weights are the only extrapolation tool.

What would need imputation for a richer use: earnings (from activity and
education, or from another survey), contributions (from a statutory
assumption on imputed earnings), and a NABS-to-VAT-rate crosswalk.

## Weights

The metadata note says to use `coef_individu` for individual characteristics
and `coef_ménage` in the household file, "essentiellement pour
l'extrapolation de la dépense annuelle par personne (DAP)". Applied
literally, the latter gives 19 413 DH per person for `DAP`, a 139.6 billion DH
total that is not a plausible national aggregate.

The script uses `coef_ménage` for household amounts and `coef_indiv` for
per-person amounts. This pairing reproduces both 2014 aggregates published by
HCP exactly: 76 317 DH per household and 15 876 DH per person (HCP note on the
ENNVM 2022/2023 results, <https://www.hcp.ma/file/243294/>). `DAM` weighted by
`coef_ménage` totals 548.8 billion DH; `DAP` weighted by `coef_indiv` totals
533.1 billion DH, close to it, while `DAP` weighted by `coef_ménage` totals
only 139.6 billion DH.

## Prototype output

With the three verified files, the script prints (weights applied):

```
households: 15970 rows, weighted 7,190,456
persons: 75691 rows, weighted 33,579,281
mean household size: 4.34
share of persons aged 15+: 73.2%
DAM mean (coef_ménage): 76,317 DH
DAP mean (coef_indiv): 15,876 DH
annual consumption expenditure: 548.8 billion DH
  DAM_G1: 36.8%
  DAM_G2:  3.2%
  DAM_G3: 23.2%
  DAM_G4:  3.1%
  DAM_G5:  8.8%
  DAM_G6:  9.4%
  DAM_G7:  5.7%
  DAM_G8:  6.3%
  DAM_G9:  3.5%
```

These are prototype aggregates from the sample weights, not official HCP
totals. The weighted population (33.6 million) is the expected order for 2014
and is a sanity check of the weights, not a validation.

## Running it

```sh
# self-check of the mapping table (no data, no extra dependency)
uv run python scripts/encdm_prototype.py --self-check

# full prototype against a local copy of the downloaded files
uv run --with pyreadstat --with pandas python scripts/encdm_prototype.py \
    --data-dir /path/to/encdm --mapping-out /tmp/encdm-mapping.tsv
```

`--data-dir` must contain the three files above. `pyreadstat` is an optional
dependency of the script only; the package does not depend on it.
