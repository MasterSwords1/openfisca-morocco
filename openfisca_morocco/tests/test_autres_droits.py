"""Autres droits : gating temporel avant 2026."""

import pytest
from openfisca_core.simulation_builder import SimulationBuilder

from openfisca_morocco import CountryTaxBenefitSystem

SYSTEM = CountryTaxBenefitSystem()


def _household_at(**inputs):
    situation = {
        "persons": {"Parent": {}},
        "households": {
            "Menage": {
                "adults": ["Parent"],
                **{name: {"2025-12": value} for name, value in inputs.items()},
            }
        },
    }
    return SimulationBuilder().build_from_dict(SYSTEM, situation)


def test_autres_droits_before_2026_are_zero():
    simulation = _household_at()
    assert float(simulation.calculate("droit_timbre", "2025-12")[0]) == 0
    assert float(simulation.calculate("taxe_assurance", "2025-12")[0]) == 0


@pytest.mark.parametrize(
    ("input_name", "value", "output"),
    [
        ("type_document_timbre", "passeport", "droit_timbre"),
        ("valeur_document_timbre", 1000, "droit_timbre"),
        ("puissance_fiscale_vehicule", 6, "droit_timbre"),
        ("branche_assurance", "autres", "taxe_assurance"),
        ("prime_assurance", 1000, "taxe_assurance"),
        ("assurance_exoneree", True, "taxe_assurance"),
    ],
)
def test_single_input_before_2026_raises(input_name, value, output):
    simulation = _household_at(**{input_name: value})
    with pytest.raises(ValueError, match="only modelled from 2026"):
        simulation.calculate(output, "2025-12")
