"""Taxes locales indirectes (loi n° 47-06).

Modèle de deux taxes indirectes locales de la loi n° 47-06 relative à la
fiscalité des collectivités territoriales :

- taxe sur les débits de boissons (articles 64 à 69) ;
- taxe de séjour (articles 70 à 76).
"""

from numpy import clip, maximum as max_, round as round_, select, where
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Company

BO_5584_DEBITS = "https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5584_fr.pdf#page=19"
BO_5584_SEJOUR = "https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5584_fr.pdf#page=20"
BO_7014_SEJOUR = "https://www.sgg.gov.ma/BO/bo_fr/2021/BO_7014_fr.pdf#page=12"


class recettes_boissons_hors_tva(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    default_value = 0.0
    label = (
        "Recettes brutes annuelles hors TVA des ventes de boissons à consommer "
        "sur place (article 65)"
    )
    reference = BO_5584_DEBITS


class taux_communal_debits_boissons(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "/1"
    default_value = 0.0
    label = (
        "Taux communal de la taxe sur les débits de boissons (2 % à 10 %), "
        "fixé par délibération du conseil communal (article 66)"
    )
    reference = BO_5584_DEBITS


class taxe_debits_boissons(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe annuelle sur les débits de boissons (articles 64 à 69)"
    reference = BO_5584_DEBITS

    def formula(entreprise, period, parameters):
        p = parameters(period).taxes_locales.taxe_debits_boissons
        recettes = max_(entreprise("recettes_boissons_hors_tva", period), 0.0)
        taux_saisi = entreprise("taux_communal_debits_boissons", period)
        taux_effectif = where(
            taux_saisi > 0.0,
            clip(taux_saisi, p.taux_minimum, p.taux_maximum),
            0.0,
        )
        return round_(recettes * taux_effectif, 2)


class CategorieEtablissementSejour(Enum):
    non_renseignee = "Non renseignée"
    luxe = "Maisons d'hôtes, centres/palais de congrès, hôtels de luxe"
    hotel_5_etoiles = "Hôtels 5 étoiles et clubs privés (clubs hôteliers depuis 2021)"
    hotel_4_etoiles = "Hôtels 4 étoiles et villages de vacances"
    hotel_3_etoiles = "Hôtels 3 étoiles et résidences touristiques"
    hotel_1_2_etoiles = (
        "Hôtels 2 étoiles et 1 étoile, motels, gîtes, relais et autres ; depuis "
        "2021, établissements et autres formes d'hébergement touristique"
    )
    riad_maison_touristes = "Riads et maisons loués aux touristes (depuis 2021)"
    exonere = (
        "Hôtel non classé, pension, camping-caravaning, auberge de jeunesse "
        "(exonérés jusqu'en 2020 ; depuis 2021, tarif des autres formes "
        "d'hébergement touristique)"
    )


class categorie_etablissement_sejour(Variable):
    value_type = Enum
    possible_values = CategorieEtablissementSejour
    default_value = CategorieEtablissementSejour.non_renseignee
    entity = Company
    definition_period = YEAR
    label = (
        "Catégorie de l'établissement d'hébergement touristique pour la taxe "
        "de séjour (articles 71 et 73)"
    )
    reference = (BO_5584_SEJOUR, BO_7014_SEJOUR)


class nuitees_totales(Variable):
    value_type = int
    entity = Company
    definition_period = YEAR
    default_value = 0
    label = "Nombre total annuel de nuitées enregistrées dans l'établissement"
    reference = BO_5584_SEJOUR


class nuitees_enfants_moins_12_ans(Variable):
    value_type = int
    entity = Company
    definition_period = YEAR
    default_value = 0
    label = (
        "Nombre annuel de nuitées exonérées d'enfants de moins de 12 ans (article 71)"
    )
    reference = BO_5584_SEJOUR


class taux_communal_sejour(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    default_value = 0.0
    label = (
        "Tarif communal de la taxe de séjour par personne et par nuitée, "
        "fixé par délibération du conseil communal (article 73)"
    )
    reference = BO_5584_SEJOUR


class taxe_sejour(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe de séjour annuelle (articles 70 à 76)"
    reference = (BO_5584_SEJOUR, BO_7014_SEJOUR)

    def formula(entreprise, period, parameters):
        # Texte de 2007 : les établissements de la catégorie « exonere » ne
        # paient pas (article 71 initial).
        p = parameters(period).taxes_locales.taxe_sejour.tarif_communal
        categorie = entreprise("categorie_etablissement_sejour", period)
        categories = [
            (CategorieEtablissementSejour.luxe, p.luxe),
            (CategorieEtablissementSejour.hotel_5_etoiles, p.hotel_5_etoiles),
            (CategorieEtablissementSejour.hotel_4_etoiles, p.hotel_4_etoiles),
            (CategorieEtablissementSejour.hotel_3_etoiles, p.hotel_3_etoiles),
            (CategorieEtablissementSejour.hotel_1_2_etoiles, p.hotel_1_2_etoiles),
        ]
        return _taxe_sejour(entreprise, period, categorie, categories)

    def formula_2021_01_01(entreprise, period, parameters):
        # Loi n° 07-20 : l'article 71 n'exonère plus que les enfants de moins
        # de 12 ans ; les anciens établissements exonérés relèvent de la
        # catégorie résiduelle g) « établissements et autres formes
        # d'hébergement touristique » ; les riads et maisons loués aux
        # touristes forment la catégorie d) (article 73).
        p = parameters(period).taxes_locales.taxe_sejour.tarif_communal
        categorie = entreprise("categorie_etablissement_sejour", period)
        categories = [
            (CategorieEtablissementSejour.luxe, p.luxe),
            (CategorieEtablissementSejour.hotel_5_etoiles, p.hotel_5_etoiles),
            (CategorieEtablissementSejour.hotel_4_etoiles, p.hotel_4_etoiles),
            (CategorieEtablissementSejour.hotel_3_etoiles, p.hotel_3_etoiles),
            (CategorieEtablissementSejour.hotel_1_2_etoiles, p.hotel_1_2_etoiles),
            (
                CategorieEtablissementSejour.riad_maison_touristes,
                p.riad_maison_touristes,
            ),
            (CategorieEtablissementSejour.exonere, p.hotel_1_2_etoiles),
        ]
        return _taxe_sejour(entreprise, period, categorie, categories)


def _taxe_sejour(entreprise, period, categorie, categories):
    """Nuitées imposables × tarif communal borné à la fourchette de la catégorie."""
    nuitees_tot = max_(entreprise("nuitees_totales", period), 0)
    nuitees_enf = max_(entreprise("nuitees_enfants_moins_12_ans", period), 0)
    nuitees_imposables = max_(nuitees_tot - nuitees_enf, 0)

    conditions = [categorie == valeur for valeur, _ in categories]
    tarif_min = select(conditions, [noeud.minimum for _, noeud in categories], 0.0)
    tarif_max = select(conditions, [noeud.maximum for _, noeud in categories], 0.0)

    taux_saisi = entreprise("taux_communal_sejour", period)
    tarif_effectif = where(
        (taux_saisi > 0.0) & (tarif_max > 0.0),
        clip(taux_saisi, tarif_min, tarif_max),
        0.0,
    )
    return round_(nuitees_imposables * tarif_effectif, 2)
