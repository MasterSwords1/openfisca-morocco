"""Historical pension taxation (2007-2026), 2025 50% base-scheme IR reduction, and pre-2007 gate."""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def simulate(period, **person_inputs):
    situation = {
        "persons": {"contribuable": person_inputs},
        "households": {"menage": {"adults": ["contribuable"]}},
    }
    builder = SimulationBuilder()
    builder.set_default_period(period)
    return builder.build_from_dict(SYSTEM, situation)


def _rcar_base_inputs(year, samcr=240_000, annees=40):
    """RCAR inputs producing samcr * 2% * annees (default: 192 000 DH/year, within RCAR ceiling)."""
    return {
        "type_liquidation_rcar": {str(year): "normale"},
        "salaire_annuel_moyen_carriere_rcar": {str(year): samcr},
        "annees_services_valables_rcar": {str(year): annees},
        "age_liquidation_rcar": {str(year): 60},
    }


def test_pension_before_2007_raises():
    simulation = simulate("2006", pension_autre_regime_annuelle=100_000)
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_brute_annuelle", "2006")
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("retenue_pension_annuelle", "2006")


def test_cimr_pension_before_2007_raises():
    simulation = simulate("2006", pension_complementaire_cimr_annuelle=100_000)
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_brute_annuelle", "2006")
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_exoneree_annuelle", "2006")


def test_base_pension_before_2007_raises():
    salaire = {f"2006-{month:02d}": 6_000 for month in range(1, 13)}
    simulation = simulate(
        "2006",
        birth="1946-01-01",
        duree_assurance_retraite={"2006": 14_400},
        salaire_moyen_reference_retraite=salaire,
    )
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_regimes_base_annuelle", "2006")


def test_zero_pension_before_2007_returns_zero():
    simulation = simulate("2006")
    assert simulation.calculate("pension_nette_imposable_annuelle", "2006")[0] == 0
    assert simulation.calculate("retenue_pension_annuelle", "2006")[0] == 0


def test_direct_base_pension_input_guarded_and_clamped():
    # Direct override of pension_regimes_base_annuelle still triggers pre-2007 gate.
    sim_2006 = simulate("2006", pension_regimes_base_annuelle=100)
    with pytest.raises(ValueError, match="Pension taxation"):
        sim_2006.calculate("pension_brute_annuelle", "2006")
    # Negative direct inputs are clamped to 0 in 2025 and 2026.
    sim_2025 = simulate("2025", pension_regimes_base_annuelle=-50_000)
    assert sim_2025.calculate("pension_brute_annuelle", "2025")[0] == 0
    assert sim_2025.calculate("pension_nette_annuelle", "2025")[0] == 0
    sim_2026 = simulate("2026", pension_regimes_base_annuelle=-50_000)
    assert sim_2026.calculate("pension_exoneree_annuelle", "2026")[0] == 0


def test_2007_flat_40_abatement_and_2007_scale():
    # 2007: 40 % flat abatement (art. 60-I), 2007 IR scale, 180 DH/dependent.
    # 100 000 * 60 % = 60 000 net -> ir_brut = 9 900; 2 dependents = 360 -> 9 540.
    simulation = simulate(
        "2007",
        pension_autre_regime_annuelle=100_000,
        nombre_personnes_a_charge=2,
        cotisations_sociales_obligatoires=0,
    )
    assert simulation.calculate("abattement_pension_annuel", "2007")[
        0
    ] == pytest.approx(40_000)
    assert simulation.calculate("pension_nette_imposable_annuelle", "2007")[
        0
    ] == pytest.approx(60_000)
    assert simulation.calculate("impot_sur_le_revenu", "2007")[0] == pytest.approx(
        9_540
    )
    assert simulation.calculate("retenue_pension_annuelle", "2007")[0] == pytest.approx(
        9_540
    )


def test_2013_flat_55_abatement_without_168k_split():
    # 2013 (LF 115-12): 55 % flat on full pension (no 168 000 DH split yet).
    # 240 000 * 55 % = 132 000 -> net = 108 000 -> 2010-2024 scale: 34 % * 108 000 - 17 200 = 19 520.
    simulation = simulate(
        "2013",
        pension_autre_regime_annuelle=240_000,
        cotisations_sociales_obligatoires=0,
    )
    assert simulation.calculate("abattement_pension_annuel", "2013")[
        0
    ] == pytest.approx(132_000)
    assert simulation.calculate("pension_nette_imposable_annuelle", "2013")[
        0
    ] == pytest.approx(108_000)
    assert simulation.calculate("impot_sur_le_revenu", "2013")[0] == pytest.approx(
        19_520
    )


def test_2014_and_2020_and_2024_historical_abatements():
    # 2014: 55 % up to 168k + 40 % above -> 92 400 + 28 800 = 121 200 -> net 118 800.
    sim_2014 = simulate("2014", pension_autre_regime_annuelle=240_000)
    assert sim_2014.calculate("abattement_pension_annuel", "2014")[0] == pytest.approx(
        121_200
    )
    # 2020: 60 % up to 168k + 40 % above -> 100 800 + 28 800 = 129 600 -> net 110 400.
    sim_2020 = simulate("2020", pension_autre_regime_annuelle=240_000)
    assert sim_2020.calculate("abattement_pension_annuel", "2020")[0] == pytest.approx(
        129_600
    )
    # 2024: base RCAR 192 000 -> abattement 127 200 -> net 64 800; base scheme taxable (no 50 % reduction yet).
    # 2010-2024 scale: 30 % * 64 800 - 14 000 = 5 440.
    sim_2024 = simulate("2024", **_rcar_base_inputs(2024))
    assert sim_2024.calculate("pension_exoneree_annuelle", "2024")[0] == pytest.approx(
        0
    )
    assert sim_2024.calculate("reduction_ir_pensions_regimes_base", "2024")[
        0
    ] == pytest.approx(0)
    assert sim_2024.calculate("impot_sur_le_revenu", "2024")[0] == pytest.approx(
        0.30 * 64_800 - 14_000
    )


def test_2025_half_ir_reduction_on_base_scheme_only():
    # 2025 (LF 60-24 art. 8-IV-8): 50 % reduction of IR due on base-scheme pensions.
    # Base RCAR pension = 192 000 -> abattement 127 200 -> net = 64 800.
    # 2025 scale: 20 % * 64 800 - 10 000 = 2 960; 50 % reduction = 1 480 -> IR = 1 480.
    sim_base = simulate("2025", **_rcar_base_inputs(2025))
    assert sim_base.calculate("pension_regimes_base_annuelle", "2025")[
        0
    ] == pytest.approx(192_000)
    assert sim_base.calculate("pension_exoneree_annuelle", "2025")[0] == pytest.approx(
        0
    )
    assert sim_base.calculate("ir_brut", "2025")[0] == pytest.approx(2_960)
    assert sim_base.calculate("reduction_ir_pensions_regimes_base", "2025")[
        0
    ] == pytest.approx(1_480)
    assert sim_base.calculate("impot_sur_le_revenu", "2025")[0] == pytest.approx(1_480)
    assert sim_base.calculate("retenue_pension_annuelle", "2025")[0] == pytest.approx(
        1_480
    )


def test_2025_cimr_is_excluded_from_half_ir_reduction():
    # CIMR is NOT a base scheme under art. 59-II-A: fully taxed in 2025 (exempt only from 2026).
    sim_cimr = simulate("2025", pension_complementaire_cimr_annuelle=240_000)
    assert sim_cimr.calculate("pension_exoneree_annuelle", "2025")[0] == pytest.approx(
        0
    )
    assert sim_cimr.calculate("reduction_ir_pensions_regimes_base", "2025")[
        0
    ] == pytest.approx(0)
    assert sim_cimr.calculate("impot_sur_le_revenu", "2025")[0] == pytest.approx(10_080)
    assert sim_cimr.calculate("retenue_pension_annuelle", "2025")[0] == pytest.approx(
        10_080
    )


def test_2025_mixed_base_and_cimr_proportional_reduction():
    # 120 000 base + 120 000 CIMR = 240 000 total -> net 93 600 -> ir_brut 10 080.
    # Half of pension is base scheme -> 50 % reduction applies to 50 % of IR = 2 520 -> IR = 7 560.
    sim_mix = simulate(
        "2025",
        **_rcar_base_inputs(2025, samcr=200_000, annees=30),
        pension_complementaire_cimr_annuelle=120_000,
    )
    assert sim_mix.calculate("reduction_ir_pensions_regimes_base", "2025")[
        0
    ] == pytest.approx(2_520)
    assert sim_mix.calculate("impot_sur_le_revenu", "2025")[0] == pytest.approx(7_560)
    assert sim_mix.calculate("retenue_pension_annuelle", "2025")[0] == pytest.approx(
        7_560
    )


def test_2025_mixed_base_pension_and_salary_proportional_reduction():
    # Base RCAR pension = 192 000 (net = 64 800) + salary net imposable = 64 800
    # -> global = 129 600. 2025 IR brut: 34 % * 129 600 - 22 000 = 22 064.
    # Pension share = 64 800 / 129 600 = 0.50 -> reduction = 50 % * 0.50 * 22 064 = 5 516.
    # Note: salary 86 400 * (1 - 0.25) = 64 800 with 0 contributions.
    sim_mix = simulate(
        "2025",
        **_rcar_base_inputs(2025, samcr=240_000, annees=40),
        salaire_brut_global={f"2025-{m:02d}": 7_200 for m in range(1, 13)},
        cotisations_sociales_obligatoires=0,
    )
    assert sim_mix.calculate("salaire_net_imposable", "2025")[0] == pytest.approx(
        64_800
    )
    assert sim_mix.calculate("ir_brut", "2025")[0] == pytest.approx(22_064)
    assert sim_mix.calculate("reduction_ir_pensions_regimes_base", "2025")[
        0
    ] == pytest.approx(5_516)
    assert sim_mix.calculate("impot_sur_le_revenu", "2025")[0] == pytest.approx(16_548)


def test_pension_applies_from_2026():
    simulation = simulate("2026", pension_autre_regime_annuelle=100_000)
    assert simulation.calculate("pension_nette_imposable_annuelle", "2026")[
        0
    ] == pytest.approx(30_000)


@pytest.mark.parametrize(
    ("period", "expected_taux_1", "expected_taux_surplus", "expected_seuil"),
    [
        ("2007-01-01", 0.40, 0.40, None),
        ("2010-01-01", 0.40, 0.40, None),
        ("2013-01-01", 0.55, 0.55, None),
        ("2014-01-01", 0.55, 0.40, 168_000),
        ("2015-01-01", 0.55, 0.40, 168_000),
        ("2020-01-01", 0.60, 0.40, 168_000),
        ("2023-01-01", 0.70, 0.40, 168_000),
        ("2026-01-01", 0.70, 0.40, 168_000),
    ],
)
def test_cgi_art_60_i_abattement_history(
    period, expected_taux_1, expected_taux_surplus, expected_seuil
):
    params = SYSTEM.parameters(period).impot_revenu.pensions
    assert params.taux_premiere_tranche == pytest.approx(expected_taux_1)
    assert params.taux_surplus == pytest.approx(expected_taux_surplus)
    if expected_seuil is None:
        assert not hasattr(params, "seuil_premiere_tranche")
    else:
        assert params.seuil_premiere_tranche == pytest.approx(expected_seuil)
