"""Gating for pension taxation.

The pension IR rules are encoded from the 2026 CGI edition only: the 2025
half-reduction and the earlier abatement/exemption history are not modelled.
A pre-2026 pension amount must raise rather than be silently taxed with the
2026 rules.
"""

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


def test_taxable_pension_before_2026_raises():
    simulation = simulate("2025", pension_autre_regime_annuelle=100_000)
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_brute_annuelle", "2025")
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("impot_sur_le_revenu", "2025")


def test_cimr_pension_before_2026_raises():
    simulation = simulate("2025", pension_complementaire_cimr_annuelle=100_000)
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_brute_annuelle", "2025")


def test_base_pension_before_2026_raises():
    salaire = {f"2025-{month:02d}": 6_000 for month in range(1, 13)}
    simulation = simulate(
        "2025",
        birth="1965-01-01",
        duree_assurance_retraite={"2025": 14_400},
        salaire_moyen_reference_retraite=salaire,
    )
    with pytest.raises(ValueError, match="Pension taxation"):
        simulation.calculate("pension_regimes_base_annuelle", "2025")


def test_zero_pension_before_2026_returns_zero():
    simulation = simulate("2025")
    assert simulation.calculate("pension_nette_imposable_annuelle", "2025")[0] == 0
    assert simulation.calculate("impot_sur_le_revenu", "2025")[0] == 0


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
