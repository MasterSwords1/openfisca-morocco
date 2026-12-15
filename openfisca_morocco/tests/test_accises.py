"""Quotités de la TIC et gating temporel."""

import pytest
from openfisca_core.errors import ParameterNotFoundError

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def _tic(period):
    return SYSTEM.parameters(period).accises.tic


def test_cigarette_schedule_is_dated():
    cigarettes = _tic("2022-01-01").tabacs.cigarettes
    assert cigarettes.specifique == 100
    assert cigarettes.ad_valorem == pytest.approx(0.67)
    assert cigarettes.minimum_perception == pytest.approx(710.2)

    cigarettes = _tic("2026-01-01").tabacs.cigarettes
    assert cigarettes.specifique == 550
    assert cigarettes.ad_valorem == pytest.approx(0.565)
    assert cigarettes.minimum_perception == pytest.approx(953)


def test_cigarette_schedule_changes_on_january_first():
    before = _tic("2025-12-31").tabacs.cigarettes
    after = _tic("2026-01-01").tabacs.cigarettes
    assert before.specifique == 400
    assert before.ad_valorem == pytest.approx(0.61)
    assert before.minimum_perception == pytest.approx(900.9)
    assert after.specifique == 550
    assert after.ad_valorem == pytest.approx(0.565)
    assert after.minimum_perception == pytest.approx(953)


def test_drinks_rates_from_2024():
    drinks = _tic("2024-01-01").boissons_alcools
    assert drinks.biere == 1550
    assert drinks.vin == 1150
    assert drinks.alcool_ethylique_spiritueux == 25500


def test_energy_rates_from_2025():
    energy = _tic("2025-01-01").produits_energetiques
    assert energy.fuel_oil_lourd == pytest.approx(24.24)
    assert energy.houille == pytest.approx(12.48)
    assert energy.bitume == 51
    assert energy.huiles_lubrifiantes == 234


def test_unverified_period_raises_instead_of_guessing():
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2023-12-31").boissons_alcools.biere
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2024-12-31").produits_energetiques.bitume
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2021-12-31").tabacs.cigarettes.specifique
