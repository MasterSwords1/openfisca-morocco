"""Prestations sociales — Allocations familiales (CNSS).

Modélisation du régime des allocations familiales servies par la Caisse Nationale
de Sécurité Sociale (CNSS) aux assurés sociaux ayant des enfants à charge.

Cadre législatif et réglementaire :
- Dahir portant loi n° 1-72-184 du 27 juillet 1972 relatif au régime de sécurité
  sociale (articles 40 et 41 ; article 40 pour l'affiliation, la résidence et
  le plafond de six enfants, article 41 pour le taux).
- Décret n° 2-72-541, article 6 (modifié par le décret n° 2-96-319) : âges
  limites et situations ouvrant droit.
- Décret n° 2-08-358 du 9 juillet 2008, modifié par le décret n° 2-19-750 puis
  par le décret n° 2-23-715 du 29 octobre 2025 (BO n° 7453) :
  * 200 DH par mois pour chacun des 3 premiers enfants (rangs 1 à 3) de
    2008-07 à 2019-06, 300 DH depuis 2019-07-01 (décret 2-19-750) ;
  * 36 DH par mois pour les rangs 4 à 6 de 2008-07 à 2022-12 ;
  * 100 DH par mois pour les rangs 4 à 6 depuis 2023-01-01 (effet rétroactif
    du décret 2-23-715) ;
  * plafond légal de 6 enfants par assuré social.
- Régime antérieur (décrets 2-78-622 puis 2-79-691 modifié) : montants
  historisés depuis 1979 (`montant_enfants_*`), condition de salaire en montant
  fixe (`salaire_minimum_mensuel` : 80 DH, puis 500 DH au 21 mars 2002),
  plafond de 6 enfants appliqué depuis 1979 (les 4 enfants non déclarés du
  régime antérieur ne sont pas modélisés).

Conditions d'ouverture du droit (Décret 2-72-541, art. 6 ; Dahir 1-72-184,
art. 40 et 41) : l'enfant doit résider au Maroc et être à la charge de
l'assuré. L'âge limite dépend de la situation :
- moins de 12 ans : droit sans condition de scolarité ;
- de 12 à moins de 21 ans : enfant scolarisé ou poursuivant des études au
  Maroc ou à l'étranger ;
- de 12 à moins de 18 ans : enfant placé en apprentissage ;
- sans limite d'âge : enfant en situation de handicap, sans revenu, lorsque le
  handicap est survenu avant la limite d'âge applicable à sa situation
  (12/18/21 ans). La date de survenance n'est pas un input :
  `enfant_handicape_cnss` doit être déclaré par l'appelant comme couvrant ce
  cas.

Conditions d'ouverture du droit modélisées :
- rémunération : avant le 1er juillet 2008, un salaire d'au moins 80 DH dans
  le mois (décret 2-78-622, art. 2), 500 DH au 21 mars 2002 (décret 2-01-2722),
  sans distinction de secteur ; depuis, un salaire mensuel au moins égal à
  60 % du SMIG non agricole ou du SMAG agricole (Décret 2-08-358, art. 2),
  modélisé par `remplit_condition_salaire_af` à partir de `salaire_brut`,
  `secteur_agricole` (`False` par défaut), `code_travail.smig.smig_mensuel`
  et `code_travail.smag.smag_mensuel` (convention de 26 jours/mois). Les
  travailleurs saisonniers (moyenne sur six mois, art. 2 al. 2) ne sont pas
  modélisés ;
- affiliation : 108 jours de cotisations pendant six mois civils
  d'immatriculation (dahir 1-72-184, art. 40) ; le modèle ne peut pas la
  déduire de ses données, elle est exposée par l'input
  `remplit_condition_108_jours_af` (vrai par défaut) ;
- au moins un adulte du ménage (rôle `adults`) doit remplir les deux
  conditions pour que les allocations soient servies.

Restent non modélisés : la résidence effective au Maroc, la charge exclusive
et effective de l'enfant de moins de 12 ans, la preuve de la scolarité ou du
handicap, la condition de ressources du père (loi n° 07-92, art. 21) et le
cas de la fille ou sœur de l'article 6(e). Les inputs `enfant_*_cnss`
permettent de déclarer la situation de chaque enfant ; un enfant de moins de
12 ans est éligible par défaut **si son âge est connu** (une date de naissance
absente donne un âge bien au-delà des limites et n'ouvre pas le droit au titre
de l'âge ; seule la branche handicap peut alors s'appliquer).
L'âge est apprécié au premier jour du mois : l'enfant né le 1er atteint la
limite ce mois-là, celui né après le 1er le mois suivant. Un enfant dépendant doit être placé dans le rôle `children`, y compris
lorsqu'il est majeur ou handicapé : le rôle décrit la dépendance, pas l'âge.

Le rang est la position parmi les enfants éligibles, et non l'ordre de
naissance : des enfants devenus inéligibles ne consomment pas de rang.

Entités :
- `remplit_condition_salaire_af` : Salaire mensuel au moins égal à 60 % du SMIG (ou du SMAG en secteur agricole) (Person, bool, MONTH)
- `remplit_condition_108_jours_af` : Affiliation de 108 jours déclarée par l'appelant (Person, bool, MONTH, défaut vrai)
- `nombre_enfants` : Nombre d'enfants à charge ouvrant droit (Household, entier, MONTH)
- `allocations_familiales` : Montant mensuel servi au ménage (Household, float, MONTH)
"""

from numpy import clip, datetime64, where
from openfisca_core.periods import MONTH
from openfisca_core.variables import Variable

from openfisca_morocco.entities import Household, Person

# Bornes d'âge du Décret 2-72-541, art. 6 (modifié par le décret 2-96-319).
AGE_LIMITE_SANS_SCOLARITE = 12
AGE_LIMITE_SCOLARITE = 21
AGE_LIMITE_APPRENTISSAGE = 18
# Rangs couverts par chaque barème : 1 à 3, puis 4 à 6 (Décret 2-08-358).
DERNIER_RANG_PREMIER_BAREME = 3


class enfant_scolarise_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Enfant scolarisé ou poursuivant des études de 12 à moins de 21 ans au sens des allocations familiales CNSS"
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"


class enfant_apprenti_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Enfant en apprentissage de 12 à moins de 18 ans au sens des allocations familiales CNSS"
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"


class enfant_etudes_superieures_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = "Enfant de 12 à moins de 21 ans poursuivant des études supérieures (variante de enfant_scolarise_cnss)"
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"


class enfant_handicape_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Enfant en situation de handicap survenu avant la limite d'âge applicable, "
        "au sens des allocations familiales CNSS"
    )
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"


class enfant_handicape_sans_revenu_cnss(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = False
    label = (
        "Enfant handicapé sans revenu stable ; la condition de ressources du père "
        "(loi n° 07-92, art. 21) doit être vérifiée par l'appelant"
    )
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"


class remplit_condition_salaire_af(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = (
        "Assuré percevant un salaire mensuel au moins égal à 60 % du SMIG "
        "(ou du SMAG en secteur agricole) — condition d'ouverture des "
        "allocations familiales CNSS"
    )
    reference = (
        "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"
        # Décret 2-08-358, art. 2
    )

    def formula_1979_01_01(person, period, parameters):
        """Avant le 1er juillet 2008 : montant fixe, sans distinction de secteur.

        80 DH dans le mois (décret 2-78-622, art. 2), 500 DH au 21 mars 2002
        (décret 2-01-2722). La réserve des allocataires de 1961 et le salaire
        moyen des saisonniers ne sont pas modélisés.
        """
        cnss = parameters(period).prestations_sociales.allocations_familiales.cnss
        return person("salaire_brut", period) >= cnss.salaire_minimum_mensuel

    def formula_2008_07_01(person, period, parameters):
        cnss = parameters(period).prestations_sociales.allocations_familiales.cnss
        smig_mensuel = parameters(period).code_travail.smig.smig_mensuel
        smag_mensuel = parameters(period).code_travail.smag.smag_mensuel
        salaire_minimum = where(
            person("secteur_agricole", period),
            smag_mensuel,
            smig_mensuel,
        )
        return (
            person("salaire_brut", period) >= cnss.part_smig_minimale * salaire_minimum
        )


class remplit_condition_108_jours_af(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    default_value = True
    label = (
        "Assuré justifiant de 108 jours de cotisations pendant six mois civils "
        "d'immatriculation à la CNSS (condition d'affiliation, vrai par défaut)"
    )
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"  # Dahir 1-72-184, art. 40


class nombre_enfants(Variable):
    value_type = int
    entity = Household
    definition_period = MONTH
    label = (
        "Nombre d'enfants à charge remplissant les conditions d'âge (rôle "
        "children, non plafonné ; le plafond de 6 s'applique au montant)"
    )
    reference = "https://www.acaps.ma/sites/default/files/publication_documents/decret_ndeg_2-72-541.pdf"  # Décret 2-72-541, art. 6

    def formula(household, period, parameters):
        """Compte les enfants du rôle CHILD qui remplissent les conditions d'âge."""
        age = household.members("age", period)
        birth = household.members("birth", period)
        scolarise = household.members("enfant_scolarise_cnss", period)
        apprenti = household.members("enfant_apprenti_cnss", period)
        superieur = household.members("enfant_etudes_superieures_cnss", period)
        handicape = household.members("enfant_handicape_cnss", period)
        sans_revenu = household.members("enfant_handicape_sans_revenu_cnss", period)
        is_child = household.members_role == Household.CHILD
        # A child born during the month is entitled for that month, even though
        # `age` (computed at the period start) is still negative.
        alive = birth <= datetime64(str(period.stop))
        eligible = alive & (
            (age < AGE_LIMITE_SANS_SCOLARITE)
            | (
                (age >= AGE_LIMITE_SANS_SCOLARITE)
                & (age < AGE_LIMITE_SCOLARITE)
                & (scolarise | superieur)
            )
            | (
                (age >= AGE_LIMITE_SANS_SCOLARITE)
                & (age < AGE_LIMITE_APPRENTISSAGE)
                & apprenti
            )
            | (handicape & sans_revenu)
        )
        return household.sum(eligible & is_child)


class allocations_familiales(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    unit = "currency-MAD"
    label = "Montant mensuel des allocations familiales CNSS servies au ménage"
    reference = "https://www.sgg.gov.ma/BO/bo_ar/2008/BO_5649_ar.pdf#page=7"  # Dahir 1-72-184, arts. 40-41 ; Décret 2-08-358

    def formula(household, period, parameters):
        """Calcule les allocations familiales mensuelles de la CNSS selon le barème réglementaire.

        Barème fixé par le Décret n° 2-08-358, modifié par les décrets
        n° 2-19-750 et n° 2-23-715 :
        - Rangs 1 à 3 : 200 MAD / mois par enfant de 2008-07 à 2019-06,
          300 MAD / mois depuis 2019-07
        - Rangs 4 à 6 : 36 MAD / mois de 2008-07 à 2022-12, 100 MAD / mois
          depuis 2023-01-01 (effet rétroactif du décret 2-23-715)
        - Au-delà du 6ème enfant : 0 MAD (plafond légal de 6 enfants)
        """
        params = parameters(period).prestations_sociales.allocations_familiales.cnss
        nb_enfants = household("nombre_enfants", period)

        condition_remplie = (
            household.members.has_role(Household.ADULT)
            & household.members("remplit_condition_salaire_af", period)
            & household.members("remplit_condition_108_jours_af", period)
        )
        droit_ouvert = household.any(condition_remplie)

        plafond = params.plafond_enfants
        montant_t1 = params.montant_enfants_1_a_3
        montant_t2 = params.montant_enfants_4_a_6

        enfants_eligibles = clip(nb_enfants, 0, plafond)
        enfants_t1 = clip(enfants_eligibles, 0, DERNIER_RANG_PREMIER_BAREME)
        enfants_t2 = clip(
            enfants_eligibles - DERNIER_RANG_PREMIER_BAREME,
            0,
            DERNIER_RANG_PREMIER_BAREME,
        )

        montant = (enfants_t1 * montant_t1) + (enfants_t2 * montant_t2)
        return where(droit_ouvert, montant, 0.0)
