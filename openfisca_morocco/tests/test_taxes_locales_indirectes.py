"""Tests unitaires et adversariaux des taxes locales indirectes (loi n° 47-06)."""

import numpy as np
import pytest
from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem


def _build_tbs():
    return CountryTaxBenefitSystem()


def test_parametres_debits_boissons_et_sejour():
    tbs = _build_tbs()
    p_boissons = tbs.parameters("2026-01-01").taxes_locales.taxe_debits_boissons
    assert p_boissons.taux_minimum == 0.02
    assert p_boissons.taux_maximum == 0.10

    p_sejour = tbs.parameters("2026-01-01").taxes_locales.taxe_sejour.tarif_communal
    assert p_sejour.luxe.minimum == 15.0
    assert p_sejour.luxe.maximum == 30.0
    assert p_sejour.hotel_5_etoiles.minimum == 10.0
    assert p_sejour.hotel_5_etoiles.maximum == 25.0
    assert p_sejour.hotel_4_etoiles.minimum == 5.0
    assert p_sejour.hotel_4_etoiles.maximum == 10.0
    assert p_sejour.hotel_3_etoiles.minimum == 3.0
    assert p_sejour.hotel_3_etoiles.maximum == 7.0
    assert p_sejour.hotel_1_2_etoiles.minimum == 2.0
    assert p_sejour.hotel_1_2_etoiles.maximum == 5.0
    # Loi n° 07-20, art. 73-d (BO n° 7014, p. 1194) : riads et maisons loués
    # aux touristes, 10 à 25 DH, depuis le 1er janvier 2021.
    assert p_sejour.riad_maison_touristes.minimum == 10.0
    assert p_sejour.riad_maison_touristes.maximum == 25.0


def test_dates_d_effet_loi_07_20_et_loi_14_25():
    tbs = _build_tbs()
    # Catégorie de l'art. 73-d absente avant la loi n° 07-20 (1er janvier 2021).
    p_2020 = tbs.parameters("2020-12-31").taxes_locales.taxe_sejour.tarif_communal
    with pytest.raises(ParameterNotFoundError):
        _ = p_2020.riad_maison_touristes.minimum
    # Loi n° 14-25, art. 4 : en vigueur à la publication au BO n° 7412 du
    # 12 juin 2025 (texte arabe) ; nouvelles zones de l'art. 45 à cette date.
    tub = "taxe_terrains_urbains_non_batis"
    p_avant = getattr(tbs.parameters("2025-06-11").taxes_locales, tub).tarif_communal
    p_apres = getattr(tbs.parameters("2025-06-12").taxes_locales, tub).tarif_communal
    assert p_apres.zone_equipee.minimum == 15.0
    assert p_apres.zone_equipee.maximum == 30.0
    assert p_apres.zone_intermediaire.minimum == 5.0
    assert p_apres.zone_faible.minimum == 0.5
    assert p_apres.zone_faible.maximum == 2.0
    with pytest.raises(ParameterNotFoundError):
        _ = p_avant.zone_equipee.minimum


def test_adversarial_negative_inputs_and_excess_children():
    tbs = _build_tbs()
    sb = SimulationBuilder()
    data = {
        "persons": {"gerant": {}},
        "companies": {
            "neg_cafe": {
                "membres": ["gerant"],
                "recettes_boissons_hors_tva": {"2026": -50000.0},
                "taux_communal_debits_boissons": {"2026": 0.05},
                "categorie_etablissement_sejour": {"2026": "luxe"},
                "nuitees_totales": {"2026": 100},
                "nuitees_enfants_moins_12_ans": {"2026": 250},
                "taux_communal_sejour": {"2026": 20.0},
            },
            "neg_rate": {
                "recettes_boissons_hors_tva": {"2026": 100000.0},
                "taux_communal_debits_boissons": {"2026": -0.05},
                "categorie_etablissement_sejour": {"2026": "hotel_4_etoiles"},
                "nuitees_totales": {"2026": -10},
                "nuitees_enfants_moins_12_ans": {"2026": -5},
                "taux_communal_sejour": {"2026": -10.0},
            },
        },
    }
    sim = sb.build_from_entities(tbs, data)
    np.testing.assert_allclose(
        sim.calculate("taxe_debits_boissons", "2026"), [0.0, 0.0]
    )
    np.testing.assert_allclose(sim.calculate("taxe_sejour", "2026"), [0.0, 0.0])


def test_vectorized_large_population_companies():
    tbs = _build_tbs()
    n = 500
    sb = SimulationBuilder()
    entreprises = {
        f"ent_{i}": {
            "recettes_boissons_hors_tva": {"2026": 100000.0 + i * 100.0},
            "taux_communal_debits_boissons": {"2026": 0.05},
            "categorie_etablissement_sejour": {"2026": "hotel_3_etoiles"},
            "nuitees_totales": {"2026": 1000},
            "nuitees_enfants_moins_12_ans": {"2026": 100},
            "taux_communal_sejour": {"2026": 5.0},
        }
        for i in range(n)
    }
    entreprises["ent_0"]["membres"] = ["gerant"]
    sim = sb.build_from_entities(
        tbs, {"persons": {"gerant": {}}, "companies": entreprises}
    )
    debits = sim.calculate("taxe_debits_boissons", "2026")
    sejour = sim.calculate("taxe_sejour", "2026")
    assert debits.shape == (n,)
    assert sejour.shape == (n,)
    assert np.allclose(sejour, 4500.0)


def test_interoperability_tva_and_taxe_professionnelle():
    tbs = _build_tbs()
    sb = SimulationBuilder()
    data = {
        "persons": {"gerant": {}},
        "companies": {
            "hotel_restaurant": {
                "membres": ["gerant"],
                "recettes_boissons_hors_tva": {"2026": 500000.0},
                "taux_communal_debits_boissons": {"2026": 0.08},
                "categorie_etablissement_sejour": {"2026": "hotel_4_etoiles"},
                "nuitees_totales": {"2026": 2000},
                "nuitees_enfants_moins_12_ans": {"2026": 200},
                "taux_communal_sejour": {"2026": 10.0},
                "classe_taxe_professionnelle": {"2026": "classe_1"},
                "valeur_locative_professionnelle": {"2026": 120000.0},
                "tva_collectee_taux_normal": {"2026-01": 100000.0},
            }
        },
    }
    sim = sb.build_from_entities(tbs, data)
    assert sim.calculate("taxe_debits_boissons", "2026")[0] == 40000.0
    assert sim.calculate("taxe_sejour", "2026")[0] == 18000.0
    assert sim.calculate("taxe_professionnelle", "2026")[0] > 0.0
    assert sim.calculate("tva_nette_a_payer", "2026-01")[0] == 100000.0
