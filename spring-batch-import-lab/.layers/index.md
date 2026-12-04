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

Chaque mois, un système exporte les contacts de l'entreprise dans un fichier CSV de 20 000 lignes, qu'il faut charger dans une base. Une boucle `for` qui lit et insère ligne par ligne fait l'affaire jusqu'au jour où la ligne 12 346 est fausse : faut-il tout recommencer, et comment savoir ce qui est déjà en base ? Dans ce lab, vous écrivez cet import avec **Spring Batch**, le module de Spring pour les **traitements par lots** (*batch*) : il lit le fichier par paquets, les **chunks**, écarte les lignes invalides, note son état dans des tables de la base, et reprend après un plantage là où il s'était arrêté.

**Niveau** : vous découvrez Spring Batch. Vous connaissez Java (records, lambdas), Maven, le SQL, le format CSV et les bases de Spring Boot : générer un projet sur Spring Initializr, `application.yaml`, les beans déclarés par `@Configuration` et `@Bean`, l'injection par constructeur. Pour les revoir : les bits [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role) et [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration) ; le lab [spring-contacts-api-lab](https://byte-layers.com/fr/labs/spring-contacts-api-lab) est une lecture possible, pas un prérequis.

**Ce qu'il faut** :

- un **JDK 25** (LTS) ; le lab est testé avec Java 25.0.2 et Spring Boot 4.2.0, qui apporte Spring Batch 6.1.0 et H2 2.5 ; Maven n'est pas nécessaire, le projet apporte son propre lanceur (`mvnw`) ;
- `git`, `curl` et `unzip` ;
- un éditeur ou un IDE Java, par exemple IntelliJ IDEA ou VS Code avec l'extension Java.

Aucun serveur n'est à installer : la base est **H2**, écrite dans un fichier du projet, et l'application s'arrête d'elle-même à la fin du traitement. Le kit, dans le dépôt public du cours, donne deux fichiers de contacts (novembre et décembre, données fictives, quelques lignes fausses à des places connues), le programme qui les a générés (`GenerateContacts.java`) et le SQL de la table `contact`. Il contient aussi `solutions/`, la solution de chaque étape, en dernier recours. Le projet, vous le générez et l'écrivez.

Voici ce que fait le job que vous allez écrire. Le **reader** lit une ligne du fichier, le **processor** la valide et la nettoie, et le **writer** écrit en base un paquet de 500 contacts d'un coup ; chaque paquet est une transaction, et après chacune Spring Batch note dans son **JobRepository** où il en est :

```mermaid
flowchart LR
  F[contacts-2026-11.csv] --> R[reader<br/>FlatFileItemReader]
  R -->|un contact| P[processor<br/>ContactProcessor]
  P -->|500 contacts| W[writer<br/>JdbcBatchItemWriter]
  W --> C[(table contact)]
  W -. après chaque chunk .-> B[(tables BATCH_*<br/>JobRepository)]
```

La table `contact` et les tables `BATCH_*` sont dans la même base, le fichier H2 : c'est ce qui permet d'écrire un paquet de contacts et l'état du traitement dans la même transaction.

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Générer le projet, configurer une base H2 en fichier, lire les tables `BATCH_*` | support, puis objectif |
| 02 | Écrire un premier job : lire le fichier par chunks de 500 | objectif |
| 03 | Relancer le même job, puis passer le fichier en paramètre : `JobInstance` et `JobParameters` | objectif, avec une expérience |
| 04 | Valider et normaliser chaque contact, puis l'écrire en base | objectif |
| 05 | Ignorer les lignes fausses : `skip`, `skipLimit` et un listener | objectif, avec une expérience |
| 06 | Faire planter l'import de décembre, corriger, reprendre au bon chunk | objectif, avec une expérience |
| 07 | Ajouter un rapport de fin, à vous | objectif, moins guidé |

Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. L'étape 07 est moins guidée : un cahier des charges, pas de squelette.

Les fichiers du lab vivent dans `~/byte-layers/java/contacts-batch`, et le dépôt du cours dans `~/byte-layers/java/courses-java`. La fin de l'étape 07 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git, et remplacez `./mvnw` par `./mvnw.cmd` si `./mvnw` ne se lance pas.
