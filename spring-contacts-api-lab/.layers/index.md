---
title: "Spring Boot : première API avec une base"
description: "Lab pas à pas : les contacts du TP JPA deviennent une API REST Spring Boot. Initializr, application.yaml, H2 et sa console, Flyway, entités Lombok + JPA, Spring Data JPA, service, contrôleur /api/v1, puis Swagger UI."
tags:
  - lab
  - java
  - spring
  - spring-boot
  - jpa
  - rest
difficulty: beginner
duration: 120
requires: "0.10.0"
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

> Contrat validé, contenu à écrire.
