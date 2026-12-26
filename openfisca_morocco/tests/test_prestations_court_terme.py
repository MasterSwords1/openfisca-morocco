"""Tests unitaires et adversariaux des prestations à court terme CNSS."""

import numpy as np
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

TBS = CountryTaxBenefitSystem()


def _simuler_personne(period="2025-01", **inputs):
    data = {
        "persons": {
            "p1": {k: {period: v} for k, v in inputs.items()},
        },
        "households": {
            "h1": {"adults": ["p1"]},
        },
    }
    return SimulationBuilder().build_from_dict(TBS, data)


def test_negative_inputs_are_clamped_to_zero():
    sim = _simuler_personne(
        assure_cnss=True,
        salaire_moyen_6_mois=-5000.0,
        jours_cotisation_6_mois=60,
        jours_arret_maladie=-10,
        salaire_maintenu_journalier=-100.0,
        ayants_droit_deces=False,
        frais_funeraires_reels=-200.0,
    )
    assert sim.calculate("indemnite_journaliere_maladie", "2025-01")[0] == 0.0
    assert sim.calculate("allocation_deces", "2025-01")[0] == 0.0


def test_ijm_extreme_days_capped_at_364_over_24_months():
    sim = _simuler_personne(
        assure_cnss=True,
        salaire_moyen_6_mois=6000.0,
        jours_cotisation_6_mois=100,
        jours_arret_maladie=500,
        jours_ijm_deja_indemnises_24_mois=300,
    )
    # 364 - 300 = 64 jours restants; taux = 200 * 2/3 = 133.3333...
    expected = (200.0 * 2.0 / 3.0) * 64
    got = sim.calculate("indemnite_journaliere_maladie", "2025-01")[0]
    assert np.isclose(got, expected, atol=0.01)


def test_ijmat_extreme_days_capped_at_98():
    sim = _simuler_personne(
        assure_cnss=True,
        cesse_tout_travail_maternite=True,
        reside_au_maroc=True,
        salaire_moyen_10_mois=6000.0,
        jours_cotisation_10_mois=60,
        jours_conge_maternite=150,
        jours_ijmat_deja_indemnises=90,
    )
    # 98 - 90 = 8 jours restants * 200 DH/jour = 1600 DH
    got = sim.calculate("indemnite_journaliere_maternite", "2025-01")[0]
    assert np.isclose(got, 1600.0, atol=0.01)


def test_vectorized_population_n_500():
    n = 500
    persons = {
        f"p{i}": {
            "assure_cnss": {"2025-01": True},
            "salaire_moyen_6_mois": {"2025-01": 6000.0},
            "jours_cotisation_6_mois": {"2025-01": 60},
            "jours_arret_maladie": {"2025-01": 13},
        }
        for i in range(n)
    }
    households = {f"h{i}": {"adults": [f"p{i}"]} for i in range(n)}
    sim = SimulationBuilder().build_from_dict(
        TBS, {"persons": persons, "households": households}
    )

    ijm = sim.calculate("indemnite_journaliere_maladie", "2025-01")
    assert ijm.shape == (n,)
    assert np.allclose(ijm, (200.0 * 2.0 / 3.0) * 10, atol=0.01)


def test_cross_scheme_fallback_to_salaire_brut():
    sim = _simuler_personne(
        assure_cnss=True,
        salaire_brut=6000.0,
        jours_cotisation_6_mois=60,
        jours_arret_maladie=13,
    )
    ijm = sim.calculate("indemnite_journaliere_maladie", "2025-01")[0]
    cnss = sim.calculate("cotisation_cnss_salarie", "2025-01")[0]
    assert np.isclose(ijm, (200.0 * 2.0 / 3.0) * 10, atol=0.01)
    assert cnss > 0


def test_court_terme_dahir_1972_effective_date_boundary():
    import pytest
    from openfisca_core.errors import ParameterNotFoundError

    pct = TBS.parameters.prestations_sociales.prestations_court_terme
    with pytest.raises(ParameterNotFoundError):
        _ = pct("1972-09-30").maladie.jours_cotisation_requis
    assert pct("1972-10-01").maladie.jours_cotisation_requis == 54
