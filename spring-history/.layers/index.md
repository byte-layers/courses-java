---
title: "D'où vient Spring"
description: "De J2EE à Spring Boot : ce que J2EE et les EJB 2 rendaient lourd, ce que Spring 1.0 a simplifié avec des objets Java ordinaires et un conteneur léger, ce que Java EE 5 et 6 ont repris avec les annotations et CDI, pourquoi Spring Boot (2014) a relancé Spring, et ce qui a suivi jusqu'à Spring Boot 4."
tags:
  - bit
  - java
  - spring
  - history
difficulty: beginner
duration: 12
requires: "0.10.0"
contract:
  goal: "Situer Spring dans l'histoire de Java côté serveur : ce que J2EE rendait lourd, ce que Spring a simplifié, ce que Java EE a repris avec les annotations, et pourquoi Spring Boot a relancé Spring."
  level: beginner
  profile: professional
  knows: ["Java", "ce qu'est une application serveur"]
  subject: ["J2EE, EJB", "POJO", "Spring Framework", "Java EE 5 et 6, annotations, CDI", "Spring Boot", "Jakarta EE"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Spring est né contre une plateforme jugée trop lourde, J2EE, puis cette plateforme s'est simplifiée à son tour, et Spring Boot a changé la façon de démarrer un projet Spring. Ce bit suit cette histoire dans l'ordre, sans entrer dans la syntaxe : ce que chaque étape rendait difficile, et ce que la suivante a retiré. Les annotations citées s'apprennent dans [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container).

**Prérequis** : Java, et savoir ce qu'est une application serveur (une application qui répond à des requêtes, en général HTTP).

# De J2EE à Spring Boot

## J2EE et les EJB 2 : beaucoup de code autour du métier

**J2EE** (1999) est la plateforme Java des applications d'entreprise. Le code métier y vit dans des **EJB** (Enterprise JavaBeans), hébergés par un **serveur d'applications** qui fournit transactions, sécurité et accès distant. Avec EJB 2, une classe métier ne suffit pas : il faut deux interfaces imposées, un descripteur XML, et une recherche **JNDI** pour trouver le bean depuis le code qui l'appelle.

```scene
lesson: assets/history.scene.json
step: j2ee
```

Le prix se paie surtout au quotidien : un EJB ne se teste pas sans son serveur, et chaque essai passe par un déploiement.

## Spring 1.0 : des objets Java ordinaires et un conteneur léger

En 2002, Rod Johnson publie *Expert One-on-One J2EE Design and Development*, avec le code d'un framework qui devient **Spring**. Le projet est ouvert en 2003 ; **Spring 1.0** sort le 24 mars 2004. Son idée : écrire le métier en **POJO** (Plain Old Java Object, une classe Java ordinaire), et laisser un **conteneur** léger créer ces objets et leur passer leurs dépendances, d'après un fichier XML. Les transactions se déclarent sans EJB, et l'application tourne dans un simple Tomcat.

```scene
lesson: assets/history.scene.json
step: spring1
```

Un `ContactService` se teste maintenant avec un `new` et un faux DAO, sans serveur. Le mécanisme du conteneur est le sujet du bit [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container).

## Java EE et Spring passent aux annotations

Le standard se simplifie. **Java EE 5** (2006) passe aux **annotations** : avec EJB 3, l'interface home disparaît, le descripteur XML devient facultatif, le bean est un POJO (une interface métier reste exigée jusqu'à EJB 3.1, dans Java EE 6), et la persistance devient **JPA**. **Java EE 6** (fin 2009) standardise l'injection de dépendances avec **CDI** (Contexts and Dependency Injection). Spring suit le même chemin : **Spring 2.5** (2007) lit `@Component` et `@Autowired`, **Spring 3.0** (2009) peut aussi se configurer par des classes Java (`@Configuration`).

```scene
lesson: assets/history.scene.json
step: annotations
```

L'écart de lourdeur qui avait fait naître Spring se réduit : le standard redevient un choix sérieux face à lui. Une application Spring, elle, reste à **assembler** à la main : choisir les bibliothèques et leurs versions compatibles, installer un serveur, écrire la configuration de chaque brique.

## Spring Boot (2014) : l'assemblage tout fait

En octobre 2012, un utilisateur demande dans le suivi de Spring (ticket SPR-9888) de pouvoir lancer une application web depuis un simple `main()`, sans conteneur de servlets à installer. **Spring Boot 1.0** sort le 1er avril 2014. Il ne remplace pas Spring, il l'assemble : des **starters** (une dépendance qui amène un groupe de bibliothèques aux versions compatibles), l'**auto-configuration** (des réglages par défaut selon ce qui est présent), et un **serveur web embarqué** dans le jar.

```scene
lesson: assets/history.scene.json
step: boot
```

Rob Winch, de l'équipe Spring, le montrait avec une application qui tient dans un tweet, lancée par la ligne de commande de Spring Boot (`spring run app.groovy`) :

```groovy
@RestController
class HelloController {

  @RequestMapping("/")
  def hello() {
    [message: "Hello"]
  }
}
```

Pas de `web.xml`, pas de serveur à installer : `GET /` renvoie `{"message":"Hello"}`. En échange, Boot décide beaucoup sans le dire : ses réglages par défaut sont implicites, et il faut savoir les lire pour comprendre ce que fait l'application. Ce que Boot fait exactement à votre place est le sujet du bit [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role).

## Depuis : le réactif, Jakarta EE, les images natives

Spring et Spring Boot suivent ensuite les évolutions de Java et de Java EE. **Spring Framework 5** (septembre 2017) ajoute **WebFlux**, un web réactif et non bloquant, à côté de Spring MVC. Java EE passe à la fondation Eclipse et devient **Jakarta EE** ; ses paquets passent de `javax.*` à `jakarta.*`. **Spring Boot 3** (novembre 2022) exige Java 17, adopte `jakarta.*` et sait produire une **image native** avec GraalVM : un exécutable compilé à l'avance, qui démarre sans JVM (voir [Java côté serveur aujourd'hui : à côté de Spring](https://byte-layers.com/fr/bits/java-frameworks-today)). **Spring Boot 4** sort en novembre 2025, sur Spring Framework 7.

```scene
lesson: assets/history.scene.json
step: today
```

Spring et Jakarta EE ne sont pas pour autant deux blocs opposés : la documentation de Spring rappelle qu'il n'adopte pas la plateforme Jakarta EE en entier, mais s'appuie sur certaines de ses spécifications (Servlet, JPA, Bean Validation…). La version courante au moment d'écrire ce bit est **Spring Boot 4.2**, sortie en novembre 2026.

> 📖 [Histoire de Spring, dans sa documentation](https://docs.spring.io/spring-framework/reference/overview.html#overview-history) · [Spring 1.0 Final](https://spring.io/blog/2004/03/24/spring-framework-1-0-final-released) · [Les annotations de Spring 2.5](https://spring.io/blog/2008/01/28/spring-2-5-s-comprehensive-annotation-support) · [Le ticket SPR-9888](https://github.com/spring-projects/spring-framework/issues/14521) · [Spring Boot 1.0 GA](https://spring.io/blog/2014/04/01/spring-boot-1-0-ga-released) · [L'application dans un tweet](https://github.com/rwinch/spring-boot-hello/tree/master/tweet) · [Spring 5 et WebFlux](https://spring.io/blog/2017/09/28/spring-framework-5-0-goes-ga) · [Spring Boot 3.0](https://spring.io/blog/2022/11/24/spring-boot-3-0-goes-ga) · [Spring Boot 4.0](https://spring.io/blog/2025/11/20/spring-boot-4-0-0-available-now) · [Spring Boot 4.2](https://spring.io/blog/2026/11/19/spring-boot-4-2-0-available-now)

## Quatre questions sur l'histoire de Spring

```quiz
title: "D'où vient Spring"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Avec EJB 2, qu'est-ce qui rendait un bean métier difficile à tester ?"
    answers:
      - "Il fallait l'écrire en XML"
      - "Il dépendait du serveur d'applications : chaque essai passait par un déploiement"
      - "Il ne pouvait pas contenir de code métier"
    correct: 2
    explanation: "Le bean, ses interfaces et son descripteur ne vivent que dans le serveur d'applications. Spring a rendu le métier testable avec de simples POJO."
  - prompt: "Que propose Spring 1.0 (2004) à la place des EJB ?"
    answers:
      - "Des classes Java ordinaires, créées et reliées par un conteneur léger"
      - "Un nouveau serveur d'applications plus rapide"
      - "Un langage de configuration qui remplace Java"
    correct: 1
    explanation: "Le conteneur Spring crée les objets et leur passe leurs dépendances, d'après une configuration (XML à l'époque). Un simple Tomcat suffit."
  - prompt: "Qu'apporte Java EE 6, fin 2009 ?"
    answers:
      - "Le retour des descripteurs XML obligatoires"
      - "CDI, l'injection de dépendances standardisée"
      - "Spring Boot"
    correct: 2
    explanation: "Java EE 5 avait introduit les annotations et JPA ; Java EE 6 ajoute CDI. Le standard rattrape alors une bonne part de la simplicité de Spring."
  - prompt: "Que fait Spring Boot par rapport à Spring Framework ?"
    answers:
      - "Il remplace le conteneur Spring par un autre"
      - "Il assemble Spring à votre place : starters, auto-configuration, serveur embarqué"
      - "Il supprime les annotations"
    correct: 2
    explanation: "Boot repose sur Spring Framework. Il choisit les dépendances compatibles, règle par défaut ce qui est présent et embarque le serveur web dans le jar."
```

## Récap

- **J2EE** et les **EJB 2** : du code imposé (interfaces, descripteur XML, JNDI) et un serveur d'applications, même pour tester.
- **Spring 1.0** (2004) : des **POJO** et un **conteneur** léger qui les crée et les relie ; un simple Tomcat suffit.
- **Java EE 5** (2006, annotations, JPA) puis **Java EE 6** (2009, **CDI**) se simplifient ; Spring passe aussi aux annotations (2.5), puis accepte la configuration en Java (3.0).
- **Spring Boot** (2014) **assemble** Spring : starters, auto-configuration, serveur embarqué, `java -jar`.
- Depuis : WebFlux (2017), Jakarta EE et `jakarta.*`, Spring Boot 3 (2022, images natives), Spring Boot 4 (2025), 4.2 (2026).

Pour aller plus loin : [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container), puis, pour voir ce qui existe à côté de Spring aujourd'hui, [Java côté serveur aujourd'hui : à côté de Spring](https://byte-layers.com/fr/bits/java-frameworks-today).

```ack
J'ai compris
```
