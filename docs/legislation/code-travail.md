# Code du travail: pay items, overtime, paid leave and SMIG

This page documents the labour-code pay items computed on the `Person` entity
for **monthly** or **annual** periods from **July 2004**:

- the statutory **seniority bonus** (*prime d'ancienneté*, art. 350);
- the statutory **severance pay** (*indemnité de licenciement*, arts. 52–53);
- **overtime** pay and its annual cap (arts. 196–202, décret n° 2-04-570);
- **paid leave** accrual (arts. 231–232, 238);
- the **SMIG** floor and a compliance check (art. 356).

The rules are encoded from Loi n° 65-99 portant Code du travail (BO n° 5167 du
8 décembre 2003, complété par le BO n° 5210) and décret n° 2-04-570 du
29 décembre 2004 (BO n° 5280). The Code entered into force on **8 June 2004**,
six months after publication (article 589); the model starts in July 2004, the
first full month and the start of the SMIG series. The SMIG series is taken from the decrees fixing
the non-agricultural minimum wage, including décret n° 2.24.1122 for 2025
(BO n° 7367) and décret n° 2.25.983 for 2026 (BO n° 7469).

## Gross pay and taxable pay

`salaire_brut_global` is the CGI article 56 gross salary. When it is not
supplied directly, it is assembled from:

```
salaire_brut_global = salaire_de_base
                    + prime_anciennete_legale
                    + remuneration_heures_supplementaires
                    + avantages_en_nature
                    + indemnite_frais_professionnels
```

Each item enters a different base:

| Item | Gross (`salaire_brut_global`) | IR base (`salaire_brut_imposable`) | Forfait base (art. 59) | CNSS base (`salaire_brut`) |
|---|---|---|---|---|
| `salaire_de_base` | yes | yes | yes | caller |
| `prime_anciennete_legale` | yes | yes | yes | caller |
| `remuneration_heures_supplementaires` | yes | yes | yes | caller |
| `avantages_en_nature` | yes (art. 56) | yes (art. 56) | **no** (art. 59-I-A) | caller |
| `indemnite_frais_professionnels` | yes | **no** (art. 57-1°) | no | caller |
| `elements_exoneres` | caller | **no** (art. 57) | no | caller |

`salaire_brut` (the CNSS/AMO base) is always a caller input: the package does
not derive it from the gross. Dahir n° 1-72-184 art. 19 bases contributions on
all remuneration, including allowances, bonuses, gratuities and benefits in
cash or kind, with no expense-allowance exclusion. The caller is responsible
for its own ceiling and exclusions.

`salaire_brut_imposable` is the annual gross minus `elements_exoneres` and the
justified expense allowance. `frais_professionnels` (annual) and
`frais_professionnels_mensuel` then apply the article 59 rates to that taxable
base **minus the benefits in kind**, because article 59-I-A excludes
"avantages en argent ou en nature" from the forfait base.

## Seniority bonus

Article 350 sets step rates, not marginal rates. The rate applies to the whole
base once the threshold is reached:

| Service | Rate |
|---|---|
| less than 2 years | 0 % |
| 2 years | 5 % |
| 5 years | 10 % |
| 12 years | 15 % |
| 20 years | 20 % |
| 25 years | 25 % |

The base is `salaire_de_base`. Article 353 defines the legal base as salary,
accessories and overtime increases, excluding family allowances, tips (except
for employees paid only in tips), gratuities, profit sharing, expense
reimbursements and similar items. The package does not decompose those
elements: the caller aggregates the article 353 base in `salaire_de_base`.

The bonus is one of the components of `salaire_brut_global` (see
[Gross pay and taxable pay](#gross-pay-and-taxable-pay)), so it automatically
enters the IR and monthly-withholding pipelines. If the caller supplies
`salaire_brut_global` directly, that input overrides the formula and must
already include the bonus. The bonus is not added to `salaire_brut`, the
CNSS/AMO base; include it there as well when it is subject to contributions.

## Severance pay

Article 52 opens the right after **six months** in the same enterprise. Article
53 grants, for each year or fraction of a year of effective service:

| Service | Hours of salary per year |
|---|---|
| first 5 years | 96 |
| years 6 to 10 | 144 |
| years 11 to 15 | 192 |
| beyond 15 years | 240 |

A fraction of a year counts as a full year. The model uses:

```
heures = 96 × min(years, 5)
       + 144 × min(max(years − 5, 0), 5)
       + 192 × min(max(years − 10, 0), 5)
       + 240 × max(years − 15, 0)
indemnite_licenciement_legale = heures × max(salaire_brut_global, smig_mensuel) / 191
```

The right is conditioned on `licenciement_sans_faute`: a dismissal for grave
misconduct (art. 61) produces no statutory indemnity. Article 56 floors the
reference salary at the SMIG.

## SMIG, SMAG and historical textile SMIG

`smig_horaire` and `smig_mensuel` are dated from July 2004. The monthly amount
is the hourly rate × 191 hours. At the time of writing:

| From | Hourly (MAD) | Monthly, 191 h (MAD) |
|---|---|---|
| 2023-09-01 | 16.29 | 3 111.39 |
| 2025-01-01 | 17.10 | 3 266.10 |
| 2026-01-01 | 17.92 | 3 422.72 |

`salaire_conforme_smig` is a monthly boolean comparing `salaire_brut_global`
with `smig_mensuel`. At the exact centime the check allows a half-centime
numerical tolerance: an annual amount divided by twelve can be stored a
fraction below the published monthly SMIG in float32. The tolerance cannot
flip a verdict at a whole centime.

`code_travail.smag` encodes the agricultural minimum daily cash wage
(`smag_journalier`, 2004–2026, excluding benefits in kind per art. 357) and its
26-day monthly reference (`smag_mensuel = smag_journalier × 26`, modelling
convention aligned with art. 184's 2 496 h/year and CNSS practice). Note that
the 2025 and 2026 decrees stagger SMAG increases to **1 April** (`93.00 DH/day`
on `2025-04-01`, `97.44 DH/day` on `2026-04-01`). `salaire_conforme_smag`
checks `salaire_brut_global − max(avantages_en_nature, 0)` against
`smag_mensuel`, and setting `secteur_agricole = True` switches the CNSS family
allowance 60 % floor (`remplit_condition_salaire_af`) to `smag_mensuel`
(Décret n° 2-08-358, art. 2).

`code_travail.smig_textile` preserves the historical 2008–2013 transitional
textile and clothing sector hourly rates (Décrets n° 2-08-292 art. 3 and
n° 2-11-247 art. 3), deactivated from `2014-07-01` upon permanent convergence
with the general SMIG (Décret n° 2-14-343).

## Overtime

Overtime pay is built from four hour inputs, one per article 201 band:

| Variable | Band | Increase |
|---|---|---|
| `heures_supplementaires_jour` | 6 h–21 h, working day | 25 % |
| `heures_supplementaires_nuit` | 21 h–6 h, working day | 50 % |
| `heures_supplementaires_repos_jour` | 6 h–21 h, weekly rest day | 50 % |
| `heures_supplementaires_repos_nuit` | 21 h–6 h, weekly rest day | 100 % |

The bands are those of non-agricultural activities (5 h–20 h / 20 h–5 h in
agriculture). The hourly rate is the article 202 base divided by 191 monthly
hours (art. 238):

```
taux_horaire = assiette_heures_supplementaires / 191
remuneration = (hours × taux_horaire) + (hours × taux_horaire × increase)
```

`assiette_heures_supplementaires` is the caller's aggregation of salary and
accessories, excluding family allowances, tips and expense reimbursements
(art. 202). The annual cap is a boolean, not a hard stop:
`heures_supplementaires_annuelles` sums the four bands over the year and
`heures_supplementaires_conformes` compares it with 80 hours, or 100 hours when
`accord_delegues_heures_supplementaires` is true (décret n° 2-04-570, art. 2).
Overtime beyond the cap is still paid; the boolean reports the breach.

## Paid leave

`conges_jours_acquis` (annual) accrues, per month of service, 1.5 working days
after six months of service, or 2 days for an employee under 18 (art. 231).
Each complete five-year period of service adds 1.5 days, and the total is
capped at 30 days (art. 232). The formula assumes a full year of service and a
leave year aligned with the calendar year; it does not reconstruct hire dates.
The leave indemnity (arts. 249–250), equal to the pay the employee would have
received, including benefits in kind, is not computed: it is a payment for
leave months without work, outside the scope of a monthly payroll model.

## Example

```python
from openfisca_core.simulations import SimulationBuilder
from openfisca_morocco import CountryTaxBenefitSystem

tbs = CountryTaxBenefitSystem()
simulation = SimulationBuilder().build_from_dict(
    tbs,
    {
        "persons": {
            "Salarie": {
                "salaire_de_base": {"2025-01": 6000},
                "anciennete_annees": {"2025-01": 6},
                "licenciement_sans_faute": {"2025-01": True},
            }
        }
    },
)

print(simulation.calculate("prime_anciennete_legale", "2025-01"))  # [600.]
print(simulation.calculate("salaire_brut_global", "2025-01"))  # [6600.]
print(simulation.calculate("indemnite_licenciement_legale", "2025-01").round(2))
# [21562.3]
print(simulation.calculate("salaire_conforme_smig", "2025-01"))  # [ True]
```

An annual `salaire_de_base` is divided over the months like the other salary
inputs.

## Limitations

- **Article 353 base is caller-built.** The package does not sort salary
  components into the included and excluded categories; `salaire_de_base` is
  the caller's aggregation.
- **Severance reference is the current month.** The model uses the month's
  `salaire_brut_global`, not the average of the 52 weeks before termination
  (art. 55). With constant pay the two coincide.
- **Set the dismissal flag for the termination month.** `indemnite_licenciement_legale`
  is a normal monthly variable; `licenciement_sans_faute` should be true only
  for the month in which the contract ends, not for the whole employment.
- **Only the statutory indemnity.** Notice pay, damages for abusive dismissal
  and the loss-of-employment allowance (the art. 59 items, subject to the
  art. 60 retirement exclusion) and the 100 % increase for staff
  representatives (art. 58) are not modelled.
- **Seniority is an input.** `anciennete_annees` is supplied by the caller;
  service periods assimilated by arts. 351–352 are not reconstructed from
  hire dates.
- **Contractual seniority schemes.** Article 350 does not apply when the
  contract, internal rules or collective agreement already base pay on
  seniority. The model always applies the statutory steps, so a caller in that
  case should supply `salaire_brut_global` directly instead of
  `salaire_de_base`; the direct input overrides the bonus formula.
- **Non-agricultural overtime bands and full-time schedule.** SMAG and the
  agricultural CNSS family-allowance floor are modelled, but agricultural
  overtime night bands (20 h–5 h), seasonal 6-month averaging for family
  allowances (Décret 2-08-358 art. 2 al. 2), and part-time prorating are not.
- **Overtime cap is reported, not enforced.** `heures_supplementaires_conformes`
  is a boolean; the model does not refuse or reprice hours beyond the cap.
- **Paid leave is accrual only.** `conges_jours_acquis` assumes a full year of
  service in a calendar leave year; it does not track leave taken, and the
  leave indemnity (arts. 249–250) is not computed.
- **Benefits in kind and allowances are inputs.** `avantages_en_nature` is the
  employer's real-value assessment (art. 58-I); `indemnite_frais_professionnels`
  must contain only the justified fraction. The package cannot verify either.
- **The CNSS base is caller-built.** `salaire_brut` is not derived from the
  gross; see [Gross pay and taxable pay](#gross-pay-and-taxable-pay).
- **Monthly withholding is a payroll estimate.** The pay items feed
  `salaire_brut_global`, but the annual IR assessment and the monthly
  withholding keep the limits described in [coverage](coverage.md).
