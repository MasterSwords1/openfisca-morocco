# Unemployment benefit (IPE)

This page documents the *indemnité pour perte d'emploi* (IPE) served by the
CNSS, modelled on the `Person` entity for **monthly** periods from
**December 2014**.

The rules are encoded from the dahir portant loi n° 1-72-184 relatif au régime
de sécurité sociale, chapter IV bis (articles 46 bis to 46 quinquies) added by
loi n° 03-14 (BO n° 6292 du 18 septembre 2014, p. 4086, effective 1 December 2014). The implementing decree
for the IPE contribution rate is décret n° 2-14-14 (BO ar n° 6317 du 15 décembre 2014, p. 8410). The contribution that finances
the benefit is separately modelled in `cotisations_sociales.py`.

## Eligibility

Article 46 bis opens the right to an insured person who:

- lost their job **involuntarily** (`perte_emploi_involontaire`);
- proves **780 insured days** over the 36 months before the loss, including
  **260 days** over the last 12 months (`jours_assurance_ipe_36_mois`,
  `jours_assurance_ipe_12_mois`). Voluntary-insurance days do not count, so
  the caller must exclude them;
- is **registered as a job seeker** with the ANAPEC (`inscrit_anapec`);
- is **fit for work** (`apte_au_travail`, true by default).

Article 64 of the same dahir excludes holders of an invalidity or old-age
pension (`titulaire_pension_invalidite_vieillesse`). A return to employment
ends the entitlement (`reprise_emploi`, article 46 quinquies).

`eligible_ipe` combines those conditions with the duration window: the
benefit is served from the month of the job loss, for six months.

## Amount

Article 46 ter sets the benefit at **70 %** of the average monthly declared
salary over the 36 months preceding the loss
(`salaire_moyen_ipe_36_mois`), **capped at the legal minimum wage**
(`smig_mensuel`, the non-agricultural SMIG from `code_travail/smig.yaml`):

```
salaire_reference_ipe = min(0.70 × salaire_moyen_ipe_36_mois, smig_mensuel)
indemnite_perte_emploi_mensuelle =
    eligible_ipe ? salaire_reference_ipe : 0
```

With the 2026 SMIG of 3 422,72 DH, the cap is reached from an average salary
of 4 889,60 DH. There is **no waiting period and no degressivity**: the law
fixed a flat six-month benefit, so the same amount is served every eligible
month (`mois_restants_ipe` counts the monthly payments left, current month
included).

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
                "salaire_moyen_ipe_36_mois": {"2026-03": 4000},
                "jours_assurance_ipe_36_mois": {"2026-03": 780},
                "jours_assurance_ipe_12_mois": {"2026-03": 260},
                "perte_emploi_involontaire": {"2026-03": True},
                "inscrit_anapec": {"2026-03": True},
                "date_perte_emploi": {"ETERNITY": "2026-03-10"},
            }
        }
    },
)

print(simulation.calculate("eligible_ipe", "2026-03"))  # [ True]
print(simulation.calculate("salaire_reference_ipe", "2026-03"))  # [2800.]
print(simulation.calculate("mois_restants_ipe", "2026-03"))  # [6]
```

## Limitations

- **The salary history is an input.** `salaire_moyen_ipe_36_mois` is the
  average declared salary over 36 months; the package does not rebuild it from
  monthly CNSS declarations.
- **Insured days are inputs.** `jours_assurance_ipe_36_mois` and
  `jours_assurance_ipe_12_mois` are supplied by the caller, who must exclude
  voluntary-insurance days; no contribution record is reconstructed.
- **The 60-day filing deadline is not modelled.** Missing it forfeits the
  right, but it depends on the filing date, which is not an input; the
  parameter `delai_demande_jours` documents the rule.
- **ANAPEC conduct is not modelled.** Refusing a suitable offer or being
  removed from the register is represented only indirectly, through
  `inscrit_anapec` and `apte_au_travail`.
- **Death and successors.** The remainder due to the beneficiaries on the
  death of the insured (article 46 quater) is not modelled.
- **No agricultural variant.** The cap uses the non-agricultural SMIG; the
  agricultural minimum wage (SMAG) is not applied.
- **Month granularity.** The entitlement is counted in whole months from the
  month of the loss; the law starts it the day after the loss, so a partial
  first month is not prorated.
- **The contribution is modelled separately.** `cotisations_sociales.py`
  covers the IPE contribution; this page covers the benefit only.
