---
title: "Les migrations avec Flyway"
description: "Comment Flyway versionne un schéma : scripts numérotés, table flyway_schema_history, migrations en attente, empreintes, et pourquoi on ne modifie jamais une migration déjà appliquée."
tags:
  - bit
  - database
  - sql
  - migrations
  - flyway
difficulty: beginner
duration: 10
requires: "0.10.0"
contract:
  goal: "Comprendre comment Flyway versionne un schéma de base : scripts numérotés, table d'historique, migrations en attente, et pourquoi on ne modifie jamais une migration déjà appliquée."
  level: beginner
  profile: [learner, professional]
  knows: ["SQL : CREATE TABLE, ALTER TABLE", "ce qu'est une migration (bit db-migrations, conseillé)"]
  subject: ["Flyway", "migration versionnée V<n>__nom.sql", "flyway_schema_history", "checksum", "migrate, info, validate", "migration répétable"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Flyway est un outil de migrations de schéma : il applique des scripts SQL dans l'ordre, une seule fois chacun, et garde dans la base elle-même la trace de ce qu'il a fait. Il ne dépend pas du langage de l'application : il se lance en ligne de commande, ou au démarrage de l'application. Vous verrez comment il lit ses fichiers, ce qu'il note, et ce qu'il fait d'une migration modifiée après coup.

**Prérequis** : lire `CREATE TABLE` et `ALTER TABLE`. Le principe des migrations est expliqué dans [Faire évoluer un schéma : les migrations](https://byte-layers.com/fr/bits/db-migrations), conseillé avant ce bit.

# Versionner un schéma avec Flyway

L'exemple est une petite bibliothèque : une table `books`, puis un ISBN pour chaque livre, puis une table `loans` pour les emprunts. Les sorties montrées viennent de Flyway 13.13 sur une base SQLite, colonnes réduites pour tenir dans le terminal. SQLite tient toute la base dans un fichier, sans serveur à installer : c'est le plus court chemin pour lire de vraies sorties. Tout ce qui suit vaut de la même façon pour PostgreSQL ou MySQL.

## Le nom du fichier porte la version

Une **migration versionnée** est un fichier SQL rangé dans le dossier des migrations, que Flyway lit à chaque lancement. Son nom suit un motif fixe : le préfixe `V`, la **version**, deux tirets bas, une **description**, puis `.sql`.

```scene
lesson: assets/flyway.scene.json
step: naming
```

Les versions se trient comme des nombres : `V10` vient après `V2`, et `V2.5` se glisse entre les deux. La description ne sert qu'aux humains ; Flyway l'affiche avec des espaces à la place des tirets bas.

> 📖 [Les migrations versionnées (Flyway)](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/versioned-migrations)

## `migrate` applique ce qui manque, dans l'ordre

Deux commandes servent tous les jours. `flyway info` compare le dossier à ce que la base a déjà reçu, et marque *Pending* (**en attente**) les migrations à appliquer. `flyway migrate` les applique, de la plus petite version à la plus grande, et note chacune.

```scene
lesson: assets/flyway.scene.json
step: history
```

Au premier lancement, Flyway crée sa table d'historique. Aux suivants, il n'applique que les nouvelles migrations : une base neuve reçoit tout, une base à jour ne reçoit rien.

> 💡 **Remarque.** Une migration dont la version est **plus petite** que la dernière appliquée (une `V2.5` arrivée après `V3`) est refusée par défaut : Flyway la signale et s'arrête. L'option `outOfOrder` l'accepte, à décider en équipe.

> 📖 [La commande migrate](https://documentation.red-gate.com/flyway/reference/commands/migrate) · [La commande info](https://documentation.red-gate.com/flyway/reference/commands/info) · [L'option outOfOrder](https://documentation.red-gate.com/flyway/reference/configuration/flyway-namespace/flyway-out-of-order-setting)

## La table `flyway_schema_history` garde la trace

La table d'historique s'appelle **`flyway_schema_history`**. Elle a une ligne par migration appliquée : sa version, sa description, son fichier, la date, la durée, et deux colonnes qui comptent pour la suite.

```scene
lesson: assets/flyway.scene.json
step: table
```

La colonne **`checksum`** est l'**empreinte** du fichier : un nombre calculé sur son contenu, qui change dès qu'un caractère change. La colonne `success` dit si la migration est passée en entier. Cette table appartient à Flyway : on la lit, on ne l'écrit pas à la main.

> 📖 [La table d'historique (Flyway)](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/flyway-schema-history-table)

## Une migration appliquée ne se modifie pas

À chaque lancement, Flyway recalcule l'empreinte de chaque fichier et la compare à celle de l'historique : c'est la **validation**, que `migrate` fait d'abord et que `flyway validate` fait seule. Si un fichier déjà appliqué a changé, Flyway refuse d'aller plus loin.

```scene
lesson: assets/flyway.scene.json
step: checksum
```

Le bon geste : remettre le fichier tel qu'il était et écrire une **nouvelle** migration (`V4`). La commande `flyway repair` répare l'historique : elle retire les migrations en échec (ce qu'elles ont laissé dans la base reste à nettoyer à la main) et réaligne les empreintes sur les fichiers. Ce réalignement sert quand la modification est voulue et sans effet sur le schéma, un commentaire corrigé par exemple, jamais pour cacher un changement.

> 📖 [La commande validate](https://documentation.red-gate.com/flyway/reference/commands/validate) · [La commande repair](https://documentation.red-gate.com/flyway/reference/commands/repair)

## Les migrations répétables : `R__`

Certains objets se décrivent mieux en entier qu'en différences : une vue, une fonction, une procédure. Pour eux, Flyway a les **migrations répétables** : préfixe `R`, deux tirets bas, une description, et **pas de version**.

```scene
lesson: assets/flyway.scene.json
step: repeatable
```

Une répétable passe après toutes les versionnées en attente. Ensuite, Flyway la rejoue **chaque fois que son empreinte change**, et marque l'ancienne ligne de l'historique *Superseded* (**remplacée**). Son script doit donc pouvoir être relancé sans erreur : `DROP VIEW IF EXISTS`, puis `CREATE VIEW`.

> 📖 [Les migrations répétables (Flyway)](https://documentation.red-gate.com/flyway/flyway-concepts/migrations/repeatable-migrations)

## Quatre questions pour vérifier ce que vous avez retenu

```quiz
title: "Les migrations avec Flyway"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le dossier contient V1__init.sql, V2__add_isbn.sql et V10__add_index.sql. Dans quel ordre Flyway les applique-t-il ?"
    answers:
      - "V1, V10, V2 : l'ordre alphabétique des noms"
      - "V1, V2, V10 : les versions sont comparées comme des nombres"
      - "Dans l'ordre où les fichiers ont été créés"
    correct: 2
    explanation: "Flyway trie les versions numériquement : 10 vient après 2. L'ordre alphabétique ou la date du fichier ne comptent pas."
  - prompt: "La base a déjà reçu V1 et V2. Vous ajoutez V3 et lancez flyway migrate. Que se passe-t-il ?"
    answers:
      - "Flyway rejoue V1, V2 puis V3"
      - "Flyway n'applique que V3, puis la note dans flyway_schema_history"
      - "Flyway demande de vider la base"
    correct: 2
    explanation: "V1 et V2 sont notées dans flyway_schema_history ; seule V3 est en attente (Pending)."
  - prompt: "Quelqu'un modifie V2__add_isbn.sql, déjà appliquée partout. Que fait Flyway au lancement suivant ?"
    answers:
      - "Il applique la nouvelle version de V2"
      - "Il ignore le changement sans rien dire"
      - "Il refuse : l'empreinte (checksum) du fichier ne correspond plus à celle de l'historique"
    correct: 3
    explanation: "La validation compare les empreintes. Le remède : remettre V2 tel qu'il était et écrire le changement dans une nouvelle migration, V4."
  - prompt: "Quand Flyway rejoue-t-il une migration R__books_view.sql déjà appliquée ?"
    answers:
      - "Quand son contenu change, donc son empreinte"
      - "À chaque lancement, même sans changement"
      - "Jamais : comme une versionnée, elle ne passe qu'une fois"
    correct: 1
    explanation: "Une répétable n'a pas de version : Flyway la rejoue quand son empreinte change, après les versionnées en attente."
```

## Récap

- Une **migration versionnée** s'appelle `V<version>__<description>.sql` ; les versions se trient comme des nombres.
- `flyway info` montre les migrations **en attente** ; `flyway migrate` les applique dans l'ordre, une seule fois chacune.
- La table **`flyway_schema_history`** note chaque migration appliquée, avec l'**empreinte** (`checksum`) de son fichier.
- Un fichier déjà appliqué qui change est **refusé** par la validation : on le remet et on écrit une nouvelle migration ; `repair` retire les migrations en échec et ne réaligne les empreintes que pour des changements voulus et sans effet.
- Une **migration répétable** `R__…` n'a pas de version : elle est rejouée quand son contenu change.

```ack
J'ai compris
```
