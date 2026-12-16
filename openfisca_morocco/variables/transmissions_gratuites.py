"""Droits d'enregistrement sur les transmissions à titre gratuit.

Modèle des droits dus à l'occasion d'une donation entre vifs ou d'une
succession (CGI, articles 127 à 135) :

- il n'existe **aucun droit de mutation par décès** au Maroc : le CGI ne
  comporte aucun tarif de succession et la dévolution héréditaire n'est pas
  imposée ; ``droits_mutation_par_deces`` vaut donc toujours zéro ;
- les droits portent sur les actes : inventaire après décès (1 %),
  partage entre cohéritiers (1,5 %), délivrance de legs (1 %) et testaments
  (droit fixe de 200 DH) ;
- la donation entre vifs est taxée à 1,5 % dans le cercle familial (ligne
  directe, époux, frères et sœurs, kafala) et, hors de ce cercle, au taux de
  la nature du bien transmis (4 %, 5 %, 6 % ou 3 %).

La base imposable suit l'article 132 : actif net à partager pour le partage
(les dettes sont déduites), valeur des biens donnés sans déduction des
charges pour la donation, actif brut pour l'inventaire après décès. Les
valeurs et les taux ne sont modélisés que pour 2026, comme le reste du
module d'enregistrement : une simulation antérieure qui fournit l'un des
inputs lève une erreur plutôt que d'appliquer un tarif non vérifié.
"""

from numpy import maximum as max_, round as round_, select, where
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.debuts_modelisation import DEBUT_TRANSMISSIONS_GRATUITES
from openfisca_morocco.entities import Household

BO_CGI = "https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5487-bis_fr.pdf"


class TypeActeTransmission(Enum):
    non_renseigne = "Non renseigné"
    donation = "Donation entre vifs"
    partage_successoral = "Partage de succession"
    inventaire_apres_deces = "Inventaire après décès"
    delivrance_legs = "Délivrance de legs"
    testament = "Testament ou libéralité à cause de mort"


class LienParenteDonation(Enum):
    non_renseigne = "Non renseigné"
    ligne_directe = "Ligne directe (ascendants, descendants)"
    conjoint = "Époux"
    fratrie = "Frères et sœurs"
    kafala = "Enfant pris en charge par kafala"
    autres = "Autres personnes (hors cercle familial)"


class NatureBienTransmis(Enum):
    non_renseigne = "Non renseigné"
    immeuble_bati = "Immeuble bâti"
    terrain_nu = "Terrain nu"
    fonds_commerce = "Fonds de commerce"
    biens_meubles = "Biens meubles"


def _taux_donation_hors_famille(nature, params):
    return select(
        [
            nature == NatureBienTransmis.immeuble_bati,
            nature == NatureBienTransmis.terrain_nu,
            nature == NatureBienTransmis.fonds_commerce,
            nature == NatureBienTransmis.biens_meubles,
        ],
        [
            params.taux.donation_hors_famille.immeuble_bati,
            params.taux.donation_hors_famille.terrain_nu,
            params.taux.donation_hors_famille.fonds_commerce,
            params.taux.donation_hors_famille.biens_meubles,
        ],
        0.0,
    )


def _taux_transmission(acte, lien, nature, params):
    hors_famille = _taux_donation_hors_famille(nature, params)
    taux_donation = select(
        [
            lien == LienParenteDonation.autres,
            lien == LienParenteDonation.non_renseigne,
        ],
        [hors_famille, 0.0],
        params.taux.donation_famille,
    )
    return select(
        [
            acte == TypeActeTransmission.donation,
            acte == TypeActeTransmission.partage_successoral,
            acte == TypeActeTransmission.inventaire_apres_deces,
            acte == TypeActeTransmission.delivrance_legs,
        ],
        [
            taux_donation,
            params.taux.partage_successoral,
            params.taux.inventaire_apres_deces,
            params.taux.delivrance_legs,
        ],
        0.0,
    )


def _transmission_renseignee(household, period):
    return (
        (
            household("type_acte_transmission", period)
            != TypeActeTransmission.non_renseigne
        )
        | (household("valeur_biens_transmis", period) != 0)
        | (household("passif_successoral", period) != 0)
        | (
            household("lien_parente_donateur", period)
            != LienParenteDonation.non_renseigne
        )
        | (
            household("nature_bien_transmis", period)
            != NatureBienTransmis.non_renseigne
        )
    )


class type_acte_transmission(Variable):
    value_type = Enum
    entity = Household
    definition_period = YEAR
    possible_values = TypeActeTransmission
    default_value = TypeActeTransmission.non_renseigne
    label = "Type d'acte de transmission à titre gratuit"
    reference = BO_CGI


class valeur_biens_transmis(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Valeur des biens transmis (donnés, partagés, inventoriés ou légués)"
    reference = BO_CGI


class passif_successoral(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Passif de la succession déduit pour le partage uniquement "
        "(article 132-I-3°) ; jamais déduit d'une donation (article 132-I-4°) "
        "ni de l'actif brut d'un inventaire (article 132-I-17°)"
    )
    reference = BO_CGI


class lien_parente_donateur(Variable):
    value_type = Enum
    entity = Household
    definition_period = YEAR
    possible_values = LienParenteDonation
    default_value = LienParenteDonation.non_renseigne
    label = "Lien de parenté entre le donateur et le donataire (article 133-I-C-4°)"
    reference = BO_CGI


class nature_bien_transmis(Variable):
    value_type = Enum
    entity = Household
    definition_period = YEAR
    possible_values = NatureBienTransmis
    default_value = NatureBienTransmis.non_renseigne
    label = (
        "Nature du bien transmis, pour le taux d'une donation hors du cercle "
        "familial (article 133-I)"
    )
    reference = BO_CGI


class base_imposable_transmission(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Base imposable de la transmission : actif net pour le partage, "
        "valeur sans déduction des charges pour la donation, actif brut pour "
        "l'inventaire (article 132)"
    )
    reference = BO_CGI

    def formula(household, period):
        if period.start.year < DEBUT_TRANSMISSIONS_GRATUITES:
            if _transmission_renseignee(household, period).any():
                raise ValueError("Transmission duties are only modelled from 2026.")
            return household.filled_array(0.0)
        acte = household("type_acte_transmission", period)
        valeur = max_(household("valeur_biens_transmis", period), 0)
        passif = max_(household("passif_successoral", period), 0)
        return where(
            acte == TypeActeTransmission.partage_successoral,
            max_(valeur - passif, 0),
            valeur,
        )


class droits_mutation_par_deces(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Droits de mutation par décès : aucun droit de succession n'existe au "
        "Maroc, la dévolution héréditaire n'est pas imposée"
    )
    reference = BO_CGI

    def formula(household, period):
        # Le CGI 2026 (articles 127 à 135) ne comporte aucun tarif de
        # mutation par décès : seuls les actes de la succession sont taxés.
        return household.filled_array(0.0)


class droits_transmission_gratuite(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Droits d'enregistrement sur la donation ou l'acte de succession"
    reference = BO_CGI

    def formula(household, period, parameters):
        if period.start.year < DEBUT_TRANSMISSIONS_GRATUITES:
            if _transmission_renseignee(household, period).any():
                raise ValueError("Transmission duties are only modelled from 2026.")
            return household.filled_array(0.0)
        params = parameters(period).enregistrement.transmissions_gratuites
        acte = household("type_acte_transmission", period)
        base = household("base_imposable_transmission", period)
        taux = _taux_transmission(
            acte,
            household("lien_parente_donateur", period),
            household("nature_bien_transmis", period),
            params,
        )
        proportionnel = where(
            (base > 0) & (taux > 0),
            max_(base * taux, params.minimum_perception),
            0.0,
        )
        fixe = where(
            acte == TypeActeTransmission.testament,
            params.droit_fixe.testament,
            0.0,
        )
        return round_(proportionnel + fixe, 2)
