---
title: "Java côté serveur aujourd'hui : à côté de Spring"
description: "Ce qui a fait naître d'autres frameworks à côté de Spring Boot (le coût du démarrage, les conteneurs), et ce qui les sépare : Jakarta EE et MicroProfile, des standards à plusieurs implémentations ; Micronaut, qui prépare l'application à la compilation, et Helidon, qui allège ; Quarkus, les standards préparés au build ; l'image native GraalVM, que Spring Boot 3 produit aussi."
tags:
  - bit
  - java
  - spring
  - quarkus
  - micronaut
difficulty: beginner
duration: 12
requires: "0.10.0"
contract:
  goal: "Situer Quarkus, Micronaut, Helidon, Jakarta EE et Spring en natif à côté de Spring Boot, et savoir sur quels critères ils diffèrent : démarrage, mémoire, compilation native, standard ou framework."
  level: beginner
  profile: professional
  knows: ["ce qu'est Spring Boot (bit spring-boot-role)", "JVM"]
  subject: ["Quarkus", "Micronaut", "Helidon", "Jakarta EE, MicroProfile", "GraalVM, image native, AOT"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Spring Boot est très répandu côté serveur, mais ce n'est pas le seul framework Java. Depuis le milieu des années 2010, d'autres sont apparus, souvent pour une même raison : une application déployée en conteneurs démarre et s'arrête souvent, et le temps de démarrage et la mémoire y coûtent davantage. Ce bit les range par ce qui les distingue, sans comparer leurs performances chiffrées : elles dépendent trop de l'application et des versions.

**Prérequis** : savoir ce que Spring Boot fait à votre place, le sujet du bit [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role).

# Les frameworks Java à côté de Spring Boot

## Au démarrage, un framework classique découvre l'application

Spring Boot, comme Java EE avant lui, travaille surtout **au démarrage** : il parcourt les classes de l'application, lit leurs annotations par **réflexion** (l'API Java qui inspecte une classe pendant l'exécution), calcule quelles dépendances donner à quel objet, et génère des **proxies** (des objets intermédiaires pour les transactions ou les repositories). Ce travail se refait à chaque lancement, sur chaque instance.

```scene
lesson: assets/today.scene.json
step: startup
```

Sur un serveur qui tourne des semaines, quelques secondes de démarrage ne pèsent rien. Dans un cluster qui ajoute des instances à la demande, ou une fonction qui démarre à chaque appel, elles comptent.

## Jakarta EE et MicroProfile : des spécifications, plusieurs implémentations

Jusqu'ici, le critère était le moment où le framework travaille. Le deuxième critère est ailleurs : écrit-on pour un **standard**, que plusieurs produits mettent en œuvre, ou pour un **framework** ?

**Jakarta EE** est la suite de Java EE, confié par Oracle à la fondation Eclipse en 2017 ; depuis Jakarta EE 9 (fin 2020), ses paquets s'appellent `jakarta.*`. Ce n'est pas un produit, mais un ensemble de **spécifications** : CDI, Persistence (JPA), RESTful Web Services… **MicroProfile** (2016) y ajoute des API pour les microservices : configuration, état de santé, télémétrie.

```scene
lesson: assets/today.scene.json
step: standards
```

Des **implémentations** concurrentes les mettent en œuvre (Open Liberty, WildFly, Payara, Helidon MP…). Le code écrit pour l'API standard passe de l'une à l'autre. Spring, lui, est un framework : il utilise certaines de ces spécifications (JPA, Servlet, Bean Validation), sans suivre la plateforme en entier.

## Micronaut prépare à la compilation, Helidon allège

**Micronaut** (1.0 en octobre 2018) garde un style proche de Spring (contrôleurs, injection par annotations), mais déplace le travail : ses processeurs d'annotations lisent le code **pendant la compilation** et y préparent l'injection et les proxies. Sa documentation le résume : pas de réflexion ni de proxies générés à l'exécution, sauf en dernier recours. **Helidon** (Oracle, 2018) vise aussi des services légers, mais par un autre chemin, avec deux styles. **Helidon SE** (appelé Helidon Core depuis la version 27) est une API Java explicite : le code construit lui-même le serveur et déclare ses routes, le framework a peu à découvrir. **Helidon MP** propose MicroProfile et les API de Jakarta EE, avec annotations et injection de dépendances, sur ce même socle léger.

```scene
lesson: assets/today.scene.json
step: buildtime
```

Chez Micronaut, le démarrage n'a plus qu'à créer les objets. En échange, ce qui est décidé à la compilation l'est pour de bon : moins de magie à l'exécution, et des erreurs de câblage signalées plus tôt.

## Quarkus : les standards, préparés à la compilation

**Quarkus** (Red Hat, présenté en mars 2019, 1.0 en novembre 2019) part de la même idée, qu'il formule ainsi : faire au build ce que les frameworks traditionnels font à l'exécution (lire la configuration, scanner le classpath…). On y écrit avec les **API standard** : CDI pour l'injection (par son implémentation, ArC), les services REST de Jakarta EE, MicroProfile. Une extension accepte aussi une partie des annotations de Spring (`@Autowired`, `@Service`), pour faciliter une migration.

```scene
lesson: assets/today.scene.json
step: quarkus
```

Quarkus a été pensé dès le départ pour l'image native, sujet de la section suivante : ses extensions préparent au build ce que la compilation native demande.

## L'image native : un exécutable, au prix d'un monde fermé

**GraalVM** fournit `native-image`, qui analyse l'application depuis son `main` et en fait un **exécutable** pour une plateforme (Linux x86, macOS arm…), sans JVM à installer. La documentation de Spring Boot l'annonce avec moins de mémoire et un démarrage beaucoup plus rapide. En échange, le **monde est fermé** : la réflexion et les proxies se déclarent, le classpath est figé, le build est plus long.

```scene
lesson: assets/today.scene.json
step: native
```

Spring y est venu aussi : le projet expérimental **Spring Native** (bêta en mars 2021) est devenu le **traitement AOT** de Spring Boot 3 (novembre 2022). **AOT** veut dire *ahead-of-time* : préparer l'application avant l'exécution, au build, comme le font Micronaut et Quarkus. Une application Spring Boot reste une application JVM par défaut, et peut devenir une image native, avec les limites du monde fermé (des profils et des beans conditionnels moins libres).

Pour situer chacun, d'après ce qui les distingue :

| | Nature | Travail du framework | Image native |
|---|---|---|---|
| Spring Boot | framework | surtout au démarrage | oui, par l'AOT (depuis Spring Boot 3) |
| Jakarta EE, MicroProfile | spécifications | selon l'implémentation | selon l'implémentation |
| Micronaut | framework | à la compilation | oui |
| Helidon | framework (SE) ou MicroProfile (MP) | selon le style | oui |
| Quarkus | framework sur les API standard | au build | oui, dès sa conception |

> 📖 [Jakarta EE](https://jakarta.ee/about/jakarta-ee/) · [MicroProfile](https://microprofile.io/) · [Micronaut, l'inversion de contrôle](https://docs.micronaut.io/5.2.x/core/#core-ioc) · [Micronaut 1.0](https://micronaut.io/2018/10/23/micronaut-1-0-ga-released/) · [Helidon SE](https://helidon.io/docs/v4/se/introduction) · [Helidon MP](https://helidon.io/docs/v4/mp/introduction) · [Helidon Core, ex-SE](https://helidon.io/docs/core/v27/introduction) · [Quarkus, container first](https://quarkus.io/container-first/) · [Quarkus et les annotations de Spring](https://quarkus.io/guides/spring-di) · [GraalVM Native Image](https://www.graalvm.org/latest/reference-manual/native-image/) · [Spring Boot et les images natives](https://docs.spring.io/spring-boot/reference/packaging/native-image/introducing-graalvm-native-images.html#packaging.native-image.introducing-graalvm-native-images.key-differences-with-jvm-deployments)

## Quatre questions sur les frameworks d'aujourd'hui

```quiz
title: "Java côté serveur aujourd'hui"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Pourquoi le temps de démarrage compte-t-il plus en conteneurs ?"
    answers:
      - "Parce que les conteneurs interdisent la réflexion"
      - "Parce que des instances démarrent et s'arrêtent souvent : le travail du démarrage se refait à chaque fois"
      - "Parce qu'un conteneur n'a pas de JVM"
    correct: 2
    explanation: "Un framework classique découvre l'application à chaque lancement. Quand on ajoute des instances à la demande, ce coût se paie souvent."
  - prompt: "Qu'est-ce que Jakarta EE ?"
    answers:
      - "Un serveur d'applications d'Oracle"
      - "Un ensemble de spécifications, mises en œuvre par plusieurs implémentations"
      - "Le nouveau nom de Spring"
    correct: 2
    explanation: "Jakarta EE est la suite de Java EE à la fondation Eclipse. Open Liberty, WildFly ou Payara en sont des implémentations."
  - prompt: "Qu'ont en commun Micronaut et Quarkus ?"
    answers:
      - "Ils déplacent vers la compilation ou le build le travail qu'un framework classique fait au démarrage"
      - "Ils refusent toute annotation"
      - "Ils ne fonctionnent qu'en image native"
    correct: 1
    explanation: "Les deux préparent l'injection et les proxies avant l'exécution. Ils tournent aussi sur une JVM classique."
  - prompt: "Que coûte une image native GraalVM, en échange d'un démarrage plus rapide ?"
    answers:
      - "Rien : c'est le même jar, en plus rapide"
      - "Un monde fermé : réflexion à déclarer, classpath figé, build plus long"
      - "L'abandon de Spring"
    correct: 2
    explanation: "native-image analyse tout depuis le main. Spring Boot 3 produit aussi des images natives par son traitement AOT, avec ces mêmes limites."
```

## Récap

- Un framework classique (Spring Boot, Java EE) fait son travail **au démarrage** : scan, réflexion, injection, proxies ; en conteneurs, ce coût se paie souvent.
- **Jakarta EE** et **MicroProfile** sont des **spécifications** à plusieurs implémentations ; Spring en utilise certaines, sans suivre la plateforme.
- **Micronaut** et **Helidon** (2018) visent des services légers : Micronaut prépare l'injection **à la compilation** ; Helidon SE se programme par des API explicites, Helidon MP par MicroProfile.
- **Quarkus** (2019) fait **au build** le travail du démarrage, avec les API standard, et accepte une partie des annotations de Spring.
- **GraalVM** produit une **image native** : démarrage rapide, moins de mémoire, mais un **monde fermé** ; Spring Boot 3 y arrive par l'**AOT**.

La suite, pour revenir à Spring Boot : [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration).

```ack
J'ai compris
```
