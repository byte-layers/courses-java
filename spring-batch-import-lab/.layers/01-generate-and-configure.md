---
title: "01 - Générer le projet, et donner une mémoire à Spring Batch"
description: "Vérifier le JDK, générer le projet sur Spring Initializr avec Spring Batch JDBC et H2, préparer un petit outil pour interroger la base, puis configurer une base H2 écrite dans un fichier : au démarrage, Spring Batch y crée ses six tables BATCH_*, son JobRepository."
---

Spring Batch garde la trace de chaque traitement dans des tables, le **JobRepository** : c'est ce qui lui permet de savoir qu'un import a déjà tourné, ou de le reprendre. Cette étape prépare le projet et cette mémoire. 01.1 et 01.3 sont des **supports** ; 01.2 et 01.4 sont des **objectifs**.

## 01.1 - Vérifier le JDK

Le projet sera compilé en Java 25. Affichez la version de votre JDK :

```exec
java -version
```

La première ligne doit commencer par `java version "25` ou `openjdk version "25` (par exemple `java version "25.0.2" 2026-01-20 LTS`). Une version plus ancienne refusera de compiler le projet : installez un JDK 25, par exemple depuis [Adoptium](https://adoptium.net/temurin/releases/?version=25), puis rouvrez le terminal.

## 01.2 - Générer le projet avec Spring Batch JDBC

<!-- goal: create -->

Sur [start.spring.io](https://start.spring.io), deux dépendances suffisent :

| Dépendance | Ce qu'elle apporte |
|---|---|
| **Spring Batch JDBC** (`batch-jdbc`) | Spring Batch, **et** un JobRepository rangé dans des tables SQL ; elle tire aussi le starter JDBC (`DataSource`, pool HikariCP, `JdbcTemplate`) |
| **H2 Database** (`h2`) | une base SQL en Java, rien à installer |

L'Initializr propose aussi **Spring Batch** tout court (`batch`). Avec celle-là seule, le JobRepository vit en mémoire et disparaît à l'arrêt de l'application : aucune table n'est créée, et un traitement interrompu ne peut pas reprendre. Ce lab a besoin de la version JDBC.

Remplissez le formulaire avec ces valeurs :

| Champ | Valeur |
|---|---|
| Project | **Maven** |
| Language | **Java** |
| Spring Boot | **4.2.0** |
| Group / Artifact | `com.example` / `contacts-batch` |
| Package name | `com.example.contacts` |
| Packaging | **Jar** |
| Java | **25** |
| Dependencies | **Spring Batch JDBC**, **H2 Database** |

🚧 **À faire** : générez le projet `contacts-batch` avec ces choix, depuis le site ou votre IDE, et placez-le dans `~/byte-layers/java/contacts-batch` : le dossier qui contient `pom.xml` doit être `~/byte-layers/java/contacts-batch` lui-même. Depuis le site, dézippez le fichier téléchargé dans `~/byte-layers/java/`.

📖 [Spring Initializr](https://start.spring.io) · [Spring Boot : Spring Batch](https://docs.spring.io/spring-boot/reference/io/spring-batch.html)

```hint
La forme en ligne de commande fait la même chose que le bouton Generate : `curl https://start.spring.io/starter.zip` avec un paramètre `-d` par champ du formulaire (`type=maven-project`, `bootVersion=4.2.0`, `javaVersion=25`, `groupId`, `artifactId`, `packageName`, et `dependencies=batch-jdbc,h2`), puis `unzip` dans `~/byte-layers/java/contacts-batch`.
```

Le contrôle suivant regarde le dossier : le `pom.xml`, ses dépendances, sa version de Java, le lanceur `mvnw` et la classe `main`.

```verify
D=~/byte-layers/java/contacts-batch
[ -f "$D/pom.xml" ] || { echo "Il n'y a pas de pom.xml dans $D : le dossier qui contient pom.xml doit être $D lui-même."; exit 1; }
grep -q "<artifactId>spring-boot-starter-batch-jdbc</artifactId>" "$D/pom.xml" || { echo "Le pom.xml n'a pas spring-boot-starter-batch-jdbc : choisissez Spring Batch JDBC, pas Spring Batch tout court."; exit 1; }
grep -q "<artifactId>h2</artifactId>" "$D/pom.xml" || { echo "Le pom.xml n'a pas la dépendance h2."; exit 1; }
grep -q "<java.version>25</java.version>" "$D/pom.xml" || { echo "Le pom.xml ne vise pas Java 25 (<java.version>25</java.version>)."; exit 1; }
grep -A2 "<artifactId>spring-boot-starter-parent</artifactId>" "$D/pom.xml" | grep -q "<version>4\.2\." || { echo "Le parent n'est pas Spring Boot 4.2."; exit 1; }
[ -f "$D/mvnw" ] || { echo "Le lanceur mvnw manque."; exit 1; }
[ -f "$D/src/main/java/com/example/contacts/ContactsBatchApplication.java" ] || { echo "La classe com.example.contacts.ContactsBatchApplication manque : vérifiez Package name et Artifact."; exit 1; }
echo "Le projet contacts-batch est généré : Spring Boot 4.2, Java 25, Spring Batch JDBC et H2."
```

````solution
La même chose que le formulaire, en une commande : elle télécharge le projet, puis le dézippe dans `~/byte-layers/java/contacts-batch`.

```bash
mkdir -p ~/byte-layers/java && cd ~/byte-layers/java && curl -s https://start.spring.io/starter.zip -d type=maven-project -d language=java -d bootVersion=4.2.0 -d javaVersion=25 -d groupId=com.example -d artifactId=contacts-batch -d name=contacts-batch -d packageName=com.example.contacts -d dependencies=batch-jdbc,h2 -o contacts-batch.zip && unzip -q contacts-batch.zip -d contacts-batch && rm contacts-batch.zip
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `curl -s https://start.spring.io/starter.zip` | appelle l'API de Spring Initializr, sans barre de progression |
> | `-d champ=valeur` | un champ du formulaire : `-d` envoie les paramètres comme le bouton Generate |
> | `-o contacts-batch.zip` | écrit la réponse, le projet zippé, dans ce fichier |
> | `unzip -q … -d contacts-batch` | dézippe en silence dans le dossier `contacts-batch` |
> | `&&` | ne passe à la commande suivante que si la précédente a réussi |
````

Dans le `pom.xml` généré, `spring-boot-starter-batch-jdbc` n'a pas de `<version>` : le parent `spring-boot-starter-parent` 4.2.0 choisit Spring Batch 6.1.0 et H2 2.5.252. L'Initializr ajoute aussi `spring-boot-h2console`, la console web de H2, qui ne sert pas ici : l'application n'a pas de serveur web.

## 01.3 - Préparer un outil pour interroger la base

L'application n'a pas d'interface : pour lire ses tables, vous passerez par **H2 Shell**, l'outil en ligne de commande livré dans le jar de H2. Cette section est un **support** : jouez ses commandes avec ▶.

D'abord, copiez le jar de H2 dans un dossier `tools` du projet. Maven l'a déjà dans ses dépendances ; le plugin `dependency` sait en faire une copie :

```exec
cd ~/byte-layers/java/contacts-batch && ./mvnw -q dependency:copy-dependencies -DincludeArtifactIds=h2 -DoutputDirectory=tools -Dmdep.stripVersion=true
```

| Option | Rôle |
|---|---|
| `dependency:copy-dependencies` | copie des dépendances du projet dans un dossier |
| `-DincludeArtifactIds=h2` | seulement celle dont l'artifact est `h2` |
| `-DoutputDirectory=tools` | dans le dossier `tools` du projet |
| `-Dmdep.stripVersion=true` | sans la version dans le nom : `h2.jar`, dans `tools` |

Ensuite, écrivez un petit script `sql` qui lance H2 Shell sur la base du lab avec la requête qu'on lui donne :

```exec
cd ~/byte-layers/java/contacts-batch && cat > sql <<'EOF'
#!/bin/sh
java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "$1"
EOF
chmod +x sql
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > sql <<'EOF'` … `EOF` | écrit dans le fichier `sql` tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` laissent `$1` tel quel dans le fichier |
> | `#!/bin/sh` | la première ligne du script : le shell qui l'exécute |
> | `java -cp tools/h2.jar org.h2.tools.Shell` | lance la classe `Shell` du jar de H2 |
> | `-url jdbc:h2:file:./data/contacts` | la base que l'application va utiliser : le fichier `contacts.mv.db` du dossier `data`, sous le dossier courant |
> | `-user sa -sql "$1"` | l'utilisateur, et la requête : le premier argument donné au script |
> | `chmod +x sql` | rend le script exécutable |

Vous l'appellerez depuis le dossier du projet, par exemple `./sql "SHOW TABLES"`. Une précaution : H2 n'ouvre un fichier qu'à un programme à la fois. Lancez `./sql` quand l'application est arrêtée, ce qui est toujours le cas ici une fois le traitement fini.

📖 [H2 : Command Line Tools, Shell](https://h2database.com/html/tutorial.html#shell_tool) · [maven-dependency-plugin : copy-dependencies](https://maven.apache.org/plugins/maven-dependency-plugin/copy-dependencies-mojo.html#includeArtifactIds)

```acknowledge
J'ai copié tools/h2.jar et écrit le script sql
```

## 01.4 - Une base H2 en fichier, et les tables `BATCH_*`

<!-- goal: configure, run, observe -->

Sans réglage, Spring Boot crée une base H2 **en mémoire**, perdue à chaque arrêt : le JobRepository oublierait tout entre deux lancements. Le lab écrit donc la base dans un **fichier**, `data/contacts.mv.db`. Trois réglages vont avec :

| Propriété | Valeur | Pourquoi |
|---|---|---|
| `spring.datasource.url` | `jdbc:h2:file:./data/contacts` | une base H2 écrite dans le dossier `data` du projet, qui survit à l'arrêt |
| `spring.datasource.username` | `sa` | pour une base en mémoire, Boot prend `sa` tout seul ; pour un fichier, il ne met aucun utilisateur, et `./sql` ne pourrait pas se connecter avec `sa` |
| `spring.batch.jdbc.initialize-schema` | `always` | Boot crée les tables de Spring Batch au démarrage seulement pour une base embarquée en mémoire ; avec `always`, il les crée aussi dans le fichier, et laisse en place celles qui existent déjà |

🚧 **À écrire** : supprimez `src/main/resources/application.properties`, et créez à sa place `src/main/resources/application.yaml` avec `spring.application.name` à `contacts-batch` et les trois propriétés du tableau.

📖 [Spring Boot : Configure a DataSource](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.datasource.configuration) · [Spring Boot : Initialize a Spring Batch Database](https://docs.spring.io/spring-boot/how-to/data-initialization.html#howto.data-initialization.batch)

```hint
Sous `spring:`, trois branches côte à côte : `application:` (avec `name`), `datasource:` (avec `url` et `username`), et `batch:`, puis `jdbc:`, puis `initialize-schema: always`. Deux espaces par niveau, jamais de tabulation.
```

Le contrôle suivant construit l'application dans un dossier temporaire, la démarre, puis cherche les tables de Spring Batch dans la base qu'elle a écrite :

```verify
D=~/byte-layers/java/contacts-batch
[ -f "$D/src/main/resources/application.properties" ] && { echo "application.properties existe encore : supprimez-le, il l'emporterait sur le YAML."; exit 1; }
[ -f "$D/src/main/resources/application.yaml" ] || [ -f "$D/src/main/resources/application.yml" ] || { echo "Il n'y a pas de application.yaml dans src/main/resources."; exit 1; }
[ -f "$D/tools/h2.jar" ] || { echo "tools/h2.jar manque : jouez les commandes de la section 01.3."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar > app.log 2>&1 || { echo "L'application ne démarre pas (le YAML est-il bien indenté ?) :"; grep -E "Caused by|Reason" app.log | head -3; exit 1; }
grep -q "url=jdbc:h2:file:./data/contacts user=SA" app.log || { echo "La connexion n'est pas jdbc:h2:file:./data/contacts avec l'utilisateur sa : vérifiez spring.datasource."; exit 1; }
N=$(java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "SELECT COUNT(*) FROM INFORMATION_SCHEMA.TABLES WHERE TABLE_NAME LIKE 'BATCH%'" | sed -n 2p | tr -d ' ')
[ "$N" = "6" ] || { echo "La base n'a pas les six tables BATCH_* (trouvé : $N) : vérifiez spring.batch.jdbc.initialize-schema."; exit 1; }
cd / && rm -rf "$T"
echo "La base est un fichier H2, et Spring Batch y a créé ses six tables BATCH_*."
```

````solution
`src/main/resources/application.yaml` :

```yaml
spring:
  application:
    name: contacts-batch
  datasource:
    url: jdbc:h2:file:./data/contacts
    username: sa
  batch:
    jdbc:
      initialize-schema: always
```

La même chose, écrite par une commande :

```bash
cd ~/byte-layers/java/contacts-batch/src/main/resources && rm -f application.properties && cat > application.yaml <<'EOF'
spring:
  application:
    name: contacts-batch
  datasource:
    url: jdbc:h2:file:./data/contacts
    username: sa
  batch:
    jdbc:
      initialize-schema: always
EOF
```
````

Lancez l'application. `spring-boot:run` compile le projet puis lance la classe `main` ; `-q` cache le journal de Maven, pas celui de l'application. La première fois, `mvnw` télécharge Maven puis les dépendances : comptez une à deux minutes.

```exec
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run
```

L'application démarre et s'arrête aussitôt : elle n'a encore aucun traitement à faire. Voici les lignes à lire (dates et identifiants raccourcis) :

```text
... HikariPool-1 - Added connection conn0: url=jdbc:h2:file:./data/contacts user=SA
... Started ContactsBatchApplication in 0.543 seconds (process running for 0.673)
... Running default command line with: []
... HikariPool-1 - Shutdown initiated...
```

`Running default command line` vient de `JobLauncherApplicationRunner`, la pièce de Spring Boot qui lance au démarrage le job de l'application, s'il y en a un. Il n'y en a pas encore : il n'a rien lancé.

Regardez maintenant ce que Spring Batch a écrit dans la base :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "SHOW TABLES"
```

H2 répond par la liste des tables de la base, six, toutes de Spring Batch :

```text
TABLE_NAME                   | TABLE_SCHEMA
BATCH_JOB_EXECUTION          | PUBLIC
BATCH_JOB_EXECUTION_CONTEXT  | PUBLIC
BATCH_JOB_EXECUTION_PARAMS   | PUBLIC
BATCH_JOB_INSTANCE           | PUBLIC
BATCH_STEP_EXECUTION         | PUBLIC
BATCH_STEP_EXECUTION_CONTEXT | PUBLIC
(6 rows, 13 ms)
```

Ces six tables sont le JobRepository. Elles sont vides pour l'instant, faute de job à lancer :

| Table | Ce qu'elle garde |
|---|---|
| `BATCH_JOB_INSTANCE` | une ligne par **job** et par jeu de paramètres qui l'identifie |
| `BATCH_JOB_EXECUTION_PARAMS` | les paramètres de chaque lancement |
| `BATCH_JOB_EXECUTION` | une ligne par **lancement** : début, fin, statut (`COMPLETED`, `FAILED`…) |
| `BATCH_STEP_EXECUTION` | une ligne par étape de chaque lancement, avec ses **compteurs** : lus, écrits, ignorés, transactions validées |
| `BATCH_JOB_EXECUTION_CONTEXT`, `BATCH_STEP_EXECUTION_CONTEXT` | l'état à reprendre en cas de panne, par exemple la position du lecteur dans le fichier |

Le dossier `data` contient maintenant `contacts.mv.db`, le fichier de la base. Relancer l'application ne recrée pas les tables : elles existent, Boot les laisse.

📖 [Spring Batch : Meta-Data Schema](https://docs.spring.io/spring-batch/reference/schema-appendix.html#metaDataSchemaOverview)
