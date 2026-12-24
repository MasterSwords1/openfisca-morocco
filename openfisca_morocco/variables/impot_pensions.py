"""Impôt sur le revenu des pensions de retraite et rentes viagères.

Règles encodées à partir du Code Général des Impôts 2026 :

- article 56 : les pensions et rentes viagères sont des revenus salariaux ;
- article 57-27° : exonération des pensions servies par les régimes de
  retraite de base visés à l'article 59-II-A (CNSS, RCAR, pensions civiles et
  militaires) et, pour le secteur privé, des contrats de groupe de la CIMR
  remplissant les conditions de l'article 28-III ; les autres régimes
  complémentaires restent imposables. La version 2026 s'applique aux pensions
  acquises à compter du 1er janvier 2026 (loi de finances n° 50-25) ;
- article 59 (III et IV) : cotisations de prévoyance sociale et part salariale
  des primes d'assurance-groupe déductibles ;
- article 60-I : abattement de 70 % sur la fraction annuelle brute allant
  jusqu'à 168 000 DH et de 40 % pour le surplus ;
- article 73-I : barème progressif annuel ;
- article 74 : déduction pour charges de famille ;
- article 156 : retenue à la source par le débirentier.

Le modèle couvre les pensions de vieillesse/retraite des régimes de base
(CNSS et RCAR, calculées dans ``retraite.py``) et les pensions d'autres
régimes fournies en entrée. Les pensions d'invalidité (exonérées par
l'article 57-4°), les pensions de survivants et la réduction de 80 % sur les
pensions étrangères de l'article 76 ne sont pas modélisées.
"""

from numpy import float64, maximum as max_, minimum as min_, sum as sum_
from openfisca_core.periods import MONTH, YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.debuts_modelisation import DEBUT_IMPOSITION_PENSIONS
from openfisca_morocco.entities import Person


def _check_pension_period(period, montants):
    """Pension taxation is encoded from the 2026 CGI only."""
    if period.start.year < DEBUT_IMPOSITION_PENSIONS and (montants != 0).any():
        raise ValueError(
            "Pension taxation is only modelled from 2026; the 2025 "
            "half-reduction and the earlier rules are not encoded."
        )


class pension_regimes_base_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Pensions de retraite annuelles servies par les régimes de base "
        "(CNSS vieillesse et RCAR)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, articles 57-27° et 59-II-A

    def formula(person, period, parameters):
        months = period.get_subperiods(MONTH)
        pension = sum_(
            [
                person("pension_vieillesse_cnss", month)
                + person("pension_retraite_rcar", month)
                for month in months
            ],
            axis=0,
            dtype=float64,
        )
        _check_pension_period(period, pension)
        return pension


class pension_complementaire_cimr_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Pensions annuelles des contrats de retraite complémentaire de groupe "
        "de la CIMR"
    )
    reference = "https://www.tax.gov.ma"  # CGI, article 57-27°

    # Entrée : montant annuel des pensions de groupe de la CIMR. L'exonération
    # suppose les conditions de l'article 28-III remplies ; le contrat
    # individuel reste imposable et se déclare dans
    # `pension_autre_regime_annuelle`.


class pension_autre_regime_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Pensions et rentes viagères annuelles des autres régimes "
        "(complémentaires hors CIMR de groupe, source étrangère)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, articles 57-27° et 60-I

    # Entrée : seule catégorie imposable depuis 2026. La réduction de 80 % sur
    # les pensions étrangères transférées en dirhams non convertibles
    # (article 76) n'est pas modélisée.


class cotisations_pensions(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    default_value = 0.0
    label = (
        "Cotisations et primes de l'article 59 (III et IV) retenues sur les pensions"
    )
    reference = "https://www.tax.gov.ma"  # CGI, article 59-III et IV

    # Entrée : cotisations de prévoyance sociale et part salariale des primes
    # d'assurance-groupe. Les cotisations AMO des retraités ne sont pas
    # paramétrées dans le package ; l'appelant les fournit.


class pension_brute_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pensions et rentes viagères brutes annuelles, tous régimes"
    reference = "https://www.tax.gov.ma"  # CGI, article 56

    def formula(person, period, parameters):
        autres = person("pension_complementaire_cimr_annuelle", period) + person(
            "pension_autre_regime_annuelle", period
        )
        _check_pension_period(period, autres)
        return person("pension_regimes_base_annuelle", period) + autres


class pension_exoneree_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pensions annuelles exonérées d'IR (article 57-27°)"
    reference = "https://www.tax.gov.ma"  # CGI, article 57-27°

    def formula(person, period, parameters):
        # Depuis 2026 : régimes de base et contrats de groupe de la CIMR.
        return person("pension_regimes_base_annuelle", period) + person(
            "pension_complementaire_cimr_annuelle", period
        )


class pension_imposable_brute_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pensions et rentes viagères brutes annuelles imposables"
    reference = "https://www.tax.gov.ma"  # CGI, articles 57-27° et 60-I

    def formula(person, period, parameters):
        return max_(
            person("pension_brute_annuelle", period)
            - person("pension_exoneree_annuelle", period),
            0,
        )


class abattement_pension_annuel(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Abattement forfaitaire annuel sur les pensions imposables "
        "(70 % jusqu'à 168 000 DH, 40 % au-delà)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, article 60-I

    def formula(person, period, parameters):
        base = max_(
            person("pension_imposable_brute_annuelle", period)
            - person("cotisations_pensions", period),
            0,
        )
        # Le seuil de 168 000 DH date de 2014 : hors du champ modélisé
        # (2026 et après), aucune pension imposable ne subsiste.
        if period.start.year < DEBUT_IMPOSITION_PENSIONS:
            return person.filled_array(0.0)
        params = parameters(period).impot_revenu.pensions
        # 70 % sur la fraction qui ne dépasse pas le seuil annuel, 40 % pour
        # le surplus (article 60-I).
        return params.taux_premiere_tranche * min_(
            base, params.seuil_premiere_tranche
        ) + params.taux_surplus * max_(base - params.seuil_premiere_tranche, 0)


class pension_nette_imposable_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pensions nettes annuelles entrant dans le revenu global imposable"
    reference = "https://www.tax.gov.ma"  # CGI, articles 60-I et 73-I

    def formula(person, period, parameters):
        base = max_(
            person("pension_imposable_brute_annuelle", period)
            - person("cotisations_pensions", period),
            0,
        )
        return max_(base - person("abattement_pension_annuel", period), 0)


class retenue_pension_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Retenue à la source annuelle sur la pension, barème moins charges de "
        "famille (plancher à zéro)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, articles 73-I, 74 et 156

    def formula(person, period, parameters):
        bareme = parameters(period).impot_revenu.bareme
        impot = bareme.calc(person("pension_nette_imposable_annuelle", period))
        # Article 75 : les réductions pour charges de famille s'imputent sur
        # la retenue à la source.
        return max_(impot - person("deduction_charges_famille", period), 0)


class pension_nette_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pension nette annuelle après retenue à la source"
    reference = "https://www.tax.gov.ma"  # CGI, articles 60-I, 73-I et 156

    def formula(person, period, parameters):
        # La retenue est calculée sur la pension seule, comme le fait le
        # débirentier ; avec d'autres revenus, l'impôt définitif est
        # `impot_sur_le_revenu` et la régularisation annuelle peut différer.
        return person("pension_brute_annuelle", period) - person(
            "retenue_pension_annuelle", period
        )
