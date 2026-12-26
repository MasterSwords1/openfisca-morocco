"""Transcription guard for the art. 40-I coefficients and the duty table.

These tables are long and easy to mistype; the behavioural tests only exercise a
few categories and bands. This test compares the packaged values with the table
read from the CGI 2026 edition, so a changed digit fails the suite.
"""

from pathlib import Path

import yaml

from openfisca_morocco import CountryTaxBenefitSystem

PARAMETERS = (
    Path(__file__).resolve().parent.parent
    / "parameters"
    / "impot_revenu"
    / "regimes_professionnels.yaml"
)
SYSTEM = CountryTaxBenefitSystem()

COEFFICIENTS = {
    "alimentation_generale": 0.06,
    "autres_produits_alimentaires": 0.08,
    "matieres_premieres": 0.08,
    "materiaux_construction": 0.08,
    "produits_chimiques": 0.10,
    "autres_produits_non_alimentaires": 0.12,
    "restauration_rapide": 0.10,
    "restaurant_debit_boissons": 0.20,
    "transport": 0.10,
    "entretien": 0.15,
    "location_biens_meubles": 0.20,
    "autres_locations_gestion": 0.25,
    "coiffure_esthetique": 0.20,
    "metiers_techniques": 0.30,
    "autres_artisans_services": 0.12,
    "courtiers": 0.45,
    "autres_prestations": 0.20,
    "fabrication_alimentaire": 0.10,
    "fabrication_non_alimentaire": 0.10,
    "chevillard": 0.04,
    "marchand_tabac": 0.03,
    "marchand_gaz": 0.045,
    "marchand_farine": 0.05,
    "armateur_peche": 0.07,
    "boulanger": 0.08,
}

THRESHOLDS = [500.0, 1000.0, 2500.0, 5000.0, 10000.0, 25000.0, 50000.0]
ANNUAL_DUTIES = [1200.0, 1560.0, 2280.0, 2880.0, 4200.0, 6000.0, 9000.0, 14400.0]


def _value(node):
    return next(iter(node["values"].values()))["value"]


def _load():
    return yaml.safe_load(PARAMETERS.read_text())


def test_coefficients_match_article_40():
    coefficients = _load()["cpu"]["coefficients"]
    assert set(coefficients) - {"description", "metadata"} == set(COEFFICIENTS)
    for name, expected in COEFFICIENTS.items():
        assert _value(coefficients[name]) == expected, name


def test_duty_table_matches_article_73():
    table = _load()["cpu"]["droits_complementaires"]
    for index, expected in enumerate(THRESHOLDS, start=1):
        assert _value(table[f"seuil_{index}"]) == expected
    for index, expected in enumerate(ANNUAL_DUTIES, start=1):
        assert _value(table[f"montant_{index}"]) == expected


def test_regimes_professionnels_statutory_history():
    # Auto-entrepreneur: LF 2014 (BO 6217 bis) 1 % / 2 % -> LF 2019 (BO 6736 bis) 0.5 % / 1 %.
    ae_2014 = SYSTEM.parameters(
        "2014-01-01"
    ).impot_revenu.regimes_professionnels.auto_entrepreneur
    assert ae_2014.taux_commercial == 0.01
    assert ae_2014.taux_services == 0.02
    assert ae_2014.seuil_commercial == 500_000.0
    assert ae_2014.seuil_services == 200_000.0

    ae_2018 = SYSTEM.parameters(
        "2018-12-31"
    ).impot_revenu.regimes_professionnels.auto_entrepreneur
    assert ae_2018.taux_commercial == 0.01
    assert ae_2018.taux_services == 0.02

    ae_2019 = SYSTEM.parameters(
        "2019-01-01"
    ).impot_revenu.regimes_professionnels.auto_entrepreneur
    assert ae_2019.taux_commercial == 0.005
    assert ae_2019.taux_services == 0.01
    assert ae_2019.seuil_commercial == 500_000.0
    assert ae_2019.seuil_services == 200_000.0

    # CPU rate/thresholds/duties enacted in LF 2021 (2021-01-01); 25-row
    # coefficients table integrated into CGI art. 40-I by LF 2022 (2022-01-01).
    cpu_2021 = SYSTEM.parameters("2021-01-01").impot_revenu.regimes_professionnels.cpu
    assert cpu_2021.taux == 0.10
    assert cpu_2021.seuil_commercial == 2_000_000.0
    assert cpu_2021.seuil_services == 500_000.0
    assert cpu_2021.droits_complementaires.montant_1 == 1_200.0

    cpu_2022 = SYSTEM.parameters("2022-01-01").impot_revenu.regimes_professionnels.cpu
    assert cpu_2022.coefficients.alimentation_generale == 0.06
    assert cpu_2022.coefficients.courtiers == 0.45

    ns_2007 = SYSTEM.parameters(
        "2007-01-01"
    ).impot_revenu.regimes_professionnels.net_simplifie
    assert ns_2007.abattement_centre_gestion == 0.15
