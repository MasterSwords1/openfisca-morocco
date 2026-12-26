# Retirement pensions (CNSS and RCAR)

This page describes the retirement model: what the package computes, what
the caller must supply, and what is out of scope.

## Two schemes, one package

- **CNSS** covers private-sector employees: dahir portant loi n° 1-72-184 of
  27 July 1972 (BO n° 3121, effective `1972-10-01` per art. 87), articles 47
  to 61, as amended by loi n° 02-24 (BO n° 7383) and décret n° 2-25-265
  (BO n° 7399).
- **RCAR** covers public-sector contract staff: dahir portant loi n° 1-77-216
  and its application decree n° 2-77-551 (BO n° 3389 bis, effective `1978-01-13`
  per arts. 63 / 68), modified by decree n° 2-20-935 (BO n° 7036, effective
  `2021-08-19` per art. 4 and BO ar n° 7014).

The two schemes stay in the core package rather than an extension. They are two
statutory base regimes of the same country, like the IR and the IS already
shipped here, and their parameters live in separate files
(`prestations_sociales/retraites/cnss.yaml` and `rcar.yaml`). An extension
package would add an installation step for a household calculation that
already needs the IR pipeline. The decision is recorded here; if the pension
model later grows a career reconstruction engine, it can move to
`openfisca_morocco_pension` without changing the variables' names.

## CNSS

| Element | Rule | Source |
| --- | --- | --- |
| Old-age age | 60 years (55 for miners with five underground years, not modelled) | art. 53 |
| Old-age duration | at least 1 320 days since 1 January 2023 (3 240 days before 2023, and for insured persons born before 1 January 1963 under art. 13) | art. 53, loi 02-24 |
| Old-age rate | 50 % × days / 3 240 (rounded to 2 decimal places) between 1 320 and 3 239 days; 50 % at 3 240 days + 1 % per 216-day period beyond, capped at 70 % | arts. 55-56, décret 2-25-265 art. 1 |
| Invalidity duration | 1 080 days, of which 108 in the twelve months before the incapacity; waived for an accident | art. 47 |
| Invalidity rate | 50 % + 1 % per 216-day period beyond 3 240 days, capped at 70 %; + 10 % of the average salary for permanent third-person assistance | arts. 50-52 |
| Survivors | 1 320 days minimum since 1 January 2023 (3 240 days before; loi 02-24 art. 57 / arts. 11 & 13); 50 % for all spouses together, 50 % per double orphan, 25 % per single orphan; total capped at the deceased's pension, reduced proportionally above it | arts. 57, 60-61, loi 02-24 |
| Minimum pension | 500 DH (`1996-01-01`, décret 2-96-318); 600 DH (`2008-07-01`, décret 2-08-360); 1 000 DH (`2011-07-01`, décret 2-11-342); from 1 January 2023: 1 000 DH for invalidity, and tiered 600 / 700 / 800 / 900 / 1 000 DH for old age | art. 68, décret 2-25-265 art. 2 |
| 2020 revalorisation | + 5 % on pensions in force before 1 January 2020, with a 100 DH monthly floor | décret 2-22-910 |

The reference salary is the average of the salaries subject to contribution
over the best 3 or 5 years (old age, art. 55) or the best 1 or 5 years
(invalidity, art. 50). Those salaries are capped by the CNSS contribution
ceiling (6 000 DH per month, `prestations_sociales/cotisations/cnss.yaml`), so
the reference salary cannot exceed that ceiling.

## RCAR

The RCAR rules implemented here are the ones published on its official
"Régime général" page (updated 1 April 2023) and the 2021 decree:

- minimum 3 years of valid service; normal age 60, early retirement from 55;
- annual pension = min(SAMCR, `salaire_plafond_annuel`) × rate, where SAMCR is
  the revalued average career salary capped at 4× the regime average salary
  (dahir n° 1-77-216 art. 17; décret n° 2-77-551 arts. 28 and 35; décret
  n° 2-20-935 arts. 35 and 36 — official CNRA series encoded from 1978
  [36,000 DH/year] to 2025 [257,328 DH/year], carried forward for 2026 until
  the 2026 ceiling is published) and the rate is 2 % per valid year, plus 1 %
  per validated prior year once the rate exceeds 60 %;
- proportional pension (dahir n° 1-77-216, art. 21): 2 % per valid year at
  age 60 with no flat abatement;
- early pension (décret n° 2-77-551, art. 33): 0.4 % reduction per month before
  60 (max 24 %) from `1978-01-13`, raised by décret n° 2-20-935 (`2021-08-19`)
  to 0.5 % per month capped at 30 % of the normal or proportional allocation;
- invalidity: the years left until 60 are added free, capped at a 60 % rate;
- death: 50 % to the spouses together, 50 % to the orphans;
- below 3 years, a lump-sum *pécule* replaces the pension.

## IR on pensions

The income-tax treatment is documented in
[income categories](impot-revenu-categories.md#pensions-and-life-annuities):
the CNSS and RCAR base pensions are exempt from 2026, other schemes are taxed
after the article 60-I abatement, and the withholding is computed in
`impot_pensions.py`. This page covers the pension amounts only.

## What is not modelled

- **Career reconstruction.** The package does not rebuild a career from
  payroll records. The caller supplies the reference salary and the number of
  valid days or years; the statutes' averaging and validation rules are
  documented above but not computed.
- **Revalorisation of pensions already in payment.** The RCAR annual rate
  (two thirds of salary growth, capped by inflation, floor zero) and the CNSS
  2020 increase are recorded as parameters, but a pension liquidated during
  the simulation is computed from current salaries and does not need past
  indexation. Applying them to a pension in force would need the year the
  pension started and the annual index series; `pension_reference_survivants`
  lets the caller pass an already revalued amount instead.
- **Pécule and capitalisation.** The RCAR lump sum (contributions capitalised
  at 4.75 %) is not computed: it needs the contribution history.
- **CMR and complementary regimes.** Civil-servant pensions (CMR) and the
  RCAR complementary regime or CIMR contracts are separate schemes. Only
  the RCAR general regime and the CNSS base regime are modelled.
- **Work-accident and occupational-disease annuities**, and the
  family-allowance side of the CNSS.
- **The 108-day recent period for invalidity** is an input
  (`jours_assurance_douze_mois_invalidite`), not a reconstruction from a
  payroll history.

## Parameters and dates

Every parameter file is dated in `openfisca_morocco/data/parameter_vintage.json`.
The CNSS rules start on 27 July 1972, the RCAR rules on 4 October 1977, the
minimum pension in 1996 (raised in 2002), the RCAR revision on 27 July 2021 and
the CNSS 2020 revalorisation with effect from 1 January 2020. Simulating a
period before the first encoded date raises `ParameterNotFoundError` instead of
applying an anachronistic rate.
