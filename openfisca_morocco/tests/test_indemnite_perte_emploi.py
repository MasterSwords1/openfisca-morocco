"""Indemnité pour perte d'emploi : gating temporel avant décembre 2014."""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def _person_at(**inputs):
    situation = {
        "persons": {
            "Salarie": {
                **{
                    name: (
                        {"ETERNITY": value}
                        if name == "date_perte_emploi"
                        else {"2014-11": value}
                    )
                    for name, value in inputs.items()
                },
            }
        },
    }
    return SimulationBuilder().build_from_dict(SYSTEM, situation)


def test_ipe_before_december_2014_is_zero():
    simulation = _person_at()
    assert (
        float(simulation.calculate("indemnite_perte_emploi_mensuelle", "2014-11")[0])
        == 0
    )
    assert float(simulation.calculate("salaire_reference_ipe", "2014-11")[0]) == 0


@pytest.mark.parametrize(
    ("input_name", "value"),
    [
        ("salaire_moyen_ipe_36_mois", 4_000),
        ("jours_assurance_ipe_36_mois", 780),
        ("jours_assurance_ipe_12_mois", 260),
        ("perte_emploi_involontaire", True),
        ("inscrit_anapec", True),
        ("apte_au_travail", False),
        ("titulaire_pension_invalidite_vieillesse", True),
        ("reprise_emploi", True),
        ("date_perte_emploi", "2014-11-15"),
    ],
)
def test_ipe_single_input_before_december_2014_raises(input_name, value):
    simulation = _person_at(**{input_name: value})
    with pytest.raises(ValueError, match="IPE is only modelled"):
        simulation.calculate("indemnite_perte_emploi_mensuelle", "2014-11")
