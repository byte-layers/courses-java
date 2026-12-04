---
title: "Les dataframes en Java : analyser un jeu de données avec Tablesaw"
description: "Lab pas à pas : charger un jeu de données public dans un dataframe Java (Tablesaw), le typer, filtrer, agréger, joindre et exporter, en mettant chaque geste en face de son équivalent pandas ; puis la même analyse en SQL avec DuckDB, et deux agrégats exposés par une API Spring Boot."
tags:
  - lab
  - java
  - dataframe
  - tablesaw
  - duckdb
  - data
difficulty: beginner
duration: 120
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Analyser un jeu de données public en Java avec une bibliothèque de dataframes (Tablesaw) : charger, typer, filtrer, agréger, joindre et exporter, en reliant chaque geste à son équivalent pandas ; puis comparer avec la même analyse en SQL sous DuckDB et exposer deux agrégats par une API Spring Boot."
  goal_verbs: [install, implement, run, observe, measure]
  level: beginner
  profile: professional
  knows: ["Java 17+ (records, lambdas, streams, collections)", "Maven", "SQL : SELECT, WHERE, GROUP BY, JOIN", "le format CSV", "pour la dernière partie seulement : les bases de Spring Boot (un @RestController qui rend du JSON)"]
  subject: ["dataframe : table en mémoire rangée par colonnes, colonnes typées", "Tablesaw : Table, colonnes, lecture CSV et types déduits ou imposés", "sélection, filtre (where, Selection), tri", "colonne calculée", "agrégation (summarize ... by), tableau croisé", "jointure entre deux tables", "valeurs manquantes", "export CSV", "équivalents pandas de chaque geste", "DuckDB : SQL en processus sur un fichier CSV ou Parquet, depuis JDBC", "mémoire et taille des données : quand une table ne tient plus en mémoire, Spark en remarque"]
  scaffold: kit
  scaffold_reason: "Le kit fournit le projet Maven avec ses dépendances et une classe main vide, parce que l'objectif est l'analyse, pas la construction du projet ; l'apprenant écrit chaque traitement, et la partie Spring Boot finale est moins guidée."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-04
---

Vous savez interroger une base en SQL et écrire une boucle sur une `List<Record>`. Entre les deux, il y a un outil que les analystes Python utilisent tous les jours et que Java connaît moins : le **dataframe**, une table en mémoire, rangée par colonnes typées, qu'on filtre, groupe et joint en quelques appels. Ce lab le pratique en Java avec **Tablesaw**, sur un vrai jeu de données public, et met chaque geste en face de son équivalent **pandas**, pour lire le code d'un collègue Python ou porter une analyse.

La question qui sert de fil : **quels prénoms ont été donnés en France depuis 1900, où et quand ?** Le Fichier des prénoms de l'Insee compte les naissances par prénom, sexe, année et département : 3,8 millions de lignes, 81 Mo de CSV, assez pour que les choix de types, de valeurs manquantes et de mémoire comptent.

**Niveau** : vous découvrez les dataframes. Vous connaissez Java (records, lambdas, streams), Maven, le SQL (`SELECT`, `WHERE`, `GROUP BY`, `JOIN`) et le format CSV. Pour la dernière étape seulement, les bases de Spring Boot : un `@RestController` qui rend du JSON ; deux bits courts les rappellent, [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role) et [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration), et le lab [Spring Boot : première API avec une base](https://byte-layers.com/fr/labs/spring-contacts-api-lab) se lit en complément, sans être nécessaire. Aucune connaissance de pandas n'est demandée : ses lignes sont là pour la correspondance.

**Ce qu'il faut** :

- un **JDK 25** (LTS) ; le lab est testé avec Java 25.0.2, Tablesaw 0.44.4, DuckDB 2.0.1 (pilote JDBC 2.0.1.0) et Spring Boot 4.2.0 ; Maven n'est pas nécessaire, le projet apporte son propre lanceur (`mvnw`) ;
- `curl`, `unzip` et `sha256sum` (sous macOS, `shasum -a 256` fait la même chose) ;
- une centaine de Mo de disque pour les données, plus les dépendances Maven, et un éditeur ou un IDE Java.

Les données sont celles de l'Insee, sous [Licence Ouverte 2.0](https://www.insee.fr/fr/information/2008466#titre-bloc-10) : le [Fichier des prénoms, édition 2023](https://www.insee.fr/fr/statistiques/7633685) (naissances de 1900 à 2022) et le [Code officiel géographique 2026](https://www.insee.fr/fr/information/8740222) pour les départements et les régions. Elles sont téléchargées à l'étape 01, et leur empreinte SHA-256 est contrôlée avant usage.

Le chemin des données, de l'Insee à l'API :

```mermaid
flowchart LR
  A[dpt2022.csv<br/>Insee] -->|"02, 03 : lire, typer"| B[Table Tablesaw<br/>3,8 M lignes]
  B -->|"03, 04 : filtrer, trier,<br/>colonne calculée"| C[Tables filtrées]
  C -->|"05 : summarize, pivot"| D[Agrégats]
  G[v_departement_2026.csv<br/>v_region_2026.csv] -->|"06 : jointure"| E
  D --> E[Naissances par région]
  E -->|"06 : write().csv"| F[out/*.csv]
  A -->|"07 : SQL"| H[DuckDB<br/>en processus]
  H -->|"Table.read().db"| D
  D -->|"08 : @RestController"| I[API JSON<br/>:8483]
```

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Poser le kit Maven, télécharger les données et vérifier leur empreinte, lancer le kit | support |
| 02 | Lire le CSV, regarder sa structure, passer des types déduits aux types imposés | objectif, avec une expérience |
| 03 | Sélectionner, filtrer, trier ; lire le fichier dans le bon encodage | objectif |
| 04 | Calculer une colonne, compter les valeurs manquantes et décider quoi en faire | objectif |
| 05 | Agréger avec `summarize ... by`, construire un tableau croisé | objectif |
| 06 | Joindre une seconde table, réparer une clé, exporter en CSV | objectif, avec une expérience |
| 07 | La même question en SQL avec DuckDB, puis mesurer temps et mémoire | objectif, avec une expérience |
| 08 | Deux agrégats derrière une API Spring Boot | objectif, moins guidé |

Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. Le guidage décroît : les dernières sections de 05 et 06 donnent moins de squelette, et l'étape 08 ne donne que ce que l'API doit répondre.

Les fichiers du lab vivent dans `~/byte-layers/java/dataframes` (le projet d'analyse et ses données) et `~/byte-layers/java/names-api` (l'API de l'étape 08). La fin de l'étape 08 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git, et remplacez `./mvnw` par `./mvnw.cmd` si `./mvnw` ne se lance pas.
