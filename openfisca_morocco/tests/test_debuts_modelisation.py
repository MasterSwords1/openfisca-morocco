"""Every modelled start agrees with the parameter that carries it.

``openfisca_morocco/debuts_modelisation.py`` names the first year of each rule
area. A formula only receives parameter values at its period, so the binding
is asserted here: this module loads the parameter tree and checks each
constant against the earliest dated instant of its parameter.

The check is exact for a constant bound to one parameter leaf: moving that
date fails. For a constant bound to a node, a scale or a representative leaf,
the earliest instant is a minimum over the children, so moving one child date
fails only when it becomes (or stops being) the earliest one. A guard that
allows a year before a parameter exists is not detected either: parameters
used only in later branches legitimately start after the area's first year.
"""

import re
from pathlib import Path

import pytest
from openfisca_core.parameters import Parameter, ParameterNode, ParameterScale

from openfisca_morocco import CountryTaxBenefitSystem, debuts_modelisation as debuts

TBS = CountryTaxBenefitSystem()
SOURCES = Path(__file__).parents[1]

# Constant name -> dotted path of the parameter that carries the start.
LIES_A_UN_PARAMETRE = [
    ("DEBUT_BAREME_IR", "impot_revenu.bareme"),
    (
        "DEBUT_FRAIS_PROFESSIONNELS",
        "impot_revenu.frais_professionnels.taux_2010_2022",
    ),
    (
        "DEBUT_FRAIS_PROFESSIONNELS_TAUX_MULTIPLES",
        "impot_revenu.frais_professionnels.taux_basse_remuneration",
    ),
    ("DEBUT_RETENUE_MENSUELLE", "prestations_sociales.cotisations.amo"),
    (
        "DEBUT_REVENUS_FONCIERS",
        "impot_revenu.revenus_categories.revenus_fonciers.abattement",
    ),
    (
        "DEBUT_CAPITAUX_MOBILIERS",
        "impot_revenu.revenus_categories.capitaux_mobiliers.taux_interets",
    ),
    (
        "DEBUT_DEDUCTIONS_GLOBALES",
        "impot_revenu.deductions_globales.taux_plafond_logement",
    ),
    ("DEBUT_PATRIMOINE", "impot_revenu.patrimoine"),
    ("DEBUT_IMPOSITION_PENSIONS", "impot_revenu.pensions"),
    (
        "DEBUT_ABATTEMENT_PENSIONS_SEUIL",
        "impot_revenu.pensions.seuil_premiere_tranche",
    ),
    (
        "DEBUT_REGIMES_PROFESSIONNELS",
        "impot_revenu.regimes_professionnels.cpu.coefficients",
    ),
    (
        "DEBUT_COTISATIONS_INDEPENDANTS",
        "prestations_sociales.cotisations.independants.amo.taux_forfaitaire",
    ),
    (
        "DEBUT_RETRAITE_DROITS_INDEPENDANTS",
        "prestations_sociales.cotisations.independants.retraite.coefficient_droits",
    ),
    (
        "DEBUT_ENREGISTREMENT",
        "enregistrement.droits.enregistrement.constitution_societe",
    ),
    ("DEBUT_TRANSMISSIONS_GRATUITES", "enregistrement.transmissions_gratuites"),
    ("DEBUT_CODE_TRAVAIL", "code_travail.smig.smig_mensuel"),
    ("DEBUT_TAUX_TRANSITOIRES_TVA", "tva.transitoires"),
]

# Modelling decisions: no parameter starts at that date. The completeness
# test only checks that each constant is classified; it cannot prove that a
# constant listed here really has no parameter.
SANS_PARAMETRE = {
    "DEBUT_REVENUS_ETRANGERS",
}

# A period start compared with a number is a start guard that bypasses
# debuts_modelisation.py. The optional ``)`` catches the
# ``(period.start.year, period.start.month) < (2004, 7)`` shape.
GARDE_LITTERALE = re.compile(r"period\.start(?:\.\w+)?\)?\s*(?:<|>|<=|>=)\s*\(?\s*\d")


def _premier_instant(parameter):
    """Earliest dated instant of a parameter, scale or node."""
    if isinstance(parameter, Parameter):
        # values_list is sorted from the most recent instant to the oldest.
        return min(value.instant_str for value in parameter.values_list)
    if isinstance(parameter, ParameterScale):
        return min(
            _premier_instant(child)
            for bracket in parameter.brackets
            for child in bracket.children.values()
        )
    assert isinstance(parameter, ParameterNode)
    return min(_premier_instant(child) for child in parameter.children.values())


def _parametre(chemin):
    node = TBS.parameters
    for part in chemin.split("."):
        node = node.children[part]
    return node


def test_chaque_constante_est_classee():
    """A new start constant must be bound to a parameter or declared free."""
    declarees = {nom for nom, _ in LIES_A_UN_PARAMETRE} | SANS_PARAMETRE
    attendues = {nom for nom in dir(debuts) if nom.startswith("DEBUT_")}
    assert declarees == attendues


def test_aucune_annee_litterale_dans_une_garde():
    """A start comparison must go through a named constant."""
    fautes = [
        f"{path.relative_to(SOURCES)}:{numero}: {ligne.strip()}"
        for path in SOURCES.rglob("*.py")
        if "tests" not in path.parts
        for numero, ligne in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        if GARDE_LITTERALE.search(ligne)
    ]
    assert fautes == []


@pytest.mark.parametrize(
    ("nom", "chemin"),
    LIES_A_UN_PARAMETRE,
    ids=[nom for nom, _ in LIES_A_UN_PARAMETRE],
)
def test_debut_egal_premier_instant_du_parametre(nom, chemin):
    debut = getattr(debuts, nom)
    instant = _premier_instant(_parametre(chemin))
    if isinstance(debut, tuple):
        assert (int(instant[:4]), int(instant[5:7])) == debut
    else:
        assert int(instant[:4]) == debut
