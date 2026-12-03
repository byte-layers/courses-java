---
title: "Spring Boot : première API avec une base"
description: "Lab pas à pas : les contacts du TP JPA deviennent une API REST Spring Boot. Générer le projet avec Spring Initializr, lire la classe main et @ComponentScan, passer la configuration en YAML, la base H2 et sa console, le schéma par Flyway, les entités Lombok + JPA vérifiées au démarrage, Spring Data JPA (requête dérivée, JPQL, SQL natif), un service injecté par constructeur, un contrôleur /api/v1 avec ses DTO, puis Swagger UI."
tags:
  - lab
  - java
  - spring
  - spring-boot
  - jpa
  - rest
difficulty: beginner
duration: 150
introTitle: "Le lab"
requires: "0.10.0"
options:
  allowManualProgress: false
  autoCompleteOnNext: unverifiable
contract:
  goal: "Construire avec Spring Boot une API REST versionnée sur une base H2, de l'Initializr à Swagger UI, en laissant Spring créer et câbler les couches entité, repository, service et contrôleur."
  goal_verbs: [create, install, configure, implement, run, observe, debug]
  level: beginner
  profile: professional
  knows: ["Java 17+ (classes, interfaces, Optional, collections)", "Maven", "JPA / Hibernate : @Entity, EntityManager, JPQL", "SQL", "HTTP et REST : verbes, codes, JSON", "le TP carnet de contacts (couches entity, repository, service, console)"]
  subject: ["Spring Initializr", "starter", "auto-configuration", "@SpringBootApplication et @ComponentScan", "application.yaml", "console H2", "Flyway dans Spring Boot", "Spring Data JPA, JpaRepository, @Query", "@Service, @Transactional", "injection par attribut ou par constructeur", "@RestController, ResponseEntity, /api/v1", "récursion JSON, @JsonIgnore, DTO", "springdoc, Swagger UI"]
  scaffold: from-scratch
  scaffold_reason: "Générer le projet à l'Initializr fait partie de l'objectif ; le public connaît Maven et JPA, il écrit chaque couche lui-même et voit ce que Spring retire du TP."
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Dans le TP « carnet de contacts », vous avez tout écrit à la main : le `persistence.xml`, l'`EntityManagerFactory`, les transactions `begin` / `commit`, et la ligne qui assemble les couches, `new ContactService(new ContactRepositoryJpa(em))`. Dans ce lab, les mêmes contacts deviennent une **API REST** avec **Spring Boot**, et vous regardez, couche par couche, ce que Spring fait à votre place : il crée les objets, les relie, ouvre les transactions, applique le schéma et écrit le JSON.

**Niveau** : vous découvrez Spring. Vous connaissez Java, Maven, JPA (entité, `EntityManager`, JPQL), le SQL et les bases de HTTP. Pour le contexte, trois bits courts se lisent avant ou après : [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container), [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role) et [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration). Le principe de Flyway est dans [Les migrations avec Flyway](https://byte-layers.com/fr/bits/flyway-migrations).

**Ce qu'il faut** :

- un **JDK 25** (LTS) ; le lab est testé avec Java 25.0.2, Spring Boot 4.2.0 ; Maven n'est pas nécessaire, le projet apporte son propre lanceur (`mvnw`) ;
- `curl` et `unzip`, un navigateur ;
- un éditeur ou un IDE Java, par exemple IntelliJ IDEA ou VS Code avec l'extension Java.

Le domaine reste celui du TP, avec deux tables de plus pour les relations : un **contact** a plusieurs **adresses** (`@OneToMany`) et appartient à un **groupe**, « Famille » ou « Travail » (`@ManyToOne`). À la fin, l'API répond sur `http://localhost:8481/api/v1/contacts` et se documente dans Swagger UI.

Les couches que vous écrivez, de la requête HTTP à la base, et l'annotation qui fait de chacune un bean :

```text
requête HTTP ─▶ ContactController   @RestController   étapes 08, 09   JSON ⇄ DTO
                     │
                     ▼
                ContactService      @Service          étape 07        transactions
                     │
                     ▼
                ContactRepository   interface Spring Data, étape 06   requêtes
                     │
                     ▼
                entités JPA         @Entity           étape 05        Contact ─┬─ n Address
                     │                                                        └─ 1 ContactGroup
                     ▼
                base H2             schéma par Flyway, étapes 03, 04
```

| Étape | Ce que vous faites | Rôle |
|---|---|---|
| 01 | Générer le projet avec Spring Initializr, le lancer | support, puis objectif |
| 02 | Lire `@SpringBootApplication`, voir `@ComponentScan` trouver (ou pas) un contrôleur | objectif, avec une expérience |
| 03 | Passer la configuration en YAML, ouvrir la console H2 | objectif |
| 04 | Créer le schéma avec Flyway | objectif |
| 05 | Écrire les entités avec Lombok et JPA, faire vérifier le schéma au démarrage | objectif, avec une expérience |
| 06 | Écrire les repositories Spring Data JPA : requête dérivée, JPQL, SQL natif | objectif |
| 07 | Écrire le service, injecté par attribut puis par constructeur | objectif |
| 08 | Écrire le contrôleur `/api/v1/contacts`, rencontrer la récursion JSON | objectif, avec une expérience |
| 09 | Répondre avec des DTO, créer, modifier et supprimer | objectif |
| 10 | Documenter l'API avec Swagger UI | objectif |
| 11 | Les groupes, à vous | objectif, moins guidé |

Chaque « À écrire » donne le lien vers la documentation, puis un indice et la solution en recours. L'étape 11 est moins guidée : elle reprend les motifs des étapes 06 à 09.

Les fichiers du lab vivent dans `~/byte-layers/java/contacts-api`. La fin de l'étape 11 dit comment tout supprimer.

**Sous Windows**, tapez les commandes dans le terminal **Git Bash**, livré avec Git, et remplacez `./mvnw` par `./mvnw.cmd` si `./mvnw` ne se lance pas.
