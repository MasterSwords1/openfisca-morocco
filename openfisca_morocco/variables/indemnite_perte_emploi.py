"""Indemnité pour perte d'emploi (IPE) servie par la CNSS.

Loi n° 03-14 modifiant et complétant le dahir n° 1-72-184 relatif au régime de
sécurité sociale, articles 46 bis à 46 quinquies (BO n° 6292 du 18 septembre
2014, p. 4086) :

- conditions d'ouverture : perte involontaire d'emploi, au moins 780 jours
  d'assurance sur les 36 derniers mois dont 260 sur les 12 derniers (les jours
  d'assurance volontaire ne comptent pas), inscription à l'ANAPEC et aptitude
  au travail ;
- exclusion des titulaires d'une pension d'invalidité ou de vieillesse
  (article 64 du même dahir) ;
- montant : 70 % du salaire mensuel moyen déclaré sur les 36 derniers mois,
  sans excéder le salaire minimum légal (SMIG non agricole) ;
- durée : 6 mois à compter du lendemain de la perte d'emploi, sans délai de
  carence ni dégressivité ; une reprise d'emploi met fin au droit (article
  46 quinquies, qui impose de la déclarer).

Le salaire mensuel moyen sur 36 mois est saisi comme input : le modèle ne
reconstitue pas l'historique des déclarations CNSS. Ce qui n'est pas modélisé :
le délai de forclusion de 60 jours (procédural, il dépend de la date de dépôt),
le refus d'une offre convenable ou la radiation de l'ANAPEC (saisis
indirectement par ``inscrit_anapec``), le reliquat dû aux ayants droit en cas de
décès, le SMAG agricole, et l'articulation au jour près entre la date de perte
d'emploi et les mensualités (le droit est compté en mois entiers depuis le mois
de la perte).
"""

from datetime import date

from numpy import datetime64, maximum as max_, minimum as min_, where
from openfisca_core.periods import ETERNITY, MONTH
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Person

BO_LOI_03_14 = "https://www.sgg.gov.ma/BO/bo_fr/2014/BO_6292_fr.pdf"
DATE_ENTREE_VIGUEUR = date(2014, 12, 1)


def _avant_entree_en_vigueur(period):
    return (period.start.year, period.start.month) < (
        DATE_ENTREE_VIGUEUR.year,
        DATE_ENTREE_VIGUEUR.month,
    )


def _mois_depuis_perte(person, period):
    perte = person("date_perte_emploi", period)
    return (datetime64(period.start.date, "M") - perte.astype("datetime64[M]")).astype(
        int
    )


def _ipe_renseignee(person, period):
    return (
        (person("salaire_moyen_ipe_36_mois", period) > 0)
        | (person("jours_assurance_ipe_36_mois", period) > 0)
        | (person("jours_assurance_ipe_12_mois", period) > 0)
        | person("perte_emploi_involontaire", period)
        | person("inscrit_anapec", period)
        | ~person("apte_au_travail", period)
        | person("titulaire_pension_invalidite_vieillesse", period)
        | person("reprise_emploi", period)
        | (person("date_perte_emploi", period) != datetime64(DATE_ENTREE_VIGUEUR))
    )


def _guard_vigueur(person, period):
    """Signale un usage avant 2014-12 et indique s'il faut retourner zéro."""
    if not _avant_entree_en_vigueur(period):
        return False
    if _ipe_renseignee(person, period).any():
        raise ValueError("IPE is only modelled from December 2014.")
    return True


class salaire_moyen_ipe_36_mois(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Salaire mensuel moyen déclaré au cours des 36 mois précédant la perte "
        "d'emploi (salaire de référence)"
    )
    reference = BO_LOI_03_14


class jours_assurance_ipe_36_mois(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    label = (
        "Jours d'assurance au régime de sécurité sociale sur les 36 mois "
        "précédant la perte d'emploi (hors assurance volontaire)"
    )
    reference = BO_LOI_03_14


class jours_assurance_ipe_12_mois(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    label = "Jours d'assurance au régime de sécurité sociale sur les 12 derniers mois"
    reference = BO_LOI_03_14


class perte_emploi_involontaire(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Perte d'emploi indépendante de la volonté du salarié"
    reference = BO_LOI_03_14


class inscrit_anapec(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Inscrit comme demandeur d'emploi auprès de l'ANAPEC"
    reference = BO_LOI_03_14


class apte_au_travail(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = True
    label = "Apte au travail (par défaut, oui)"
    reference = BO_LOI_03_14


class titulaire_pension_invalidite_vieillesse(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Titulaire d'une pension d'invalidité ou de vieillesse, exclu de "
        "l'indemnité pour perte d'emploi (article 64)"
    )
    reference = BO_LOI_03_14


class date_perte_emploi(Variable):
    value_type = date
    entity = Person
    definition_period = ETERNITY
    default_value = DATE_ENTREE_VIGUEUR
    label = "Date de la perte d'emploi (point de départ des six mois d'indemnisation)"
    reference = BO_LOI_03_14


class reprise_emploi(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Reprise d'un emploi pendant la période d'indemnisation, qui met fin "
        "au droit (article 46 quinquies)"
    )
    reference = BO_LOI_03_14


class salaire_reference_ipe(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Salaire de référence IPE : 70 % du salaire moyen déclaré, plafonné au "
        "SMIG non agricole"
    )
    reference = BO_LOI_03_14

    def formula(person, period, parameters):
        if _guard_vigueur(person, period):
            return person.filled_array(0.0)
        params = parameters(period).prestations_sociales.indemnite_perte_emploi
        smig = parameters(period).code_travail.smig.smig_mensuel
        salaire_moyen = max_(person("salaire_moyen_ipe_36_mois", period), 0)
        return min_(salaire_moyen * params.taux_remplacement, smig)


class eligible_ipe(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Éligibilité à l'indemnité pour perte d'emploi"
    reference = BO_LOI_03_14

    def formula(person, period, parameters):
        if _guard_vigueur(person, period):
            return person.filled_array(False)
        params = parameters(period).prestations_sociales.indemnite_perte_emploi
        mois_depuis_perte = _mois_depuis_perte(person, period)
        return (
            person("perte_emploi_involontaire", period)
            & (
                person("jours_assurance_ipe_36_mois", period)
                >= params.jours_assurance_requis_36_mois
            )
            & (
                person("jours_assurance_ipe_12_mois", period)
                >= params.jours_assurance_requis_12_mois
            )
            & person("inscrit_anapec", period)
            & person("apte_au_travail", period)
            & ~person("titulaire_pension_invalidite_vieillesse", period)
            & ~person("reprise_emploi", period)
            & (mois_depuis_perte >= 0)
            & (mois_depuis_perte < params.duree_indemnisation_mois)
        )


class mois_restants_ipe(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    label = "Mensualités IPE restant à servir, mois courant inclus"
    reference = BO_LOI_03_14

    def formula(person, period, parameters):
        if _guard_vigueur(person, period):
            return person.filled_array(0)
        params = parameters(period).prestations_sociales.indemnite_perte_emploi
        mois_depuis_perte = _mois_depuis_perte(person, period)
        return where(
            person("eligible_ipe", period),
            max_(params.duree_indemnisation_mois - mois_depuis_perte, 0),
            0,
        )


class indemnite_perte_emploi_mensuelle(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Indemnité pour perte d'emploi mensuelle servie à la personne"
    reference = BO_LOI_03_14

    def formula(person, period):
        return where(
            person("eligible_ipe", period),
            person("salaire_reference_ipe", period),
            0.0,
        )
