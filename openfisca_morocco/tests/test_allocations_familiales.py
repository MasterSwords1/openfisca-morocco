"""Unit tests for CNSS Family Allowances (Allocations familiales).

Tests the statutory rules encoded from:
- Dahir portant loi n° 1-72-184 du 27 juillet 1972 (articles 40 et 41)
- Décret n° 2-72-541, article 6 (âges limites)
- Décret n° 2-08-358, modifié par les décrets n° 2-19-750 et n° 2-23-715
  (condition de salaire de l'article 2 et montants)
- Historical statutory schedules as a cross-check; the
  amounts and ages follow Décrets 2-08-358 / 2-19-750 / 2-23-715 and 2-72-541
  art. 6.
"""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

import openfisca_morocco

CHILD = {"birth": {"ETERNITY": "2015-01-01"}}


@pytest.fixture
def tbs():
    return openfisca_morocco.CountryTaxBenefitSystem()


def test_family_allowance_grid_parameters(tbs):
    params = tbs.parameters("2025-01").prestations_sociales.allocations_familiales.cnss
    assert params.plafond_enfants == 6
    assert params.montant_enfants_1_a_3 == 300.0
    assert params.montant_enfants_4_a_6 == 100.0
    assert params.part_smig_minimale == 0.6


def test_family_allowances_progression(tbs):
    expected_scale = {
        0: 0.0,
        1: 300.0,
        2: 600.0,
        3: 900.0,
        4: 1000.0,
        5: 1100.0,
        6: 1200.0,
        7: 1200.0,
        10: 1200.0,
    }

    sb = SimulationBuilder()
    households_def = {}
    persons_def = {}

    for count in expected_scale:
        h_id = f"famille_{count}"
        adult_id = f"adult_{count}"
        persons_def[adult_id] = {"salaire_brut": {"2025-01": 3000}}
        child_ids = [f"child_{count}_{i}" for i in range(count)]
        for cid in child_ids:
            persons_def[cid] = dict(CHILD)
        households_def[h_id] = {
            "adults": [adult_id],
            "children": child_ids,
        }

    sim = sb.build_from_entities(
        tbs,
        {
            "households": households_def,
            "persons": persons_def,
        },
    )

    hh = sim.household
    actual_amounts = hh("allocations_familiales", "2025-01")
    actual_counts = hh("nombre_enfants", "2025-01")

    for idx, count in enumerate(expected_scale.keys()):
        assert actual_counts[idx] == count
        assert actual_amounts[idx] == pytest.approx(expected_scale[count], abs=1e-5)


def test_family_allowances_direct_input_override(tbs):
    sb = SimulationBuilder()
    sim = sb.build_from_dict(
        tbs,
        {
            "persons": {"p1": {"salaire_brut": {"2025-01": 3000}}},
            "households": {
                "f1": {"adults": ["p1"], "nombre_enfants": {"2025-01": 5}},
            },
        },
    )
    hh = sim.household
    assert hh("nombre_enfants", "2025-01")[0] == 5
    assert hh("allocations_familiales", "2025-01")[0] == pytest.approx(1100.0, abs=1e-5)


def test_family_allowances_flat_rate_above_smig_threshold(tbs):
    """Statutory check: above 60 % of the SMIG, the allowance is flat rate per child.

    The employer pays 6.40% contribution on gross salary, while the employee receives
    the statutory allowance regardless of whether their gross salary is just above
    the 60 % SMIG threshold (3,000 DH), at the CNSS ceiling (6,000 DH), or high
    above the ceiling (50,000 DH).
    """
    sb = SimulationBuilder()
    sim = sb.build_from_dict(
        tbs,
        {
            "persons": {
                "low": {"salaire_brut": {"2025-01": 3000}},
                "mid": {"salaire_brut": {"2025-01": 6000}},
                "high": {"salaire_brut": {"2025-01": 50000}},
                "c1": dict(CHILD),
                "c2": dict(CHILD),
                "c3": dict(CHILD),
            },
            "households": {
                "h_low": {"adults": ["low"], "children": ["c1"]},
                "h_mid": {"adults": ["mid"], "children": ["c2"]},
                "h_high": {"adults": ["high"], "children": ["c3"]},
            },
        },
    )
    hh = sim.household
    af = hh("allocations_familiales", "2025-01")
    assert af[0] == 300.0
    assert af[1] == 300.0
    assert af[2] == 300.0


def _benefit(tbs, child, period="2025-01"):
    simulation = SimulationBuilder().build_from_dict(
        tbs,
        {
            "persons": {
                "adult": {
                    "birth": {"ETERNITY": "1980-01-01"},
                    "salaire_brut": {period: 3000},
                },
                "child": child,
            },
            "households": {
                "family": {"adults": ["adult"], "children": ["child"]},
            },
        },
    )
    return float(simulation.calculate("allocations_familiales", period)[0])


def test_age_boundaries_and_schooling_branches(tbs):
    assert _benefit(tbs, {"birth": {"ETERNITY": "2013-06-01"}}) == 300  # 11
    assert _benefit(tbs, {"birth": {"ETERNITY": "2013-01-01"}}) == 0  # 12, no flag
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2013-01-01"},
                "enfant_scolarise_cnss": {"2025-01": True},
            },
        )
        == 300
    )
    assert _benefit(tbs, {"birth": {"ETERNITY": "2007-06-01"}}) == 0  # 17, no flag
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2007-06-01"},
                "enfant_apprenti_cnss": {"2025-01": True},
            },
        )
        == 300
    )
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2007-01-01"},
                "enfant_apprenti_cnss": {"2025-01": True},
            },
        )
        == 0
    )  # 18, apprenticeship ends before 18
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2007-01-01"},
                "enfant_scolarise_cnss": {"2025-01": True},
            },
        )
        == 300
    )  # 18, studies continue to 21
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2005-01-01"},
                "enfant_etudes_superieures_cnss": {"2025-01": True},
            },
        )
        == 300
    )  # 20
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2005-01-01"},
                "enfant_scolarise_cnss": {"2025-01": True},
            },
        )
        == 300
    )  # 20, scolarisé
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2004-01-01"},
                "enfant_scolarise_cnss": {"2025-01": True},
            },
        )
        == 0
    )  # 21, scolarisé, excluded
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2007-01-01"},
                "enfant_etudes_superieures_cnss": {"2025-01": True},
            },
        )
        == 300
    )  # 18, higher studies start at 18
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2008-01-01"},
                "enfant_etudes_superieures_cnss": {"2025-01": True},
            },
        )
        == 300
    )  # 17, studies (including higher) up to 21
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2004-01-01"},
                "enfant_etudes_superieures_cnss": {"2025-01": True},
            },
        )
        == 0
    )  # 21, higher studies end before 21


def test_higher_study_flag_is_a_study_variant_from_12(tbs):
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2013-01-01"},
                "enfant_etudes_superieures_cnss": {"2025-01": True},
            },
        )
        == 300
    )


def test_child_born_during_the_month_is_entitled_for_that_month(tbs):
    assert _benefit(tbs, {"birth": {"ETERNITY": "2025-01-15"}}) == 300
    assert _benefit(tbs, {"birth": {"ETERNITY": "2025-02-01"}}) == 0


def test_future_birth_is_not_eligible(tbs):
    assert _benefit(tbs, {"birth": {"ETERNITY": "2030-01-01"}}) == 0


def test_missing_birth_is_excluded_from_age_bands_but_not_from_disability(tbs):
    assert _benefit(tbs, {}) == 0
    assert (
        _benefit(
            tbs,
            {
                "enfant_handicape_cnss": {"2025-01": True},
                "enfant_handicape_sans_revenu_cnss": {"2025-01": True},
            },
        )
        == 300
    )


def test_leap_day_birth_follows_the_month_start_convention(tbs):
    child = {
        "birth": {"ETERNITY": "2004-02-29"},
        "enfant_scolarise_cnss": {
            "2025-01": True,
            "2025-02": True,
            "2025-03": True,
        },
    }
    assert _benefit(tbs, child, "2025-01") == 300  # still 20
    assert _benefit(tbs, child, "2025-02") == 300  # still 20 on 1 February
    assert _benefit(tbs, child, "2025-03") == 0  # 21 after the anniversary


def test_disabled_child_without_age_limit_only_without_income(tbs):
    base = {"birth": {"ETERNITY": "1990-01-01"}}
    assert (
        _benefit(
            tbs,
            {**base, "enfant_handicape_sans_revenu_cnss": {"2025-01": True}},
        )
        == 0
    )
    assert _benefit(tbs, {**base, "enfant_handicape_cnss": {"2025-01": True}}) == 0
    assert (
        _benefit(
            tbs,
            {
                **base,
                "enfant_handicape_cnss": {"2025-01": True},
                "enfant_handicape_sans_revenu_cnss": {"2025-01": True},
            },
        )
        == 300
    )


def test_child_over_21_without_disability_not_eligible(tbs):
    assert _benefit(tbs, {"birth": {"ETERNITY": "2002-06-01"}}) == 0


def test_disabled_adult_in_adult_role_is_not_a_child(tbs):
    simulation = SimulationBuilder().build_from_dict(
        tbs,
        {
            "persons": {
                "adult": {"birth": {"ETERNITY": "1980-01-01"}},
                "disabled_adult": {
                    "birth": {"ETERNITY": "1990-01-01"},
                    "enfant_handicape_cnss": {"2025-01": True},
                    "enfant_handicape_sans_revenu_cnss": {"2025-01": True},
                },
            },
            "households": {
                "family": {"adults": ["adult", "disabled_adult"]},
            },
        },
    )
    assert float(simulation.calculate("nombre_enfants", "2025-01")[0]) == 0


def test_retroactive_100_dh_from_january_2023(tbs):
    cases = [
        ("2022-12", 4, 936.0),
        ("2023-01", 4, 1000.0),
        ("2022-12", 6, 1008.0),
        ("2023-01", 6, 1200.0),
    ]
    for period, count, expected in cases:
        simulation = SimulationBuilder().build_from_dict(
            tbs,
            {
                "persons": {"adult": {"salaire_brut": {period: 3000}}},
                "households": {
                    "family": {
                        "adults": ["adult"],
                        "nombre_enfants": {period: count},
                    }
                },
            },
        )
        assert float(
            simulation.calculate("allocations_familiales", period)[0]
        ) == pytest.approx(expected)


def test_disabled_child_12_to_17_eligible_without_schooling(tbs):
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2010-01-01"},
                "enfant_handicape_cnss": {"2025-01": True},
                "enfant_handicape_sans_revenu_cnss": {"2025-01": True},
            },
        )
        == 300
    )


def test_twelve_year_old_apprentice_eligible(tbs):
    assert (
        _benefit(
            tbs,
            {
                "birth": {"ETERNITY": "2013-01-01"},
                "enfant_apprenti_cnss": {"2025-01": True},
            },
        )
        == 300
    )


def test_child_born_on_last_day_of_month_eligible(tbs):
    assert _benefit(tbs, {"birth": {"ETERNITY": "2025-01-31"}}) == 300


def test_wage_condition_threshold_and_108_day_input(tbs):
    part = tbs.parameters(
        "2025-01"
    ).prestations_sociales.allocations_familiales.cnss.part_smig_minimale
    smig = tbs.parameters("2025-01").code_travail.smig.smig_mensuel
    threshold = float(part * smig)

    def allowance(salaire, jours=True):
        simulation = SimulationBuilder().build_from_dict(
            tbs,
            {
                "persons": {
                    "adult": {
                        "salaire_brut": {"2025-01": salaire},
                        "remplit_condition_108_jours_af": {"2025-01": jours},
                    },
                    "child": dict(CHILD),
                },
                "households": {
                    "family": {"adults": ["adult"], "children": ["child"]},
                },
            },
        )
        return float(simulation.calculate("allocations_familiales", "2025-01")[0])

    assert allowance(threshold) == 300.0
    assert allowance(threshold - 0.01) == 0.0
    assert allowance(threshold, jours=False) == 0.0


@pytest.mark.parametrize(
    ("period", "rangs_1_a_3", "rangs_4_a_6"),
    [
        ("1979-01", 36, 36),  # décret 2-78-622, BO 3469 p. 258
        ("1987-12", 36, 36),
        ("1988-01", 54, 36),  # décret 2-87-745, BO 3923 p. 47
        ("1991-01", 80, 36),  # décret 2-91-51, BO 4088 p. 105
        ("1994-06", 80, 36),
        ("1994-07", 100, 36),  # décret 2-94-529, BO 4268 p. 401-402
        ("1996-07", 150, 36),  # décret 2-96-808, BO 4436 p. 785-786
        ("2008-06", 150, 36),
        ("2008-07", 200, 36),  # décret 2-08-358, BO 5649 p. 2235
    ],
)
def test_family_allowance_amounts_history(tbs, period, rangs_1_a_3, rangs_4_a_6):
    params = tbs.parameters(period).prestations_sociales.allocations_familiales.cnss
    assert params.montant_enfants_1_a_3 == rangs_1_a_3
    assert params.montant_enfants_4_a_6 == rangs_4_a_6


def test_agricultural_wage_condition_uses_60_percent_smag(tbs):
    """Décret n° 2-08-358 art. 2: agricultural workers use 60 % of monthly SMAG."""
    # April 2026: SMAG = 97.44 * 26 = 2,533.44 -> 60% = 1,520.064 DH
    # (vs non-agricultural SMIG = 3,422.72 -> 60% = 2,053.632 DH).
    smag_threshold_apr = float(
        0.6 * tbs.parameters("2026-04").code_travail.smag.smag_mensuel
    )
    # March 2026 still uses April 2025 SMAG (93.00 * 26 = 2,418.00 -> 60% = 1,450.80 DH).
    smag_threshold_mar = float(
        0.6 * tbs.parameters("2026-03").code_travail.smag.smag_mensuel
    )
    assert smag_threshold_mar == pytest.approx(1450.80, abs=0.01)
    assert smag_threshold_apr == pytest.approx(1520.064, abs=0.01)

    sim = SimulationBuilder().build_from_dict(
        tbs,
        {
            "persons": {
                "agri_ok": {
                    "salaire_brut": {"2026-04": 1600.0},
                    "secteur_agricole": {"2026-04": True},
                },
                "agri_low": {
                    "salaire_brut": {"2026-04": 1500.0},
                    "secteur_agricole": {"2026-04": True},
                },
                "non_agri_same_wage": {
                    "salaire_brut": {"2026-04": 1600.0},
                    "secteur_agricole": {"2026-04": False},
                },
                "c1": dict(CHILD),
                "c2": dict(CHILD),
                "c3": dict(CHILD),
            },
            "households": {
                "h_agri_ok": {"adults": ["agri_ok"], "children": ["c1"]},
                "h_agri_low": {"adults": ["agri_low"], "children": ["c2"]},
                "h_non_agri": {"adults": ["non_agri_same_wage"], "children": ["c3"]},
            },
        },
    )
    assert list(sim.calculate("allocations_familiales", "2026-04")) == pytest.approx(
        [300.0, 0.0, 0.0]
    )

    # March 2026 boundary: 1,500 DH passes 60% SMAG in March (1,450.80) but fails in April (1,520.06).
    sim_mar = SimulationBuilder().build_from_dict(
        tbs,
        {
            "persons": {
                "agri": {
                    "salaire_brut": {"2026-03": 1500.0, "2026-04": 1500.0},
                    "secteur_agricole": {"2026-03": True, "2026-04": True},
                },
                "c": dict(CHILD),
            },
            "households": {"h": {"adults": ["agri"], "children": ["c"]}},
        },
    )
    assert float(sim_mar.calculate("allocations_familiales", "2026-03")[0]) == 300.0
    assert float(sim_mar.calculate("allocations_familiales", "2026-04")[0]) == 0.0


@pytest.mark.parametrize(
    ("period", "seuil"),
    [
        ("1979-01", 80.0),  # décret 2-78-622, art. 2, BO 3469 p. 258
        ("2002-02", 80.0),
        ("2002-04", 500.0),  # décret 2-01-2722, BO 4988 p. 159 (21 mars 2002)
        ("2008-06", 500.0),
    ],
)
def test_family_allowance_fixed_wage_condition_before_2008(tbs, period, seuil):
    """Avant 2008-07 : salaire minimum fixe ; allocation simulable depuis 1979."""
    from openfisca_core.simulation_builder import SimulationBuilder

    def allowance(salaire):
        simulation = SimulationBuilder().build_from_entities(
            tbs,
            {
                "persons": {
                    "adult": {"salaire_brut": {period: salaire}},
                    "child": {"birth": {"ETERNITY": f"{int(period[:4]) - 3}-01-01"}},
                },
                "households": {"family": {"adults": ["adult"], "children": ["child"]}},
            },
        )
        return float(simulation.calculate("allocations_familiales", period)[0])

    montant = float(
        tbs.parameters(
            period
        ).prestations_sociales.allocations_familiales.cnss.montant_enfants_1_a_3
    )
    assert allowance(seuil) == montant
    assert allowance(seuil - 0.01) == 0.0
