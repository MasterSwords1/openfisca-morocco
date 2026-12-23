"""Prestations à court terme servies par la CNSS (maladie, maternité, décès).

Dahir portant loi n° 1-72-184 du 27 juillet 1972 relatif au régime de sécurité
sociale, articles 32 à 46 (BO n° 3121 du 23 août 1972, pp. 1150, 1153-1154),
modifié par la loi n° 17-02 (BO n° 5266 du 18 novembre 2004, pp. 2056-2057) :

- Indemnité journalière de maladie (IJM, articles 32 à 36) : 54 jours de
  cotisations dans les 6 mois civils précédents (0 jour en cas d'accident non
  professionnel), délai de carence de 3 jours, durée maximale de 52 semaines
  (364 jours) sur 24 mois consécutifs, taux de 2/3 du salaire journalier moyen
  plafonné à 6 000 DH/mois avec plancher de 2/3 du SMIG, exclusion des AT/MP
  et réduction en cas de maintien de salaire par l'employeur.
- Indemnité journalière de maternité (IJMat, articles 37 à 38) : 54 jours de
  cotisations dans les 10 mois civils précédents, cessation de tout travail
  salarié et résidence au Maroc, durée maximale de 14 semaines (98 jours),
  taux de 100 % du salaire journalier moyen plafonné à 6 000 DH/mois.
- Allocation au décès (articles 43 à 46) : 54 jours dans les 6 mois (ou
  accident / titulaire de pension), 60 fois le salaire journalier moyen
  plafonné avec plancher de 10 000 DH pour les ayants droit, ou remboursement
  des frais funéraires plafonné à 30 fois le salaire journalier moyen pour un
  tiers sans ayants droit.

Lorsque ``salaire_moyen_6_mois`` ou ``salaire_moyen_10_mois`` vaut 0, le modèle
utilise ``salaire_brut`` du mois comme salaire mensuel de référence.
"""

from numpy import clip, maximum as max_, minimum as min_, where
from openfisca_core.periods import MONTH
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Person

BO_DAHIR_1972 = "https://www.sgg.gov.ma/BO/bo_fr/1972/bo_3121_fr.pdf"
BO_LOI_17_02 = "https://www.sgg.gov.ma/BO/bo_fr/2004/bo_5266_fr.pdf"


def _salaire_journalier_plafonne(salaire_mensuel, plafond_mensuel):
    """Salaire journalier moyen (base 30 jours) plafonné au plafond CNSS."""
    salaire_positif = max_(0.0, salaire_mensuel)
    return min_(salaire_positif, plafond_mensuel) / 30.0


class assure_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Assuré affilié au régime de sécurité sociale (CNSS)"
    reference = BO_DAHIR_1972


class salaire_moyen_6_mois(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = (
        "Salaire mensuel moyen déclaré au cours des 6 mois civils précédant "
        "l'incapacité ou le décès (utilise salaire_brut si 0)"
    )
    reference = BO_DAHIR_1972


class salaire_moyen_10_mois(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = (
        "Salaire mensuel moyen déclaré au cours des 10 mois civils précédant "
        "l'arrêt de travail pour maternité (utilise salaire_brut si 0)"
    )
    reference = BO_DAHIR_1972


class jours_cotisation_6_mois(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Jours de cotisations CNSS au cours des 6 mois civils précédents"
    reference = BO_DAHIR_1972


class jours_cotisation_10_mois(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Jours de cotisations CNSS au cours des 10 mois civils précédents"
    reference = BO_DAHIR_1972


class accident_non_professionnel(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Incapacité ou décès résultant d'un accident non professionnel "
        "(dispense de la condition de 54 jours de stage, articles 32 et 43)"
    )
    reference = BO_DAHIR_1972


class accident_travail_ou_maladie_pro(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Incapacité résultant d'un accident du travail ou d'une maladie "
        "professionnelle (exclue de l'IJM, article 1)"
    )
    reference = BO_DAHIR_1972


class jours_arret_maladie(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Nombre de jours d'incapacité de travail pour maladie sur la période"
    reference = BO_DAHIR_1972


class jours_ijm_deja_indemnises_24_mois(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = (
        "Nombre de jours d'IJM déjà indemnisés au cours des 24 derniers mois "
        "(plafond de 364 jours, article 34)"
    )
    reference = BO_DAHIR_1972


class salaire_maintenu_journalier(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = (
        "Salaire journalier maintenu par l'employeur pendant l'arrêt maladie "
        "(article 36)"
    )
    reference = BO_DAHIR_1972


class cesse_tout_travail_maternite(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Cessation de tout travail salarié pour congé de maternité"
    reference = BO_LOI_17_02


class reside_au_maroc(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = True
    label = "Résidence au Maroc (condition de l'IJMat, article 37)"
    reference = BO_DAHIR_1972


class jours_conge_maternite(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = "Nombre de jours de congé de maternité sur la période"
    reference = BO_LOI_17_02


class jours_ijmat_deja_indemnises(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    default_value = 0
    label = (
        "Nombre de jours d'IJMat déjà indemnisés pour la maternité en cours "
        "(plafond de 98 jours, article 37)"
    )
    reference = BO_LOI_17_02


class ayants_droit_deces(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = True
    label = "Existence d'ayants droit à charge pour l'allocation au décès"
    reference = BO_DAHIR_1972


class frais_funeraires_reels(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    default_value = 0.0
    unit = "currency-MAD"
    label = (
        "Frais funéraires réellement engagés par un tiers en l'absence "
        "d'ayants droit (article 46)"
    )
    reference = BO_DAHIR_1972


class titulaire_pension_cnss_deces(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Titulaire d'une pension d'invalidité ou de vieillesse au moment du "
        "décès (dispense de stage, article 43)"
    )
    reference = BO_DAHIR_1972


class eligible_ijm(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Éligibilité à l'indemnité journalière de maladie (IJM)"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        p = parameters(period).prestations_sociales.prestations_court_terme.maladie
        assure = person("assure_cnss", period)
        at_mp = person("accident_travail_ou_maladie_pro", period)
        jours = person("jours_cotisation_6_mois", period)
        accident = person("accident_non_professionnel", period)
        return assure & ~at_mp & ((jours >= p.jours_cotisation_requis) | accident)


class indemnite_journaliere_maladie_taux_jour(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Montant journalier de l'indemnité journalière de maladie (IJM)"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        params = parameters(period)
        p = params.prestations_sociales.prestations_court_terme.maladie
        plafond = params.prestations_sociales.cotisations.cnss.plafond_mensuel
        smig = params.code_travail.smig.smig_mensuel

        eligible = person("eligible_ijm", period)
        salaire_ref = person("salaire_moyen_6_mois", period)
        salaire_brut = person("salaire_brut", period)
        salaire_mensuel = where(salaire_ref > 0, salaire_ref, salaire_brut)

        sjm = _salaire_journalier_plafonne(salaire_mensuel, plafond)
        plancher_jour = p.taux_remplacement * (smig / 30.0)
        ijm_brute = max_(p.taux_remplacement * sjm, plancher_jour)

        maintenu = max_(0.0, person("salaire_maintenu_journalier", period))
        ijm_nette = where(
            maintenu > 0, min_(ijm_brute, max_(0.0, sjm - maintenu)), ijm_brute
        )
        return where(eligible, ijm_nette, 0.0)


class indemnite_journaliere_maladie(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Indemnité journalière de maladie (IJM) versée sur la période"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        p = parameters(period).prestations_sociales.prestations_court_terme.maladie
        taux_jour = person("indemnite_journaliere_maladie_taux_jour", period)
        jours_arret = max_(0, person("jours_arret_maladie", period))
        deja_indemnises = max_(0, person("jours_ijm_deja_indemnises_24_mois", period))
        jours_restants = max_(0, p.duree_maximale_jours - deja_indemnises)
        jours_indemnises = clip(
            jours_arret - p.delai_carence_jours, 0, jours_restants
        )
        return taux_jour * jours_indemnises


class eligible_ijmat(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Éligibilité à l'indemnité journalière de maternité (IJMat)"
    reference = BO_LOI_17_02

    def formula(person, period, parameters):
        p = parameters(period).prestations_sociales.prestations_court_terme.maternite
        assure = person("assure_cnss", period)
        cesse = person("cesse_tout_travail_maternite", period)
        maroc = person("reside_au_maroc", period)
        jours = person("jours_cotisation_10_mois", period)
        return assure & cesse & maroc & (jours >= p.jours_cotisation_requis)


class indemnite_journaliere_maternite_taux_jour(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Montant journalier de l'indemnité journalière de maternité (IJMat)"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        params = parameters(period)
        p = params.prestations_sociales.prestations_court_terme.maternite
        plafond = params.prestations_sociales.cotisations.cnss.plafond_mensuel

        eligible = person("eligible_ijmat", period)
        salaire_ref = person("salaire_moyen_10_mois", period)
        salaire_brut = person("salaire_brut", period)
        salaire_mensuel = where(salaire_ref > 0, salaire_ref, salaire_brut)

        sjm = _salaire_journalier_plafonne(salaire_mensuel, plafond)
        return where(eligible, p.taux_remplacement * sjm, 0.0)


class indemnite_journaliere_maternite(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Indemnité journalière de maternité (IJMat) versée sur la période"
    reference = BO_LOI_17_02

    def formula(person, period, parameters):
        p = parameters(period).prestations_sociales.prestations_court_terme.maternite
        taux_jour = person("indemnite_journaliere_maternite_taux_jour", period)
        jours_conge = max_(0, person("jours_conge_maternite", period))
        deja_indemnises = max_(0, person("jours_ijmat_deja_indemnises", period))
        jours_restants = max_(0, p.duree_maximale_jours - deja_indemnises)
        jours_indemnises = clip(jours_conge, 0, jours_restants)
        return taux_jour * jours_indemnises


class eligible_allocation_deces(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Éligibilité à l'allocation au décès CNSS"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        p = parameters(period).prestations_sociales.prestations_court_terme.deces
        assure = person("assure_cnss", period)
        jours = person("jours_cotisation_6_mois", period)
        accident = person("accident_non_professionnel", period)
        pension = person("titulaire_pension_cnss_deces", period)
        return assure & (
            (jours >= p.jours_cotisation_requis) | accident | pension
        )


class allocation_deces(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Allocation au décès CNSS (ayants droit ou frais funéraires)"
    reference = BO_DAHIR_1972

    def formula(person, period, parameters):
        params = parameters(period)
        p = params.prestations_sociales.prestations_court_terme.deces
        plafond = params.prestations_sociales.cotisations.cnss.plafond_mensuel

        eligible = person("eligible_allocation_deces", period)
        salaire_ref = person("salaire_moyen_6_mois", period)
        salaire_brut = person("salaire_brut", period)
        salaire_mensuel = where(salaire_ref > 0, salaire_ref, salaire_brut)

        sjm = _salaire_journalier_plafonne(salaire_mensuel, plafond)
        montant_ayants_droit = max_(
            p.plancher, p.multiplicateur_salaire_journalier * sjm
        )
        frais_reels = max_(0.0, person("frais_funeraires_reels", period))
        montant_tiers = min_(frais_reels, p.plafond_frais_funeraires_jours * sjm)

        ayants_droit = person("ayants_droit_deces", period)
        montant = where(ayants_droit, montant_ayants_droit, montant_tiers)
        return where(eligible, montant, 0.0)
