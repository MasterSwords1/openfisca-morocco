"""Code du travail — prime d'ancienneté, indemnité de licenciement et SMIG."""

import pytest
from openfisca_core.simulations import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

TBS = CountryTaxBenefitSystem()


def simulate(person, period="2025-01"):
    return SimulationBuilder().build_from_dict(TBS, {"persons": {"worker": person}})


@pytest.mark.parametrize(
    ("anciennete", "taux"),
    [
        (1.99, 0.0),
        (2, 0.05),
        (4.99, 0.05),
        (5, 0.10),
        (11.99, 0.10),
        (12, 0.15),
        (19.99, 0.15),
        (20, 0.20),
        (24.99, 0.20),
        (25, 0.25),
    ],
)
def test_seniority_bonus_rate_at_each_threshold(anciennete, taux):
    simulation = simulate(
        {
            "salaire_de_base": {"2025-01": 6000},
            "anciennete_annees": {"2025-01": anciennete},
        }
    )

    assert simulation.calculate("prime_anciennete_legale", "2025-01")[
        0
    ] == pytest.approx(6000 * taux, abs=0.01)


@pytest.mark.parametrize(
    ("anciennete", "heures"),
    [
        (0.49, 0),
        (0.5, 96),
        (5, 480),
        (6, 624),
        (10, 1200),
        (11, 1392),
        (15, 2160),
        (16, 2400),
        (21, 3600),
        (26, 4800),
    ],
)
def test_severance_hours_per_bracket(anciennete, heures):
    # Set the gross salary directly so the seniority bonus does not change the
    # hourly reference; this isolates the article 53 hour schedule.
    simulation = simulate(
        {
            "salaire_brut_global": {"2025-01": 6000},
            "anciennete_annees": {"2025-01": anciennete},
            "licenciement_sans_faute": {"2025-01": True},
        }
    )

    hourly = 6000 / 191
    assert simulation.calculate("indemnite_licenciement_legale", "2025-01")[
        0
    ] == pytest.approx(heures * hourly, abs=0.05)


def test_severance_requires_six_months_and_a_non_fault_dismissal():
    for anciennete, sans_faute, expected in [
        (0.49, True, 0),
        (0.5, True, 96 * 6000 / 191),
        (6, False, 0),
    ]:
        simulation = simulate(
            {
                "salaire_brut_global": {"2025-01": 6000},
                "anciennete_annees": {"2025-01": anciennete},
                "licenciement_sans_faute": {"2025-01": sans_faute},
            }
        )
        assert simulation.calculate("indemnite_licenciement_legale", "2025-01")[
            0
        ] == pytest.approx(expected, abs=0.05)


def test_severance_is_floored_at_the_smig():
    simulation = simulate(
        {
            "salaire_brut_global": {"2025-01": 2000},
            "anciennete_annees": {"2025-01": 1},
            "licenciement_sans_faute": {"2025-01": True},
        }
    )
    assert simulation.calculate("indemnite_licenciement_legale", "2025-01")[
        0
    ] == pytest.approx(96 * 17.10, abs=0.05)

    simulation = simulate(
        {
            "salaire_brut_global": {"2026-01": 3000},
            "anciennete_annees": {"2026-01": 1},
            "licenciement_sans_faute": {"2026-01": True},
        }
    )
    assert simulation.calculate("indemnite_licenciement_legale", "2026-01")[
        0
    ] == pytest.approx(96 * 17.92, abs=0.05)


def test_smig_compliance_threshold():
    for period, salary, expected in [
        ("2025-01", 3266.10, True),
        ("2025-01", 3266.09, False),
        ("2026-01", 3422.72, True),
        ("2026-01", 3422.71, False),
    ]:
        simulation = simulate(
            {"salaire_brut_global": {period: salary}},
            period=period,
        )
        assert (
            bool(simulation.calculate("salaire_conforme_smig", period)[0]) is expected
        )


def test_smig_compliance_with_annual_inputs():
    # Annual inputs are divided by twelve and stored as float32; at the exact
    # centime the division can land a fraction below the SMIG. The compliance
    # check must still return the published verdict.
    for year, monthly, expected in [
        ("2025", 3266.10, True),
        ("2025", 3266.09, False),
        ("2026", 3422.72, True),
        ("2026", 3422.71, False),
    ]:
        simulation = simulate({"salaire_brut_global": {year: monthly * 12}})
        assert (
            bool(simulation.calculate("salaire_conforme_smig", f"{year}-01")[0])
            is expected
        )

    simulation = simulate({"salaire_de_base": {"2025": 3266.10 * 12}})
    assert simulation.calculate("salaire_brut_global", "2025-01")[0] == pytest.approx(
        3266.10, abs=0.001
    )
    assert bool(simulation.calculate("salaire_conforme_smig", "2025-01")[0]) is True


def test_gross_salary_includes_the_legal_seniority_bonus():
    simulation = simulate(
        {
            "salaire_de_base": {"2025-01": 6000},
            "anciennete_annees": {"2025-01": 3},
        }
    )
    assert simulation.calculate("prime_anciennete_legale", "2025-01")[
        0
    ] == pytest.approx(300, abs=0.01)
    assert simulation.calculate("salaire_brut_global", "2025-01")[0] == pytest.approx(
        6300, abs=0.01
    )


def test_direct_gross_salary_input_bypasses_the_bonus_formula():
    # Documented override: an explicit salaire_brut_global wins over the
    # formula, so the caller must include the bonus in that input.
    simulation = simulate(
        {
            "salaire_de_base": {"2025-01": 6000},
            "salaire_brut_global": {"2025-01": 6000},
            "anciennete_annees": {"2025-01": 3},
        }
    )
    assert simulation.calculate("prime_anciennete_legale", "2025-01")[
        0
    ] == pytest.approx(300, abs=0.01)
    assert simulation.calculate("salaire_brut_global", "2025-01")[0] == pytest.approx(
        6000, abs=0.01
    )


def test_annual_base_salary_is_divided_before_the_bonus():
    simulation = simulate(
        {
            "salaire_de_base": {"2025": 72000},
            "anciennete_annees": {"2025-01": 3},
        }
    )
    assert simulation.calculate("salaire_de_base", "2025-01")[0] == pytest.approx(
        6000, abs=0.01
    )
    assert simulation.calculate("prime_anciennete_legale", "2025-01")[
        0
    ] == pytest.approx(300, abs=0.01)


def test_labor_code_before_july_2004_raises():
    simulation = simulate(
        {
            "salaire_de_base": {"2004-06": 6000},
            "anciennete_annees": {"2004-06": 3},
        }
    )
    with pytest.raises(ValueError, match="only modelled from July 2004"):
        simulation.calculate("prime_anciennete_legale", "2004-06")


@pytest.mark.parametrize(
    "period", ["2004-07", "2015-07", "2022-09", "2025-01", "2026-01"]
)
def test_monthly_smig_is_the_hourly_rate_times_191(period):
    params = TBS.parameters(period).code_travail.smig
    assert params.smig_mensuel == pytest.approx(
        round(params.smig_horaire * params.heures_mensuelles, 2), abs=0.01
    )


@pytest.mark.parametrize(
    ("period", "expected_daily"),
    [
        ("2004-06-07", 47.77),
        ("2004-07-01", 50.00),
        ("2008-07-01", 52.50),
        ("2009-07-01", 55.12),
        ("2011-07-01", 60.63),
        ("2012-07-01", 63.39),
        ("2014-07-01", 66.56),
        ("2015-07-01", 69.73),
        ("2019-07-01", 73.22),
        ("2020-07-01", 76.70),
        ("2022-09-01", 84.37),
        ("2023-09-01", 88.58),
        ("2025-03-01", 88.58),
        ("2025-04-01", 93.00),
        ("2026-03-01", 93.00),
        ("2026-04-01", 97.44),
    ],
)
def test_smag_schedule_and_26_day_monthly_equivalent(period, expected_daily):
    params = TBS.parameters(period).code_travail.smag
    assert params.jours_mensuels == 26
    assert params.smag_journalier == pytest.approx(expected_daily, abs=0.001)
    assert params.smag_mensuel == pytest.approx(round(expected_daily * 26, 2), abs=0.01)


def test_salaire_conforme_smag_excludes_benefits_in_kind_art_357():
    # April 2026 SMAG mensuel = 97.44 * 26 = 2,533.44 DH.
    # Cash wage 2,400 + benefits in kind 300 = 2,700 gross, but art. 357
    # excludes benefits in kind from agricultural minimum-wage compliance.
    non_compliant = simulate(
        {
            "salaire_de_base": {"2026-04": 2400},
            "avantages_en_nature": {"2026-04": 300},
            "secteur_agricole": {"2026-04": True},
        }
    )
    assert not bool(non_compliant.calculate("salaire_conforme_smag", "2026-04")[0])

    # Exact cash compliance in March 2026 (93.00 * 26 = 2,418.00) vs April 2026 (2,533.44).
    march = simulate({"salaire_brut_global": {"2026-03": 2418.00}})
    april = simulate({"salaire_brut_global": {"2026-04": 2418.00}})
    assert bool(march.calculate("salaire_conforme_smag", "2026-03")[0])
    assert not bool(april.calculate("salaire_conforme_smag", "2026-04")[0])


def test_smig_textile_historical_series_and_convergence():
    assert (
        TBS.parameters(
            "2008-07-01"
        ).code_travail.smig_textile.regime_derogatoire_en_vigueur
        == 1
    )
    assert TBS.parameters(
        "2008-07-01"
    ).code_travail.smig_textile.smig_textile_horaire == pytest.approx(9.90)
    # Decree 2-08-292 art. 3: annual steps on 1 July; decree 2.11.247 art. 3:
    # steps on 1 July and 1 December 2011-2013.
    for date, rate in (
        ("2009-06-30", 9.90),
        ("2009-07-01", 10.14),
        ("2010-07-01", 10.39),
        ("2011-06-30", 10.39),
        ("2011-07-01", 10.91),
        ("2011-12-01", 11.17),
        ("2012-07-01", 11.44),
        ("2012-12-01", 11.70),
        ("2013-07-01", 11.97),
        ("2013-12-01", 12.24),
    ):
        assert TBS.parameters(
            date
        ).code_travail.smig_textile.smig_textile_horaire == pytest.approx(rate)
    assert (
        TBS.parameters(
            "2014-07-01"
        ).code_travail.smig_textile.regime_derogatoire_en_vigueur
        == 0
    )
    assert (
        TBS.parameters("2014-07-01").code_travail.smig_textile.smig_textile_horaire
        == 0.0
    )
