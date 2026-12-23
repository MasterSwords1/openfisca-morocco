"""Taxes locales sur les immeubles et les activités (loi n° 47-06).

Modèle des quatre taxes locales de la loi n° 47-06 relative à la fiscalité des
collectivités territoriales :

- taxe d'habitation (articles 19 à 32) ;
- taxe de services communaux (articles 33 à 38) ;
- taxe professionnelle (articles 5 à 18) ;
- taxe sur les terrains urbains non bâtis (articles 39 à 49).

La valeur locative n'est pas fixée par la loi : elle est déterminée localement
par la commission de recensement de chaque commune (articles 23 et 32), d'après
la moyenne des loyers pratiqués pour des habitations similaires, puis révisée de
2 % tous les cinq ans. C'est donc une **entrée** du modèle, fournie par
l'utilisateur, et non un paramètre national : le package ne contient aucun taux
communal, aucune valeur locative d'exemple et aucune commune de référence. Le
tarif de la taxe sur les terrains urbains non bâtis est lui aussi communal : la
loi n'en fixe que la fourchette (article 45), et `taux_communal_tub` est
l'entrée explicite de l'utilisateur.

Les taux, barèmes, planchers et franchises sont en revanche nationaux et vivent
dans ``parameters/taxes_locales`` avec leur date d'application et leur source
au Bulletin officiel (BO n° 5584 du 6 décembre 2007 pour le texte de base,
BO n° 7014 du 19 août 2021 pour les modifications de la loi n° 07-20, entrées
en vigueur le 1er janvier 2021, et BO n° 7412 du 12 juin 2025 pour la loi
n° 14-25, en vigueur à sa publication — traduction française au BO n° 7418
du 3 juillet 2025).
"""

from numpy import ceil, maximum as max_, round as round_, select, where
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import YEAR
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Company, Household

BO_5584 = "https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5584_fr.pdf"
BO_7014 = "https://www.sgg.gov.ma/BO/bo_fr/2021/BO_7014_fr.pdf"


class valeur_locative_logement(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = (
        "Valeur locative annuelle du logement, fixée par la commission de recensement"
    )
    reference = BO_5584


class habitation_principale(Variable):
    value_type = bool
    entity = Household
    definition_period = YEAR
    default_value = False
    label = "Le logement est l'habitation principale du redevable"
    reference = BO_5584


class immeuble_ex_province_tanger(Variable):
    value_type = bool
    entity = Household
    definition_period = YEAR
    default_value = False
    label = "L'immeuble est situé dans l'ex-province de Tanger"
    reference = BO_5584


class annees_depuis_achevement_construction(Variable):
    value_type = int
    entity = Household
    definition_period = YEAR
    default_value = 0
    label = "Années écoulées depuis l'achèvement de la construction (0 : non renseigné)"
    reference = BO_5584


class taxe_habitation(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe d'habitation annuelle"
    reference = BO_5584

    def formula(menage, period, parameters):
        p = parameters(period).taxes_locales.taxe_habitation
        valeur_locative = menage("valeur_locative_logement", period)
        principale = menage("habitation_principale", period)
        tanger = menage("immeuble_ex_province_tanger", period)
        annees = menage("annees_depuis_achevement_construction", period)

        base = valeur_locative * (1 - p.abattement_residence_principale * principale)
        taxe = p.bareme.calc(base)
        # L'abattement de l'article 24 n'est cumulable avec aucune autre
        # réduction : la réduction de moitié de Tanger ne s'applique donc
        # qu'aux immeubles qui ne bénéficient pas de l'abattement.
        taxe = taxe * where(tanger & ~principale, p.reduction_ex_province_tanger, 1.0)
        # Exonération temporaire de cinq ans des constructions neuves
        # affectées à l'habitation principale (article 22-II).
        exonere = (
            principale
            & (annees >= 1)
            & (annees <= p.duree_exoneration_construction_neuve)
        )
        taxe = where(exonere, 0.0, taxe)
        # Franchise : la taxe inférieure au seuil n'est pas émise. Les montants
        # sont arrondis au centime pour que le bruit flottant du barème
        # (99,999… au lieu de 100) ne fasse pas basculer la franchise.
        taxe = round_(taxe, 2)
        return where(taxe < p.franchise, 0.0, taxe)


class bien_situe_zone_peripherique(Variable):
    value_type = bool
    entity = Household
    definition_period = YEAR
    default_value = False
    label = (
        "Le bien est situé hors du périmètre urbain : zone périphérique "
        "(avant 2021) ou autre zone couverte par un plan d'aménagement (depuis 2021)"
    )
    reference = BO_5584


class taxe_services_communaux(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe de services communaux annuelle"
    reference = BO_5584

    def formula(menage, period, parameters):
        p = parameters(period).taxes_locales.taxe_services_communaux
        abattement = parameters(
            period
        ).taxes_locales.taxe_habitation.abattement_residence_principale
        valeur_locative = menage("valeur_locative_logement", period)
        principale = menage("habitation_principale", period)
        peripherie = menage("bien_situe_zone_peripherique", period)

        base = valeur_locative * (1 - abattement * principale)
        taux = where(peripherie, p.taux_peripherie, p.taux_urbain)
        return round_(base * taux, 2)


class ClasseTaxeProfessionnelle(Enum):
    non_renseignee = "Non renseignée"
    classe_3 = "Classe 3 (C3)"
    classe_2 = "Classe 2 (C2)"
    classe_1 = "Classe 1 (C1)"


class valeur_locative_professionnelle(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Valeur locative des locaux, matériel et outillage professionnels"
    reference = BO_5584


class classe_taxe_professionnelle(Variable):
    value_type = Enum
    entity = Company
    definition_period = YEAR
    possible_values = ClasseTaxeProfessionnelle
    default_value = ClasseTaxeProfessionnelle.non_renseignee
    label = "Classe de la nomenclature des activités professionnelles (article 5)"
    reference = BO_5584


class commune_avec_perimetre_urbain(Variable):
    value_type = bool
    entity = Company
    definition_period = YEAR
    default_value = False
    label = "La commune du lieu d'imposition inclut un périmètre urbain"
    reference = BO_5584


class paiement_anticipe_taxe_professionnelle(Variable):
    value_type = bool
    entity = Company
    definition_period = YEAR
    default_value = False
    label = "Le redevable est visé à l'article 10-I-2°-b (paiement par anticipation, droit minimum applicable)"
    reference = BO_5584


def _taux_par_classe(classe, p):
    return select(
        [
            classe == ClasseTaxeProfessionnelle.classe_1,
            classe == ClasseTaxeProfessionnelle.classe_2,
        ],
        [p.taux_classe_1, p.taux_classe_2],
        p.taux_classe_3,
    )


def _minimum_par_classe(classe, urbain, p):
    return select(
        [
            classe == ClasseTaxeProfessionnelle.classe_1,
            classe == ClasseTaxeProfessionnelle.classe_2,
        ],
        [
            where(
                urbain,
                p.minimum_classe_1_commune_avec_perimetre_urbain,
                p.minimum_classe_1_commune_sans_perimetre_urbain,
            ),
            where(
                urbain,
                p.minimum_classe_2_commune_avec_perimetre_urbain,
                p.minimum_classe_2_commune_sans_perimetre_urbain,
            ),
        ],
        where(
            urbain,
            p.minimum_classe_3_commune_avec_perimetre_urbain,
            p.minimum_classe_3_commune_sans_perimetre_urbain,
        ),
    )


class taxe_professionnelle(Variable):
    value_type = float
    entity = Company
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe professionnelle annuelle"
    reference = BO_5584

    def formula(entreprise, period, parameters):
        p = parameters(period).taxes_locales.taxe_professionnelle
        classe = entreprise("classe_taxe_professionnelle", period)
        valeur_locative = entreprise("valeur_locative_professionnelle", period)
        anticipe = entreprise("paiement_anticipe_taxe_professionnelle", period)
        urbain = entreprise("commune_avec_perimetre_urbain", period)

        taxe = valeur_locative * _taux_par_classe(classe, p)
        # Droit minimum : il ne vise que les redevables de l'article 10-I-2°-b.
        minimum = _minimum_par_classe(classe, urbain, p)
        taxe = where(anticipe, max_(taxe, minimum), taxe)
        non_renseignee = classe == ClasseTaxeProfessionnelle.non_renseignee
        taxe = round_(taxe, 2)
        return where(non_renseignee | (taxe < p.franchise), 0.0, taxe)


class ZoneTub(Enum):
    non_renseignee = "Non renseignée"
    zone_immeuble = "Zone immeuble (avant 2025)"
    zone_villa_et_autres = "Zone villa, logement individuel et autres (avant 2025)"
    zone_equipee = "Zone équipée (depuis 2025)"
    zone_intermediaire = "Zone à équipement intermédiaire (depuis 2025)"
    zone_faible = "Zone à équipement faible (depuis 2025)"


class superficie_terrain_urbain_non_bati(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "m2"
    default_value = 0.0
    label = (
        "Superficie imposable du terrain urbain non bâti en mètres carrés "
        "(article 39 ; zéro pour un terrain entièrement bâti ou exonéré)"
    )
    reference = BO_5584


class zone_tub(Variable):
    value_type = Enum
    entity = Household
    definition_period = YEAR
    possible_values = ZoneTub
    default_value = ZoneTub.non_renseignee
    label = (
        "Zone du terrain pour la taxe sur les terrains urbains non bâtis (article 45)"
    )
    reference = BO_5584


class taux_communal_tub(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD/m2"
    default_value = 0.0
    label = (
        "Tarif communal de la TUB en dirhams par mètre carré, fixé par "
        "délibération du conseil communal dans la fourchette légale (article 45)"
    )
    reference = BO_5584


class taux_tub_legal_minimum(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD/m2"
    label = "Tarif communal minimum légal de la TUB pour la zone (article 45)"
    reference = BO_5584

    def formula(menage, period, parameters):
        p = parameters(
            period
        ).taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal
        zone = menage("zone_tub", period)
        return select(
            [zone == ZoneTub.zone_immeuble, zone == ZoneTub.zone_villa_et_autres],
            [p.zone_immeuble.minimum, p.zone_villa_et_autres.minimum],
            0.0,
        )

    def formula_2025_06_12(menage, period, parameters):
        p = parameters(
            period
        ).taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal
        zone = menage("zone_tub", period)
        return select(
            [
                zone == ZoneTub.zone_equipee,
                zone == ZoneTub.zone_intermediaire,
                zone == ZoneTub.zone_faible,
            ],
            [
                p.zone_equipee.minimum,
                p.zone_intermediaire.minimum,
                p.zone_faible.minimum,
            ],
            0.0,
        )


class taux_tub_legal_maximum(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD/m2"
    label = "Tarif communal maximum légal de la TUB pour la zone (article 45)"
    reference = BO_5584

    def formula(menage, period, parameters):
        p = parameters(
            period
        ).taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal
        zone = menage("zone_tub", period)
        return select(
            [zone == ZoneTub.zone_immeuble, zone == ZoneTub.zone_villa_et_autres],
            [p.zone_immeuble.maximum, p.zone_villa_et_autres.maximum],
            0.0,
        )

    def formula_2025_06_12(menage, period, parameters):
        p = parameters(
            period
        ).taxes_locales.taxe_terrains_urbains_non_batis.tarif_communal
        zone = menage("zone_tub", period)
        return select(
            [
                zone == ZoneTub.zone_equipee,
                zone == ZoneTub.zone_intermediaire,
                zone == ZoneTub.zone_faible,
            ],
            [
                p.zone_equipee.maximum,
                p.zone_intermediaire.maximum,
                p.zone_faible.maximum,
            ],
            0.0,
        )


class taux_communal_tub_dans_intervalle_legal(Variable):
    value_type = bool
    entity = Household
    definition_period = YEAR
    label = (
        "Le tarif communal fourni est dans la fourchette légale de la zone ; "
        "faux aussi quand la zone n'existe pas pour la période"
    )
    reference = BO_5584

    def formula(menage, period):
        zone = menage("zone_tub", period)
        taux = menage("taux_communal_tub", period)
        minimum = menage("taux_tub_legal_minimum", period)
        maximum = menage("taux_tub_legal_maximum", period)
        return (zone != ZoneTub.non_renseignee) & (taux >= minimum) & (taux <= maximum)


class taxe_terrains_urbains_non_batis(Variable):
    value_type = float
    entity = Household
    definition_period = YEAR
    unit = "currency-MAD"
    label = "Taxe sur les terrains urbains non bâtis annuelle"
    reference = BO_5584

    def formula(menage, period, parameters):
        p = parameters(period).taxes_locales.taxe_terrains_urbains_non_batis
        # Chaque fraction de mètre carré compte pour un mètre carré entier
        # (article 43).
        superficie = ceil(menage("superficie_terrain_urbain_non_bati", period))
        taux = menage("taux_communal_tub", period)
        taxe = round_(superficie * taux, 2)
        return where(taxe < p.franchise, 0.0, taxe)
