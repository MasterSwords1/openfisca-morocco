> Ce fichier reprend [CONTRIBUTING.md](CONTRIBUTING.md) en français. La version
> anglaise reste la référence en cas de divergence ; mettez les deux à jour
> ensemble.

Merci de vouloir contribuer à OpenFisca ! :smiley:

En bref : [GitHub Flow](https://guides.github.com/introduction/flow/),
[SemVer](http://semver.org/).

## Pull requests

Nous suivons le [GitHub Flow](https://guides.github.com/introduction/flow/) :
toute contribution passe par une pull request vers la branche `main`.

Ouvrir une Pull Request signifie que vous voulez que ce code soit mergé. Pour
seulement en discuter, envoyez un lien vers votre branche avec vos questions
par le canal de communication de votre choix.

### Relecture par les pairs

Chaque pull request doit être relue par quelqu'un d'autre que son auteur.

> S'il n'y a pas de relecteur disponible, on peut se relire soi-même, mais
> seulement après au moins 24 heures sans avoir travaillé sur le code relu.

Pour aider les relecteurs, ajoutez à votre pull request une **explication
claire** de vos changements.

En cas de changement cassant, vous **devez** préciser ce qui a été déprécié.

> Vous devez aussi fournir des indications pour aider les utilisateurs à
> adapter leur code à la nouvelle version du paquet.

## Annoncer les changements

### Numéro de version

Nous suivons la spécification [semantic versioning](http://semver.org/) :
tout changement impacte le numéro de version, et le numéro de version ne
transmet que des informations de **compatibilité de l'API**.

Exemples :

#### Incrément de patch

- Corriger ou améliorer un calcul existant.

#### Incrément mineur

- Ajouter une variable au système de taxes et prestations.

#### Incrément majeur

- Renommer ou supprimer une variable du système de taxes et prestations.

### Journal des changements

Les changements d'openfisca-morocco doivent être compréhensibles par des
utilisateurs qui ne travaillent pas forcément sur le code. Le journal doit donc
être le plus explicite possible.

Chaque changement est documenté avec les éléments suivants :

- En première ligne, le numéro de version et un lien vers la Pull Request qui
  introduit le changement. Le niveau du titre correspond au niveau
  d'incrémentation de la version.

> Par exemple :
>
> # 13.0.0 - [#671](https://example.com/repository/pull/671)
>
> ## 13.2.0 - [#676](https://example.com/repository/pull/676)
>
> ### 13.1.5 - [#684](https://example.com/repository/pull/684)

- La deuxième ligne indique le type de changement :

- `Tax and benefit system evolution` : amélioration, correction ou mise à jour
  d'un calcul.

- `Technical improvement` : performance, installation, syntaxe des formules…

- `Crash fix` : concerne tous les réutilisateurs.

- `Minor change` : refactorisation, métadonnées… sans impact pour les
  utilisateurs.

- Pour une `Tax and benefit system evolution`, précisez ensuite :

  - les périodes concernées, avec le jour de début et/ou de fin (`from
    01/01/2017` est correct, `from 2017` est ambigu) ;
  - les zones du système concernées, par le chemin relatif des fichiers
    modifiés, sans l'extension `.py`.

> Par exemple :
>
> - Impacted periods: Until 31/12/2015.
> - Impacted areas: `benefits/healthcare/universal_coverage`

- Enfin, pour tout sauf `Minor Change`, décrivez les changements du point de
  vue de l'utilisateur : dans quel cas le problème a été constaté ? Quelle
  nouvelle fonctionnalité est disponible ? Quel nouveau comportement est
  adopté ?

Si une Pull Request contient plusieurs changements distincts, plusieurs
paragraphes peuvent être ajoutés au journal. Pour un rendu Markdown correct,
séparez-les par `<!-- -->`.
