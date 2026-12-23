"""Calculateur borné de remboursement AMO (Loi n° 65-00, secteur privé / CNSS).

Modélise le remboursement des soins de santé au titre de l'Assurance Maladie
Obligatoire de base (Loi n° 65-00, Dahir n° 1-02-296 du 3 octobre 2002,
BO n° 5058 du 21 novembre 2002, pp. 1335-1336) et du Décret n° 2-05-737 du
18 juillet 2005 (BO n° 5344 du 18 août 2005, p. 613) :

- Assiette remboursable bornée par la Tarification nationale de référence (TNR) :
  ``min(frais_sante_engages, tarif_national_reference)`` (Loi 65-00, art. 9 et 12).
  Si ``tarif_national_reference`` vaut 0 alors que ``frais_sante_engages > 0``,
  la base remboursable est nulle (aucun TNR n'est fabriqué).
- Taux de remboursement (Décret n° 2-05-737, art. 2) :
  - 70 % de la TNR pour les soins courants couverts ;
  - 90 % de la TNR pour les affections de longue durée / coûteuses (ALD/ALC)
    prises en charge dans les hôpitaux publics et établissements de santé de l'État.
- Exclusions légales :
  - Non-assurés CNSS (``assure_cnss == False``) ;
  - Accidents du travail et maladies professionnelles (AT/MP, Loi 65-00, art. 7, al. 2) ;
  - Prestations exclues par l'article 8 de la Loi 65-00 (chirurgie esthétique,
    cures thermales, acupuncture, mésothérapie, thalassothérapie, homéopathie,
    médecine dite douce).
- Reste à charge : ``frais_sante_engages - remboursement_amo`` (ticket modérateur
  et éventuel dépassement d'honoraires).
"""

from numpy import maximum as max_, minimum as min_, round as round_, where
from openfisca_core.periods import MONTH
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Person

BO_LOI_65_00 = "https://www.sgg.gov.ma/BO/bo_fr/2002/bo_5058_fr.pdf"
BO_DECRET_2_05_737 = "https://www.sgg.gov.ma/BO/bo_fr/2005/bo_5344_fr.pdf#page=9"


class frais_sante_engages(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = "Frais de santé engagés sur le mois"
    reference = f"{BO_LOI_65_00}#page=8"


class tarif_national_reference(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = "Tarification nationale de référence (TNR) des soins engagés"
    reference = f"{BO_LOI_65_00}#page=8"


class affection_longue_duree(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Affection de longue durée ou longue et coûteuse (ALD/ALC)"
    reference = BO_DECRET_2_05_737


class etablissement_sante_public(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Soins dispensés dans un hôpital public ou établissement de santé de l'État"
    reference = BO_DECRET_2_05_737


class soins_exclus_amo(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Soins exclus de l'AMO (chirurgie esthétique, cures thermales, "
        "acupuncture, mésothérapie, thalassothérapie, homéopathie, médecine douce)"
    )
    reference = f"{BO_LOI_65_00}#page=8"


class eligible_remboursement_amo(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Éligibilité au remboursement AMO (assuré CNSS hors AT/MP et soins exclus)"
    reference = f"{BO_LOI_65_00}#page=7"

    def formula(person, period, parameters):
        assure = person("assure_cnss", period)
        at_mp = person("accident_travail_ou_maladie_pro", period)
        soins_exclus = person("soins_exclus_amo", period)
        return assure & ~at_mp & ~soins_exclus


class taux_remboursement_amo(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "/1"
    label = "Taux de remboursement AMO applicable (0.70 standard, 0.90 ALD public)"
    reference = BO_DECRET_2_05_737

    def formula(person, period, parameters):
        eligible = person("eligible_remboursement_amo", period)
        ald = person("affection_longue_duree", period)
        public = person("etablissement_sante_public", period)
        p = parameters(period).prestations_sociales.remboursement_amo

        taux = where(ald & public, p.taux_ald_hopital_public, p.taux_standard)
        return where(eligible, taux, 0.0)


class remboursement_amo(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Montant remboursé par l'AMO (CNSS)"
    reference = BO_DECRET_2_05_737

    def formula(person, period, parameters):
        eligible = person("eligible_remboursement_amo", period)
        frais = max_(person("frais_sante_engages", period), 0.0)
        tnr = max_(person("tarif_national_reference", period), 0.0)
        taux = person("taux_remboursement_amo", period)

        base_remboursable = min_(frais, tnr)
        return where(eligible, round_(base_remboursable * taux, 2), 0.0)


class reste_a_charge_amo(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Reste à charge après remboursement AMO (ticket modérateur et dépassement)"
    reference = f"{BO_LOI_65_00}#page=8"

    def formula(person, period, parameters):
        frais = max_(person("frais_sante_engages", period), 0.0)
        remboursement = person("remboursement_amo", period)
        return round_(frais - remboursement, 2)
