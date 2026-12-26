"""Retirement pensions: CNSS (private sector) and RCAR (public contract staff).

The two schemes are separate rule sets with separate parameters:

- CNSS, dahir portant loi n° 1-72-184 of 27 July 1972 (BO n° 3121), articles
  47 to 61, as amended by loi n° 02-24 (BO n° 7383) and décret n° 2-25-265
  (BO n° 7399): invalidity, old-age (including proportional pension from 1 320
  days since 2023-01-01) and survivors' pensions, with minimum pensions fixed
  by decree.
- RCAR, dahir portant loi n° 1-77-216 of 4 October 1977 and its application
  decree n° 2-77-551 (BO n° 3389 bis), modified by decree n° 2-20-935
  (BO n° 7036). The liquidation rules summarised here are the ones published
  by the RCAR on its "Régime général" page.

Career reconstruction is out of scope: the caller supplies the reference
salary and the number of valid days or years, and the package applies the
statutory rate. ``docs/legislation/retraite.md`` states what is and is not modelled.
"""

from numpy import (
    datetime64,
    floor,
    maximum as max_,
    minimum as min_,
    round as round_,
    select,
    where,
)
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import MONTH, YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Person

# Un an compte douze mois; les taux annuels RCAR sont ramenés au mois.
MOIS_PAR_AN = 12

CNSS = [
    "https://www.sgg.gov.ma/BO/bo_fr/1972/bo_3121_fr.pdf",  # Dahir 1-72-184, articles 47 to 61
    "https://www.sgg.gov.ma/BO/AR/3111/2025/BO_7383_Ar.pdf#page=8",  # Loi 02-24
    "https://www.sgg.gov.ma/BO/AR/3111/2025/BO_7399_Ar.pdf#page=3",  # Décret 2-25-265
]
RCAR = "https://www.sgg.gov.ma/BO/bo_fr/1977/bo_3389-bis_fr.pdf"  # RCAR régime général


# ---------------------------------------------------------------------------
# CNSS
# ---------------------------------------------------------------------------


class salaire_moyen_reference_retraite(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Salaire mensuel moyen de référence de la pension CNSS (moyenne des "
        "meilleures années, plafonnée à l'assiette de cotisation)"
    )
    reference = CNSS

    # The average itself is reconstructed outside the package: the dahir
    # (articles 50 and 55) defines it as the total of the salaries subject to
    # contribution over the best 1 or 5 years (invalidity) or 3 or 5 years
    # (old age), divided by 12, 36 or 60.


class duree_assurance_retraite(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Durée d'assurance retraite, en jours (CNSS)"
    reference = CNSS


class invalidite_reconnue(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Invalidité permanente totale reconnue par la CNSS"
    reference = CNSS


class invalidite_origine_accident(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Invalidité consécutive à un accident (dispense de durée d'assurance)"
    reference = CNSS


class jours_assurance_douze_mois_invalidite(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    default_value = 0.0
    label = (
        "Jours d'assurance dans les douze mois précédant l'incapacité "
        "(condition d'ouverture de la pension d'invalidité CNSS)"
    )
    reference = CNSS


class assistance_tierce_personne(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Recours obligatoire à l'assistance permanente d'une tierce personne"
    reference = CNSS


class nombre_conjoints_survivants(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Nombre de conjoints survivants ouvrant droit à pension"
    reference = CNSS


class nombre_orphelins_pere_et_mere(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Nombre d'orphelins de père et de mère ouvrant droit à pension"
    reference = CNSS


class nombre_orphelins_pere_ou_mere(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Nombre d'orphelins de père ou de mère ouvrant droit à pension"
    reference = CNSS


class pension_reference_survivants(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Pension d'invalidité ou de vieillesse du défunt servant de base à la "
        "pension de survivants"
    )
    reference = CNSS


def _taux_cnss(jours, parametres):
    """Statutory rate: 50 % plus 1 % per 216-day period beyond 3 240 days."""
    tranches = floor(
        max_(jours - parametres.seuil_majoration_jours, 0) / parametres.tranche_jours
    )
    return min_(
        parametres.taux_base + tranches * parametres.majoration_par_tranche,
        parametres.taux_maximum,
    )


class pension_vieillesse_cnss(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Pension de vieillesse mensuelle servie par la CNSS"
    reference = CNSS

    def formula(person, period, parameters):
        parametres = parameters(period).prestations_sociales.retraites.cnss.vieillesse
        age = person("age", period)
        jours = max_(person("duree_assurance_retraite", period.start.year), 0)
        salaire = max_(person("salaire_moyen_reference_retraite", period), 0)
        minimum = parameters(period).prestations_sociales.retraites.cnss.minimum_mensuel
        eligible = (age >= parametres.age_legal) & (
            jours >= parametres.seuil_majoration_jours
        )
        pension = max_(salaire * _taux_cnss(jours, parametres), minimum)
        return where(eligible, pension, 0.0)

    def formula_2023_01_01(person, period, parameters):
        """Loi n° 02-24 (BO 7383) et Décret n° 2-25-265 (BO 7399).

        Note : la limite d'âge de 55 ans pour les mineurs de fond (art. 13 de
        la loi n° 02-24) n'est pas modélisée, conformément à docs/legislation/retraite.md.
        """
        parametres = parameters(period).prestations_sociales.retraites.cnss.vieillesse
        age = person("age", period)
        birth = person("birth", period)
        jours = max_(person("duree_assurance_retraite", period.start.year), 0)
        salaire = max_(person("salaire_moyen_reference_retraite", period), 0)

        # Art. 13 de la loi n° 02-24 : les assurés ayant atteint 60 ans avant
        # le 1er janvier 2023 (nés avant le 1er janvier 1963) restent soumis au
        # seuil de 3 240 jours.
        exclu_art13 = birth < datetime64("1963-01-01")
        duree_requise = where(
            exclu_art13,
            parametres.seuil_majoration_jours,
            parametres.duree_minimum_jours,
        )
        eligible = (age >= parametres.age_legal) & (jours >= duree_requise)

        # Décret n° 2-25-265 art. 1 : taux proportionnel arrondi à 2 décimales
        # en pourcentage (4 décimales en ratio) entre 1 320 et 3 239 jours.
        taux_proportionnel = round_(
            parametres.taux_base * (jours / parametres.seuil_majoration_jours), 4
        )
        taux = where(
            jours < parametres.seuil_majoration_jours,
            taux_proportionnel,
            _taux_cnss(jours, parametres),
        )

        # Décret n° 2-25-265 art. 2 : minimum mensuel échelonné selon la durée.
        tranches = parametres.minimum_mensuel_tranches
        minimum = select(
            [
                jours >= 2857,
                jours >= 2473,
                jours >= 2089,
                jours >= 1705,
                jours >= 1320,
            ],
            [
                tranches.tranche_2857_et_plus,
                tranches.tranche_2473_2856,
                tranches.tranche_2089_2472,
                tranches.tranche_1705_2088,
                tranches.tranche_1320_1704,
            ],
            default=0.0,
        )
        pension = max_(salaire * taux, minimum)
        return where(eligible, pension, 0.0)


class pension_invalidite_cnss(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Pension d'invalidité mensuelle servie par la CNSS"
    reference = CNSS

    def formula(person, period, parameters):
        parametres = parameters(period).prestations_sociales.retraites.cnss.invalidite
        jours = person("duree_assurance_retraite", period.start.year)
        jours_douze_mois = person(
            "jours_assurance_douze_mois_invalidite", period.start.year
        )
        salaire = max_(person("salaire_moyen_reference_retraite", period), 0)
        accident = person("invalidite_origine_accident", period)
        age = person("age", period)
        minimum = parameters(period).prestations_sociales.retraites.cnss.minimum_mensuel
        # Article 47: at least 1 080 days of insurance, of which 108 in the
        # twelve months before the incapacity, unless the invalidity results
        # from an accident.
        duree_requise = (jours >= parametres.duree_minimum_jours) & (
            jours_douze_mois >= parametres.duree_minimum_douze_mois
        )
        eligible = (
            person("invalidite_reconnue", period)
            & (age < parametres.age_legal)
            & (accident | duree_requise)
        )
        taux = _taux_cnss(jours, parametres)
        taux = taux + where(
            person("assistance_tierce_personne", period),
            parametres.majoration_tierce_personne,
            0.0,
        )
        pension = max_(salaire * taux, minimum)
        return where(eligible, pension, 0.0)


class pension_survivants_cnss(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Pension de survivants mensuelle servie par la CNSS"
    reference = CNSS

    def formula(person, period, parameters):
        parametres = parameters(period).prestations_sociales.retraites.cnss.survivants
        conjoints = max_(person("nombre_conjoints_survivants", period), 0)
        doubles = max_(person("nombre_orphelins_pere_et_mere", period), 0)
        simples = max_(person("nombre_orphelins_pere_ou_mere", period), 0)
        parts = (
            where(conjoints > 0, parametres.part_conjoint, 0.0)
            + doubles * parametres.part_orphelin_pere_et_mere
            + simples * parametres.part_orphelin_pere_ou_mere
        )
        # Article 61: the total may not exceed the deceased's pension; each
        # category is reduced proportionally when the shares exceed 100 %.
        reduction = where(parts > 1, 1 / max_(parts, 1), 1.0)
        return (
            max_(person("pension_reference_survivants", period), 0.0)
            * parts
            * reduction
        )


# ---------------------------------------------------------------------------
# RCAR
# ---------------------------------------------------------------------------


class TypeLiquidationRcar(Enum):
    normale = "Retraite normale"
    proportionnelle = "Retraite proportionnelle"
    anticipee = "Retraite anticipée"
    invalidite = "Pension d'invalidité"


class type_liquidation_rcar(Variable):
    value_type = Enum
    entity = Person
    definition_period = YEAR
    possible_values = TypeLiquidationRcar
    default_value = TypeLiquidationRcar.normale
    label = "Type de liquidation de la pension RCAR"
    reference = RCAR


class salaire_annuel_moyen_carriere_rcar(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Salaire annuel moyen de carrière revalorisé (SAMCR) du régime RCAR"
    reference = RCAR


class annees_services_valables_rcar(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Années de services valables au RCAR (affiliation, validation, rachat)"
    reference = RCAR


class annees_validation_services_anterieurs_rcar(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    default_value = 0.0
    label = "Années de validation de services antérieurs au RCAR"
    reference = RCAR


class age_liquidation_rcar(Variable):
    value_type = int
    entity = Person
    definition_period = YEAR
    label = "Âge à la liquidation de la pension RCAR"
    reference = RCAR


class pension_retraite_rcar(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Pension mensuelle du régime général du RCAR"
    reference = RCAR

    def formula(person, period, parameters):
        parametres = parameters(period).prestations_sociales.retraites.rcar
        samcr = max_(
            person("salaire_annuel_moyen_carriere_rcar", period.start.year), 0.0
        )
        # Dahir 1-77-216 art. 17 & Décret 2-77-551 arts. 28 et 35 (mod. Décret
        # 2-20-935 arts. 35 et 36) : le SAMCR est plafonné au salaire annuel
        # plafond du régime (4 fois le salaire annuel moyen, publié depuis 1978).
        if hasattr(parametres, "salaire_plafond_annuel"):
            samcr = min_(samcr, parametres.salaire_plafond_annuel)
        annees = max_(person("annees_services_valables_rcar", period.start.year), 0.0)
        validation = max_(
            person("annees_validation_services_anterieurs_rcar", period.start.year),
            0.0,
        )
        age = person("age_liquidation_rcar", period.start.year)
        type_liquidation = person("type_liquidation_rcar", period.start.year)

        # 2 % per valid year, plus 1 % per validated prior year once the rate
        # exceeds 60 % (RCAR régime général).
        taux = parametres.taux_par_annee * annees
        taux = taux + where(
            taux > parametres.seuil_taux_validation,
            parametres.taux_par_annee_validation * validation,
            0.0,
        )

        annees_invalidite = annees + max_(parametres.age_legal - age, 0)
        taux_invalidite = min_(
            parametres.taux_par_annee * annees_invalidite,
            parametres.taux_maximum_invalidite,
        )

        mois_anticipation = max_((parametres.age_legal - age) * MOIS_PAR_AN, 0)
        abattement_anticipation = min_(
            mois_anticipation * parametres.reduction_anticipation_par_mois,
            parametres.reduction_anticipation_maximum,
        )

        pension_normale = samcr * taux / MOIS_PAR_AN
        # Dahir 1-77-216 art. 21: proportional retirement at age 60 is fixed at
        # 2 % per valid year with no flat abatement (abattement_proportionnelle = 0).
        # Early retirement before 60 uses type_liquidation = anticipee.
        pension_proportionnelle = (
            samcr * taux * (1 - parametres.abattement_proportionnelle) / MOIS_PAR_AN
        )
        pension_anticipee = pension_normale * (1 - abattement_anticipation)
        pension_invalidite = samcr * taux_invalidite / MOIS_PAR_AN

        pension = select(
            [
                type_liquidation == TypeLiquidationRcar.normale,
                type_liquidation == TypeLiquidationRcar.proportionnelle,
                type_liquidation == TypeLiquidationRcar.anticipee,
                type_liquidation == TypeLiquidationRcar.invalidite,
            ],
            [
                pension_normale,
                pension_proportionnelle,
                pension_anticipee,
                pension_invalidite,
            ],
            default=0.0,
        )
        # Below three years of valid service the RCAR pays a pécule, not a
        # pension; the pécule is not modelled (see docs/legislation/retraite.md).
        return where(annees >= parametres.duree_minimum_annees, pension, 0.0)
