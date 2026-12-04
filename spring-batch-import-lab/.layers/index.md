---
title: "Spring Batch : importer un gros fichier sans tout recommencer"
description: "Lab pas à pas : un job Spring Batch importe un fichier CSV de contacts dans une base, par paquets (chunks), ignore les lignes invalides, garde son état dans les tables BATCH_* et reprend après un plantage là où il s'était arrêté."
tags:
  - lab
  - java
  - spring
  - spring-boot
  - spring-batch
difficulty: beginner
duration: 120
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Écrire avec Spring Batch un job qui importe un gros fichier CSV de contacts dans une base, par chunks, en ignorant les lignes invalides, et qui reprend après un plantage là où il s'était arrêté grâce à l'état gardé dans son JobRepository."
  goal_verbs: [create, configure, implement, run, observe, debug]
  level: beginner
  profile: professional
  knows: ["Java 17+ (records, lambdas, collections)", "Maven", "les bases de Spring Boot : projet Spring Initializr, application.yaml, beans, @Configuration et @Bean, injection par constructeur", "SQL", "le format CSV"]
  subject: ["traitement par lots (batch) contre traitement unitaire", "Job, Step, JobLauncher", "traitement par chunks : ItemReader, ItemProcessor, ItemWriter", "FlatFileItemReader, JdbcBatchItemWriter", "JobRepository et tables BATCH_*, starter batch-jdbc", "JobParameters, JobInstance, JobExecution", "skip et retry (faultTolerant)", "reprise après échec (restart)", "listeners", "comparaison avec un worker maison sur une file RabbitMQ, partitionnement en remarque"]
  scaffold: kit
  scaffold_reason: "Le kit fournit seulement le fichier de contacts (avec ses lignes fausses) et la table cible ; le projet se génère à l'Initializr et l'apprenant écrit chaque pièce du job, parce que l'objectif est le job, pas la préparation des données."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-04
---

> Contrat proposé par Claude d'après le lab spring-contacts-api-lab, validé d'avance par Boris (« vas y créer les contrats à partir de notre précédent lab et enchaîne », 2026-12-04) ; contenu à écrire.
