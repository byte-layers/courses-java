---
title: "02 - Un premier job : lire le fichier par chunks"
description: "Récupérer les fichiers de contacts du kit, écrire le record Contact, puis un Job d'un seul Step orienté chunks : un FlatFileItemReader qui lit le CSV vers le record, et un writer qui journalise chaque chunk de 500 contacts. Lancer le job, puis lire ses compteurs dans BATCH_STEP_EXECUTION."
---

Un traitement Spring Batch est un **Job**, fait d'une ou plusieurs étapes, les **Steps**. L'étape la plus courante est **orientée chunks** : elle lit les éléments un par un, les regroupe par paquets de taille fixe, et écrit chaque paquet d'un coup, dans une transaction. Ce premier job lit 2 000 contacts par paquets de 500 et se contente de les journaliser. 02.1 est un **support** ; 02.2 et 02.3 sont des **objectifs**.

## 02.1 - Récupérer les fichiers de contacts

Les fichiers sont dans le dépôt public du cours. Clonez-le, s'il n'est pas déjà là :

```exec
mkdir -p ~/byte-layers/java && { [ -d ~/byte-layers/java/courses-java ] || git clone --depth 1 https://github.com/byte-layers/courses-java.git ~/byte-layers/java/courses-java; }
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p ~/byte-layers/java` | crée le dossier, et ses parents s'il le faut |
> | `[ -d … ] \|\| git clone …` | ne clone que si le dossier n'existe pas encore : `[ -d … ]` teste qu'un dossier existe, `\|\|` lance la suite seulement si ce test échoue |
> | `--depth 1` | ne télécharge que la dernière version, sans l'historique |

Copiez les deux fichiers de contacts dans un dossier `input` du projet :

```exec
mkdir -p ~/byte-layers/java/contacts-batch/input && cp ~/byte-layers/java/courses-java/spring-batch-import-lab/kit/data/contacts-2026-11.csv ~/byte-layers/java/courses-java/spring-batch-import-lab/kit/data/contacts-2026-12.csv ~/byte-layers/java/contacts-batch/input/
```

Regardez le début du fichier de novembre :

```exec
head -4 ~/byte-layers/java/contacts-batch/input/contacts-2026-11.csv
```

La commande affiche l'en-tête et les trois premiers contacts du fichier :

```text
nom;prenom;email;telephone;ville;code_postal;groupe
clément;Maxime;maxime.clement.1@example.org;06.39.98.02.53;Saint-Étienne;42000;Clients
Martin;Hélène;helene.martin.2@example.org;0639985929;Rennes;35000;Travail
Simon;Jules;JULES.SIMON.3@EXAMPLE.COM;0639985826;Bordeaux;33000;Famille
```

Une ligne d'en-tête, puis 20 000 contacts, sept colonnes séparées par des **points-virgules**, comme dans les exports d'un tableur réglé en français. Les saisies sont irrégulières : noms en minuscules ou en majuscules, adresses mail en majuscules, téléphones écrits de quatre façons. Les données sont fictives : des noms courants, des adresses sur les domaines réservés `example.org`, `example.com` et `example.net`, des numéros dans la plage `06 39 98` réservée à la fiction. Elles sont produites par le programme `kit/data/GenerateContacts.java` du dépôt, qui dit aussi où sont les quelques lignes fausses.

```acknowledge
J'ai copié les deux fichiers de contacts dans input/
```

## 02.2 - Écrire le record `Contact` et le job

<!-- goal: implement, configure -->

Un job se déclare en beans, dans une classe `@Configuration`, avec les **builders** de Spring Batch. Quatre pièces, de la plus petite à la plus grande :

| Pièce | Rôle | Builder |
|---|---|---|
| le **reader** | lit le fichier, une ligne à la fois, et en fait un objet `Contact` | `FlatFileItemReaderBuilder` |
| le **writer** | reçoit un **chunk**, la liste des contacts d'un paquet, et en fait quelque chose ; ici, il le journalise | une lambda : `ItemWriter` n'a qu'une méthode |
| le **step** | assemble reader et writer, avec la taille du chunk et le gestionnaire de transactions | `StepBuilder` |
| le **job** | enchaîne les steps ; ici, un seul | `JobBuilder` |

Le step et le job reçoivent le **`JobRepository`**, le bean qui écrit dans les tables `BATCH_*` : Spring Boot le crée à partir de la base. Le step reçoit aussi le **`PlatformTransactionManager`** de la base : chaque chunk sera une transaction, validée (*commit*) quand le writer a fini.

Le cycle d'un chunk, répété jusqu'à la fin du fichier :

```text
read      ligne → Contact, ligne → Contact, …   un élément à la fois, 500 fois
process   facultatif : ce premier job n'en a pas
write     un seul appel, avec la liste des 500 contacts
commit    la transaction du chunk : ce qu'a écrit le writer, et la position du reader
          puis le chunk suivant
```

Le reader découpe chaque ligne aux points-virgules et range les morceaux, dans l'ordre, dans des champs nommés ; `targetType(Contact.class)` construit alors un `Contact` dont les composants portent ces noms. Les noms sont en anglais, comme le reste du code, et pas ceux de l'en-tête du fichier.

🚧 **À écrire** : deux fichiers dans `src/main/java/com/example/contacts/`.

D'abord `Contact.java`, un **record** de sept composants `String`, dans l'ordre des colonnes du fichier : `lastname`, `firstname`, `email`, `phone`, `city`, `zipCode`, `groupName`.

Puis `ImportJobConfig.java`, à partir de ce squelette :

```java
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

    @Bean
    public FlatFileItemReader<Contact> contactReader() {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                // TODO : le fichier de novembre à lire, avec resource()
                // TODO : sauter la ligne d'en-tête, avec linesToSkip()
                // TODO : couper aux points-virgules, avec delimited()
                //        puis delimiter()
                // TODO : nommer les colonnes comme les composants
                //        de Contact, avec names()
                // TODO : construire un Contact par ligne, targetType()
                // TODO : s'arrêter aux 2 000 premiers, maxItemCount()
                .build();
    }

    @Bean
    public ItemWriter<Contact> logWriter() {
        return chunk -> log.info("Chunk de {} contacts, le premier : {}",
                chunk.size(), chunk.getItems().getFirst());
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, ItemWriter<Contact> logWriter) {
        return new StepBuilder("importStep", jobRepository)
                // TODO : la taille des paquets, avec chunk()
                // TODO : une transaction par paquet, transactionManager()
                // TODO : brancher les deux beans reçus, avec reader()
                //        et writer()
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                // TODO : le premier step du job, avec start()
                .build();
    }
}
```

Les chunks font **500** contacts. Le `name("contactReader")` du reader n'est pas décoratif : Spring Batch s'en sert comme préfixe pour ranger dans le JobRepository la position du lecteur dans le fichier. `maxItemCount(2000)` limite ce premier essai aux 2 000 premiers contacts.

📖 [FlatFileItemReader : Simple Delimited File Reading Example](https://docs.spring.io/spring-batch/reference/readers-and-writers/flat-files/file-item-reader.html#simpleDelimitedFileReadingExample) · [`FlatFileItemReaderBuilder.maxItemCount`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/infrastructure/item/file/builder/FlatFileItemReaderBuilder.html#maxItemCount%28int%29) · [Configuring a Step : `chunk` et `transactionManager`](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/configuring.html) · [`ChunkOrientedStepBuilder.transactionManager`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#transactionManager%28org.springframework.transaction.PlatformTransactionManager%29) · [Configuring a Job](https://docs.spring.io/spring-batch/reference/job/configuring-job.html)

```hint
Le record tient en deux lignes : `public record Contact(String lastname, String firstname, String email, String phone, String city, String zipCode, String groupName) { }`. Dans le reader : `.resource(new FileSystemResource("input/contacts-2026-11.csv"))`, `.linesToSkip(1)`, `.delimited().delimiter(";")`, `.names("lastname", "firstname", "email", "phone", "city", "zipCode", "groupName")`, `.targetType(Contact.class)`, `.maxItemCount(2000)`. Le step commence par `.<Contact, Contact>chunk(500)`, le job par `.start(importStep)`.
```

Le contrôle suivant construit l'application dans un dossier temporaire, la lance, et lit dans son journal les chunks journalisés et le statut du job :

```verify
D=~/byte-layers/java/contacts-batch
J="$D/src/main/java/com/example/contacts"
[ -f "$J/Contact.java" ] || { echo "Il manque Contact.java dans com/example/contacts."; exit 1; }
[ -f "$J/ImportJobConfig.java" ] || { echo "Il manque ImportJobConfig.java dans com/example/contacts."; exit 1; }
[ -f "$D/input/contacts-2026-11.csv" ] || { echo "input/contacts-2026-11.csv manque : jouez les commandes de la section 02.1."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar > app.log 2>&1
grep -q "status: \[COMPLETED\]" app.log || { echo "Le job ne finit pas en COMPLETED :"; grep -E "Caused by|status: " app.log | head -3; exit 1; }
N=$(grep -c "Chunk de 500 contacts" app.log)
[ "$N" = "4" ] || { echo "On attend quatre chunks de 500 contacts (2 000 lus) ; le journal en montre $N. Vérifiez chunk(500) et maxItemCount(2000)."; exit 1; }
grep -q "le premier : Contact\[lastname=clément, firstname=Maxime" app.log || { echo "Le premier contact n'est pas Maxime Clément : vérifiez linesToSkip(1), le séparateur et l'ordre des noms."; exit 1; }
cd / && rm -rf "$T"
echo "Le job lit 2 000 contacts en quatre chunks de 500, et finit en COMPLETED."
```

````solution
`src/main/java/com/example/contacts/Contact.java` :

```java
package com.example.contacts;

public record Contact(String lastname, String firstname, String email, String phone,
        String city, String zipCode, String groupName) {
}
```

`src/main/java/com/example/contacts/ImportJobConfig.java` :

```java
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

    @Bean
    public FlatFileItemReader<Contact> contactReader() {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                .resource(new FileSystemResource("input/contacts-2026-11.csv"))
                .linesToSkip(1)
                .delimited()
                .delimiter(";")
                .names("lastname", "firstname", "email", "phone", "city", "zipCode", "groupName")
                .targetType(Contact.class)
                .maxItemCount(2000)
                .build();
    }

    @Bean
    public ItemWriter<Contact> logWriter() {
        return chunk -> log.info("Chunk de {} contacts, le premier : {}",
                chunk.size(), chunk.getItems().getFirst());
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, ItemWriter<Contact> logWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .writer(logWriter)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .build();
    }
}
```

La même chose, écrite par une commande :

```bash
J=~/byte-layers/java/contacts-batch/src/main/java/com/example/contacts && cat > "$J/Contact.java" <<'EOF'
package com.example.contacts;

public record Contact(String lastname, String firstname, String email, String phone,
        String city, String zipCode, String groupName) {
}
EOF
cat > "$J/ImportJobConfig.java" <<'EOF'
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

    @Bean
    public FlatFileItemReader<Contact> contactReader() {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                .resource(new FileSystemResource("input/contacts-2026-11.csv"))
                .linesToSkip(1)
                .delimited()
                .delimiter(";")
                .names("lastname", "firstname", "email", "phone", "city", "zipCode", "groupName")
                .targetType(Contact.class)
                .maxItemCount(2000)
                .build();
    }

    @Bean
    public ItemWriter<Contact> logWriter() {
        return chunk -> log.info("Chunk de {} contacts, le premier : {}",
                chunk.size(), chunk.getItems().getFirst());
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, ItemWriter<Contact> logWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .writer(logWriter)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .build();
    }
}
EOF
```
````

## 02.3 - Lancer le job, et lire ses compteurs

<!-- goal: run, observe -->

Le projet a maintenant un bean `Job`, un seul : au démarrage, `JobLauncherApplicationRunner`, un composant de Spring Boot, le trouve et le lance. Il passe pour cela par le **`JobOperator`** de Spring Batch, l'interface qui démarre, arrête et relance les jobs. 📖 [Spring Boot : Running Spring Batch Jobs on Startup](https://docs.spring.io/spring-boot/reference/io/spring-batch.html#io.spring-batch.running-jobs-on-startup) · [The Domain Language of Batch : JobOperator](https://docs.spring.io/spring-batch/reference/domain.html#jobOperator)

Lancez l'application :

```exec
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run
```

Le journal raconte le job, son step, puis les quatre chunks (dates et noms de classes raccourcis) :

```text
... Running default command line with: []
... Job: [SimpleJob: [name=importContactsJob]] launched with the following parameters: [{}]
... Executing step: [importStep]
... Chunk de 500 contacts, le premier : Contact[lastname=clément, firstname=Maxime, email=maxime.clement.1@example.org, phone=06.39.98.02.53, city=Saint-Étienne, zipCode=42000, groupName=Clients]
... Chunk de 500 contacts, le premier : Contact[lastname=Gautier, firstname=Romain, email=romain.gautier.501@example.net, phone=+33 6 39 98 46 93, city=Metz, zipCode=57000, groupName=Travail]
... Chunk de 500 contacts, le premier : Contact[lastname=FONTAINE, firstname=Léa, email=lea.fontaine.1001@example.org, phone=0639984568, city=Clermont-Ferrand, zipCode=63000, groupName=Famille]
... Chunk de 500 contacts, le premier : Contact[lastname=ROUSSEL, firstname=Manon, email=manon.roussel.1501@example.net, phone=+33 6 39 98 20 45, city=Lille, zipCode=59000, groupName=Travail]
... Step: [importStep] executed in 55ms
... Job: [SimpleJob: [name=importContactsJob]] completed with the following parameters: [{}] and the following status: [COMPLETED] in 67ms
```

Le writer n'a été appelé que quatre fois, avec 500 contacts chaque fois : les contacts 1, 501, 1001 et 1501 ouvrent chacun un chunk. Le job a tourné **sans paramètres** : `[{}]`.

Le JobRepository a noté ce lancement. Lisez les compteurs du step dans `BATCH_STEP_EXECUTION` :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "SELECT STEP_NAME, STATUS, READ_COUNT, WRITE_COUNT, COMMIT_COUNT FROM BATCH_STEP_EXECUTION"
```

La réponse tient en une ligne, celle du step `importStep` :

```text
STEP_NAME  | STATUS    | READ_COUNT | WRITE_COUNT | COMMIT_COUNT
importStep | COMPLETED | 2000       | 2000        | 4
(1 row, 8 ms)
```

2 000 contacts lus, 2 000 passés au writer, quatre transactions validées : une par chunk. C'est la taille du chunk qui règle ce compromis : plus il est grand, moins il y a de transactions, mais plus un échec en défait.

> ⚖️ **`JobLauncher` ou `JobOperator` ?** Beaucoup d'exemples lancent un job avec `JobLauncher.run(job, parameters)`. Dans Spring Batch 6, cette interface est dépréciée, et sa suppression est prévue à partir de 6.2 : `JobOperator` l'étend et la remplace, avec `start(job, parameters)`. 📖 [`JobLauncher`, dépréciée depuis 6.0](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/launch/JobLauncher.html)

```acknowledge
J'ai vu les quatre chunks dans le journal et les compteurs dans BATCH_STEP_EXECUTION
```
