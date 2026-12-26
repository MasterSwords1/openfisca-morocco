# Coverage and provenance

This page documents what the package models, the legal sources and the known
limitations. See the [README](../../README.md) for a short overview and
[development](../guides/development.md) for installation and usage.

## Scope

[OpenFisca](https://openfisca.org) model of Moroccan tax and benefit law. The
project started from the [OpenFisca Country Template](https://github.com/openfisca/country-template).

The package models the **impôt sur le revenu (IR)** on salarial income for
**annual** periods from **1 January 2007**, with the historical scales and
deductions of 2007–2008, 2009, 2010–2024 and the 2025 reform (before 2016, pass
`cotisations_sociales_obligatoires` explicitly), and the **monthly payroll
withholding** (*retenue à la source*) from **January 2016**. Professional income under the
net-réel regime is modelled from 2007, the simplified/CPU/auto-entrepreneur
regimes from 2022, and rental, capital, property and foreign income from 2026
(see [`impot-revenu-categories.md`](impot-revenu-categories.md)).

It also models the **cotisations sociales obligatoires (CNSS + AMO)** and
charges patronales, the contributory **allocations familiales (CNSS)** and
**aide sociale directe (ASD)** for **monthly** periods, including the September
school-return allowance and the placement and exceptional allowances. **TVA**
is declared by an enterprise for **monthly** periods, with dated rates running
**2004–2026**. **Registration duties and land-conservation fees** on real-estate
acquisitions and company capital, and the **impôt sur les sociétés (IS)** and
**cotisation minimale (CM)** on the `Company` entity, start in 2026. The
**Code du travail** pay items — seniority bonus, severance, overtime, paid
leave and the SMIG floor — are modelled for **monthly** (and, for paid leave,
**annual**) periods from **July 2004**.

ASD eligibility inputs and registry limitations are documented in
[`aide-sociale-directe.md`](aide-sociale-directe.md).

| | |
|---|---|
| Country | Morocco |
| Currency | dirham (MAD), `currency-MAD` |
| Entities | `Person`, `Household`, `Company` |
| Periods | `YEAR` (IR assessment, IS/CM, registration duties, local taxes), `MONTH` (IR withholding, TVA, social contributions, family allowances, direct social assistance, Code du travail) |
| First modelled period | 2004-01-01 (TVA), 2004-07-01 (Code du travail), 2007-01-01 (IR with supplied contributions, pension IR), 2008-01-01 (local taxes), 2008-07-01 (family-allowance amounts), 2016-01-01 (CNSS/AMO employee and employer, monthly IR withholding), 2021-01-01 (registration duties & conservation fees), 2022-01-01 (CPU, auto-entrepreneur, net simplifié), 2023-12-01 (direct social assistance), 2026-01-01 (IS/CM, gratuitous transmissions) |
| Licence | AGPL-3.0-or-later |

## What is modelled

The IR pipeline of the Code Général des Impôts (CGI), in the order the law
applies it:

```
salaire_brut_global − elements_exoneres            (art. 56, 57)
    = salaire_brut_imposable
    − cotisations_sociales_obligatoires             (art. 58)
    − frais_professionnels                          (art. 59)
    = salaire_net_imposable
    + revenu_professionnel_net                      (arts. 30–39)
    + revenus_fonciers_bruts × (1 − 40 %)           (art. 64-II)
    + revenu_etranger_imposable (gross, 2026+)       (art. 25)
    = revenu_global_imposable
    → ir_brut via the progressive scale             (art. 73-I)
    − deduction_charges_famille                     (art. 74)
    − retenue_fonciere (capped at the tax due)      (arts. 73-II, 160 bis)
    = impot_sur_le_revenu  (floored at 0)
```

The professional-expense forfait is computed on `salaire_brut_imposable`
(art. 59-I), not on the balance after social contributions; the contributions
are a separate deduction (art. 59-II).

Dividends, fixed-income interest and capital gains are taxed at liberatory rates
outside this barème; `impot_capitaux_mobiliers` reports them and
`impot_sur_le_revenu_menage` sums the individual liabilities.

### Monthly withholding

Payroll withholding applies the same articles month by month from **January
2016**:

```
salaire_brut_global − elements_exoneres                 (arts. 56–57)
    = salaire_brut_imposable_mensuel
    − cotisations_sociales_salarie                       (art. 58)
    − frais_professionnels_mensuel                       (art. 59)
    = salaire_net_imposable_mensuel
    → ir_brut_mensuel via the monthly scale              (art. 73-I)
    − deduction_charges_famille_mensuelle                (art. 74)
    = ir_prelevement_source_mensuel
salaire_net_a_payer = salaire_brut − cotisations_sociales_salarie
                      − ir_prelevement_source_mensuel
```

The monthly scale is the annual art. 73-I scale divided by twelve, with the
published centime thresholds. The professional-expense ceiling and the 78 000
DH switch are prorated to the month, and the family deduction is the annual
amount divided by twelve. This is a payroll estimate: the annual
`impot_sur_le_revenu` remains the reference, and no annual regularisation or
credit for the twelve withholdings is modelled. With constant pay the twelve
withholdings add up to the annual tax, because every base is prorated
linearly; with variable pay they do not.

### Coverage table

| CGI article | Provision | Variables | Parameters | From |
|---|---|---|---|---|
| 56 | Salaries, wages, benefits in cash or in kind | `salaire_brut_global` (input, or `salaire_de_base` + seniority bonus + overtime + `avantages_en_nature` + expense allowance) | `code_travail.prime_anciennete`, `code_travail.heures_supplementaires` | 2007-01-01 |
| 57 | Exempt elements of pay | `elements_exoneres` and `indemnite_frais_professionnels` (inputs) | — | 2007-01-01 |
| 58 | Compulsory social contributions borne by the employee | `cotisations_sociales_obligatoires` (input) | — | 2007-01-01 |
| 56–58 | Gross taxable pay | `salaire_brut_imposable` | — | 2007-01-01 |
| 59 | Forfaitary professional-expense deduction | `frais_professionnels` | `impot_revenu.frais_professionnels` | 2007-01-01 |
| 58–59 | Net taxable pay (the scale's base) | `salaire_net_imposable` | — | 2007-01-01 |
| 73-I | Progressive annual scale | `ir_brut` | `impot_revenu.bareme` | 2007-01-01 |
| 74 | Family-charge deduction | `deduction_charges_famille` | `impot_revenu.deduction_charges_famille` | 2007-01-01 |
| 74 | Net income tax payable | `impot_sur_le_revenu` | — | 2007-01-01 |
| 56–58 | Monthly gross taxable pay | `salaire_brut_imposable_mensuel` | — | 2016-01-01 |
| 59 | Monthly professional-expense deduction | `frais_professionnels_mensuel` | `impot_revenu.frais_professionnels` | 2016-01-01 |
| 58–59 | Monthly net taxable pay | `salaire_net_imposable_mensuel` | — | 2016-01-01 |
| 73-I | Monthly progressive scale | `ir_brut_mensuel` | `impot_revenu.bareme_mensuel` | 2016-01-01 |
| 74 | Monthly family-charge deduction | `deduction_charges_famille_mensuelle` | `impot_revenu.deduction_charges_famille` | 2016-01-01 |
| 73-I–74 | Monthly withholding | `ir_prelevement_source_mensuel` | — | 2016-01-01 |
| 56–74 | Monthly net pay | `salaire_net_a_payer` | — | 2016-01-01 |

The figures, for reference:

- **Scale, 2007–2008 (art. 73-I, LF 2007):** 0 % up to 24 000 DH, then 15 %
  (24 001–30 000), 25 % (30 001–45 000), 35 % (45 001–60 000), 40 %
  (60 001–120 000), 42 % above.
- **Scale, 2009 (art. 73-I, LF 2009):** 0 % up to 28 000 DH, then 12 %
  (28 001–40 000), 24 % (40 001–50 000), 34 % (50 001–60 000), 38 %
  (60 001–150 000), 40 % above.
- **Scale, 2010–2024 (art. 73-I, LF 2010):** 0 % up to 30 000 DH, then 10 %
  (30 001–50 000), 20 % (50 001–60 000), 30 % (60 001–80 000), 34 %
  (80 001–180 000), 38 % above.
- **Scale, from 2025 (art. 73-I, LF 2025):** 0 % up to 40 000 DH, then 10 %
  (40 001–60 000), 20 % (60 001–80 000), 30 % (80 001–100 000), 34 %
  (100 001–180 000), 37 % above.
- **Professional expenses (art. 59):** 17 % capped at 24 000 DH in 2007–2008;
  20 % capped at 28 000 DH in 2009; 20 % of gross taxable pay before social
  contributions, capped at 30 000 DH, from 2010 to 2022; 35 % up to 78 000 DH
  and 25 % above, capped at 35 000 DH, from 2023. The 78 000 DH threshold is a
  switch, not a progressive band: 78 001 DH moves the whole forfait to 25 %.
- **Family charges (art. 74):** 180 DH per dependent in 2007–2008 (1 080 DH
  maximum), 360 DH from 2009 to 2024, 500 DH in 2025 and 600 DH from 2026, at
  most 6 dependents (2 160 DH maximum to 2024, 3 000 DH in 2025, 3 600 DH from
  2026).

`birth` and `age` are also available: they are factual demographics, not
legislation, and carry no legal reference. Moroccan age-based provisions will
build on them.

## What is modelled — Code du travail

The statutory payroll items on the `Person` entity, for **monthly** periods
from July 2004 (paid-leave accrual is annual):

```
salaire_de_base × taux d'ancienneté                   (arts. 350, 353)
    = prime_anciennete_legale
assiette (art. 202) / 191 h × heures × (1 + majoration)  (art. 201)
    = remuneration_heures_supplementaires
salaire_brut_global = salaire_de_base + prime_anciennete_legale
                   + remuneration_heures_supplementaires
                   + avantages_en_nature + indemnite_frais_professionnels
heures (art. 53) × max(salaire_brut_global, SMIG) / 191
    = indemnite_licenciement_legale
salaire_brut_global >= smig_mensuel
    = salaire_conforme_smig                            (art. 356)
jours acquis = 1,5 (ou 2) × 12 + 1,5 × périodes de 5 ans, ≤ 30
    = conges_jours_acquis                              (arts. 231, 232)
```

| Labour Code article | Provision | Variables | Parameters | From |
|---|---|---|---|---|
| 350, 353 | Seniority bonus and its base | `prime_anciennete_legale`, `salaire_de_base` (input) | `code_travail.prime_anciennete` | 2004-07-01 |
| 52–53 | Severance after six months, 96/144/192/240 hours per year | `indemnite_licenciement_legale`, `anciennete_annees` and `licenciement_sans_faute` (inputs) | `code_travail.indemnite_licenciement` | 2004-07-01 |
| 356 | SMIG floor and compliance check | `salaire_conforme_smig` | `code_travail.smig` | 2004-07-01 |
| 196–202 | Overtime increases by band, article 202 base | `heures_supplementaires_*`, `taux_horaire_heures_supplementaires`, `majoration_heures_supplementaires`, `remuneration_heures_supplementaires`, `assiette_heures_supplementaires` (input) | `code_travail.heures_supplementaires` | 2004-07-01 |
| Décret 2-04-570, art. 2 | Annual overtime cap, 80 h or 100 h with the delegates' agreement | `heures_supplementaires_annuelles`, `heures_supplementaires_conformes`, `accord_delegues_heures_supplementaires` (input) | `code_travail.heures_supplementaires` | 2004-07-01 |
| 231, 232, 238 | Paid-leave accrual, five-year increase, 30-day cap | `conges_jours_acquis`, `anciennete_annees` and `birth` (inputs) | `code_travail.conge_paye` | 2004-07-01 |

The bonus, overtime pay, benefits in kind and the expense allowance are
included in `salaire_brut_global` unless the caller supplies that variable
directly. The severance reference is the month's gross salary, floored at the
SMIG; the 52-week average of article 55 is approximated by that month.
See [`code-travail.md`](code-travail.md) for the rates, the hour schedule and
the limits.

## What is modelled — TVA

The VAT declaration of an enterprise, on the `Company` entity, for **monthly**
periods (CGI article 112):

```
chiffre_affaires × taux par taux déclaré        (art. 98, 99, 247-XXXXI)
    + tva_collectee_article100
    = tva_collectee_totale
(tva_deductible_charges + tva_deductible_immobilisations)
    × prorata_deduction_calcule de l'année précédente
      (ou prorata_deduction manuel si aucun chiffre d'affaires détaillé)
                                                (art. 101, 104)
    = tva_deductible_autorisee
tva_collectee_totale
    − (tva_deductible_autorisee + credit_tva_anterieur)
    = tva_nette_a_payer / credit_tva_a_reporter  (floored at 0)
```

### Dated rates, not a flat triple

| Period | General rates | Legal basis |
|---|---|---|
| 2004-01-01 → 2023-12-31 | 20 % · 14 % · 10 % · 7 % | Loi n° 30-85, then CGI arts. 98–99 (loi n° 43-06) |
| 2024-01-01 → 2026-12-31 | 20 % · 10 % | CGI art. 99 rewritten by loi de finances n° 55-23; art. 98 abrogated |

The four-rate structure ends on **1 January 2024**, not in 2026: the 2024
finance law rewrites article 99 as `A) 20 %` / `B) 10 %` and abrogates article
98. The 7 % and 14 % parameters therefore stay declared (so 2004–2023 can be
simulated) but carry `en_vigueur = 0` from 2024-01-01, and a chiffre d'affaires
declared on those brackets is reported separately in
`chiffre_affaires_taux_abroge` instead of being taxed at an abrogated rate.

### Article 100 specific rates

The model also computes the Article 100 taxes for quantities that the caller
has already classified under that article. It uses hectolitres for wines and
alcoholic beverages sold otherwise than for consumption on the premises, and
grams of gold/platinum or silver contained in the relevant articles. The amount is included in
`tva_collectee_totale`.

| Effective period | Wine/alcohol | Gold/platinum | Silver |
|---|---:|---:|---:|
| 2007-01-01 → 2010-12-31 | 100 DH/hl | 4 DH/g | 0.05 DH/g |
| 2011-01-01 → 2019-12-31 | 100 DH/hl | 5 DH/g | 0.10 DH/g |
| From 2020-01-01 | Article 100 repealed | Article 100 repealed | Article 100 repealed |

The exact rate periods and amendment quotes are available from
`openfisca_morocco.tva.article100`. `quantites_article100_hors_periode` flags
non-zero quantities before 2007 or from 2020 onward. The catalog does not
reconstruct the pre-CGI regime or decide how a transaction is taxed after the
2020 repeal; use the law in force for that transaction.

### Transitional rates, 2024–2026

Article 247-XXXXI gives seven operation categories their own glide path. They
are selected by the `tva_operation_transitoire` input, and they are *not*
general rates:

| Operation (`tva_operation_transitoire`) | 2024 | 2025 | 2026 |
|---|---:|---:|---:|
| `electricite` | 16 % | 18 % | 20 % |
| `compteur_electricite` | 11 % | 15 % | 20 % |
| `electricite_renouvelable` | 12 % | 10 % | 10 % |
| `sucre` | 8 % | 9 % | 10 % |
| `transport_hors_urbain_et_routier` | 16 % | 18 % | 20 % |
| `transport_urbain_et_routier` | 13 % | 12 % | 10 % |
| `courtier_assurances` | 12 % | 10 % | 10 % |

Water and sanitation have no glide path: 10 % from 1 January 2024
(art. 247-XXXXI-A). Before 2024 no transitional rate exists, and
`tva_taux_transitoire` returns 0 rather than an invented value.

### What the TVA module does not do

It does **not** choose an exemption or rate from an arbitrary product
description. Quote-backed Article 91, Article 92 and Article 99 catalogs are
available for the consolidated editions 2007, 2010, 2014, 2018, 2021, 2024 and
2026. Each entry must be requested by its exact edition year and item ID. The
returned quote, rate or exemption treatment, item ID and source path let a
caller inspect the clause. The catalogs do not classify a transaction.

Both exemption catalogs are itemized. Article 91 and 92 expose two levels: the
article-level context and numbered clauses (`list_article_91_items`,
`list_article_92_items`), and the nested bullets and letters printed beneath a
clause (`list_article_91_subitems`, `list_article_92_subitems`). Each sub-item
names the clause it sits under through `parent_item_id`, so a leaf is addressed
directly instead of being flattened into a parent quotation. Article 99 exposes
its `billable_leaf` rows the same way through `list_article_99_subitems`. A
clause the consolidated text prints as `(abrogé)` is retained with
`is_abrogated` true rather than dropped.

`aggregate_article_99_turnover` maps caller-selected exact Article 99 item IDs
to summed taxable bases by rate. It does not take product descriptions as
input. Items that cite a separate Article 247 transitional schedule are
rejected so their turnover can be entered through `tva_operation_transitoire`.

Article 91 entries preserve exemptions without a right to deduct, while
Article 92 entries preserve exemptions with a right to deduct. The annual
`prorata_deduction_calcule` uses turnover categories entered explicitly by the
caller: taxable turnover plus Article 92 and Article 94 turnover in the
numerator; those amounts plus Article 91 and out-of-scope turnover in the
denominator. The year N result applies to monthly deductions in year N+1. If
the previous year has no positive declared turnover total, the existing
monthly `prorata_deduction` input is used. See [`tva-prorata.md`](tva-prorata.md)
for the input list and limitations.

The prorata inputs describe turnover categories; they do not infer a category
from Article 91/92 catalog entries or transaction descriptions. The model does
not implement the capital-goods regularization required by Article 104-II.

The CGI Article 99 catalog has **no 2004 edition**. Article 91 and 92 remain
snapshot-only: their rows carry no effective dates, so an edition year must
never be read as a validity period. A separate pre-CGI Article 15 catalog below
records the lists as of 1 January 2004 and 1 January 2005; it is not part of
Article 99 or the 2006 LAR Article 101 snapshot.

Article 99 rows **do** carry effective dates, but only where a primary source
names the instrument. Each row exposes `effective_attribution`: a rate segment
whose start and end are dated independently. A boundary is either `proven`
(amending instrument, artifact, SHA-256 and a verbatim quote) or `bracketed`
with a machine-readable reason and no date at all. 299 of the 420 rows
(71.2 %) are fully proven; the other 121 cannot be priced on a specific day and
a date query refuses them rather than guessing.

To enumerate the documented clauses for an exact snapshot, then retrieve one
item directly:

```python
from datetime import date
from decimal import Decimal

from openfisca_morocco.tva.article99 import (
    aggregate_article_99_turnover,
    get_article_99_item,
    list_article_99_items,
)

items = list_article_99_items(2024)
print([(item.item_id, item.rate) for item in items])
item = get_article_99_item(2024, "2024-art99-general-20pct")
print(item.rate)  # "20%"
print(item.quote)  # verbatim clause from the 2024 edition
print(item.corpus_file)  # source text path in the consolidated legal corpus
print(item.source_endnote_labels)  # tuple of catalog labels, or None
print(item.amendment_citations[0].law)  # cited finance law, when available
print(item.amendment_citations[0].amending_law_corpus_file)

# The dated segment this row belongs to.
attribution = item.effective_attribution
print(attribution.status)  # "proven" or "bracketed"
print(attribution.valid_from, attribution.valid_to)  # valid_to is exclusive
print(attribution.covers(date(2024, 6, 1)))

turnover_by_rate = aggregate_article_99_turnover(
    2024,
    {
        "2024-art99-general-20pct": Decimal("1000"),
        "2024-art99-10pct-001": Decimal("500"),
    },
)
print(dict(turnover_by_rate))  # 20%: 1000 MAD; 10%: 500 MAD

# With on_date, an item whose effective dates are not proven raises
# Article99UndatedItemError; the general 20 % item above is bracketed.
```

Article 91 and 92 have separate exact-snapshot lookups:

```python
from openfisca_morocco.tva.article91_92 import (
    get_article_92_item,
    get_article_92_subitem,
    list_article_91_items,
    list_article_92_subitems,
)

exemptions_without_deduction = list_article_91_items(2026)
export = get_article_92_item(2026, "2026-art92-clause-001")
print(export.right_to_deduct)  # True
print(export.quote)  # source quotation for the clause itself

leaves = list_article_92_subitems(2007)
leaf = get_article_92_subitem(2007, "2007-art92-clause-005-sub-1")
print(leaf.parent_item_id)  # the clause the bullet sits under
print(leaf.nesting_depth)  # 1 for a bullet directly under a clause
print(leaf.quote)  # the bullet's own text, not the parent's
```

The package-local source catalog is
`openfisca_morocco/data/tva_article91_92_catalog.json` (schema version 2). It is
a verbatim projection of the consolidated DGI CGI dataset: 606 article-level and numbered
clause rows plus 603 nested sub-item rows across the seven snapshots, each row
keeping its corpus `item_id` and quote byte-for-byte. Sub-items get a stable
ASCII ID of the form `<parent>-sub-<n>`; the corpus ID they came from is kept as
`source_item_id`. 45 of the 606 top-level rows and 11 of the 603 sub-items are
printed `(abrogé)` in their edition and are retained as `abrogated`. Snapshots
mark an edition, never a validity period, and the Articles are re-checked by
`openfisca_morocco/data/tva_article91_92_catalog.json` preserves the
projection and fails if the artifact is stale or a quote no longer matches the
corpus.

`list_article_99_items` preserves the source order and returns an immutable
tuple. The package-local catalog is
`openfisca_morocco/data/tva_article99_catalog.json`.
It retains source quotes and provenance but omits the source's one-day
`as_of`, `valid_from` and `valid_to` snapshot markers, which are not validity
periods. Real dates live only inside `effective_attribution`, never on the
snapshot row. When the source quote or parent qualification contains a
verifiable endnote marker, the returned `amendment_citations` includes the named
law/article, citation scope, pinned source hashes, and the amending-law excerpt.
Page-footer notes with ambiguous item association are not linked by proximity.
A clause that the corpus splits into several `billable_leaf` rows is exposed
through `list_article_99_subitems`; a sub-item has no date of its own and
returns its parent's `effective_attribution` object rather than a copy.
`conditions` are projected verbatim from the corpus, including the six
`exclusion` qualifiers that narrow a listed clause.
The catalog is stored in `openfisca_morocco/data/tva_article99_catalog.json` and
fails when the packaged artifact is stale.

### Historical Loi 30-85 Article 15 snapshots

The package also provides distinct Article 15 lists from the former TVA law,
Loi n° 30-85, as of **1 January 2004** and **1 January 2005**. The API preserves
the catalog's 40 and 41 source-ordered quoted items, rates, deduction flags,
conditions, item IDs, source paths, and available endnote and Gazette
amendment citations. These are point-in-time lists; the dates do not imply
continuous validity before, between, or after the snapshots. The API does not
classify products from descriptions or decide which rate applies to a
transaction.

The 2002 DGI compilation used as the baseline is available in this project as
a text-layer transcription from a Scribd-hosted copy, not as locally pinned
DGI or SGG PDF bytes. The 2004 and 2005 amendment excerpts are transcribed from
locally pinned Official Gazette scans and visually checked. The source catalog
records a review of the 2003 Finance Law amendment list and the DGI 2014
reference table; neither identifies an additional non-finance Article 15
amendment. Because the project does not contain the complete 2002–2005 Gazette
run, this search cannot establish an exhaustive negative. The catalog exposes
the reviewed sources and their limitations for callers.

```python
from openfisca_morocco.tva.article15 import (
    get_article_15_item,
    get_article_15_snapshot,
    list_article_15_items,
)

snapshot = get_article_15_snapshot(2005)
print(snapshot.as_of)  # "2005-01-01", a snapshot date
print(len(list_article_15_items(2005)))  # 41
item = get_article_15_item(2005, "2005-art15-10pct-deduct-007")
print(item.article, item.rate, item.quote)  # Article 15, not Article 99
print(item.amendment_citations[0].source_url)
```

The package-local catalog is
`openfisca_morocco/data/tva_article15_catalog.json`. It retains the source
chain audit and acquisition caveats alongside the quoted lists.

The Article 15 lists document two historical snapshots but do not provide a
continuous history. The absence of continuous validity and the other corpus
gaps are recorded in the now-closed issue
[#6](https://github.com/MasterSwords1/openfisca-morocco/issues/6) and in
the consolidated legal corpus.

### Separate 2006 LAR Article 101 snapshot

The package also contains the complete quoted Article 101 list from the
*Livre d’Assiette et de Recouvrement 2006*. It is exposed through a separate,
fixed-snapshot API and is never included in the CGI Article 99 catalog. The
LAR states in Article 212 that its provisions apply from 1 January 2006, and
Article 213 repeals Loi n° 30-85. This remains a distinct source from the 2004
and 2005 Article 15 snapshots and does not establish continuous item validity.

The snapshot contains 38 items: 14 at 7%, 16 at 10%, and 8 at 14%. It retains
the verbatim quotes, Article 101 rate headings, item conditions, deduction
treatment, corpus path, source PDF and extracted-text SHA-256 hashes, source
and retrieval URLs, and the Article 212/213 citations. The retrieval note
states that the local mirror is incomplete at the tail (235 of 241 printed
folios), while the complete Article 101 pages 95–98 were visually checked and
the DGI-hosted edition was also checked. The package does not claim that the
mirror bytes are identical to the DGI-hosted PDF.

The same snapshot now names a live primary source: Bulletin officiel n° 5382
bis (27 kaada 1426 / 29 December 2005), which promulgated loi de finances
n° 35-05. Fetched on 2026-11-14 from
`https://www.sgg.gov.ma/BO/bo_fr/2005/BO_5382-bis_fr.pdf`, the served PDF is
byte-identical to the corpus copy, so the Article 101 wording is checkable
against the enacting text. That comparison also confirms the item list: 37 of
38 rows match the bulletin OCR at 95% token coverage or better, and the last
differs only by `rebia`/`rabii`.

One naming hazard is recorded in the artifact: the 2006 text numbers the TVA
rate articles 99 (base by prior agreement), 100 (20% normal rate), 101
(reduced rates) and 102 (specific rates), whereas the 2007 and later editions
number the same four articles 97, 98, 99 and 100. A 2006 "Article 100" is
therefore *not* the specific-rate article exposed by `tva.article100`.

```python
from openfisca_morocco.tva.article101 import (
    get_lar_2006_article_101_item,
    get_lar_2006_article_101_snapshot,
    list_lar_2006_article_101_items,
)

snapshot = get_lar_2006_article_101_snapshot()
print(snapshot.effective_from)  # "2006-01-01", cited to LAR article 212
print(snapshot.source_pdf_sha256)
print(len(list_lar_2006_article_101_items()))  # 38
print(snapshot.corroborating_source.url)  # live Bulletin officiel PDF
print(snapshot.corroborating_source.article_numbering_note)
item = get_lar_2006_article_101_item("2006-art101-7pct-001")
print(item.article, item.rate, item.quote)  # Article 101, not CGI Article 99
```

The package-local source artifact is
`openfisca_morocco/data/tva_lar_2006_article101.json`.

For a transaction already assigned to an Article 100 category, the monthly
calculation accepts physical quantities directly:

```python
from datetime import date

from openfisca_morocco.tva.article100 import calculate_article_100_tax

tax = calculate_article_100_tax(date(2011, 1, 1), gold_platinum_g=3, silver_g=10)
print(tax)  # Decimal('16.00')
```

The OpenFisca variables are `volume_vins_boissons_alcoolisees_article100`,
`grammes_or_platine_article100`, and `grammes_argent_article100`. These inputs
should only contain quantities the caller has determined fall under Article
100. The total declaration includes their calculated tax for the verified
2007–2019 period.

## What is modelled — local taxes

Four taxes of the loi n° 47-06, for **annual** periods from 1 January 2008:
the taxe d'habitation (TH), the taxe de services communaux (TSC) and the taxe
professionnelle (TP) on the `Household` and `Company` entities, and the taxe sur
les terrains urbains non bâtis (TUB) on the `Household` entity.

The law fixes the rates, scales, floors and franchises throughout Morocco; the
communes only value the property and delimit their urban perimeter. The package
therefore encodes the national framework with its dates and takes the local
elements as inputs:

```
valeur_locative (input, commune valuation)                (arts. 8, 23, 32)
    × (1 − 75 % for the main residence)                    (art. 24)
    → TH marginal scale                                   (art. 27)
    → Tanger half-reduction, 5-year new-build exemption    (arts. 22-I-B, 22-II)
    → 0 below the franchise                               (art. 28)

valeur_locative (same base, exemptions included)          (art. 35)
    × 10.50 % or 6.50 %                                   (art. 36)

valeur_locative_professionnelle × class rate              (art. 9-I)
    → at least the minimum when paid in advance           (arts. 9-II, 10-I-2°-b)
    → 0 below the franchise                               (art. 10-II)

superficie_terrain_urbain_non_bati (m², rounded up)       (art. 43)
    × taux_communal_tub (commune deliberation, legal range) (art. 45)
    → 0 below the franchise                               (art. 45)
```

| 47-06 article | Provision | Variables | Parameters | From |
|---|---|---|---|---|
| 23, 32 | Valeur locative set by the commune | `valeur_locative_logement` (input) | — | 2008-01-01 |
| 24 | 75 % abatement for the main residence | `habitation_principale` (input) | `taxe_habitation.abattement_residence_principale` | 2008-01-01 |
| 27 | Marginal TH scale (0 / 10 / 20 / 30 %) | `taxe_habitation` | `taxe_habitation.bareme` | 2008-01-01 |
| 28 | TH franchise (100 DH, then 200 DH in 2021) | `taxe_habitation` | `taxe_habitation.franchise` | 2008-01-01 |
| 22-I-B | Half-reduction in the ex-province of Tanger | `immeuble_ex_province_tanger` (input) | `taxe_habitation.reduction_ex_province_tanger` | 2008-01-01 |
| 22-II | Five-year exemption of new main residences | `annees_depuis_achevement_construction` (input) | `taxe_habitation.duree_exoneration_construction_neuve` | 2008-01-01 |
| 35, 36 | TSC base and rates (10.50 % / 6.50 %) | `taxe_services_communaux`, `bien_situe_zone_peripherique` (input) | `taxe_services_communaux.taux_urbain`, `taux_peripherie` | 2008-01-01 |
| 8 | Professional valeur locative | `valeur_locative_professionnelle` (input) | — | 2008-01-01 |
| 5 | Activity class (annexed nomenclature) | `classe_taxe_professionnelle` (input) | — | 2008-01-01 |
| 9-I | TP rates (C3 10 %, C2 20 %, C1 30 %) | `taxe_professionnelle` | `taxe_professionnelle.taux_classe_3`, `taux_classe_2`, `taux_classe_1` | 2008-01-01 |
| 9-II | Minimum due on advance payment | `paiement_anticipe_taxe_professionnelle`, `commune_avec_perimetre_urbain` (inputs) | `taxe_professionnelle.minimum_*` | 2008-01-01 |
| 10-II | TP franchise (100 DH, then 200 DH in 2021) | `taxe_professionnelle` | `taxe_professionnelle.franchise` | 2008-01-01 |
| 39 | TUB scope: unbuilt urban land; the taxable surface is an input | `superficie_terrain_urbain_non_bati` (input) | — | 2008-01-01 |
| 43 | TUB base: whole square metres | `taxe_terrains_urbains_non_batis` | — | 2008-01-01 |
| 45 | TUB commune tariff within the legal bounds | `zone_tub`, `taux_communal_tub` (inputs), `taux_tub_legal_minimum`, `taux_tub_legal_maximum`, `taux_communal_tub_dans_intervalle_legal` | `taxe_terrains_urbains_non_batis.tarif_communal`, `franchise` | 2008-01-01 |

The commune-rate gap is explicit: no commune rate, no sample valeur locative
and no reference commune is embedded. See
[`taxes-locales.md`](taxes-locales.md) for the tables, the worked DGI examples
and what is not modelled.

## Provenance

Every modelled figure is traceable to a published text, and every input variable
names the article it comes from.

| Piece | Source |
|---|---|
| Code Général des Impôts (arts. 1–248) | Loi n° 43-06, Dahir n° 1-06-232 of 31 December 2006, *Bulletin Officiel* n° 5487 bis of 31 December 2006, pp. 4153–4210 |
| Art. 73-I scale in force in 2025 | Loi de finances n° 60-24 for the 2025 budget year, Dahir n° 1-24-65 of 13 December 2024, *Bulletin Officiel* n° 7362 bis of 19 December 2024 |
| Art. 73-I scale for 2010–2024 | Loi de finances n° 48-09 for the 2010 budget year, *Bulletin Officiel* n° 5800 bis of 31 December 2009; the same scale appears in the 2010, 2014, 2018, 2021 and 2024 consolidated CGI editions |
| Arts. 59 and 74 figures | CGI arts. 59 and 74, read in the 2010, 2014, 2018, 2021 and 2024 consolidated editions and in Lois de finances n° 40-08 (BO n° 5695 bis), n° 48-09 (BO n° 5800 bis), n° 50-22 (BO n° 7154 bis), n° 60-24 (BO n° 7362 bis) and n° 50-25 (BO n° 7465 bis) |
| TVA rates 2004–2026 | Consolidated finance-law dataset (`tva_rate_history.json`), where every rate carries a literal quote from the finance-law text layer; cross-checked by `openfisca_morocco/tests/test_tva_taux.py` |
| Article 99 catalog entries | Consolidated snapshots in `tva_article_lists.json`; the package artifact preserves each selected item's quote, rate, ID and corpus path for snapshots 2007, 2010, 2014, 2018, 2021, 2024 and 2026. It has no CGI Article 99 edition for 2004. Effective dates are derived per boundary from the seven consolidated editions and the fifteen finance-law transcriptions, and each dated boundary names its instrument, artifact, SHA-256 and verbatim quote. |
| Articles 91 and 92 exemption entries | Consolidated snapshots from the same parsed source catalog for 2007, 2010, 2014, 2018, 2021, 2024 and 2026; 606 article-level and numbered-clause rows plus 603 nested sub-item rows retain their quotes, deduction treatment and printed `(abrogé)` status. Snapshots do not establish continuous validity. |
| Article 100 specific rates | Five source-backed rate periods from the same catalog, with the 2011 metal-rate amendment and 2020 repeal cited. The model applies the per-unit rates only for 2007–2019 and flags non-zero quantity inputs outside that coverage. |
| Historical Loi 30-85 Article 15 | `historical_article15_2004_2005` in the same corpus dataset; the separate package artifact preserves the 2004/2005 snapshot items, quotes, conditions, available amendment citations and reviewed source-chain evidence. The available-source review found no additional non-finance amendment, but the 2002 DGI baseline PDF is not pinned and the incomplete Gazette run prevents an exhaustive negative. |
| 2006 LAR Article 101 snapshot | `historical_2006_article101` in the same corpus dataset; the separate package artifact retains all 38 quotes, conditions, deduction flags, PDF and text hashes, source URLs, checked pages, and LAR Articles 212/213 citations. It remains a separate 2006 source and does not extend the Article 99 catalog. |
| TVA declaration arithmetic | CGI arts. 98, 99, 101, 104 and 247-XXXXI as encoded in the validated Catala model `laws/ma_tax_law/catala/cgi_tva.catala_fr` and its test `test_tva_multi_rate_and_deductions` (257 000 / 150 000 / 107 000). Article 100 is separately checked against its historical consolidated text and amendment citations. |
| Annual TVA prorata | CGI art. 104-I (2021 consolidated edition): taxable, Article 92 and Article 94 turnover enter the numerator; Article 91 and out-of-scope turnover are added to the denominator; the calendar-year result applies in the following year. Inputs are declared by the caller and are not classified from the catalogs. |
| Social contributions (CNSS & AMO) | Primary legal instruments and consolidated social security rates (`social_security_rates.json`) citing Dahir 1-72-184, Décret 2-01-2723, Loi 03-14, Décret 2-73-633 / 2-86-820, Loi 65-00 et Décrets 2-05-734 / 2-14-707 |
| Allocations familiales (CNSS) | Dahir portant loi n° 1-72-184 (articles 40 et 41, article 40 dans sa rédaction issue de la Loi n° 17-02), Décret n° 2-72-541 art. 6 (âges), Décret n° 2-08-358 art. 2 (salaire d'au moins 60 % du SMIG/SMAG) et arts. 1 à 3 (barème de 2008 : 200 DH/36 DH) modifié par les décrets n° 2-19-750 (300 DH/36 DH) et n° 2-23-715 (100 DH pour les rangs 4 à 6 depuis 2023) |
| Registration duties and conservation fees | CGI 2026 arts. 127–155 (BO n° 5487 bis codification) with rates from Lois 38-07 (BO n° 5591 bis), 22-12 (BO n° 6048), 73-16 (BO n° 6577 bis), 115-12 (BO n° 6113 bis), 65-20 (BO n° 6944 bis) and 50-25 (BO n° 7465 bis); Décret n° 2-16-375 (BO n° 6484) for conservation; 4 % built, 5 % vacant land, 6 % fonds de commerce, 0.5 %/1,000 DH capital, 1.5 % + 100 DH conservation (500 DH minimum) |
| Local taxes (TH, TSC, TP, TUB) | Loi n° 47-06 relative à la fiscalité des collectivités territoriales, BO n° 5584 du 6 décembre 2007, arts. 5–10 (TP), 19–32 (TH), 33–38 (TSC) and 39–49 (TUB), pp. 1264–1271; amended by loi n° 07-20, BO n° 7014 du 19 août 2021, p. 1191–1193, and loi n° 14-25, BO n° 7418 du 3 juillet 2025, p. 2233; TH abatement and scale also in the DGI brochure « Taxe d'habitation et taxe de services communaux ». The valeur locative is set by the commune's recensement commission and the TUB tariff by a commune deliberation: both are caller inputs |
| Monthly IR withholding | CGI art. 73-I (annual barème divided by twelve) and art. 74, with the LF 2010 and LF 2025 scales; monthly professional expenses and family deduction are the annual amounts divided by twelve |
| Code du travail benefits | Loi n° 65-99, arts. 52–53 and 350–356 (BO n° 5167 (8 décembre 2003)); SMIG décrets 2.04.421, 2.08.292, 2.11.247, 2.14.343, 2.19.424, 2.22.606, 2.23.799, 2.24.1122 (2025) and 2.25.983 (2026, BO n° 7469) |
| IR categories | CGI 2026 arts. 12, 25, 28, 30–44, 61–65, 66–69, 73 and 160 bis, read in the 2026 consolidated edition; category parameters start in 2026, professional net-réel income whenever the barème exists (2007 onward) |
| IS and cotisation minimale | CGI 2026 arts. 19 and 144; 20 % / 35 % at 100,000,000 DH / 40 % financial, CM 0.25 % / 0.15 % with a 3,000 DH floor; see [`impot-societes.md`](impot-societes.md) |
| Aide sociale directe (ASD) | Loi n° 58-23 (BO n° 7253), Décrets n° 2-23-1067 / 2-23-1068, 2-24-706 (BO n° 7321), 2-25-1064 (BO n° 7468), Loi n° 41-26 (BO n° 7523) and Décret n° 2-26-434 (BO n° 7530), with the ANSS published schedules; parameter references carry the BO number and date |
| Stamp duties and insurance contract tax | CGI 2026 arts. 249–253 and 283–284, read in the 2026 consolidated edition (BO n° 7465 bis); parameter references point to the CGI edition and the DGI pages |
| Parameter values | `metadata.reference` (title + href) on each parameter, or on each of its dated values, under `openfisca_morocco/parameters/` — enforced by `openfisca_morocco/tests/test_parameter_provenance.py` |

The corpus is the source of truth for this package: figures are taken from
the consolidated legal corpus, not from memory or from unversioned web pages. Where a
controlling text has not been captured (for example IR before 2007, or the
pre-2025 amendments to other IR categories), the limitation is stated below
rather than guessed.

## Limitations

Stated plainly, because they determine what you may conclude from a simulation:

- **Partial IR categories (IR).** The model covers the professional regimes,
  art. 28 deductions, property gains and foreign income from 2026, but the
  per-client 80,000 DH withholding, the regime option procedures, treaty relief
  and foreign tax credits are not modelled, so this is still not a complete IR.
  See [`impot-revenu-categories.md`](impot-revenu-categories.md).
- **Monthly withholding is a payroll estimate (IR).** The monthly pipeline
  applies the annual barème divided by twelve from 2016, with prorated
  professional expenses and family deductions. For variable pay it does not
  reconcile with the annual assessment: `impot_sur_le_revenu` remains the
  annual tax, and no regularisation or credit for the twelve withholdings is
  modelled. Before 2016, the AMO parameters are not encoded.
- **Code du travail approximations.** `salaire_de_base` is the caller's
  article 353 base; the severance reference is the current month's
  `salaire_brut_global`, not the 52-week average; notice pay, abusive-dismissal
  damages, the 100 % staff-representative increase, the retirement exclusion
  and the loss-of-employment allowance are not modelled. SMAG and part-time
  SMIG prorating are not modelled either. See
  [`code-travail.md`](code-travail.md).
- **Historical IR covers salarial income, plus any professional net-réel
  income you supply.** The 2007–2008, 2009 and 2010–2024 scales,
  professional-expense deduction and family-charge deduction are encoded. The
  historical professional-regime deductions and ceilings are not, and rental,
  capital, property and foreign income start in 2026; those categories raise
  before 2026.
- **Historical payroll contributions start in 2016.** The employee and
  employer CNSS/AMO chains need parameters from 2016-01-01. For 2007–2015,
  supply `cotisations_sociales_obligatoires` explicitly; otherwise the
  contribution layer raises before the IR is calculated. The family-allowance
  benefit amounts start in 2008-07 (Décret 2-08-358); the 6.40 % employer
  contribution rate is encoded from 2009-01-01.
- **CNSS family-allowance eligibility is input-driven.** The model pays only
  when at least one `adults`-role member meets both the wage and affiliation
  conditions, and only for `children`-role members with a known birth date who
  are under 12; 12–20 and declared `enfant_scolarise_cnss` (or its subset
  `enfant_etudes_superieures_cnss`, a study variant); 12–17 and declared
  `enfant_apprenti_cnss`; or disabled (`enfant_handicape_cnss`, asserted by the
  caller to date from before the applicable age limit) and without income
  (`enfant_handicape_sans_revenu_cnss`). The wage condition of Décret n° 2-08-358
  art. 2 (monthly salary at least 60 % of the SMIG) is modelled by
  `remplit_condition_salaire_af` from `salaire_brut` and the non-agricultural
  monthly SMIG; the SMAG and special agricultural schemes are not modelled. The
  108-day affiliation condition is exposed as the input
  `remplit_condition_108_jours_af` (true by default) because the model cannot
  infer it from its data. Moroccan residence, the under-12 “charge exclusive et
  effective” condition, the father-income condition of loi n° 07-92 art. 21 for
  a disabled child and the art. 6(e) girl/sister case are not modelled. A child
  without a birth date defaults to 1970 and is excluded from the age-based
  bands; the disability branch can still apply. Dependent adults and disabled
  children must be placed in the `children` role.
- **CNSS family-allowance amounts before 2008-07 are not modelled.** The package
  starts with the 2008-07 schedule fixed by Décret n° 2-08-358 (200 DH for ranks
  1–3, 36 DH for ranks 4–6, so the 200 DH first-tier amount of that schedule is
  encoded); the earlier 1972 schedule under Décret n° 2-79-691 is not encoded.
  The 300 DH amount for ranks 1–3 applies from 2019-07 under Décret n° 2-19-750.
  The six-child cap is applied from 2008-07, where the modelled series starts;
  visual verification of BO n° 5266 (pp. 2057–2058) confirmed that Loi n° 17-02
  (dahir n° 1-04-127 of 4 November 2004) only amended the double-payment
  prohibition clause in Dahir 1-72-184 art. 40, and that the six-child cap
  itself predates it in Dahir portant loi n° 1-72-184 (BO n° 3121 of 23 August
  1972).
- **CNSS family-allowance amounts changed in 2023.** The 4th–6th child amount
  is 36 DH/month from 2008-07 to 2022-12 and 100 DH/month from 2023-01-01,
  following the retroactive effect of Décret n° 2-23-715 (BO n° 7453); the
  maximum for six children is 708 DH/month from 2008-07 and 1,200 DH/month
  from 2023.
- **Professional-expense special categories are not modelled.** Every salaried
  person gets the general 20 % / 35 % / 25 % rate; the art. 59 B/C rates for
  casino staff, journalists, sales representatives, merchant navy and similar
  categories are absent. Benefits in cash or in kind are excluded from the
  forfait base (art. 59-I-A).
- **IR before 2007 is not modelled.** Earlier IGR scales, rates and thresholds
  are not encoded; an IR simulation for 2006 or before raises an error.
- **IS/CM inputs and caller assertions.** `benefice_fiscal` is supplied, not
  reconstructed; the three-year condition, the 35 % exclusions, the CM start-up
  exemption, the microfinance five-year exclusion and the 4 % IR-profession CM
  rate are not computed. Money is stored as float32, so a profit within a few
  dirhams of 100,000,000 DH should set `benefice_atteint_100m` explicitly. See
  [`impot-societes.md`](impot-societes.md).
- **TVA category history is snapshot-scoped.** Articles 91, 92 and 99 support
  exact item IDs for editions 2007, 2010, 2014, 2018, 2021, 2024 and 2026; they
  do not classify descriptions or fill the periods between snapshots. The
  separate Article 15 snapshots cover 2004 and 2005, and the LAR Article 101
  snapshot covers 2006. These sources do not establish a continuous
  transaction-to-category history for every month from 2004 onward. See the
  now-closed [#6](https://github.com/MasterSwords1/openfisca-morocco/issues/6)
  and the consolidated legal corpus.
- **Article 100 has bounded coverage.** The model applies its verified specific
  rates from 2007 through 2019. Its pre-2007 predecessor regime is not encoded:
  the 2006 text does contain the same specific rates but numbers them Article
  102, with 99/100/101/102 where 2007+ has 97/98/99/100, so exposing them as
  Article 100 would conflate the two numberings (BO n° 5382 bis). Article 100 was repealed
  in 2020 and later treatment is not inferred from its former rates. Non-zero
  quantities outside the verified interval are flagged.
- **Registration duties model the 2 % surcharge through a single flag.** The
  deed's stated payment modalities, the bank-credit / article 193-deposit
  carve-outs and the share premium are not modelled; see
  [`enregistrement.md`](enregistrement.md).
- **Local taxes model the national framework, not a commune's roll.** The
  TH/TSC/TP rates, scales and floors are the law's; the valeur locative, the
  urban-perimeter classification and the activity class are caller inputs, and
  no commune rate or sample valuation is embedded. The TUB legal bounds are
  parameterised, but its tariff is a commune deliberation supplied by the
  caller, and its article 39 exclusions, article 41–42 exemptions and
  collection are not modelled. The permanent exemptions, the roll's issuance,
  penalties and reliefs, and the 2 %/5-year valuation revision are not
  modelled either. See [`taxes-locales.md`](taxes-locales.md).
- **TVA before 2004 is not modelled.** The rate dataset starts on 1 January
  2004; before that date the rate lookup raises.
- **No import or export VAT.** Domestic VAT is modelled; import/export
  procedures are not. Registration duties and the Article 100 specific rates
  are modelled, with the coverage limits stated above. See the now-closed
  issue [#6](https://github.com/MasterSwords1/openfisca-morocco/issues/6).
- **Aide sociale directe models published rules, not registry membership.** The
  package takes the RSU index and the administrative conditions as inputs; it
  does not compute the index, decide RNP/RSU registration, or reproduce an ANSS
  award. The September, placement and exceptional allowances are separate
  variables, and their entry-into-force months are not prorated. See
  [`aide-sociale-directe.md`](aide-sociale-directe.md).
- **No microdata.** The package computes on situations you provide; it ships no
  survey or administrative dataset. The survey data available for a future
  incidence layer are assessed in
  [microsimulation-assessment.md](../project/microsimulation-assessment.md).
- **Pre-1.0 API.** The package is published on PyPI as `openfisca-morocco`; the
  API may still change until 1.0
  ([#12](https://github.com/MasterSwords1/openfisca-morocco/issues/12)). See
  [development](../guides/development.md) for installation.
