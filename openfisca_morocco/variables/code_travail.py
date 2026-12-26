"""Code du travail — primes, indemnités et temps de travail.

Règles encodées à partir de la Loi n° 65-99 portant Code du travail
(BO n° 5167 du 8 décembre 2003, complété par le BO n° 5210). Le Code est entré
en vigueur le 8 juin 2004, six mois après sa publication (article 589) ; le
modèle commence en juillet 2004, premier mois complet et début de la série du
SMIG :

- article 350 : prime d'ancienneté de 5 % après deux ans, 10 % après cinq ans,
  15 % après douze ans, 20 % après vingt ans et 25 % après vingt-cinq ans ;
- article 353 : assiette de la prime (salaire, accessoires et majorations pour
  heures supplémentaires, hors éléments exclus) ;
- articles 52 et 53 : indemnité de licenciement après six mois d'ancienneté,
  à raison de 96, 144, 192 ou 240 heures de salaire par année ou fraction
  d'année selon la tranche ;
- article 356 : salaire minimum légal, dont le SMIG non agricole est fixé par
  décret et calculé sur 191 heures par mois ;
- articles 196 à 202 : heures supplémentaires, majorées de 25 % ou 50 % selon
  l'horaire et portées à 50 % ou 100 % le jour du repos hebdomadaire ;
- décret n° 2-04-570 : plafond annuel de 80 heures supplémentaires, porté à
  100 heures après consultation des délégués des salariés ;
- articles 231, 232 et 238 : congé annuel payé de un jour et demi par mois de
  service (deux jours avant dix-huit ans), majoré de un jour et demi par
  période de cinq années, dans la limite de trente jours.

L'assiette de la prime est l'entrée `salaire_de_base` : l'appelant y agrège
les éléments retenus par l'article 353. `salaire_brut_global` est ensuite
recalculé comme `salaire_de_base + prime_anciennete_legale` lorsque
l'utilisateur ne fournit pas directement `salaire_brut_global`.

L'indemnité de licenciement utilise le salaire brut global du mois comme
approximation de la moyenne des salaires des cinquante-deux semaines
précédant la rupture (art. 55), avec un plancher au SMIG (art. 56). Les
dommages-intérêts pour licenciement abusif, l'indemnité de préavis, la
majoration de 100 % des délégués (art. 58) et l'indemnité de perte d'emploi
ne sont pas modélisées.
"""

from numpy import ceil, floor, maximum as max_, minimum as min_, where
from openfisca_core.holders import set_input_divide_by_period
from openfisca_core.model_api import ADD
from openfisca_core.periods import MONTH, YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.debuts_modelisation import DEBUT_CODE_TRAVAIL
from openfisca_morocco.entities import Person

_CODE_DU_TRAVAIL = "https://www.sgg.gov.ma/BO/bo_ar/2003/BO_5167_ar.pdf"

# Salaries are stored as float32. An annual amount divided by twelve can land
# a fraction below the exact centime (for example 3,266.0998 for 3,266.10), so
# the compliance check allows half a centime and stays at the published centime.
_CENTIME_TOLERANCE = 0.005


def _check_labor_period(period):
    """The Code du travail and the SMIG series are modelled from July 2004.

    The Code entered into force on 8 June 2004, six months after its
    publication (article 589, BO n° 5167); July 2004 is the first full month
    and the start of the SMIG series.
    """
    if (period.start.year, period.start.month) < DEBUT_CODE_TRAVAIL:
        raise ValueError("The Code du travail is only modelled from July 2004.")


class salaire_de_base(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    unit = "currency-MAD"
    label = (
        "Salaire de base mensuel servant d'assiette à la prime d'ancienneté "
        "(articles 350 et 353)"
    )
    reference = _CODE_DU_TRAVAIL

    # Entrée : l'appelant agrège les éléments retenus par l'article 353.


class anciennete_annees(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "year"
    label = (
        "Ancienneté du salarié dans la même entreprise, en années "
        "(une fraction d'année est acceptée)"
    )
    reference = _CODE_DU_TRAVAIL

    # Entrée : l'ancienneté est une donnée de paie, non calculée depuis une
    # date d'embauche. Les périodes assimilées (art. 351 et 352) sont à la
    # charge de l'appelant.


class prime_anciennete_legale(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Prime d'ancienneté légale mensuelle (article 350)"
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        params = parameters(period).code_travail.prime_anciennete
        anciennete = person("anciennete_annees", period)
        # Paliers, pas taux marginaux : le taux le plus élevé atteint s'applique
        # à toute l'assiette.
        taux = where(
            anciennete >= params.seuil_25_ans,
            params.taux_25_ans,
            where(
                anciennete >= params.seuil_20_ans,
                params.taux_20_ans,
                where(
                    anciennete >= params.seuil_12_ans,
                    params.taux_12_ans,
                    where(
                        anciennete >= params.seuil_5_ans,
                        params.taux_5_ans,
                        where(
                            anciennete >= params.seuil_2_ans,
                            params.taux_2_ans,
                            0.0,
                        ),
                    ),
                ),
            ),
        )
        return person("salaire_de_base", period) * taux


class licenciement_sans_faute(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = (
        "Licenciement prononcé pour un motif autre qu'une faute grave "
        "(articles 52 et 61)"
    )
    reference = _CODE_DU_TRAVAIL

    # Entrée : le motif du licenciement est une décision de l'employeur, pas
    # une donnée calculable.


class indemnite_licenciement_legale(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Indemnité légale de licenciement (articles 52 et 53)"
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        params = parameters(period).code_travail.indemnite_licenciement
        smig = parameters(period).code_travail.smig
        anciennete = person("anciennete_annees", period)
        eligible = (anciennete >= params.anciennete_minimale_mois / 12) & person(
            "licenciement_sans_faute", period
        )
        # « Pour chaque année ou fraction d'année » : une fraction compte pour
        # une année entière.
        annees = ceil(anciennete)
        heures = (
            params.heures_par_annee_1_5 * min_(annees, 5)
            + params.heures_par_annee_6_10 * min_(max_(annees - 5, 0), 5)
            + params.heures_par_annee_11_15 * min_(max_(annees - 10, 0), 5)
            + params.heures_par_annee_16_plus * max_(annees - 15, 0)
        )
        # Art. 55 : moyenne des salaires des 52 semaines précédentes. Le mois
        # courant est utilisé comme approximation. Art. 56 : plancher au SMIG.
        salaire_reference = max_(
            person("salaire_brut_global", period), smig.smig_mensuel
        )
        salaire_horaire = salaire_reference / smig.heures_mensuelles
        return where(eligible, heures * salaire_horaire, 0.0)


class salaire_conforme_smig(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Le salaire brut global atteint-il le SMIG mensuel ? (article 356)"
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        smig = parameters(period).code_travail.smig
        return person("salaire_brut_global", period) >= (
            smig.smig_mensuel - _CENTIME_TOLERANCE
        )


class secteur_agricole(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Salarié relevant du secteur agricole (SMAG applicable au lieu du SMIG, "
        "Code du travail art. 356–358 et Décret n° 2-08-358 art. 2)"
    )
    reference = "https://www.sgg.gov.ma/BO/bo_fr/2004/bo_5210_fr.pdf#page=40"


class salaire_conforme_smag(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = (
        "Le salaire en espèces atteint-il le SMAG mensuel (26 jours, hors "
        "avantages en nature) ? (articles 356 à 358)"
    )
    reference = "https://www.sgg.gov.ma/BO/bo_fr/2004/bo_5210_fr.pdf#page=40"

    def formula(person, period, parameters):
        _check_labor_period(period)
        smag = parameters(period).code_travail.smag
        # Art. 357 du Code du travail : dans les activités agricoles, les
        # avantages en nature ne sont pas pris en compte pour le calcul du
        # salaire minimum légal.
        salaire_especes = person("salaire_brut_global", period) - max_(
            person("avantages_en_nature", period), 0
        )
        return salaire_especes >= (smag.smag_mensuel - _CENTIME_TOLERANCE)


# --- Heures supplémentaires (articles 196 à 202, décret n° 2-04-570) ---------

_DECRET_HEURES_SUPPLEMENTAIRES = "https://www.sgg.gov.ma/BO/bo_fr/2005/BO_5280_fr.pdf"


class assiette_heures_supplementaires(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    set_input = set_input_divide_by_period
    unit = "currency-MAD"
    label = (
        "Assiette mensuelle des heures supplémentaires : salaire et accessoires, "
        "hors allocations familiales, pourboires et remboursements de frais "
        "(article 202)"
    )
    reference = _CODE_DU_TRAVAIL

    # Entrée : l'appelant agrège les éléments retenus par l'article 202.


class heures_supplementaires_jour(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "hour"
    label = (
        "Heures supplémentaires effectuées de 6 h à 21 h, hors jour de repos "
        "hebdomadaire (article 201)"
    )
    reference = _CODE_DU_TRAVAIL


class heures_supplementaires_nuit(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "hour"
    label = (
        "Heures supplémentaires effectuées de 21 h à 6 h, hors jour de repos "
        "hebdomadaire (article 201)"
    )
    reference = _CODE_DU_TRAVAIL


class heures_supplementaires_repos_jour(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "hour"
    label = (
        "Heures supplémentaires effectuées de 6 h à 21 h le jour du repos "
        "hebdomadaire (article 201)"
    )
    reference = _CODE_DU_TRAVAIL


class heures_supplementaires_repos_nuit(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "hour"
    label = (
        "Heures supplémentaires effectuées de 21 h à 6 h le jour du repos "
        "hebdomadaire (article 201)"
    )
    reference = _CODE_DU_TRAVAIL


class taux_horaire_heures_supplementaires(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Taux horaire des heures supplémentaires : assiette de l'article 202 "
        "divisée par la durée mensuelle légale"
    )
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        # Article 238 : 191 heures par mois dans les activités non agricoles,
        # paramètre déjà porté par le SMIG.
        heures_mensuelles = parameters(period).code_travail.smig.heures_mensuelles
        return person("assiette_heures_supplementaires", period) / heures_mensuelles


class majoration_heures_supplementaires(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Majoration légale des heures supplémentaires du mois (article 201)"
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        params = parameters(period).code_travail.heures_supplementaires
        taux = person("taux_horaire_heures_supplementaires", period)
        return taux * (
            person("heures_supplementaires_jour", period) * params.majoration_jour
            + person("heures_supplementaires_nuit", period) * params.majoration_nuit
            + person("heures_supplementaires_repos_jour", period)
            * params.majoration_repos_jour
            + person("heures_supplementaires_repos_nuit", period)
            * params.majoration_repos_nuit
        )


class remuneration_heures_supplementaires(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Rémunération des heures supplémentaires : heures au taux normal plus "
        "majoration (articles 201 et 202)"
    )
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        heures = (
            person("heures_supplementaires_jour", period)
            + person("heures_supplementaires_nuit", period)
            + person("heures_supplementaires_repos_jour", period)
            + person("heures_supplementaires_repos_nuit", period)
        )
        return heures * person("taux_horaire_heures_supplementaires", period) + person(
            "majoration_heures_supplementaires", period
        )


class accord_delegues_heures_supplementaires(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = (
        "Accord des délégués des salariés pour porter le plafond annuel "
        "d'heures supplémentaires à 100 heures (décret n° 2-04-570, article 2)"
    )
    reference = _DECRET_HEURES_SUPPLEMENTAIRES


class heures_supplementaires_annuelles(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "hour"
    label = "Total annuel des heures supplémentaires effectuées"
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        return (
            person("heures_supplementaires_jour", period, options=[ADD])
            + person("heures_supplementaires_nuit", period, options=[ADD])
            + person("heures_supplementaires_repos_jour", period, options=[ADD])
            + person("heures_supplementaires_repos_nuit", period, options=[ADD])
        )


class heures_supplementaires_conformes(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = (
        "Le total annuel des heures supplémentaires respecte-t-il le plafond "
        "légal de 80 heures, porté à 100 heures avec l'accord des délégués ?"
    )
    reference = _DECRET_HEURES_SUPPLEMENTAIRES

    def formula(person, period, parameters):
        params = parameters(period).code_travail.heures_supplementaires
        plafond = where(
            person("accord_delegues_heures_supplementaires", period),
            params.plafond_annuel_avec_accord,
            params.plafond_annuel,
        )
        return person("heures_supplementaires_annuelles", period) <= plafond


# --- Congé annuel payé (articles 231, 232 et 238) ---------------------------

# Article 231 : le taux majoré s'applique aux salariés âgés de moins de
# dix-huit ans.
_AGE_MINEUR = 18


class conges_jours_acquis(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    unit = "day"
    label = (
        "Jours de congé annuel payé acquis pour une année de service "
        "(articles 231 et 232)"
    )
    reference = _CODE_DU_TRAVAIL

    def formula(person, period, parameters):
        _check_labor_period(period)
        params = parameters(period).code_travail.conge_paye
        # L'ancienneté et l'âge sont appréciés au premier mois de l'année de
        # congé ; l'année de service est supposée complète.
        debut = period.first_month
        anciennete = person("anciennete_annees", debut)
        age = person("age", debut)
        jours_par_mois = where(
            age < _AGE_MINEUR, params.jours_par_mois_mineur, params.jours_par_mois
        )
        # Douze mois de service dans l'année (art. 231), majorés d'un jour et
        # demi par période entière de cinq années (art. 232).
        droits = (
            12 * jours_par_mois
            + floor(anciennete / params.annees_par_periode_supplementaire)
            * params.jours_supplementaires_par_periode
        )
        return where(
            anciennete >= params.mois_ouverture_droit / 12,
            min_(droits, params.plafond_jours),
            0.0,
        )
