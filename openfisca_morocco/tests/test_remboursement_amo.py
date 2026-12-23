"""Tests unitaires et adversariaux pour le calculateur borné de remboursement AMO."""

import numpy as np
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem


def _build_sim(period: str, persons: dict):
    tbs = CountryTaxBenefitSystem()
    sb = SimulationBuilder()
    sb.create_entities(tbs)
    sb.declare_person_entity("person", list(persons.keys()))

    for pid, attrs in persons.items():
        for var_name, value in attrs.items():
            sb.set_input(
                var_name,
                period,
                [value] if isinstance(value, (int, float, bool)) else value,
                pid,
            )

    return sb.build(tbs)


def test_remboursement_amo_negative_inputs_and_zero_tnr():
    """Les entrées négatives sont ramenées à 0 et un TNR nul donne 0 remboursement."""
    period = "2025-01"
    tbs = CountryTaxBenefitSystem()
    sb = SimulationBuilder()
    sb.create_entities(tbs)
    sb.declare_person_entity("person", ["p1", "p2"])
    sim = sb.build(tbs)
    sim.set_input("assure_cnss", period, [True, True])
    sim.set_input("frais_sante_engages", period, [-500.0, 1200.0])
    sim.set_input("tarif_national_reference", period, [-200.0, 0.0])

    remb = sim.calculate("remboursement_amo", period)
    rac = sim.calculate("reste_a_charge_amo", period)

    assert np.allclose(remb, [0.0, 0.0])
    assert np.allclose(rac, [0.0, 1200.0])


def test_remboursement_amo_tnr_greater_than_frais_capped_to_frais():
    """Quand la TNR dépasse les frais engagés, l'assiette est plafonnée aux frais."""
    period = "2025-01"
    tbs = CountryTaxBenefitSystem()
    sb = SimulationBuilder()
    sb.create_entities(tbs)
    sb.declare_person_entity("person", ["p1"])
    sim = sb.build(tbs)
    sim.set_input("assure_cnss", period, [True])
    sim.set_input("frais_sante_engages", period, [500.0])
    sim.set_input("tarif_national_reference", period, [1000.0])

    assert np.allclose(sim.calculate("remboursement_amo", period), [350.0])
    assert np.allclose(sim.calculate("reste_a_charge_amo", period), [150.0])


def test_remboursement_amo_vectorized_500_persons():
    """Vérifie la vectorisation sur une population de 500 personnes."""
    period = "2025-01"
    n = 500
    tbs = CountryTaxBenefitSystem()
    sb = SimulationBuilder()
    sb.create_entities(tbs)
    sb.declare_person_entity("person", [f"p{i}" for i in range(n)])

    assure = np.array([i % 5 != 0 for i in range(n)], dtype=bool)
    at_mp = np.array([i % 10 == 1 for i in range(n)], dtype=bool)
    exclus = np.array([i % 15 == 2 for i in range(n)], dtype=bool)
    ald = np.array([i % 4 == 0 for i in range(n)], dtype=bool)
    public = np.array([i % 3 == 0 for i in range(n)], dtype=bool)
    frais = np.full(n, 1000.0)
    tnr = np.full(n, 800.0)

    sim = sb.build(tbs)
    sim.set_input("assure_cnss", period, assure)
    sim.set_input("accident_travail_ou_maladie_pro", period, at_mp)
    sim.set_input("soins_exclus_amo", period, exclus)
    sim.set_input("affection_longue_duree", period, ald)
    sim.set_input("etablissement_sante_public", period, public)
    sim.set_input("frais_sante_engages", period, frais)
    sim.set_input("tarif_national_reference", period, tnr)

    remb = sim.calculate("remboursement_amo", period)
    rac = sim.calculate("reste_a_charge_amo", period)

    expected_eligible = assure & ~at_mp & ~exclus
    expected_taux = np.where(ald & public, 0.90, 0.70)
    expected_remb = np.where(expected_eligible, np.round(800.0 * expected_taux, 2), 0.0)
    expected_rac = np.round(1000.0 - expected_remb, 2)

    assert np.allclose(remb, expected_remb)
    assert np.allclose(rac, expected_rac)


def test_remboursement_amo_cross_scheme_with_salaire_and_cotisations():
    """Vérifie l'interopérabilité avec salaire_brut et cotisation_amo_salarie."""
    period = "2025-01"
    tbs = CountryTaxBenefitSystem()
    sb = SimulationBuilder()
    sb.create_entities(tbs)
    sb.declare_person_entity("person", ["p1"])
    sim = sb.build(tbs)
    sim.set_input("salaire_brut", period, [10000.0])
    sim.set_input("assure_cnss", period, [True])
    sim.set_input("frais_sante_engages", period, [1500.0])
    sim.set_input("tarif_national_reference", period, [1000.0])

    cotis_amo = sim.calculate("cotisation_amo_salarie", period)
    remb = sim.calculate("remboursement_amo", period)
    rac = sim.calculate("reste_a_charge_amo", period)

    assert cotis_amo[0] > 0.0
    assert np.allclose(remb, [700.0])
    assert np.allclose(rac, [800.0])
