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

> Contrat proposé par Claude d'après le lab spring-contacts-api-lab, validé d'avance par Boris (« vas y créer les contrats à partir de notre précédent lab et enchaîne », 2026-12-04) ; contenu à écrire.
