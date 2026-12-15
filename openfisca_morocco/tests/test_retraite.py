"""Pensions CNSS et RCAR : montants, plafonds et gating temporel."""

import pytest
from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.simulations import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()
PERIOD = "2026-01"


def _person(period=PERIOD, **inputs):
    situation = {
        "persons": {
            "Assure": {
                name: {period if kind != "year" else period[:4]: value}
                for name, (kind, value) in inputs.items()
            }
        }
    }
    return SimulationBuilder().build_from_dict(SYSTEM, situation)


def _birth(age, period=PERIOD):
    year = int(period[:4]) - age
    return ("month", f"{year}-01-01")


def _value(simulation, variable, period=PERIOD):
    return float(simulation.calculate(variable, period)[0])


def test_vieillesse_full_career_is_capped_at_70_percent():
    simulation = _person(
        birth=_birth(60),
        duree_assurance_retraite=("year", 14400),
        salaire_moyen_reference_retraite=("month", 6000),
    )
    assert _value(simulation, "pension_vieillesse_cnss") == pytest.approx(4200)


def test_vieillesse_short_career_gets_the_base_rate():
    simulation = _person(
        birth=_birth(60),
        duree_assurance_retraite=("year", 3240),
        salaire_moyen_reference_retraite=("month", 3000),
    )
    assert _value(simulation, "pension_vieillesse_cnss") == pytest.approx(1500)


def test_vieillesse_one_216_day_tranche_adds_one_point():
    simulation = _person(
        birth=_birth(60),
        duree_assurance_retraite=("year", 3456),
        salaire_moyen_reference_retraite=("month", 3000),
    )
    assert _value(simulation, "pension_vieillesse_cnss") == pytest.approx(1530)


def test_vieillesse_requires_both_age_and_duration():
    too_young = _person(
        birth=_birth(59),
        duree_assurance_retraite=("year", 14400),
        salaire_moyen_reference_retraite=("month", 6000),
    )
    too_short = _person(
        birth=_birth(60),
        duree_assurance_retraite=("year", 3239),
        salaire_moyen_reference_retraite=("month", 6000),
    )
    assert _value(too_young, "pension_vieillesse_cnss") == 0
    assert _value(too_short, "pension_vieillesse_cnss") == 0


def test_minimum_pension_floors_a_low_pension():
    simulation = _person(
        birth=_birth(60),
        duree_assurance_retraite=("year", 3240),
        salaire_moyen_reference_retraite=("month", 100),
    )
    minimum = SYSTEM.parameters(
        PERIOD
    ).prestations_sociales.retraites.cnss.minimum_mensuel
    assert _value(simulation, "pension_vieillesse_cnss") == pytest.approx(minimum)


def test_invalidite_requires_108_days_in_the_last_twelve_months():
    enough = _person(
        birth=_birth(40),
        invalidite_reconnue=("month", True),
        duree_assurance_retraite=("year", 1080),
        jours_assurance_douze_mois_invalidite=("year", 108),
        salaire_moyen_reference_retraite=("month", 2000),
    )
    not_enough = _person(
        birth=_birth(40),
        invalidite_reconnue=("month", True),
        duree_assurance_retraite=("year", 1080),
        jours_assurance_douze_mois_invalidite=("year", 107),
        salaire_moyen_reference_retraite=("month", 2000),
    )
    assert _value(enough, "pension_invalidite_cnss") == pytest.approx(1000)
    assert _value(not_enough, "pension_invalidite_cnss") == 0


def test_invalidite_accident_waives_the_duration_condition():
    simulation = _person(
        birth=_birth(40),
        invalidite_reconnue=("month", True),
        invalidite_origine_accident=("month", True),
        duree_assurance_retraite=("year", 10),
        salaire_moyen_reference_retraite=("month", 2000),
    )
    assert _value(simulation, "pension_invalidite_cnss") == pytest.approx(1000)


def test_invalidite_third_person_adds_ten_percent_of_the_salary():
    simulation = _person(
        birth=_birth(40),
        invalidite_reconnue=("month", True),
        duree_assurance_retraite=("year", 1080),
        jours_assurance_douze_mois_invalidite=("year", 108),
        assistance_tierce_personne=("month", True),
        salaire_moyen_reference_retraite=("month", 2000),
    )
    assert _value(simulation, "pension_invalidite_cnss") == pytest.approx(1200)


def test_survivants_spouse_and_orphans_are_capped_at_the_deceased_pension():
    simulation = _person(
        pension_reference_survivants=("month", 3000),
        nombre_conjoints_survivants=("month", 1),
        nombre_orphelins_pere_et_mere=("month", 1),
        nombre_orphelins_pere_ou_mere=("month", 1),
    )
    # 50 % + 50 % + 25 % = 125 %, reduced proportionally to 100 %.
    assert _value(simulation, "pension_survivants_cnss") == pytest.approx(3000)


def test_survivants_below_the_cap_keep_their_shares():
    simulation = _person(
        pension_reference_survivants=("month", 3000),
        nombre_conjoints_survivants=("month", 1),
        nombre_orphelins_pere_ou_mere=("month", 1),
    )
    assert _value(simulation, "pension_survivants_cnss") == pytest.approx(2250)


def test_rcar_normal_pension():
    simulation = _person(
        type_liquidation_rcar=("year", "normale"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 30),
        age_liquidation_rcar=("year", 60),
    )
    assert _value(simulation, "pension_retraite_rcar") == pytest.approx(6000)


def test_rcar_proportional_pension_has_a_30_percent_abatement():
    simulation = _person(
        type_liquidation_rcar=("year", "proportionnelle"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 21),
        age_liquidation_rcar=("year", 60),
    )
    assert _value(simulation, "pension_retraite_rcar") == pytest.approx(2940)


def test_rcar_early_pension_is_reduced_half_a_point_per_month():
    simulation = _person(
        type_liquidation_rcar=("year", "anticipee"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 30),
        age_liquidation_rcar=("year", 58),
    )
    # 24 months early: 12 % reduction on 72 000 DH a year.
    assert _value(simulation, "pension_retraite_rcar") == pytest.approx(5280)


def test_rcar_invalidity_counts_the_years_left_until_60_and_caps_at_60_percent():
    simulation = _person(
        type_liquidation_rcar=("year", "invalidite"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 10),
        age_liquidation_rcar=("year", 50),
    )
    # 2 % x (10 + 10) = 40 %, below the 60 % cap.
    assert _value(simulation, "pension_retraite_rcar") == pytest.approx(4000)


def test_rcar_invalidity_cap():
    simulation = _person(
        type_liquidation_rcar=("year", "invalidite"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 25),
        age_liquidation_rcar=("year", 55),
    )
    # 2 % x (25 + 5) = 60 %, exactly at the cap.
    assert _value(simulation, "pension_retraite_rcar") == pytest.approx(6000)


def test_rcar_below_three_years_pays_no_pension():
    simulation = _person(
        type_liquidation_rcar=("year", "normale"),
        salaire_annuel_moyen_carriere_rcar=("year", 120000),
        annees_services_valables_rcar=("year", 2),
        age_liquidation_rcar=("year", 60),
    )
    assert _value(simulation, "pension_retraite_rcar") == 0


def test_revalorisation_parameters_are_dated():
    revalorisation = SYSTEM.parameters(
        "2020-01-01"
    ).prestations_sociales.retraites.cnss.revalorisation_2020
    assert revalorisation.taux == pytest.approx(0.05)
    assert revalorisation.minimum_mensuel == 100


def test_a_period_before_the_dahir_raises_instead_of_guessing():
    with pytest.raises(ParameterNotFoundError):
        _ = SYSTEM.parameters(
            "1970-01-01"
        ).prestations_sociales.retraites.cnss.vieillesse.taux_base
