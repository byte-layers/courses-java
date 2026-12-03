---
title: "Ce que Spring Boot ajoute à Spring"
description: "Starters, auto-configuration, serveur embarqué et jar exécutable : ce que Spring Boot fait à votre place, et ce qui reste du Spring Framework."
tags:
  - bit
  - java
  - spring
  - spring-boot
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Distinguer Spring Boot de Spring Framework : ce que les starters, l'auto-configuration, le serveur embarqué et le jar exécutable font à votre place."
  level: beginner
  profile: professional
  knows: ["Maven : dépendances, pom.xml", "le conteneur IoC (bit spring-ioc-container)"]
  subject: ["starter", "auto-configuration, conditions", "serveur embarqué (Tomcat)", "jar exécutable", "Spring Initializr"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Le conteneur Spring câble vos beans, mais il laisse le reste à faire : choisir les bibliothèques, déclarer la base de données, installer un serveur. **Spring Boot** fait ces choix à votre place, avec des réglages par défaut que vous pouvez remplacer. Vous verrez ses quatre apports : les **starters**, l'**auto-configuration**, le **serveur embarqué** dans un **jar exécutable**, et **Spring Initializr**, qui génère le projet.

**Prérequis** : Maven (dépendances, `pom.xml`) et le conteneur Spring, vu au bit [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container). Les exemples viennent d'un projet Spring Boot 4.2 sur Java 25 : une application de contacts, `ContactsApplication`, avec deux starters, `spring-boot-starter-webmvc` pour le web et `spring-boot-starter-data-jpa` pour JPA, plus le pilote de base `h2`.

# Spring Boot et Spring Framework

## Avec Spring seul, trois choses restent à faire

Spring Boot ne remplace pas Spring : c'est **Spring Framework** qui tourne dessous, avec le même conteneur. Avant Boot, une application Spring devait encore régler trois choses elle-même.

```scene
lesson: assets/boot-2d.scene.json
step: before
```

Choisir chaque bibliothèque **et** une version compatible avec les autres ; déclarer les beans d'infrastructure, comme la `DataSource` et l'`EntityManagerFactory` qu'on réglait dans `persistence.xml` avec JPA seul ; installer un Tomcat et y déployer un `.war`. Spring Boot répond à chacune.

## Les starters : une dépendance pour un besoin

Un **starter** est une dépendance qui regroupe tout ce qu'il faut pour un besoin : le web, JPA, la validation. Le projet hérite aussi du **parent** `spring-boot-starter-parent`, qui fixe la version de chaque bibliothèque : le `pom.xml` n'en écrit aucune.

```scene
lesson: assets/boot-2d.scene.json
step: starters
```

Dans ce projet, `./mvnw dependency:tree` montre ce que tire `spring-boot-starter-webmvc` : Spring MVC, Jackson 3.1.8 pour le JSON, et Tomcat 11.0.27 embarqué.

Depuis Spring Boot 4, ce starter s'appelle `spring-boot-starter-webmvc` ; l'ancien nom `spring-boot-starter-web`, celui des tutoriels plus anciens, existe encore mais est déprécié.

À vous : complétez le `pom.xml` pour hériter des versions de Spring Boot et déclarer le besoin « web ».

```fill
file: assets/pom.fill.xml
solution: assets/pom.xml
blanks:
  - answers: ["spring-boot-starter-parent"]
    case: exact
    hint: "Le parent qui fixe les versions de toutes les dépendances de Spring Boot."
  - answers: ["spring-boot-starter-webmvc", "spring-boot-starter-web"]
    case: exact
    hint: "Le starter du web avec Spring MVC, dans son nom de Spring Boot 4 : spring-boot-starter-… (l'ancien nom est accepté)."
```

## L'auto-configuration : des beans créés sous conditions

Au démarrage, Spring Boot passe en revue des classes d'**auto-configuration**. Chacune déclare des beans, mais seulement si ses **conditions** passent : une classe présente sur le classpath (`@ConditionalOnClass`), une propriété réglée (`@ConditionalOnProperty`), aucun bean du même type déjà déclaré (`@ConditionalOnMissingBean`).

```scene
lesson: assets/boot-2d.scene.json
step: autoconfig
```

Le pilote H2 est présent et `spring.datasource.url` n'est pas réglée : Boot crée une base H2 **en mémoire** (`jdbc:h2:mem:…`). Elle disparaît à l'arrêt, avec ses données : c'est un réglage pour démarrer vite, pas pour la production.

Si l'on retire H2, le starter JPA, lui, est toujours là et réclame une `DataSource`, mais Boot n'a plus de quoi la créer, et l'application s'arrête :

```text
Failed to configure a DataSource: 'url' attribute is not specified and no embedded datasource could be configured.

Reason: Failed to determine a suitable driver class
```

Une application web sans starter JPA ni JDBC, elle, démarre sans aucune `DataSource` : rien ne la réclame.

## Lire les décisions avec `--debug`, et garder la main

Lancée avec l'argument `--debug` (`java -jar target/contacts-0.0.1-SNAPSHOT.jar --debug`, ou `./mvnw spring-boot:run -Dspring-boot.run.arguments=--debug`), l'application affiche le **rapport des conditions** : pour chaque auto-configuration, ce qui a passé (*Positive matches*) ou non (*Negative matches*), et pourquoi. Voici deux extraits réels du même démarrage.

```text
   DataSourceAutoConfiguration matched:
      - @ConditionalOnClass found required classes 'javax.sql.DataSource', 'org.springframework.jdbc.datasource.embedded.EmbeddedDatabaseType' (OnClassCondition)

   H2ConsoleAutoConfiguration:
      Did not match:
         - @ConditionalOnBooleanProperty (spring.h2.console.enabled=true) did not find property 'spring.h2.console.enabled' (OnPropertyCondition)
```

`@ConditionalOnBooleanProperty`, qu'on y lit, est la variante de `@ConditionalOnProperty` pour une propriété qui vaut `true` ou `false`. Et la condition `@ConditionalOnMissingBean` vous laisse la main : déclarez votre propre bean `DataSource`, et Boot n'en crée plus.

```quiz
title: "Lire le rapport"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "D'après le rapport, pourquoi la console H2 n'est-elle pas active ?"
    answers:
      - "Le pilote H2 manque sur le classpath"
      - "La propriété spring.h2.console.enabled n'est pas réglée à true"
      - "Un bean de console existe déjà"
    correct: 2
    explanation: "La ligne Did not match cite la condition @ConditionalOnBooleanProperty : elle attend spring.h2.console.enabled=true. La classe de la console, elle, est bien trouvée."
```

## Le serveur embarqué, dans un jar exécutable

Le Tomcat tiré par le starter tourne **dans** l'application : plus de serveur à installer ni de `.war` à y déposer. `./mvnw package` produit un seul **jar exécutable**, et `java -jar` le lance.

```scene
lesson: assets/boot-2d.scene.json
step: jar
```

Ce jar range votre code dans `BOOT-INF/classes` et ses 68 bibliothèques dans `BOOT-INF/lib`. Son manifeste nomme deux classes : `Main-Class`, le lanceur de Spring Boot (`JarLauncher`), et `Start-Class`, votre classe `main`. Le démarrage se termine par `Tomcat started on port 8080`, le port par défaut.

## Spring Initializr génère le projet de départ

**Spring Initializr** ([start.spring.io](https://start.spring.io)) génère ce projet : vous choisissez Maven ou Gradle, la version de Spring Boot et de Java, puis les dépendances, et vous téléchargez un zip. Les IDE l'appellent aussi, sans passer par le site : IntelliJ IDEA dans son assistant de nouveau projet, VS Code avec l'extension *Spring Initializr Java Support*.

Voici le contenu du zip généré pour l'application de contacts (Maven, Spring Boot 4.2.0, Java 25, dépendances *Spring Web*, *Spring Data JPA* et *H2 Database*) :

```text
contacts/
├── .gitattributes
├── .gitignore
├── .mvn/
│   └── wrapper/
│       └── maven-wrapper.properties
├── HELP.md
├── mvnw
├── mvnw.cmd
├── pom.xml
└── src/
    ├── main/
    │   ├── java/com/example/contacts/
    │   │   └── ContactsApplication.java
    │   └── resources/
    │       ├── application.properties
    │       ├── static/
    │       └── templates/
    └── test/
        └── java/com/example/contacts/
            └── ContactsApplicationTests.java
```

Le `pom.xml` déclare le parent et les starters. Le **Maven Wrapper** (`mvnw`, `mvnw.cmd`, `.mvn/wrapper/`) accompagne le projet. `ContactsApplication` est la classe `main`, annotée `@SpringBootApplication` ; `application.properties` ne contient que le nom de l'application ; `ContactsApplicationTests` vérifie que le contexte démarre ; `HELP.md` renvoie vers la documentation des dépendances choisies.

```quiz
title: "Spring Initializr"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le projet généré contient `mvnw`. À quoi sert-il ?"
    answers:
      - "À lancer Maven dans la version prévue par le projet, sans l'installer soi-même"
      - "À déployer le jar sur un serveur Tomcat"
      - "À mettre à jour la version de Spring Boot"
    correct: 1
    explanation: "Le Maven Wrapper télécharge la version de Maven écrite dans .mvn/wrapper et la lance : ./mvnw package marche sur un poste sans Maven."
```

> 📖 [Les starters](https://docs.spring.io/spring-boot/reference/using/build-systems.html#using.build-systems.starters) · [L'auto-configuration, et la remplacer](https://docs.spring.io/spring-boot/reference/using/auto-configuration.html#using.auto-configuration.replacing) · [Les annotations de condition](https://docs.spring.io/spring-boot/reference/features/developing-auto-configuration.html#features.developing-auto-configuration.condition-annotations) · [Le serveur embarqué](https://docs.spring.io/spring-boot/reference/web/servlet.html#web.servlet.embedded-container) · [Le jar exécutable](https://docs.spring.io/spring-boot/specification/executable-jar/index.html)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Ce que Spring Boot ajoute"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Le `pom.xml` déclare `spring-boot-starter-webmvc` sans balise `<version>`. D'où vient la version ?"
    answers:
      - "Du parent spring-boot-starter-parent"
      - "De la dernière version publiée sur Maven Central"
      - "Du JDK installé"
    correct: 1
    explanation: "Le parent fixe la version de chaque bibliothèque de Spring Boot : le projet hérite d'un ensemble testé ensemble."
  - prompt: "H2 est sur le classpath et aucune `spring.datasource.url` n'est réglée. Que fait Spring Boot ?"
    answers:
      - "Il refuse de démarrer"
      - "Il crée une base H2 en mémoire et le bean dataSource"
      - "Il demande l'url au démarrage"
    correct: 2
    explanation: "Les conditions de DataSourceAutoConfiguration passent : un pilote de base embarquée est présent, aucune DataSource n'est déclarée. Boot crée une base jdbc:h2:mem."
  - prompt: "Pour lancer l'application produite par `./mvnw package`, que faut-il sur le serveur ?"
    answers:
      - "Un Tomcat où déposer le jar"
      - "Un JDK, puis java -jar sur le jar"
      - "Maven, pour lancer ./mvnw spring-boot:run"
    correct: 2
    explanation: "Le jar exécutable contient Tomcat et toutes les bibliothèques : il suffit d'un Java pour le lancer."
```

## Récap

- Spring Boot s'appuie sur **Spring Framework** et règle à votre place ce que Spring laissait à faire.
- Un **starter** apporte tout un besoin (le web, JPA) ; le **parent** `spring-boot-starter-parent` fixe les versions. Le starter web s'appelle `spring-boot-starter-webmvc` depuis Spring Boot 4.
- L'**auto-configuration** crée des beans si ses **conditions** passent : H2 présent et aucune url donnent une base en mémoire. `--debug` affiche le rapport, et votre propre bean passe avant le sien.
- Le **serveur embarqué** tourne dans un **jar exécutable**, lancé par `java -jar`.
- **Spring Initializr** (site ou IDE) génère le projet : `pom.xml`, Maven Wrapper, classe `main`, `application.properties`.

Où et comment régler ces valeurs par défaut : [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration).

```ack
J'ai compris
```
