---
title: "Régler une application Spring Boot"
description: "properties ou YAML, profils, ordre de priorité des sources, et lecture des valeurs dans le code avec @Value et @ConfigurationProperties."
tags:
  - bit
  - java
  - spring
  - spring-boot
  - configuration
difficulty: beginner
duration: 15
requires: "0.10.0"
contract:
  goal: "Savoir où et comment se règle une application Spring Boot : properties ou YAML, profils, ordre de priorité des sources, et lecture des valeurs dans le code."
  level: beginner
  profile: professional
  knows: ["ce qu'est Spring Boot (bit spring-boot-role)", "variables d'environnement"]
  subject: ["application.properties, application.yaml", "profils", "ordre des sources de configuration", "@Value", "@ConfigurationProperties"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Spring Boot choisit des valeurs par défaut : le port 8080, une base H2 en mémoire. Pour les changer, on ne touche pas au code : on règle des **propriétés**. Vous verrez où elles s'écrivent (`application.properties` ou `application.yaml`), comment un **profil** change les réglages selon l'environnement, quelle source gagne quand une clé est réglée à plusieurs endroits, et comment votre code lit ces valeurs.

**Prérequis** : ce que fait Spring Boot, vu au bit [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role), et ce qu'est une variable d'environnement. Le fil : une application de contacts et sa propriété `contacts.greeting`, qui vaut `Bonjour`. Les valeurs affichées viennent de Spring Boot 4.2 sur Java 25.

# La configuration d'une application Spring Boot

## `application.properties` : une clé par réglage

Avec JPA seul, la base se réglait dans `persistence.xml`. Spring Boot lit un fichier de réglages commun, `src/main/resources/application.properties`, une ligne `clé=valeur` par réglage. Au démarrage, chaque clé entre dans l'**Environment** de Spring, où les auto-configurations et vos beans viennent la lire.

```scene
lesson: assets/config-2d.scene.json
step: file
```

Le fichier généré par Spring Initializr ne contient que le nom de l'application ; le reste s'ajoute au besoin :

```properties
spring.application.name=contacts
server.port=8081
spring.datasource.url=jdbc:h2:file:./data/contacts
contacts.greeting=Bonjour
contacts.page-size=20
```

Les clés `spring.*` et `server.*` sont celles de Spring Boot : leur liste complète est dans l'annexe *Common Application Properties* de sa documentation. Le préfixe `contacts` est le vôtre.

## Le même fichier en YAML

Le même contenu s'écrit aussi en **YAML**, dans `application.yaml` : les morceaux de la clé deviennent des niveaux d'indentation, et les préfixes communs ne s'écrivent qu'une fois. Spring Boot lit l'un ou l'autre ; un projet en choisit **un**. Si les deux existent au même endroit, `.properties` gagne : avec `contacts.greeting=Bonjour` dans l'un et `Hello YAML` dans l'autre, l'application affiche `Bonjour`.

Dans les deux formats, un nom en plusieurs mots s'écrit en minuscules séparées par des tirets, comme `page-size` : c'est la forme que la documentation de Spring Boot recommande (*kebab-case*).

À vous : complétez `application.yaml` pour qu'il dise la même chose que les trois lignes en commentaire.

```fill
file: assets/application.fill.yaml
solution: assets/application.yaml
blanks:
  - answers: ["contacts"]
    case: exact
    hint: "Le premier morceau des clés contacts.greeting et contacts.page-size, au même niveau que spring."
  - answers: ["page-size"]
    case: exact
    hint: "Le dernier morceau de contacts.page-size, sous contacts comme greeting, écrit avec son tiret."
```

## Les profils : un fichier de plus par environnement

Un **profil** nomme un environnement : `dev`, `test`, `prod`. Le fichier `application-<profil>.properties` n'est lu que si ce profil est actif, et ses clés passent devant celles d'`application.properties`. On l'active par la propriété `spring.profiles.active`, par exemple en argument : `java -jar contacts.jar --spring.profiles.active=dev`.

```scene
lesson: assets/config-2d.scene.json
step: profiles
```

Le journal de démarrage dit quel profil est actif. Sans profil, puis avec `dev` :

```text
No active profile set, falling back to 1 default profile: "default"
The following 1 profile is active: "dev"
```

## Qui gagne quand une clé est réglée à plusieurs endroits

Une clé peut venir d'ailleurs que des fichiers : d'une **variable d'environnement**, d'un **argument** de la ligne de commande. Spring Boot les range dans un ordre fixe, et la source la plus haute gagne : un réglage de production se change au lancement, sans reconstruire le jar.

```scene
lesson: assets/config-2d.scene.json
step: order
```

Une variable d'environnement ne peut pas contenir de point : Spring Boot accepte `CONTACTS_GREETING` pour `contacts.greeting`. La règle : les points deviennent des `_`, les tirets sont retirés, le tout en majuscules ; `contacts.page-size` se règle donc par `CONTACTS_PAGESIZE`. Mesuré sur l'application d'exemple, du plus faible au plus fort :

| Source | `contacts.greeting` |
|---|---|
| `application.properties` dans le jar | `Bonjour` |
| + profil `dev` actif | `Bonjour (dev)` |
| + `CONTACTS_GREETING=Salut` | `Salut` |
| + `--contacts.greeting=Hello` | `Hello` |

La documentation liste une quinzaine de sources ; ces quatre-là sont celles qu'on règle tous les jours.

⚖️ Un secret, comme le mot de passe de la base, ne s'écrit pas dans `application.properties` : ce fichier est commité avec le code et copié dans le jar. Il passe par une variable d'environnement, `SPRING_DATASOURCE_PASSWORD` par exemple, réglée sur le serveur.

## Lire les valeurs : `@Value` et `@ConfigurationProperties`

Dans un bean, `@Value("${contacts.greeting}")` sur un attribut ou un paramètre de constructeur injecte **une** valeur. Pour un groupe de clés, une classe annotée `@ConfigurationProperties` reçoit toutes celles d'un préfixe, typées : `page-size` remplit le composant `pageSize`, converti en `int`. Un `record` convient, et `@ConfigurationPropertiesScan` sur la classe `main` le déclare comme bean.

Le choix entre les deux : `@Value` pour une valeur isolée, `@ConfigurationProperties` pour un groupe de clés qu'on veut typé, réuni en un seul objet, et validable au démarrage (avec `@Validated` et des contraintes comme `@Min`, qui demandent le starter `spring-boot-starter-validation`).

À vous : complétez le record qui reçoit `contacts.greeting` et `contacts.page-size`.

```fill
file: assets/app-properties.fill.java
solution: assets/app-properties.java
blanks:
  - answers: ["contacts"]
    case: exact
    hint: "Le préfixe commun aux deux clés, sans point final."
  - answers: ["pageSize"]
    case: exact
    hint: "Le nom Java de page-size : en camelCase, comme un champ ordinaire."
```

Injecté dans un bean, ce record affiche `AppProperties[greeting=Bonjour, pageSize=20]`.

> 📖 [Les fichiers de configuration](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.files) · [YAML](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.yaml) · [Les fichiers de profil](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.files.profile-specific) · [L'ordre des sources](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.order) · [Les variables d'environnement](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.typesafe-configuration-properties.relaxed-binding.environment-variables) · [`@ConfigurationProperties` et son activation](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.typesafe-configuration-properties.enabling-annotated-types) · [Les propriétés de Spring Boot](https://docs.spring.io/spring-boot/appendix/application-properties/index.html)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Régler une application Spring Boot"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "`application.properties` règle `server.port=8081`. En production, on veut le port 9000 sans reconstruire le jar. Que faire ?"
    answers:
      - "Lancer java -jar contacts.jar --server.port=9000"
      - "Ajouter server.port=9000 dans application.yaml"
      - "Changer le port dans la classe main"
    correct: 1
    explanation: "Un argument de la ligne de commande passe devant les fichiers du jar. Un application.yaml au même endroit perdrait contre application.properties, et il faudrait reconstruire."
  - prompt: "Le profil `dev` est actif. `application.properties` dit `Bonjour`, `application-dev.properties` dit `Bonjour (dev)`, et la variable `CONTACTS_GREETING` vaut `Salut`. Quelle valeur l'application lit-elle ?"
    answers:
      - "Bonjour"
      - "Bonjour (dev)"
      - "Salut"
    correct: 3
    explanation: "Les variables d'environnement passent devant tous les fichiers de configuration, ceux des profils compris."
  - prompt: "Quelle annotation lie toutes les clés `contacts.*` à un objet typé ?"
    answers:
      - "@Value(\"${contacts}\")"
      - "@ConfigurationProperties(prefix = \"contacts\")"
      - "@Profile(\"contacts\")"
    correct: 2
    explanation: "@ConfigurationProperties lie un préfixe à une classe ou un record ; @Value injecte une seule valeur ; @Profile active un bean selon le profil."
```

## Récap

- Les réglages s'écrivent dans **`application.properties`** (`clé=valeur`) ou **`application.yaml`** (niveaux d'indentation) ; un projet choisit un format, `.properties` gagne si les deux sont là.
- Un **profil** actif (`spring.profiles.active=dev`) ajoute `application-dev.properties`, qui passe devant le fichier commun.
- Une même clé peut venir de plusieurs **sources** : les fichiers du jar, puis les **variables d'environnement** (`CONTACTS_GREETING`), puis les **arguments** (`--contacts.greeting=…`), du plus faible au plus fort.
- **`@Value`** injecte une valeur ; **`@ConfigurationProperties`** lie un préfixe à un objet typé, déclaré par `@ConfigurationPropertiesScan`.

La suite se pratique dans le lab [Spring Boot : première API avec une base](https://byte-layers.com/fr/labs/spring-contacts-api-lab).

```ack
J'ai compris
```
