"""Every variable with a formula computes for every survey or typical-case year.

Template from the socle (public-policy-guides/core, docs/conventions/tests-modeles.md, decision Q62 a of
26/12/2026), after openfisca-senegal 0.29.17. Depends on openfisca-core only.

Why: a parameter that dies out (null value from a date on) breaks every formula that is not split by
regime; a single typical-case year never sees it.
"""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

# 1. Survey years (ENNVM 2007, ENCDM 2014, ENNVM 2022-23) and typical-case years of the guide and the
#    lab (2024 to 2026).
YEARS = ["2007", "2014", "2022", "2024", "2025", "2026"]

# 2. Variables whose input comes from another package: none.
OUTSIDE_MODEL: set[str] = set()

# 2 bis. Known gaps, as a ratchet: {cause: (defect or gap, {year: variables that fail})}. The test fails on a
#    new error AND on a gap that disappears (then remove it here). Each entry is a debt of the model.
KNOWN_GAPS: dict[str, tuple[str, dict[str, list[str]]]] = {
    "Monthly IR withholding is only modelled from 2016; the AMO p": (
        "lacune : retenue à la source mensuelle non modélisée avant 2016 (erreur explicite du modèle)",
        {
            "2007": [
                "ir_brut_mensuel",
                "ir_prelevement_source_mensuel",
                "salaire_net_a_payer",
                "salaire_net_imposable_mensuel",
            ],
            "2014": [
                "ir_brut_mensuel",
                "ir_prelevement_source_mensuel",
                "salaire_net_a_payer",
                "salaire_net_imposable_mensuel",
            ],
        },
    ),
    "impot_societes.cotisation_minimale[taux_produits_reduits]": (
        "lacune : taux réduit de la cotisation minimale IS codé seulement depuis 2023",
        {
            "2007": ["cotisation_minimale"],
            "2014": ["cotisation_minimale"],
            "2022": ["cotisation_minimale"],
        },
    ),
    "impot_societes.taux[seuil_taux_eleve]": (
        "lacune : barème de l'IS d'avant la réforme de 2023 non codé",
        {
            "2007": [
                "benefice_atteint_100m",
                "is_du_brut",
                "is_net_a_payer",
                "is_theorique",
                "taux_is_applique",
            ],
            "2014": [
                "benefice_atteint_100m",
                "is_du_brut",
                "is_net_a_payer",
                "is_theorique",
                "taux_is_applique",
            ],
            "2022": [
                "benefice_atteint_100m",
                "is_du_brut",
                "is_net_a_payer",
                "is_theorique",
                "taux_is_applique",
            ],
        },
    ),
    "prestations_sociales.allocations_familiales.cnss[part_smig_minimale]": (
        "lacune : condition de salaire AF avant 2008-07 (résorbée par la PR #241 : retirer cette entrée)",
        {
            "2007": ["allocations_familiales", "remplit_condition_salaire_af"],
        },
    ),
    "prestations_sociales.cotisations.amo.base[employeur]": (
        "lacune : AMO codée seulement depuis 2016 (créée en 2005-2006 : historique à sourcer)",
        {
            "2007": [
                "cotisation_amo_employeur",
                "cotisations_sociales_employeur",
                "cout_employeur",
            ],
            "2014": [
                "cotisation_amo_employeur",
                "cotisations_sociales_employeur",
                "cout_employeur",
            ],
        },
    ),
    "prestations_sociales.cotisations.amo.base[salarie]": (
        "lacune : idem, AMO avant 2016 ; bloque cotisations, IR et revenu net en 2007 et 2014",
        {
            "2007": [
                "complement_cotisation_minimale_ir",
                "cotisation_amo_salarie",
                "cotisations_sociales_obligatoires",
                "cotisations_sociales_salarie",
                "impot_sur_le_revenu",
                "impot_sur_le_revenu_menage",
                "ir_brut",
                "revenu_global_imposable",
                "revenu_imposable_apres_deductions",
                "salaire_net_imposable",
            ],
            "2014": [
                "complement_cotisation_minimale_ir",
                "cotisation_amo_salarie",
                "cotisations_sociales_obligatoires",
                "cotisations_sociales_salarie",
                "impot_sur_le_revenu",
                "impot_sur_le_revenu_menage",
                "ir_brut",
                "revenu_global_imposable",
                "revenu_imposable_apres_deductions",
                "salaire_net_imposable",
            ],
        },
    ),
    "taxes_locales.taxe_debits_boissons[taux_minimum]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taxe_debits_boissons"],
        },
    ),
    "taxes_locales.taxe_habitation[abattement_residence_principale]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taxe_habitation", "taxe_services_communaux"],
        },
    ),
    "taxes_locales.taxe_professionnelle[taux_classe_1]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taxe_professionnelle"],
        },
    ),
    "taxes_locales.taxe_sejour.tarif_communal.luxe[minimum]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taxe_sejour"],
        },
    ),
    "taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal.zone_immeuble[maximum]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taux_tub_legal_maximum"],
        },
    ),
    "taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal.zone_immeuble[minimum]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": [
                "taux_communal_tub_dans_intervalle_legal",
                "taux_tub_legal_minimum",
            ],
        },
    ),
    "taxes_locales.taxe_terrains_urbains_non_batis[franchise]": (
        "lacune : fiscalité locale antérieure à la loi 47-06 (2008) non codée",
        {
            "2007": ["taxe_terrains_urbains_non_batis"],
        },
    ),
}

# 3. One mode: the model has no net-to-gross inversion.
MODES = {"direct": {}}

# 4. Monthly gross wage of the first person, and the person-level case that changes the scale
#    (agricultural sector: SMAG instead of SMIG). Both are monthly inputs, set on January.
INCOMES = {"direct": {"salaire_brut": 10_000.0}}
PERSON_CASES = {
    "non_agricultural": {"secteur_agricole": False},
    "agricultural": {"secteur_agricole": True},
}


def _situation(mode: str, year: str, case: dict) -> dict:
    """Couple with one child, and a company to which the first adult belongs."""
    person = {
        name: {f"{year}-01": value} for name, value in {**INCOMES[mode], **case}.items()
    }
    return {
        "persons": {
            "a": person,
            "b": {},
            "c": {"birth": {"ETERNITY": f"{int(year) - 5}-01-01"}},
        },
        "households": {"h": {"adults": ["a", "b"], "children": ["c"]}},
        "companies": {"e": {"membres": ["a"]}},
    }


@pytest.mark.parametrize("case", sorted(PERSON_CASES))
@pytest.mark.parametrize("year", YEARS)
@pytest.mark.parametrize("mode", sorted(MODES))
def test_every_formula_computes(mode, year, case):
    tbs = CountryTaxBenefitSystem(**MODES[mode])
    simulation = SimulationBuilder().build_from_entities(
        tbs, _situation(mode, year, PERSON_CASES[case])
    )
    errors = {}
    for name, variable in sorted(tbs.variables.items()):
        if not variable.formulas or name in OUTSIDE_MODEL:
            continue
        period = (
            year if variable.definition_period in ("year", "eternity") else f"{year}-01"
        )
        try:
            simulation.calculate(name, period)
        except Exception as error:  # noqa: BLE001 - every failure is reported, none stops the scan
            errors[name] = f"{type(error).__name__}: {error}"[:200]
    expected = {
        name for _, by_year in KNOWN_GAPS.values() for name in by_year.get(year, ())
    }
    new = {name: message for name, message in errors.items() if name not in expected}
    closed = sorted(expected - set(errors))
    assert not new, f"new errors: {new}"
    assert not closed, f"gaps closed, remove them from KNOWN_GAPS: {closed}"
