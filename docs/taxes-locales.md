# Taxes locales sur les immeubles et les activités

Le package modélise quatre taxes de la loi n° 47-06 relative à la fiscalité des
collectivités territoriales (dahir n° 1-07-195, *Bulletin Officiel* n° 5584 du
6 décembre 2007) :

- la **taxe d'habitation** (articles 19 à 32) ;
- la **taxe de services communaux** (articles 33 à 38) ;
- la **taxe professionnelle** (articles 5 à 18) ;
- la **taxe sur les terrains urbains non bâtis** (articles 39 à 49).

Les taux, barèmes, planchers, fourchettes et franchises sont fixés par la loi :
ils sont encodés dans `openfisca_morocco/parameters/taxes_locales/`, avec leur
date d'application et leur source au Bulletin Officiel. La valeur locative et
le tarif communal de la TUB, eux, sont fixés localement : ce sont des
**entrées** du modèle, jamais des paramètres nationaux.

## Ce qui est national, ce qui est local

| Élément | Qui le fixe | Dans le package |
|---|---|---|
| Taux, barèmes, planchers, franchises | La loi (47-06, modifiée par 07-20 et 14-25) | `parameters/taxes_locales/*.yaml`, valeurs datées |
| Valeur locative du logement | Commission de recensement de la commune (art. 23 et 32), d'après les loyers moyens du quartier, révisée de 2 % tous les 5 ans | Entrée `valeur_locative_logement` |
| Valeur locative professionnelle | Mêmes règles pour les immeubles, le matériel et l'outillage (art. 8) | Entrée `valeur_locative_professionnelle` |
| Périmètre urbain, zone périphérique | Délimitation du ressort de la commune | Booléens `commune_avec_perimetre_urbain`, `bien_situe_zone_peripherique` |
| Classe professionnelle | Nomenclature annexée à l'article 5 | Énumération `classe_taxe_professionnelle` |
| Tarif de la TUB | Délibération du conseil communal, dans la fourchette de l'article 45 | Entrée `taux_communal_tub` ; fourchette dans les paramètres |

Aucune commune n'est nommée et aucune valeur locative d'exemple n'est
embarquée : un résultat ne vaut que pour la valeur locative que vous fournissez.

## Taxe d'habitation (articles 19 à 32)

```
valeur_locative × (1 − 75 % si habitation principale)     (art. 24)
    → barème marginal                                    (art. 27)
    × 50 % si immeuble de l'ex-province de Tanger         (art. 22-I-B)
    → 0 si construction neuve principale de 5 ans ou moins (art. 22-II)
    → 0 si taxe < franchise                              (art. 28)
```

Le barème de l'article 27 est marginal. La DGI le publie avec les montants à
déduire, qui rétablissent la continuité entre les tranches :

| Valeur locative imposable | Taux marginal | Montant à déduire |
|---|---:|---:|
| 0 à 5 000 DH | 0 % | — |
| 5 001 à 20 000 DH | 10 % | 500 DH |
| 20 001 à 40 000 DH | 20 % | 2 500 DH |
| au-delà de 40 000 DH | 30 % | 6 500 DH |

La **franchise** de l'article 28 est de 100 DH jusqu'au 31 décembre 2020 et de
200 DH depuis le 1er janvier 2021 (loi n° 07-20, BO n° 7014, p. 1191). La taxe
inférieure à ce seuil n'est ni établie ni émise.

L'abattement de 75 % n'est cumulable avec aucune autre réduction de la taxe
(art. 24) : la réduction de moitié de Tanger ne vaut que pour les immeubles qui
n'en bénéficient pas.

Exemples de la DGI, valeur locative de 36 000 DH :

- habitation principale : base 9 000 DH, soit 10 % × 4 000 = **400 DH** ;
- résidence secondaire : 10 % × 15 000 + 20 % × 16 000 = **4 700 DH**.

## Taxe de services communaux (articles 33 à 38)

```
valeur locative (celle de la TH ou de la TP)   (art. 35-a)
    × (1 − 75 % si habitation principale)        (art. 24, par renvoi DGI)
    × 10,50 % ou 6,50 %                          (art. 36)
```

La base comprend les immeubles qui bénéficient d'une exonération permanente ou
temporaire de taxe d'habitation ou de taxe professionnelle : ainsi une
construction neuve exonérée de TH pendant cinq ans reste soumise à la taxe de
services communaux. Le taux est de 10,50 % dans le périmètre des communes
urbaines, les centres délimités et les stations, et de 6,50 % dans les zones
périphériques des communes urbaines. Les exonérations de l'article 34
(exonération totale permanente de TH et TP, partis politiques, syndicats,
établissements publics pour les logements à usage d'habitation, etc.) ne sont
pas modélisées.

## Taxe professionnelle (articles 5 à 18)

```
valeur_locative_professionnelle × taux de la classe   (art. 9-I)
    → au moins le droit minimum si paiement anticipé   (art. 9-II, 10-I-2°-b)
    → 0 si taxe < franchise                            (art. 10-II)
```

| Classe | Taux |
|---|---:|
| Classe 3 (C3) | 10 % |
| Classe 2 (C2) | 20 % |
| Classe 1 (C1) | 30 % |

Le **droit minimum** ne vise que les redevables de l'article 10-I-2°-b
(paiement par anticipation : ambulants, représentants non imposés à l'IR sur
leurs salaires, personnes exerçant hors de locaux imposables, etc.). Pour un
redevable établi dans des locaux, la taxe est le taux appliqué à la valeur
locative, sans plancher.

| Classe | Commune avec périmètre urbain | Commune sans périmètre urbain |
|---|---:|---:|
| Classe 3 (C3) | 300 DH | 200 DH |
| Classe 2 (C2) | 600 DH | 300 DH |
| Classe 1 (C1) | 1 200 DH | 400 DH |

Dans le texte de 2007 (BO n° 5584, p. 1264), les colonnes étaient « communes
urbaines » / « communes rurales » et les montants étaient de 300, 600 et
1 200 DH (urbaines) et de 100, 200 et 400 DH (rurales) pour C3, C2 et C1. Le
tableau réécrit par la loi n° 07-20 (BO n° 7014, p. 1190) n'imprime que deux
montants, hors périmètre urbain : 200 DH (C3) et 300 DH (aligné sur C2) ; les
autres cases sont en pointillés et le modèle y garde les montants de 2007, faute
de texte coordonné. La franchise de l'article 10-II est passée de 100 à 200 DH
le 1er janvier 2021 (BO n° 7014, p. 1190).

## Taxe sur les terrains urbains non bâtis (articles 39 à 49)

```
superficie du terrain non bâti, arrondie au m² entier   (art. 43)
    × tarif communal                                    (art. 45)
    → 0 si la taxe est inférieure à la franchise         (art. 45)
```

Le tarif n'est pas national : l'article 45 renvoie aux « formes et conditions
prévues à l'article 168 », c'est-à-dire à une délibération du conseil communal.
La loi ne fixe qu'une fourchette par zone :

| Zone | Fourchette | Période |
|---|---:|---|
| Zone immeuble | 4 à 20 DH/m² | 2008 au 11 juin 2025 |
| Zone villa, logement individuel et autres zones | 2 à 12 DH/m² | 2008 au 11 juin 2025 |
| Zone équipée (services et réseaux essentiels) | 15 à 30 DH/m² | depuis le 12 juin 2025 |
| Zone à équipement intermédiaire (voirie, électricité, eau) | 5 à 15 DH/m² | depuis le 12 juin 2025 |
| Zone à équipement faible | 0,5 à 2 DH/m² | depuis le 12 juin 2025 |

La loi n° 14-25 entre en vigueur à sa publication au Bulletin officiel
(article 4) : le texte arabe a paru au BO n° 7412 du 12 juin 2025 (édition
générale), la traduction française au BO n° 7418 du 3 juillet 2025. Pour une
année entière, le modèle applique le tarif de l'année d'après les faits au
1er janvier (art. 44) : les nouvelles zones valent à partir de 2026.

Depuis 2025, les zones sont délimitées par décision du président du conseil
communal, visée par le gouverneur. La **franchise** est de 100 DH jusqu'au
31 décembre 2020 puis de 200 DH (loi n° 07-20). La taxe est due pour l'année
entière d'après les faits existants au 1er janvier (art. 44).

Vous fournissez `superficie_terrain_urbain_non_bati` (la surface taxable, après
application des exclusions de l'article 39 : terrains affectés à une
exploitation professionnelle ou agricole dans la limite de cinq fois la
superficie exploitée, terrains dépendants des constructions au-delà de cinq fois
la surface couverte), `zone_tub` et `taux_communal_tub`. Les variables
`taux_tub_legal_minimum` et `taux_tub_legal_maximum` donnent la fourchette
applicable à la zone et à la période, et `taux_communal_tub_dans_intervalle_legal`
signale un tarif fourni hors fourchette (il est faux aussi quand la zone
n'existe pas pour la période).

Un terrain entièrement bâti n'est pas un terrain urbain non bâti : laissez
`superficie_terrain_urbain_non_bati` à zéro et la taxe vaut zéro.

## Ce qui n'est pas modélisé

- l'émission du rôle, les échéances de paiement, les pénalités et intérêts de
  retard, les réclamations et dégrèvements (art. 15, 26, 31) ;
- la révision de 2 % tous les cinq ans de la valeur locative : fournissez la
  valeur locative en vigueur pour l'année simulée ;
- les exonérations permanentes et temporaires de la TH et de la TP (art. 20,
  22-I) et celles de la taxe de services communaux (art. 34) ;
- les exonérations de la TUB (art. 41 et 42) et la détermination
  administrative de la surface taxable : la surface fournie doit déjà tenir
  compte des exclusions de l'article 39 ;
- le recouvrement de la TUB (paiement spontané avant le 1er mars, art. 46) ;
- la classification des activités professionnelles : la classe est une entrée.

## Sources

- Loi n° 47-06 relative à la fiscalité des collectivités territoriales,
  BO n° 5584 du 6 décembre 2007 :
  <https://www.sgg.gov.ma/BO/bo_fr/2007/bo_5584_fr.pdf>
- Loi n° 07-20 modifiant et complétant la loi n° 47-06, BO n° 7014 du
  19 août 2021 : <https://www.sgg.gov.ma/BO/bo_fr/2021/BO_7014_fr.pdf>
- Loi n° 14-25 modifiant et complétant la loi n° 47-06, BO n° 7412 du
  12 juin 2025 (texte arabe) :
  <https://www.sgg.gov.ma/BO/AR/3111/2025/BO_7412_Ar.pdf> ; traduction
  française au BO n° 7418 du 3 juillet 2025 :
  <https://www.sgg.gov.ma/BO/FR/2873/2025/BO_7418_fr.pdf>
- Direction générale des impôts, brochure « Taxe d'habitation et taxe de
  services communaux ».
