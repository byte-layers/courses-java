---
title: "03 - Relancer le job : JobInstance et JobParameters"
description: "Relancer le même job et lire le refus de Spring Batch, JobInstanceAlreadyCompleteException : une JobInstance par job et par paramètres identifiants, une JobExecution par lancement. Puis passer le chemin du fichier en paramètre du job, lu par un reader @StepScope : un fichier, une instance."
---

Un import mensuel ne doit pas charger deux fois le même fichier, mais doit pouvoir charger le suivant. Spring Batch règle la question avec les **paramètres** du job. 03.1 montre la règle en la heurtant ; 03.2 s'en sert. Les deux sections sont des **objectifs**.

## 03.1 - Relancer le même job

<!-- goal: run, observe -->

Relancez l'application, avec la même commande qu'en 02.3. **Copiez-la** dans le terminal plutôt que de la jouer avec ▶ : elle va échouer exprès, et ▶ la marquerait en échec alors que l'échec est ici le résultat attendu.

```bash
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run
```

Cette fois, l'application s'arrête en erreur. Dans le journal, sous `Application run failed` et `Failed to execute ApplicationRunner`, la cause :

```text
Caused by: org.springframework.batch.core.launch.JobInstanceAlreadyCompleteException: A job instance already exists and is complete for identifying parameters={}.  If you want to run this job again, change the parameters.
```

Spring Batch distingue trois choses :

| Notion | Ce que c'est | Table |
|---|---|---|
| **JobParameters** | les paramètres d'un lancement ; ceux qui sont **identifiants** (par défaut, tous) font partie de l'identité du traitement | `BATCH_JOB_EXECUTION_PARAMS` |
| **JobInstance** | un job **et** un jeu de paramètres identifiants : « l'import du fichier de novembre » | `BATCH_JOB_INSTANCE` |
| **JobExecution** | une tentative d'exécuter une instance, avec son statut | `BATCH_JOB_EXECUTION` |

Pour un job, une instance par jeu de paramètres identifiants ; pour une instance, une exécution par lancement. Par exemple, avec un paramètre qui nomme le fichier à importer :

```text
Job importContactsJob
├── JobInstance   paramètres identifiants : {}
│   └── JobExecution   COMPLETED
├── JobInstance   paramètres identifiants : {input.file=…-11.csv}
│   └── JobExecution   COMPLETED
└── JobInstance   paramètres identifiants : {input.file=…-12.csv}
    ├── JobExecution   FAILED
    └── JobExecution   COMPLETED   (reprise de la même instance)
```

Votre base n'a pour l'instant que la première branche. Une instance terminée en `COMPLETED` ne se rejoue pas : c'est la garantie qu'un traitement fait n'est pas refait par erreur. Votre job n'a pas de paramètres, donc toutes ses exécutions visent la même instance, celle de `parameters={}`, déjà terminée.

🚧 **À écrire** : vérifiez dans le JobRepository que le lancement refusé n'a laissé aucune trace. Écrivez dans `queries/executions.sql`, à la racine du projet, une requête qui liste **chaque exécution du job** avec le nom du job, le numéro de son instance, son propre numéro et son statut, dans l'ordre des exécutions. Les tables : `BATCH_JOB_EXECUTION` (`JOB_EXECUTION_ID`, `JOB_INSTANCE_ID`, `STATUS`) et `BATCH_JOB_INSTANCE` (`JOB_INSTANCE_ID`, `JOB_NAME`). Puis jouez-la avec le script `sql` :

```bash
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/executions.sql)"
```

📖 [H2 : SELECT](https://www.h2database.com/html/commands.html#select) · [The Domain Language of Batch : JobExecution](https://docs.spring.io/spring-batch/reference/domain.html#jobexecution)

```hint
Une jointure des deux tables sur `JOB_INSTANCE_ID` : `SELECT i.JOB_NAME, e.JOB_INSTANCE_ID, e.JOB_EXECUTION_ID, e.STATUS FROM BATCH_JOB_EXECUTION e JOIN BATCH_JOB_INSTANCE i ON i.JOB_INSTANCE_ID = e.JOB_INSTANCE_ID ORDER BY e.JOB_EXECUTION_ID;`
```

Le contrôle suivant joue votre requête sur la base du projet et lit ce qu'elle renvoie :

```verify
D=~/byte-layers/java/contacts-batch
cd "$D" || exit 1
[ -f queries/executions.sql ] || { echo "Il manque le fichier queries/executions.sql à la racine du projet."; exit 1; }
O=$(./sql "$(cat queries/executions.sql)")
echo "$O" | grep -q "^Error" && { echo "La requête est refusée par H2 :"; echo "$O" | head -2; exit 1; }
H=$(echo "$O" | head -1)
for c in JOB_NAME JOB_INSTANCE_ID JOB_EXECUTION_ID STATUS; do echo "$H" | grep -q "$c" || { echo "La requête doit renvoyer la colonne $c. En-tête obtenu : $H"; exit 1; }; done
echo "$O" | grep -q "(1 row" || { echo "Il devrait y avoir une seule exécution. Sortie :"; echo "$O"; exit 1; }
echo "$O" | grep -q "importContactsJob.*COMPLETED" || { echo "L'exécution devrait être celle d'importContactsJob, en COMPLETED. Sortie :"; echo "$O"; exit 1; }
echo "Votre requête montre une seule exécution, COMPLETED : le second lancement n'a rien écrit."
```

````solution
`queries/executions.sql` :

```sql
SELECT i.JOB_NAME, e.JOB_INSTANCE_ID, e.JOB_EXECUTION_ID, e.STATUS
FROM BATCH_JOB_EXECUTION e
JOIN BATCH_JOB_INSTANCE i ON i.JOB_INSTANCE_ID = e.JOB_INSTANCE_ID
ORDER BY e.JOB_EXECUTION_ID;
```

La même chose, écrite par une commande :

```bash
cd ~/byte-layers/java/contacts-batch && mkdir -p queries && cat > queries/executions.sql <<'EOF'
SELECT i.JOB_NAME, e.JOB_INSTANCE_ID, e.JOB_EXECUTION_ID, e.STATUS
FROM BATCH_JOB_EXECUTION e
JOIN BATCH_JOB_INSTANCE i ON i.JOB_INSTANCE_ID = e.JOB_INSTANCE_ID
ORDER BY e.JOB_EXECUTION_ID;
EOF
```
````

Jouée sur la base, la requête renvoie une seule ligne, celle du lancement de 02.3 :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/executions.sql)"
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `$(cat queries/executions.sql)` | le contenu du fichier, mis à la place de la parenthèse avant que la commande parte |
> | `"…"` | les guillemets gardent la requête en un seul argument, retours à la ligne compris |
>
> H2 Shell affiche une erreur SQL sous la forme `Error: …`, mais rend quand même le code de sortie 0 : lisez la sortie.

Avec votre requête, les colonnes peuvent être dans un autre ordre ; le contenu est le même :

```text
JOB_NAME          | JOB_INSTANCE_ID | JOB_EXECUTION_ID | STATUS
importContactsJob | 1               | 1                | COMPLETED
(1 row, 9 ms)
```

Une instance, une exécution : le second lancement a été refusé avant de commencer. Une instance en `FAILED`, elle, se relance.

📖 [The Domain Language of Batch : JobInstance](https://docs.spring.io/spring-batch/reference/domain.html#jobinstance) · [JobParameters](https://docs.spring.io/spring-batch/reference/domain.html#jobParameters) · [JobExecution](https://docs.spring.io/spring-batch/reference/domain.html#jobexecution)

```acknowledge
J'ai vu JobInstanceAlreadyCompleteException, et une seule exécution dans BATCH_JOB_EXECUTION
```

## 03.2 - Le fichier en paramètre du job

<!-- goal: implement, run, observe -->

Le chemin du fichier est un bon paramètre identifiant : un fichier, une instance. Novembre ne se charge qu'une fois, décembre est une nouvelle instance. Le reader doit alors lire ce paramètre, ce qui pose un problème : les beans sont créés au démarrage de l'application, avant le lancement du job, quand les paramètres ne sont pas encore connus.

L'annotation **`@StepScope`** règle ce problème : un bean `@StepScope` est créé au début de chaque exécution du step, et ses `@Value` peuvent alors lire `jobParameters`, avec une expression `#{…}` (SpEL).

| Morceau | Rôle |
|---|---|
| `@StepScope` | sur la méthode `@Bean` : le bean est créé au démarrage du step, pas de l'application |
| `@Value` avec une expression `#{jobParameters[…]}` | sur un paramètre de la méthode : la valeur d'un paramètre de job, nommé entre crochets |

🚧 **À écrire** : dans `ImportJobConfig.java`, faites lire au reader le chemin du fichier dans le paramètre de job **`input.file`**, au lieu du chemin écrit en dur.

```java
    @Bean
    // TODO : créer le bean au début du step, avec @StepScope
    public FlatFileItemReader<Contact> contactReader(
            // TODO (paramètre) : recevoir le chemin du fichier, avec
            //   @Value et une expression SpEL sur jobParameters
            ) {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                // TODO : lire le chemin reçu au lieu du chemin en dur
                .resource(new FileSystemResource("input/contacts-2026-11.csv"))
```

Les imports à ajouter : `org.springframework.batch.core.configuration.annotation.StepScope` et `org.springframework.beans.factory.annotation.Value`. Le reste de la classe ne change pas.

📖 [Late Binding of Job and Step Attributes : Step Scope](https://docs.spring.io/spring-batch/reference/step/late-binding.html#step-scope)

```hint
La signature devient `public FlatFileItemReader<Contact> contactReader(@Value("#{jobParameters['input.file']}") String inputFile)`, avec `@StepScope` sous `@Bean`, et la ressource `new FileSystemResource(inputFile)`.
```

Spring Boot transmet au job les arguments de la ligne de commande écrits `nom=valeur`, sans `--` devant : ils deviennent ses paramètres. Avec `spring-boot:run`, ces arguments passent par la propriété `spring-boot.run.arguments` :

```bash
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv
```

| Morceau | Rôle |
|---|---|
| `-Dspring-boot.run.arguments=…` | les arguments donnés à la méthode `main` de l'application |
| `input.file=input/contacts-2026-11.csv` | un argument sans `--` devant : Boot en fait le paramètre de job `input.file` |

Un argument écrit `--input.file=…` serait au contraire une propriété de configuration de Spring, que le job ignore.

📖 [Spring Boot : Running From the Command Line](https://docs.spring.io/spring-boot/how-to/batch.html#howto.batch.running-from-the-command-line) · [Spring Boot Maven Plugin : Using Application Arguments](https://docs.spring.io/spring-boot/maven-plugin/run.html#run.examples.using-application-arguments)

Le contrôle suivant construit l'application dans un dossier temporaire et la lance avec le paramètre `input.file` :

```verify
D=~/byte-layers/java/contacts-batch
F="$D/src/main/java/com/example/contacts/ImportJobConfig.java"
grep -q "@StepScope" "$F" || { echo "Le reader n'a pas l'annotation @StepScope."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
cp input/contacts-2026-12.csv input/autre.csv
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar input.file=input/autre.csv > app.log 2>&1
grep -q "name='input.file', value=input/autre.csv" app.log || { echo "Le job n'a pas reçu le paramètre input.file :"; grep -E "Caused by|launched" app.log | head -3; exit 1; }
grep -q "status: \[COMPLETED\]" app.log || { echo "Le job ne finit pas en COMPLETED :"; grep -E "Caused by|status: " app.log | head -3; exit 1; }
grep -q "le premier : Contact\[lastname=.*email=.*\.20001@" app.log || { echo "Le reader ne lit pas le fichier donné en paramètre : il lit encore le chemin écrit en dur."; exit 1; }
cd / && rm -rf "$T"
echo "Le reader lit le fichier donné par le paramètre de job input.file."
```

````solution
`src/main/java/com/example/contacts/ImportJobConfig.java` :

```java
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

    @Bean
    @StepScope
    public FlatFileItemReader<Contact> contactReader(
            @Value("#{jobParameters['input.file']}") String inputFile) {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                .resource(new FileSystemResource(inputFile))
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
cat > ~/byte-layers/java/contacts-batch/src/main/java/com/example/contacts/ImportJobConfig.java <<'EOF'
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.ItemWriter;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

    private static final Logger log = LoggerFactory.getLogger(ImportJobConfig.class);

    @Bean
    @StepScope
    public FlatFileItemReader<Contact> contactReader(
            @Value("#{jobParameters['input.file']}") String inputFile) {
        return new FlatFileItemReaderBuilder<Contact>()
                .name("contactReader")
                .resource(new FileSystemResource(inputFile))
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

Lancez maintenant le job avec le fichier de novembre en paramètre :

```exec
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv
```

Le journal montre le paramètre, et le job tourne :

```text
... Running default command line with: [input.file=input/contacts-2026-11.csv]
... Job: [SimpleJob: [name=importContactsJob]] launched with the following parameters: [{JobParameter{name='input.file', value=input/contacts-2026-11.csv, type=class java.lang.String, identifying=true}}]
```

`identifying=true` : le paramètre fait partie de l'identité. Pour Spring Batch, c'est une **nouvelle instance**, distincte de celle sans paramètres :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/executions.sql)" && ./sql "SELECT JOB_EXECUTION_ID, PARAMETER_NAME, PARAMETER_VALUE, IDENTIFYING FROM BATCH_JOB_EXECUTION_PARAMS"
```

Votre requête de 03.1 montre la seconde instance, puis `BATCH_JOB_EXECUTION_PARAMS` montre son paramètre :

```text
JOB_NAME          | JOB_INSTANCE_ID | JOB_EXECUTION_ID | STATUS
importContactsJob | 1               | 1                | COMPLETED
importContactsJob | 2               | 2                | COMPLETED
(2 rows, 7 ms)
JOB_EXECUTION_ID | PARAMETER_NAME | PARAMETER_VALUE            | IDENTIFYING
2                | input.file     | input/contacts-2026-11.csv | Y
(1 row, 7 ms)
```

Relancer la même commande donnerait de nouveau `JobInstanceAlreadyCompleteException`, cette fois pour `identifying parameters={JobParameter{name='input.file', value=input/contacts-2026-11.csv…}}` ; le fichier de décembre, lui, ouvrirait une troisième instance.

> ⚖️ **Et pour relancer chaque nuit le même traitement ?** Un job sans fichier à lui, par exemple une purge, aurait toujours les mêmes paramètres. On lui donne alors un *incrementer* : `new JobBuilder(…).incrementer(new RunIdIncrementer())` ajoute un paramètre `run.id` qui augmente à chaque lancement, et Spring Boot s'en sert tout seul. Ici, on ne le veut pas : c'est le refus de recharger un fichier déjà chargé qui protège la base. 📖 [JobParametersIncrementer](https://docs.spring.io/spring-batch/reference/job/advanced-meta-data.html#JobParametersIncrementer)
