"""Autres droits et taxes : droits de timbre et taxe sur les contrats d'assurance.

Code Général des Impôts (LF 2009 n° 40-08, BO n° 5695 bis ; LF 2018 n° 68-17, BO n° 6633 bis ; LF 2020 n° 70-19, BO n° 6838 bis) :

- droits de timbre (articles 249 à 253) : droits fixes par classe de document
  et droits proportionnels sur les quittances en espèces (0,25 %) et les
  annonces publicitaires sur écran (5 %) ;
- taxe sur les contrats d'assurances (articles 283 et 284) : 7 % pour les
  corps de navires et la responsabilité civile des véhicules fluviaux et
  maritimes, 10 % pour les assurances temporaires décès au bénéfice des
  organismes prêteurs, 14 % pour les autres opérations.

Ce sont des droits et taxes indirects, distincts de l'IR. Seule l'édition
2026 du CGI est encodée : une simulation antérieure qui fournit un input lève
une erreur.
"""

from numpy import maximum as max_, where
from openfisca_core.indexed_enums import Enum
from openfisca_core.periods import MONTH
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Household

CGI_TIMBRE = "https://www.sgg.gov.ma/BO/bo_fr/2017/BO_6633-bis_fr.pdf"
CGI_ASSURANCE = "https://www.sgg.gov.ma/BO/bo_fr/2019/BO_6838-bis_Fr.pdf#page=24"
DATE_ENTREE_VIGUEUR = (2026, 1)


def _avant_entree_en_vigueur(period):
    return (period.start.year, period.start.month) < DATE_ENTREE_VIGUEUR


class TypeDocumentTimbre(Enum):
    non_renseigne = "Non renseigné"
    passeport = "Passeport"
    permis_conduire = "Permis de conduire"
    permis_chasse = "Permis de chasse"
    carte_nationale_identite = "Carte nationale d'identité"
    carte_nationale_identite_enfant = "CNIE d'un enfant de moins de 12 ans"
    certificat_visite_periodique = "Certificat de visite périodique"
    carte_grise = "Récépissé de mise en circulation"
    effet_commerce = "Effet de commerce"
    depot_especes = "Reçu de dépôt d'espèces"
    quittance_especes = "Quittance réglée en espèces"
    annonce_publicitaire_ecran = "Annonce publicitaire sur écran"


class BrancheAssurance(Enum):
    non_renseigne = "Non renseigné"
    corps_navires = "Corps de navires et véhicules fluviaux ou maritimes"
    temporaire_deces_pret = "Temporaire décès au bénéfice du prêteur"
    autres = "Autres branches"


class type_document_timbre(Variable):
    value_type = Enum
    possible_values = TypeDocumentTimbre
    default_value = TypeDocumentTimbre.non_renseigne
    entity = Household
    definition_period = MONTH
    label = "Classe du document soumis aux droits de timbre"
    reference = CGI_TIMBRE


class valeur_document_timbre(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    unit = "currency-MAD"
    label = (
        "Base du droit proportionnel de timbre (montant de la quittance ou de "
        "l'annonce publicitaire)"
    )
    reference = CGI_TIMBRE


class puissance_fiscale_vehicule(Variable):
    value_type = int
    entity = Household
    definition_period = MONTH
    label = "Puissance fiscale du véhicule en chevaux-vapeur (carte grise)"
    reference = CGI_TIMBRE


class droit_timbre(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Droit de timbre dû sur le document"
    reference = CGI_TIMBRE

    def formula(menage, period, parameters):
        if _avant_entree_en_vigueur(period):
            renseigne = (
                (
                    menage("type_document_timbre", period)
                    != TypeDocumentTimbre.non_renseigne
                )
                | (menage("valeur_document_timbre", period) > 0)
                | (menage("puissance_fiscale_vehicule", period) > 0)
            )
            if renseigne.any():
                raise ValueError("Stamp duties are only modelled from 2026.")
            return menage.filled_array(0.0)

        timbre = parameters(period).autres_droits.timbre.documents
        document = menage("type_document_timbre", period)
        valeur = max_(menage("valeur_document_timbre", period), 0)
        chevaux = max_(menage("puissance_fiscale_vehicule", period), 0)

        fixes = {
            TypeDocumentTimbre.passeport: timbre.passeport,
            TypeDocumentTimbre.permis_conduire: timbre.permis_conduire,
            TypeDocumentTimbre.permis_chasse: timbre.permis_chasse,
            TypeDocumentTimbre.carte_nationale_identite: timbre.carte_nationale_identite,
            TypeDocumentTimbre.carte_nationale_identite_enfant: timbre.carte_nationale_identite_enfant,
            TypeDocumentTimbre.certificat_visite_periodique: timbre.certificat_visite_periodique,
            TypeDocumentTimbre.effet_commerce: timbre.effet_commerce,
            TypeDocumentTimbre.depot_especes: timbre.depot_especes,
        }
        droit = where(document == TypeDocumentTimbre.non_renseigne, 0.0, 0.0)
        for classe, montant in fixes.items():
            droit = where(document == classe, montant, droit)
        droit = where(
            document == TypeDocumentTimbre.carte_grise,
            timbre.carte_grise_par_cheval_vapeur * chevaux,
            droit,
        )
        droit = where(
            document == TypeDocumentTimbre.quittance_especes,
            timbre.quittance_especes * valeur,
            droit,
        )
        return where(
            document == TypeDocumentTimbre.annonce_publicitaire_ecran,
            timbre.annonce_publicitaire_ecran * valeur,
            droit,
        )


class branche_assurance(Variable):
    value_type = Enum
    possible_values = BrancheAssurance
    default_value = BrancheAssurance.non_renseigne
    entity = Household
    definition_period = MONTH
    label = "Branche du contrat d'assurance"
    reference = CGI_ASSURANCE


class prime_assurance(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Prime, surprime ou cotisation du contrat d'assurance"
    reference = CGI_ASSURANCE


class assurance_exoneree(Variable):
    value_type = bool
    entity = Household
    definition_period = MONTH
    default_value = False
    label = (
        "Contrat exonéré de la taxe (accidents du travail, risques de guerre, "
        "maladie-maternité des indépendants, nuptialité-natalité ; art. 283)"
    )
    reference = CGI_ASSURANCE


class taxe_assurance(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Taxe due sur le contrat d'assurance"
    reference = CGI_ASSURANCE

    def formula(menage, period, parameters):
        if _avant_entree_en_vigueur(period):
            renseigne = (
                (menage("branche_assurance", period) != BrancheAssurance.non_renseigne)
                | (menage("prime_assurance", period) > 0)
                | menage("assurance_exoneree", period)
            )
            if renseigne.any():
                raise ValueError(
                    "The insurance contract tax is only modelled from 2026."
                )
            return menage.filled_array(0.0)

        taux = parameters(period).autres_droits.taxe_assurance.taux
        branche = menage("branche_assurance", period)
        prime = max_(menage("prime_assurance", period), 0)
        tarif = where(
            branche == BrancheAssurance.corps_navires,
            taux.corps_navires,
            where(
                branche == BrancheAssurance.temporaire_deces_pret,
                taux.temporaire_deces_pret,
                taux.autres,
            ),
        )
        return where(
            (branche == BrancheAssurance.non_renseigne)
            | menage("assurance_exoneree", period),
            0.0,
            tarif * prime,
        )
