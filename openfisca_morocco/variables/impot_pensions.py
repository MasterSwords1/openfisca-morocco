"""Impôt sur le revenu des pensions de retraite et rentes viagères.

Règles encodées à partir du Code Général des Impôts (2007 à 2026) :

- article 56 : les pensions et rentes viagères sont des revenus salariaux ;
- article 57-27° et dispositions transitoires (LF n° 60-24 art. 8-I & 8-IV-8 ;
  LF n° 50-25 art. 7-I & 7-IV-8) :
  - 2007-2024 : toutes les pensions (régimes de base, CIMR et autres régimes)
    sont imposables après abattement de l'article 60-I ;
  - 2025 : réduction de 50 % du montant de l'impôt dû au titre des pensions
    des régimes de retraite de base visés à l'article 59-II-A uniquement
    (la CIMR et les autres régimes restent pleinement imposables) ;
  - à compter du 1er janvier 2026 : exonération totale des régimes de retraite
    de base (CNSS, RCAR, pensions civiles et militaires) et, pour le secteur
    privé, des contrats de groupe de la CIMR remplissant les conditions de
    l'article 28-III ; les autres régimes complémentaires restent imposables ;
- article 59 (III et IV) : cotisations de prévoyance sociale et part salariale
  des primes d'assurance-groupe déductibles ;
- article 60-I : abattement forfaitaire sur le montant brut imposable après
  cotisations (40 % en 2007-2012 ; 55 % en 2013 ; 55 % jusqu'à 168 000 DH et
  40 % pour le surplus en 2014-2019 ; 60 % / 40 % en 2020-2022 ; 70 % / 40 %
  à compter de 2023) ;
- article 73-I : barème progressif annuel ;
- article 74 : déduction pour charges de famille ;
- article 156 : retenue à la source par le débirentier.

Le modèle couvre les pensions de vieillesse/retraite des régimes de base
(CNSS et RCAR, calculées dans ``retraite.py``) et les pensions d'autres
régimes fournies en entrée. Les pensions d'invalidité (exonérées par
l'article 57-4°), les pensions de survivants et la réduction de 80 % sur les
pensions étrangères de l'article 76 ne sont pas modélisées.
"""

from numpy import (
    clip,
    divide,
    float64,
    maximum as max_,
    minimum as min_,
    sum as sum_,
    where,
    zeros_like,
)
from openfisca_core.periods import MONTH, YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.debuts_modelisation import (
    DEBUT_ABATTEMENT_PENSIONS_SEUIL,
    DEBUT_IMPOSITION_PENSIONS,
)
from openfisca_morocco.entities import Person


def _check_pension_period(period, *arrays):
    """Pension taxation is encoded from 2007 (CGI codification, LF 43-06)."""
    if period.start.year < DEBUT_IMPOSITION_PENSIONS and any(
        (arr != 0).any() for arr in arrays
    ):
        raise ValueError("Pension taxation is only modelled from 2007.")


def _part_pension_regimes_base(person, period):
    """Share of gross taxable pensions coming from base schemes (0 to 1)."""
    pension_base = max_(person("pension_regimes_base_annuelle", period), 0.0)
    pension_imp_brute = max_(person("pension_imposable_brute_annuelle", period), 0.0)
    return clip(
        divide(
            pension_base,
            pension_imp_brute,
            out=zeros_like(pension_base, dtype=float),
            where=pension_imp_brute > 0,
        ),
        0.0,
        1.0,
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

    # Entrée : montant annuel des pensions de groupe de la CIMR. Exonérées à
    # compter de 2026 (LF n° 50-25, art. 7-I & 7-IV-8) si les conditions de
    # l'article 28-III sont remplies ; pleinement imposables de 2007 à 2025.
    # Le contrat individuel reste imposable et se déclare dans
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
        base = person("pension_regimes_base_annuelle", period)
        cimr_brut = person("pension_complementaire_cimr_annuelle", period)
        autres_brut = person("pension_autre_regime_annuelle", period)
        _check_pension_period(period, base, cimr_brut, autres_brut)
        return max_(base, 0.0) + max_(cimr_brut, 0.0) + max_(autres_brut, 0.0)


class pension_exoneree_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Pensions annuelles exonérées d'IR (article 57-27°)"
    reference = "https://www.tax.gov.ma"  # CGI, article 57-27°

    def formula(person, period, parameters):
        base = person("pension_regimes_base_annuelle", period)
        cimr_brut = person("pension_complementaire_cimr_annuelle", period)
        _check_pension_period(period, base, cimr_brut)
        if period.start.year < DEBUT_IMPOSITION_PENSIONS:
            return person.filled_array(0.0)
        params = parameters(period).impot_revenu.pensions
        # Avant 2026 : aucune exonération art. 57-27°. À compter de 2026 :
        # régimes de base (LF 60-24) et contrats de groupe de la CIMR (LF 50-25).
        return where(
            params.exoneration_regimes_base_en_vigueur > 0, max_(base, 0.0), 0.0
        ) + where(params.exoneration_cimr_en_vigueur > 0, max_(cimr_brut, 0.0), 0.0)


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
            0.0,
        )


class abattement_pension_annuel(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Abattement forfaitaire annuel sur les pensions imposables (CGI article 60-I)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, article 60-I

    def formula(person, period, parameters):
        base = max_(
            person("pension_imposable_brute_annuelle", period)
            - max_(person("cotisations_pensions", period), 0.0),
            0.0,
        )
        if period.start.year < DEBUT_IMPOSITION_PENSIONS:
            return person.filled_array(0.0)
        params = parameters(period).impot_revenu.pensions
        if period.start.year < DEBUT_ABATTEMENT_PENSIONS_SEUIL:
            # 2007-2012 : 40 % sur l'ensemble ; 2013 : 55 % sur l'ensemble.
            return params.taux_premiere_tranche * base
        # À compter de 2014 : taux majoré jusqu'à 168 000 DH, 40 % pour le surplus.
        return params.taux_premiere_tranche * min_(
            base, params.seuil_premiere_tranche
        ) + params.taux_surplus * max_(base - params.seuil_premiere_tranche, 0.0)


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
            - max_(person("cotisations_pensions", period), 0.0),
            0.0,
        )
        return max_(base - person("abattement_pension_annuel", period), 0.0)


class reduction_ir_pensions_regimes_base(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Réduction transitoire d'IR sur les pensions des régimes de retraite "
        "de base (50 % en 2025, LF n° 60-24 art. 8-IV-8)"
    )
    reference = "https://www.sgg.gov.ma/BO/FR/2873/2024/BO_7362_fr.pdf#page=43"

    def formula(person, period, parameters):
        if period.start.year < DEBUT_IMPOSITION_PENSIONS:
            return person.filled_array(0.0)
        taux = parameters(period).impot_revenu.pensions.reduction_ir_regimes_base
        if taux <= 0:
            return person.filled_array(0.0)
        part_base_dans_pension = _part_pension_regimes_base(person, period)
        pension_nette_base = (
            person("pension_nette_imposable_annuelle", period) * part_base_dans_pension
        )
        r_global = max_(person("revenu_global_imposable", period), 0.0)
        part_base_dans_global = clip(
            divide(
                pension_nette_base,
                r_global,
                out=zeros_like(pension_nette_base, dtype=float),
                where=r_global > 0,
            ),
            0.0,
            1.0,
        )
        ir_net_avant_reduction = max_(
            person("ir_brut", period) - person("deduction_charges_famille", period),
            0.0,
        )
        return ir_net_avant_reduction * part_base_dans_global * taux


class retenue_pension_annuelle(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Retenue à la source annuelle sur la pension, barème moins charges de "
        "famille et réduction transitoire éventuelle (plancher à zéro)"
    )
    reference = "https://www.tax.gov.ma"  # CGI, articles 73-I, 74 et 156

    def formula(person, period, parameters):
        if period.start.year < DEBUT_IMPOSITION_PENSIONS:
            _check_pension_period(period, person("pension_brute_annuelle", period))
            return person.filled_array(0.0)
        bareme = parameters(period).impot_revenu.bareme
        impot = bareme.calc(person("pension_nette_imposable_annuelle", period))
        # Article 75 : les réductions pour charges de famille s'imputent sur
        # la retenue à la source.
        apres_deduction = max_(impot - person("deduction_charges_famille", period), 0.0)
        taux_red = parameters(period).impot_revenu.pensions.reduction_ir_regimes_base
        if taux_red > 0:
            part_base = _part_pension_regimes_base(person, period)
            apres_deduction = apres_deduction * (1.0 - taux_red * part_base)
        return max_(apres_deduction, 0.0)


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
