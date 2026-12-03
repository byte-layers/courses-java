---
title: "Le conteneur Spring : qui crée vos objets ?"
description: "Le conteneur IoC de Spring lit une configuration, crée les beans et leur injecte leurs dépendances, à la place des new écrits à la main."
tags:
  - bit
  - java
  - spring
  - ioc
difficulty: beginner
duration: 12
requires: "0.10.0"
contract:
  goal: "Expliquer ce que fait le conteneur IoC de Spring : lire une configuration (XML, Java, annotations), créer les beans et leur injecter leurs dépendances à la place des new écrits à la main."
  level: beginner
  profile: professional
  knows: ["Java objet : interfaces, constructeurs", "les couches d'une application (repository, service)"]
  subject: ["inversion de contrôle", "injection de dépendances", "bean", "conteneur, ApplicationContext", "métadonnées de configuration", "@Component, @Service, @Repository, @Autowired"]
  delivery: platform
  validated_by: boris
  validated_on: 2026-12-03
---

Prenons une application de contacts écrite en Java sans framework, avec JPA seul : sa console, `AppConsole`, écrit elle-même `new ContactService(new ContactRepositoryJpa(em))`. Spring prend ce travail : vous **décrivez** les objets de l'application et ce dont chacun a besoin, et son **conteneur** les crée et les relie. Vous verrez ce que fait ce conteneur, les trois façons de lui décrire vos objets, et ce qui se passe quand il en manque un.

**Prérequis** : Java objet (interfaces, constructeurs) et les couches d'une application, repository et service. Les exemples viennent d'une application Spring Boot 4.2 (Spring Framework 7.1) sur Java 25.

# Le conteneur IoC de Spring

## Sans framework, votre code fait tous les `new`

Dans `AppConsole`, l'ordre de création est écrit à la main : l'`EntityManager` d'abord, puis le repository qui en a besoin, puis le service qui a besoin du repository. Le code qui **assemble** l'application est mélangé au code qui la **lance**.

```scene
lesson: assets/ioc-2d.scene.json
step: byhand
```

Tant qu'il y a trois classes, c'est lisible. Avec trente, chaque nouvelle dépendance oblige à retoucher cet assemblage, et un test qui veut un faux repository doit refaire le câblage lui-même.

## Le conteneur crée les objets et les relie

Spring renverse les rôles, d'où le nom d'**inversion de contrôle** (IoC) : vous écrivez une **description**, les **métadonnées de configuration**, et le **conteneur** (un `ApplicationContext`) crée les objets dans le bon ordre. Quand un objet demande une dépendance dans son constructeur, le conteneur lui passe celle qu'il a créée : c'est l'**injection de dépendances**.

```scene
lesson: assets/ioc-2d.scene.json
step: container
```

Les objets que le conteneur gère s'appellent des **beans**. Par défaut, chaque bean existe en **un seul exemplaire** (portée *singleton*) : dans l'application d'exemple, `ctx.getBean(ContactService.class)` appelé deux fois rend le même objet (`==` vaut `true`).

## Trois façons de décrire les beans : XML, Java, annotations

Le conteneur ne dépend pas de la façon dont la description est écrite. Trois écritures existent, et donnent les mêmes beans.

Pour garder les exemples courts, `ContactRepository` y est une classe simple, sans `EntityManager` : la version à la main, elle, créait un `ContactRepositoryJpa(em)`.

```scene
lesson: assets/ioc-2d.scene.json
step: metadata
```

Le **XML** est l'écriture historique des premières versions de Spring, toujours acceptée :

```xml
<bean id="contactRepository" class="fr.example.contacts.ContactRepository"/>
<bean id="contactService" class="fr.example.contacts.ContactService">
  <constructor-arg ref="contactRepository"/>
</bean>
```

Une **classe Java** marquée `@Configuration` décrit chaque bean par une méthode `@Bean` ; le paramètre de la méthode est la dépendance que Spring passe :

```java
@Configuration
public class AppConfig {
    @Bean
    public ContactRepository contactRepository() { return new ContactRepository(); }

    @Bean
    public ContactService contactService(ContactRepository contactRepository) {
        return new ContactService(contactRepository);
    }
}
```

Les **annotations** sur vos propres classes sont l'écriture la plus courante aujourd'hui : la section suivante.

## Les annotations : `@Service`, `@Repository` et le constructeur

Une classe marquée `@Component`, ou l'une de ses variantes qui disent la couche (`@Repository`, `@Service`, `@Controller`), devient un bean : Spring la trouve en **parcourant vos paquets** (le *component scan*). Si elle a **un seul constructeur**, Spring s'en sert pour lui passer ses dépendances, sans autre annotation. `@Autowired` sert quand il y a plusieurs constructeurs, ou pour injecter dans un attribut, une pratique qu'on évite : la dépendance ne se voit plus dans le constructeur, l'attribut ne peut pas être `final`, et un test sans Spring doit le remplir par réflexion.

À vous : faites de `ContactService` un bean de la couche service, qui garde le repository dans un attribut et le reçoit par son constructeur.

```fill
file: assets/contact-service.fill.java
solution: assets/contact-service.java
blanks:
  - answers: ["Service"]
    case: exact
    hint: "L'annotation de la couche service, parmi celles du paquet org.springframework.stereotype importé en haut du fichier."
  - answers: ["ContactRepository"]
    case: exact
    hint: "Le type de la dépendance : la classe du repository de contacts, celle qui a findAll()."
  - answers: ["ContactRepository"]
    case: exact
    hint: "Le même type que l'attribut repo : c'est ce type que Spring cherche parmi ses beans."
```

## Quand un bean manque, l'application refuse de démarrer

Le conteneur crée les beans **au démarrage**. Une dépendance qu'il ne sait pas fournir arrête tout de suite l'application, avec un message qui dit quoi chercher.

```scene
lesson: assets/ioc-2d.scene.json
step: missing
```

Voici le message réel, après avoir retiré `@Repository` de `ContactRepository` :

```text
APPLICATION FAILED TO START

Description:

Parameter 0 of constructor in fr.example.contacts.ContactService required a bean of type 'fr.example.contacts.ContactRepository' that could not be found.

Action:

Consider defining a bean of type 'fr.example.contacts.ContactRepository' in your configuration.
```

Mieux vaut cet échec immédiat qu'une `NullPointerException` au premier appel, chez un utilisateur.

> 📖 [Le conteneur et ses métadonnées](https://docs.spring.io/spring-framework/reference/core/beans/basics.html#beans-factory-metadata) · [L'injection par constructeur](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html#beans-constructor-injection) · [Le component scan](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html#beans-scanning-autodetection) · [La portée singleton](https://docs.spring.io/spring-framework/reference/core/beans/factory-scopes.html#beans-factory-scopes-singleton)

## Trois questions pour vérifier ce que vous avez retenu

```quiz
title: "Le conteneur Spring"
tracksProgress: false
showNotice: false
place: stage
questions:
  - prompt: "Avec Spring, qui exécute `new ContactService(...)` ?"
    answers:
      - "Le main de l'application, comme dans une application sans framework"
      - "Le conteneur, à partir de la description des beans"
      - "Le service lui-même, dans un bloc static"
    correct: 2
    explanation: "C'est l'inversion de contrôle : votre code décrit les beans, le conteneur les crée et leur passe leurs dépendances."
  - prompt: "`ContactService` porte `@Service` et a un seul constructeur, qui prend un `ContactRepository`. Que faut-il ajouter pour que Spring lui passe le repository ?"
    answers:
      - "Rien, si un bean ContactRepository existe"
      - "@Autowired sur l'attribut repo"
      - "Un fichier beans.xml"
    correct: 1
    explanation: "Avec un seul constructeur, Spring s'en sert pour l'injection, sans annotation. Il faut seulement qu'un bean du type demandé existe."
  - prompt: "L'application refuse de démarrer : « required a bean of type 'ContactRepository' that could not be found ». Que vérifier d'abord ?"
    answers:
      - "Que la base de données est lancée"
      - "Que ContactRepository est décrit comme bean, par exemple avec @Repository"
      - "Que ContactService a un constructeur sans paramètre"
    correct: 2
    explanation: "Le conteneur ne trouve aucun bean de ce type : la classe n'est décrite nulle part. Une annotation de la famille @Component, un @Bean ou une balise <bean> la décrit."
```

## Récap

- Le **conteneur** Spring (`ApplicationContext`) crée les objets et leur passe leurs dépendances : c'est l'**inversion de contrôle**, avec l'**injection de dépendances**.
- Les objets qu'il gère sont des **beans**, en **un seul exemplaire** par défaut.
- La description, les **métadonnées**, s'écrit en **XML**, en **classe Java** (`@Configuration`, `@Bean`) ou par **annotations** (`@Component`, `@Repository`, `@Service`, `@Controller`) trouvées par le **component scan**.
- Avec un seul constructeur, Spring l'utilise pour l'injection, sans `@Autowired`.
- Une dépendance introuvable arrête l'application **au démarrage**, avec un message qui nomme le type manquant.

Ce que Spring Boot ajoute à ce conteneur : [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role).

```ack
J'ai compris
```
