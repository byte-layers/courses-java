---
title: "01 - Générer le projet avec Spring Initializr, et le lancer"
description: "Vérifier le JDK, générer le projet sur start.spring.io (ou dans l'IDE, ou en une commande curl) avec six dépendances, faire le tour de ce qui est généré : pom parent, starters, lanceur mvnw. Puis choisir le port 8481 et lancer l'application : lire son journal de démarrage."
---

Un projet Spring Boot ne s'écrit pas à partir d'un `pom.xml` vide : on le **génère** avec **Spring Initializr**, un service de Spring qui assemble un projet prêt à compiler à partir de quelques choix. La première section est un **support** ; 01.2 et 01.4 sont des **objectifs**, et 01.3 une visite du projet généré.

## 01.1 - Vérifier le JDK

Le projet sera compilé en Java 25. Affichez la version de votre JDK :

```exec
java -version
```

La première ligne doit commencer par `java version "25` ou `openjdk version "25` (par exemple `java version "25.0.2" 2026-01-20 LTS`). Une version plus ancienne refusera de compiler le projet : installez un JDK 25, par exemple depuis [Adoptium](https://adoptium.net/temurin/releases/?version=25), puis rouvrez le terminal.

## 01.2 - Générer le projet

<!-- goal: create -->

Spring Initializr se présente sous trois formes, qui produisent le même projet :

| Forme | Où |
|---|---|
| le site | [start.spring.io](https://start.spring.io) : un formulaire, puis le bouton **Generate**, qui télécharge un `.zip` |
| l'IDE | IntelliJ IDEA (**New Project** puis **Spring Boot**) ou VS Code avec l'extension *Spring Initializr Java Support* : le même formulaire, qui ouvre le projet tout de suite |
| la ligne de commande | `curl` sur l'API du site, avec les mêmes choix en paramètres |

Remplissez le formulaire avec ces valeurs :

| Champ | Valeur | Ce que ça décide |
|---|---|---|
| Project | **Maven** | l'outil de build, et le lanceur `mvnw` livré avec le projet |
| Language | **Java** | |
| Spring Boot | **4.2.0** | la version de Boot, donc celles de toutes les dépendances qu'il gère |
| Group / Artifact | `com.example` / `contacts-api` | les coordonnées Maven |
| Package name | `com.example.contacts` | le paquet racine, où sera la classe `main` |
| Packaging | **Jar** | un seul fichier exécutable, serveur web compris |
| Java | **25** | |
| Dependencies | **Spring Web**, **Spring Data JPA**, **H2 Database**, **Flyway Migration**, **Lombok**, **Validation** | les *starters* ajoutés au `pom.xml` |

🚧 **À faire** : générez le projet `contacts-api` avec ces choix, depuis le site ou votre IDE, et placez-le dans `~/byte-layers/java/contacts-api` : le dossier qui contient `pom.xml` doit être `~/byte-layers/java/contacts-api` lui-même. Depuis le site, dézippez le fichier téléchargé dans `~/byte-layers/java/`.

📖 [Spring Initializr](https://start.spring.io) · [Developing Your First Spring Boot Application](https://docs.spring.io/spring-boot/tutorial/first-application/index.html)

```hint
La forme en ligne de commande fait la même chose que le bouton Generate : `curl https://start.spring.io/starter.zip` avec un paramètre `-d` par champ du formulaire (`type=maven-project`, `bootVersion=4.2.0`, `javaVersion=25`, `groupId`, `artifactId`, `packageName`, et `dependencies=web,data-jpa,h2,flyway,lombok,validation`), puis `unzip` dans `~/byte-layers/java/contacts-api`.
```

Le contrôle suivant regarde le dossier : le `pom.xml`, ses dépendances et sa version de Java, le lanceur `mvnw` et la classe `main`.

```verify
D=~/byte-layers/java/contacts-api
[ -f "$D/pom.xml" ] || { echo "Il n'y a pas de pom.xml dans $D : le dossier qui contient pom.xml doit être $D lui-même."; exit 1; }
for a in spring-boot-starter-webmvc spring-boot-starter-data-jpa spring-boot-starter-flyway spring-boot-starter-validation h2 lombok; do
  grep -q "<artifactId>$a</artifactId>" "$D/pom.xml" || { echo "Le pom.xml n'a pas la dépendance $a : vérifiez les six dépendances du formulaire."; exit 1; }
done
grep -q "<java.version>25</java.version>" "$D/pom.xml" || { echo "Le pom.xml ne vise pas Java 25 (<java.version>25</java.version>)."; exit 1; }
grep -A2 "<artifactId>spring-boot-starter-parent</artifactId>" "$D/pom.xml" | grep -q "<version>4\.2\." || { echo "Le parent n'est pas Spring Boot 4.2."; exit 1; }
[ -f "$D/mvnw" ] || { echo "Le lanceur mvnw manque."; exit 1; }
[ -f "$D/src/main/java/com/example/contacts/ContactsApiApplication.java" ] || { echo "La classe com.example.contacts.ContactsApiApplication manque : vérifiez Package name et Artifact."; exit 1; }
echo "Le projet contacts-api est généré : Spring Boot 4.2, Java 25, six dépendances."
```

````solution
La même chose que le formulaire, en une commande : elle télécharge le projet, puis le dézippe dans `~/byte-layers/java/contacts-api`.

```bash
mkdir -p ~/byte-layers/java && cd ~/byte-layers/java && curl -s https://start.spring.io/starter.zip -d type=maven-project -d language=java -d bootVersion=4.2.0 -d javaVersion=25 -d groupId=com.example -d artifactId=contacts-api -d name=contacts-api -d packageName=com.example.contacts -d dependencies=web,data-jpa,h2,flyway,lombok,validation -o contacts-api.zip && unzip -q contacts-api.zip -d contacts-api && rm contacts-api.zip
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `curl -s https://start.spring.io/starter.zip` | appelle l'API de Spring Initializr, sans barre de progression |
> | `-d champ=valeur` | un champ du formulaire : `-d` envoie les paramètres comme le bouton Generate |
> | `-o contacts-api.zip` | écrit la réponse, le projet zippé, dans ce fichier |
> | `unzip -q … -d contacts-api` | dézippe en silence dans le dossier `contacts-api` |
> | `&&` | ne passe à la commande suivante que si la précédente a réussi |
````

## 01.3 - Faire le tour du projet généré

Voici le projet que l'Initializr a produit, sans les fichiers de Git :

```text
contacts-api/
├── mvnw, mvnw.cmd, .mvn/          le lanceur Maven (Wrapper) : il télécharge la bonne version de Maven
├── pom.xml
└── src/
    ├── main/java/com/example/contacts/ContactsApiApplication.java    la classe main
    ├── main/resources/application.properties                         la configuration
    └── test/java/com/example/contacts/ContactsApiApplicationTests.java
```

Ouvrez `pom.xml`. Deux choses y remplacent le travail que vous faisiez dans le TP :

- le **parent** `spring-boot-starter-parent` en version `4.2.0` fixe la version de chaque bibliothèque : les dépendances du projet n'ont **pas** de `<version>`, Boot les choisit pour qu'elles marchent ensemble (dans ce projet, Hibernate 7.4.15, Flyway 12.11, H2 2.5) ;
- chaque **starter** apporte un ensemble cohérent de bibliothèques **et** l'auto-configuration qui va avec.

| Dépendance du `pom.xml` | Ce qu'elle apporte |
|---|---|
| `spring-boot-starter-webmvc` | Spring MVC, Jackson pour le JSON, un serveur Tomcat embarqué |
| `spring-boot-starter-data-jpa` | Hibernate, Spring Data JPA, le pool de connexions HikariCP |
| `spring-boot-starter-flyway` | Flyway, lancé au démarrage |
| `spring-boot-starter-validation` | Bean Validation (Hibernate Validator) : `@NotBlank`, `@Email`… |
| `spring-boot-h2console` | la console web de H2, ajoutée par l'Initializr avec H2 |
| `h2` (portée `runtime`) | la base H2 : en mémoire, rien à installer |
| `lombok` (`optional`) | Lombok, qui génère getters, setters et constructeurs à la compilation |

Les dépendances en `-test` servent aux tests ; ce lab ne les utilise pas. Le bit [Ce que Spring Boot ajoute à Spring](https://byte-layers.com/fr/bits/spring-boot-role) détaille starters et auto-configuration.

```acknowledge
J'ai fait le tour du projet généré
```

## 01.4 - Choisir le port, puis lancer l'application

<!-- goal: configure, run, observe -->

Par défaut, l'application écoute sur le port 8080, souvent déjà pris par un autre outil. Le lab utilise le **port 8481**.

🚧 **À écrire** : dans `src/main/resources/application.properties`, sous la ligne `spring.application.name=contacts-api` déjà présente, ajoutez la propriété `server.port` avec la valeur `8481`. Le format est `clé=valeur`, une propriété par ligne. La solution est à la fin de la section, après le contrôle.

📖 [Common Application Properties : `server.port`](https://docs.spring.io/spring-boot/appendix/application-properties/index.html#application-properties.server.server.port)

```hint
Une seule ligne à ajouter, sans espace autour du signe égal : `server.port=8481`.
```


Lancez l'application dans un terminal, et gardez-en un **second** pour les commandes des étapes suivantes : le bloc ci-dessous occupe son terminal tant que l'application tourne, **copiez-le** dans le premier. La première fois, `mvnw` télécharge Maven puis les dépendances : comptez une à deux minutes.

```bash
cd ~/byte-layers/java/contacts-api && ./mvnw spring-boot:run
```

`&&` enchaîne deux commandes : la seconde, `./mvnw spring-boot:run`, ne part que si la première, `cd`, a réussi. `spring-boot:run` compile le projet puis lance la classe `main`.

Le journal défile. Voici les lignes à lire, dans l'ordre où elles arrivent (les dates et identifiants sont raccourcis) :

```text
 :: Spring Boot ::                (v4.2.0)
... Starting ContactsApiApplication using Java 25.0.2 with PID 40649
... No active profile set, falling back to 1 default profile: "default"
... Finished Spring Data repository scanning in 3 ms. Found 0 JPA repository interfaces.
... Tomcat initialized with port 8481 (http)
... HikariPool-1 - Added connection conn0: url=jdbc:h2:mem:b1cbc2c7-9235-496e-bf49-6d778814817e user=SA
... Schema history table "PUBLIC"."flyway_schema_history" does not exist yet
... No migrations found. Are your locations set up correctly?
... HHH000001: Hibernate ORM core version 7.4.15.Final
... Started ContactsApiApplication in 1.764 seconds (process running for 1.955)
```

Personne n'a écrit de `persistence.xml` ni de `DataSource`, et pourtant chaque brique a démarré : c'est l'**auto-configuration**. H2 est dans le classpath, donc Boot crée une base en mémoire au nom tiré au hasard ; Flyway est là, donc il cherche des migrations (il n'en trouve pas encore) ; JPA est là, donc Hibernate démarre ; le starter web est là, donc Tomcat écoute sur le port de `server.port`.

Ouvrez [http://localhost:8481](http://localhost:8481) dans le navigateur : la page **Whitelabel Error Page** affiche `There was an unexpected error (type=Not Found, status=404)`. C'est normal, aucune route n'existe encore ; mais c'est bien Spring qui répond. Arrêtez l'application avec **Ctrl+C** dans son terminal.

> ⚠️ **Piège — `Port 8481 was already in use`.**
> - *Symptôme :* le journal finit par `APPLICATION FAILED TO START` et `Web server failed to start. Port 8481 was already in use.`
> - *Cause :* une autre application écoute déjà sur ce port, souvent une instance précédente du lab encore lancée.
> - *Correctif :* arrêtez-la (Ctrl+C dans son terminal), ou choisissez un autre port dans `server.port`.

Deux avertissements du journal sont sans conséquence ici : à la compilation, Lombok signale l'appel d'une méthode `sun.misc.Unsafe` dépréciée, et Flyway prévient que H2 2.5 est plus récente que la version avec laquelle il a été vérifié. Un troisième, `spring.jpa.open-in-view is enabled by default`, compte plus tard : l'étape 09 l'explique.

Le contrôle suivant construit l'application et la démarre sur un autre port, 8482, pour ne pas gêner la vôtre ; il vérifie qu'elle répond, puis l'arrête :

```verify
D=~/byte-layers/java/contacts-api
grep -qE "^[[:space:]]*server\.port[[:space:]]*[=:][[:space:]]*8481[[:space:]]*$" "$D/src/main/resources/application.properties" 2>/dev/null || { echo "application.properties n'a pas la ligne server.port=8481."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
grep -q "Started ContactsApiApplication" app.log || { echo "L'application ne démarre pas :"; grep -E "APPLICATION FAILED|Caused by" app.log | head -3; exit 1; }
[ "$CODE" = "404" ] || { echo "On attend un 404 sur / (aucune route encore), on a reçu $CODE."; exit 1; }
cd / && rm -rf "$T"
echo "L'application démarre et répond : 404 sur /, comme attendu tant qu'aucune route n'existe."
```

````solution
`application.properties` contient alors deux lignes, `spring.application.name=contacts-api` puis `server.port=8481`. La même chose, écrite par une commande :

```bash
echo "server.port=8481" >> ~/byte-layers/java/contacts-api/src/main/resources/application.properties
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `echo "server.port=8481"` | écrit la ligne |
> | `>> …/application.properties` | l'**ajoute** à la fin du fichier, sans effacer la ligne qui y est déjà |
````
