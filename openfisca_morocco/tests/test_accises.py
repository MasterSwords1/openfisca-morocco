"""Quotités de la TIC et gating temporel."""

import pytest
from openfisca_core.errors import ParameterNotFoundError

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def _tic(period):
    return SYSTEM.parameters(period).accises.tic


def _compensation(period):
    return SYSTEM.parameters(period).accises.compensation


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
    assert drinks.eaux_et_limonades.sucre_5g_ou_moins_100ml == 30
    assert drinks.eaux_et_limonades.sucre_plus_de_5g_moins_de_10g_100ml == 40
    assert drinks.eaux_et_limonades.sucre_10g_ou_plus_100ml == 45
    assert drinks.eaux_et_limonades.autres == 20


def test_energy_rates_from_2025():
    energy = _tic("2025-01-01").produits_energetiques
    assert energy.fuel_oil_lourd == pytest.approx(24.24)
    assert energy.fuel_oil_recycle == pytest.approx(24.24)
    assert energy.houille == pytest.approx(12.48)
    assert energy.bitume == 51
    assert energy.huiles_lubrifiantes == 234


def test_1995_petroleum_rates_are_dated():
    energy = _tic("1995-01-01").produits_energetiques
    assert energy.gasoil == pytest.approx(222.20)
    assert energy.supercarburant == pytest.approx(376.40)

    # Avant la loi de finances 1995, la quotité n'est pas vérifiée.
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("1994-12-31").produits_energetiques.gasoil
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("1994-12-31").produits_energetiques.supercarburant


def test_gasoil_1996_decree_quotity():
    # Décret n° 2-96-629 du 31 juillet 1996 (BO n° 4400 du 1er août 1996, p. 443, art. 2).
    assert _tic("1996-08-01").produits_energetiques.gasoil == pytest.approx(242.20)
    # Avant le décret, la quotité de 1995 reste applicable.
    assert _tic("1996-07-31").produits_energetiques.gasoil == pytest.approx(222.20)
    assert _tic("2026-01-01").produits_energetiques.gasoil == pytest.approx(242.20)


def test_supercarburant_keeps_its_1995_quotity():
    # Les réimpressions postérieures pointillent la ligne : pas de changement.
    assert _tic("1996-08-01").produits_energetiques.supercarburant == pytest.approx(
        376.40
    )
    assert _tic("2026-01-01").produits_energetiques.supercarburant == pytest.approx(
        376.40
    )


def test_butane_compensation_keeps_dated_history():
    butane = _compensation("2013-01-01").butane
    assert butane.taux_subvention_prix_vente == pytest.approx(2.01)
    assert butane.charge_annuelle == 15200000000
    assert _compensation(
        "2008-01-01"
    ).butane.taux_subvention_prix_vente == pytest.approx(1.57)
    assert _compensation(
        "2012-01-01"
    ).butane.taux_subvention_prix_vente == pytest.approx(2.24)


def test_sugar_compensation_series_and_forfait_history():
    assert _compensation("2000-01-01").sucre.subvention_unitaire == pytest.approx(2.0)
    assert _compensation("2011-01-01").sucre.subvention_unitaire == pytest.approx(4.1)
    assert _compensation("2013-01-01").sucre.subvention_unitaire == pytest.approx(2.9)
    assert _compensation("2013-01-01").sucre.charge_annuelle == 3590000000

    # La décision du 27 novembre 2011 reste la valeur applicable jusqu'à celle
    # du 31 décembre 2012 : elle n'est pas supprimée quand elle est remplacée.
    assert _compensation("2012-12-30").sucre.subvention_forfaitaire == 2366
    assert _compensation("2012-12-31").sucre.subvention_forfaitaire == 2661


def test_sugar_2023_revaluation_is_a_separate_series():
    # La revalorisation du 14 avril 2023 n'existe qu'à partir de sa date.
    with pytest.raises(ParameterNotFoundError):
        _ = _compensation("2023-04-13").sucre.subvention_forfaitaire_consommation
    assert _compensation("2023-04-14").sucre.subvention_forfaitaire_consommation == 3670
    assert _compensation("2026-01-01").sucre.subvention_forfaitaire_consommation == 3670
    # La série 1996-2012 n'est pas prolongée par interpolation : 2013-2023
    # n'est pas vérifié et la dernière valeur connue reste déclarée.
    assert _compensation("2023-04-14").sucre.subvention_forfaitaire == 2661


def test_butane_bottle_average_is_dated():
    # Moyennes janvier-août, datées au 1er janvier de l'année couverte.
    with pytest.raises(ParameterNotFoundError):
        _ = _compensation("2024-12-31").butane.subvention_moyenne_bonbonne_12kg
    assert _compensation(
        "2025-01-01"
    ).butane.subvention_moyenne_bonbonne_12kg == pytest.approx(53.47)
    assert _compensation(
        "2025-12-31"
    ).butane.subvention_moyenne_bonbonne_12kg == pytest.approx(53.47)
    assert _compensation(
        "2026-01-01"
    ).butane.subvention_moyenne_bonbonne_12kg == pytest.approx(61.79)


def test_flour_compensation_values():
    farine = _compensation("2014-01-01").farine
    assert farine.subvention_unitaire_fnbt == pytest.approx(143.375)
    assert farine.subvention_unitaire_fnbt_provinces_sud == pytest.approx(238.375)
    assert farine.subvention_unitaire_fsbt_provinces_sud == pytest.approx(255.432)
    assert _compensation("2012-01-01").farine.charge_annuelle_fnbt == 1377000000


def test_unverified_period_raises_instead_of_guessing():
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2023-12-31").boissons_alcools.biere
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2024-12-31").produits_energetiques.bitume
    with pytest.raises(ParameterNotFoundError):
        _ = _tic("2021-12-31").tabacs.cigarettes.specifique
    with pytest.raises(ParameterNotFoundError):
        _ = _compensation("1999-12-31").sucre.subvention_unitaire
    with pytest.raises(ParameterNotFoundError):
        _ = _compensation("2007-12-31").butane.taux_subvention_prix_vente
