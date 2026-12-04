---
title: "05 - Ignorer les lignes fausses : skip, skipLimit et un listener"
description: "Lire enfin tout le fichier de novembre : le job s'arrête à la première ligne fausse. Le rendre tolérant (faultTolerant) : ignorer les erreurs de lecture et de validation (skip) dans une limite (skipLimit), compter les lignes ignorées dans BATCH_STEP_EXECUTION, dépasser la limite exprès, puis journaliser chaque ligne ignorée avec un SkipListener."
---

Jusqu'ici, le reader s'arrêtait à 2 000 contacts, tous corrects. Le fichier complet en contient 20 000, dont quelques-uns faux. Cette étape décide de ce qu'on en fait. Les deux sections sont des **objectifs**.

## 05.1 - Lire tout le fichier, puis ignorer les lignes fausses

<!-- goal: configure, run, observe, debug -->

Dans `ImportJobConfig.java`, supprimez la ligne `.maxItemCount(2000)` du reader, puis relancez l'import sur une base vide. **Copiez** la commande plutôt que de la jouer avec ▶ : elle va échouer exprès, et ▶ la marquerait en échec alors que cet échec est ce qu'on veut voir.

```bash
cd ~/byte-layers/java/contacts-batch && rm -rf data && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv
```

Le job s'arrête en `FAILED`. Plus haut dans le journal, sous `Encountered an error executing step importStep in job importContactsJob`, la cause :

```text
Caused by: org.springframework.batch.infrastructure.item.file.FlatFileParseException: Parsing error at line: 2346 in resource=[file [/Users/vous/byte-layers/java/contacts-batch/input/contacts-2026-11.csv]], input=[mathieu;Laura;laura.mathieu.2345@example.net;0639986749;Tours;37000]
Caused by: org.springframework.batch.infrastructure.item.file.transform.IncorrectTokenCountException: Incorrect number of tokens found in record: expected 7 actual 6
```

La ligne 2346 du fichier n'a que six colonnes : il manque le groupe. Les compteurs disent où le job en était :

```bash
cd ~/byte-layers/java/contacts-batch && ./sql "SELECT STATUS, READ_COUNT, WRITE_COUNT, COMMIT_COUNT, ROLLBACK_COUNT FROM BATCH_STEP_EXECUTION"
```

Le step échoué a laissé ses compteurs dans la table :

```text
STATUS | READ_COUNT | WRITE_COUNT | COMMIT_COUNT | ROLLBACK_COUNT
FAILED | 2344       | 2000        | 4            | 1
(1 row, 8 ms)
```

Quatre chunks validés, soit 2 000 contacts en base ; le cinquième, ouvert à la ligne 2002, a été annulé (*rollback*) avec ses 344 contacts déjà lus. Pour un import de contacts, s'arrêter à la première ligne fausse est trop sévère : mieux vaut écarter la ligne, la noter, et continuer. C'est le rôle de la **tolérance aux fautes** du step :

| Méthode du step | Ce qu'elle fait |
|---|---|
| `faultTolerant()` | rend le step tolérant ; sans elle, `skip` n'est pas pris en compte |
| `skip(Classe.class)` | une exception de cette classe, ou d'une sous-classe, fait **ignorer** l'élément au lieu d'arrêter le step ; un appel par classe |
| `skipLimit(n)` | au-delà de `n` éléments ignorés, lecture, traitement et écriture confondus, le step échoue quand même |

Dans un chunk, un élément écarté sort du cycle là où il a échoué :

```text
           élément 1   élément 2   élément 3   élément 4   …
read       ✔           ✔           ✘ skip      ✔
process    ✔           ✘ skip                  ✔
write      un seul appel, avec les éléments 1, 4, …
commit     les contacts écrits, les compteurs, la position du reader
```

Une ligne écartée à la lecture n'atteint pas le processor, un contact écarté au traitement n'atteint pas le writer ; chaque fois, `READ_SKIP_COUNT` ou `PROCESS_SKIP_COUNT` augmente de un. La limite est un garde-fou : dix lignes fausses sur 20 000, c'est un fichier à nettoyer ; dix mille, c'est un fichier qui n'est pas le bon.

🚧 **À écrire** : dans le step de `ImportJobConfig.java`, après `writer(contactWriter)`, rendez le step tolérant aux deux erreurs de donnée, celle du reader et celle du processor, avec **au plus dix** lignes écartées.

```java
                .writer(contactWriter)
                // TODO : rendre le step tolérant, avec faultTolerant()
                // TODO : déclarer les deux exceptions à ignorer,
                //        avec skip()
                // TODO : une limite de lignes ignorées, avec skipLimit()
                .build();
```

L'import à ajouter : `org.springframework.batch.infrastructure.item.file.FlatFileParseException`.

📖 [Configuring Skip Logic](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/configuring-skip.html) · [`ChunkOrientedStepBuilder.skip`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#skip%28java.lang.Class...%29)

```hint
Quatre lignes : `.faultTolerant()`, `.skip(FlatFileParseException.class)`, `.skip(InvalidContactException.class)`, `.skipLimit(10)`. Et la ligne `.maxItemCount(2000)` du reader a bien disparu.
```

Le contrôle suivant lance le job sur tout le fichier de novembre, dans un dossier temporaire, puis lit les compteurs du step :

```verify
D=~/byte-layers/java/contacts-batch
grep -q "maxItemCount" "$D/src/main/java/com/example/contacts/ImportJobConfig.java" && { echo "Le reader a encore maxItemCount : supprimez la ligne, pour lire tout le fichier."; exit 1; }
D=~/byte-layers/java/contacts-batch
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar input.file=input/contacts-2026-11.csv > app.log 2>&1
q() { java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "$1" | sed -n 2p | sed 's/ *$//'; }
grep -q "status: \[COMPLETED\]" app.log || { echo "Le job ne finit pas en COMPLETED :"; grep -E "Caused by|status: " app.log | head -3; exit 1; }
R=$(q "SELECT READ_COUNT || '/' || WRITE_COUNT || '/' || READ_SKIP_COUNT || '/' || PROCESS_SKIP_COUNT FROM BATCH_STEP_EXECUTION")
[ "$R" = "19998/19993/2/5" ] || { echo "Compteurs attendus, lus/écrits/ignorés à la lecture/ignorés au traitement : 19998/19993/2/5. Trouvé : $R"; exit 1; }
cd / && rm -rf "$T"
echo "Le job lit tout le fichier : 19 993 contacts écrits, 2 lignes ignorées à la lecture, 5 au traitement."
```

````solution
`src/main/java/com/example/contacts/ImportJobConfig.java` :

```java
package com.example.contacts;

import javax.sql.DataSource;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.database.JdbcBatchItemWriter;
import org.springframework.batch.infrastructure.item.database.builder.JdbcBatchItemWriterBuilder;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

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
                .build();
    }

    @Bean
    public JdbcBatchItemWriter<Contact> contactWriter(DataSource dataSource) {
        return new JdbcBatchItemWriterBuilder<Contact>()
                .dataSource(dataSource)
                .sql("INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name)"
                        + " VALUES (:lastname, :firstname, :email, :phone, :city, :zipCode, :groupName)")
                .beanMapped()
                .build();
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, JdbcBatchItemWriter<Contact> contactWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(contactWriter)
                .faultTolerant()
                .skip(FlatFileParseException.class)
                .skip(InvalidContactException.class)
                .skipLimit(10)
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

import javax.sql.DataSource;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.database.JdbcBatchItemWriter;
import org.springframework.batch.infrastructure.item.database.builder.JdbcBatchItemWriterBuilder;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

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
                .build();
    }

    @Bean
    public JdbcBatchItemWriter<Contact> contactWriter(DataSource dataSource) {
        return new JdbcBatchItemWriterBuilder<Contact>()
                .dataSource(dataSource)
                .sql("INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name)"
                        + " VALUES (:lastname, :firstname, :email, :phone, :city, :zipCode, :groupName)")
                .beanMapped()
                .build();
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, JdbcBatchItemWriter<Contact> contactWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(contactWriter)
                .faultTolerant()
                .skip(FlatFileParseException.class)
                .skip(InvalidContactException.class)
                .skipLimit(10)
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

Relancez l'import sur une base vide, cette fois avec ▶ :

```exec
cd ~/byte-layers/java/contacts-batch && rm -rf data && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv
```

Le job finit en `COMPLETED`. Les compteurs disent ce qu'il a écarté :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "SELECT STATUS, READ_COUNT, WRITE_COUNT, READ_SKIP_COUNT, PROCESS_SKIP_COUNT, COMMIT_COUNT FROM BATCH_STEP_EXECUTION"
```

La réponse montre le step terminé et ses compteurs de lignes ignorées :

```text
STATUS    | READ_COUNT | WRITE_COUNT | READ_SKIP_COUNT | PROCESS_SKIP_COUNT | COMMIT_COUNT
COMPLETED | 19998      | 19993       | 2               | 5                  | 40
(1 row, 8 ms)
```

Sur 20 000 lignes : 2 illisibles (`READ_SKIP_COUNT`), donc 19 998 lues ; parmi elles, 5 refusées par le processor (`PROCESS_SKIP_COUNT`) ; 19 993 écrites, en 40 transactions. Une ligne ignorée ne fait pas annuler son chunk : seul l'élément fautif est écarté.

> **🧪 Manip — dépasser la limite**
>
> 1. Dans le step, passez `skipLimit(10)` à `skipLimit(3)`.
> 2. Relancez l'import sur une base vide, avec la même commande.
> 3. Lisez le statut et la cause :
>
> ```text
> Caused by: org.springframework.batch.core.step.skip.SkipLimitExceededException: Skip limit of '3' exceeded
> ```
>
> *Observé : le job finit en `FAILED`. Trois lignes ont été ignorées (2346, 5679, 8081) ; la quatrième, 11112, une adresse qui finit par `@`, dépasse la limite et arrête le step.*
>
> Remettez `skipLimit(10)`.

## 05.2 - Journaliser les lignes ignorées : un `SkipListener`

<!-- goal: implement, run, observe -->

Les compteurs disent **combien** de lignes ont été ignorées, pas **lesquelles**. Pour corriger la source, il faut la liste. Un **listener** est un objet que Spring Batch appelle à des moments précis du traitement ; un **`SkipListener<I, O>`** est appelé pour chaque élément ignoré, et Spring Batch garantit qu'il l'est une seule fois par élément :

| Méthode | Appelée quand | Ce qu'elle reçoit |
|---|---|---|
| `onSkipInRead(Throwable)` | une ligne est ignorée à la lecture | l'exception seulement : la ligne n'a pas pu devenir un `Contact` |
| `onSkipInProcess(I, Throwable)` | un élément est ignoré par le processor | l'élément lu et l'exception |
| `onSkipInWrite(O, Throwable)` | un élément est ignoré à l'écriture | l'élément et l'exception |

Les trois méthodes ont un corps vide par défaut : on n'écrit que celles qui servent. À la lecture, l'exception est une `FlatFileParseException`, qui donne la ligne fautive : `getLineNumber()`, son numéro dans le fichier, et `getInput()`, son texte.

🚧 **À écrire** : créez `src/main/java/com/example/contacts/SkippedLineLogger.java` à partir de ce squelette, puis enregistrez-le sur le step.

```java
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.listener.SkipListener;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;

public class SkippedLineLogger implements SkipListener<Contact, Contact> {

    private static final Logger log = LoggerFactory.getLogger(SkippedLineLogger.class);

    // TODO : journaliser une ligne ignorée à la lecture, son numéro
    //        et son texte, dans onSkipInRead()

    // TODO : journaliser un contact refusé par le processor, et
    //        pourquoi, dans onSkipInProcess()
}
```

Dans le step de `ImportJobConfig.java`, ajoutez une ligne après la limite :

```java
                // TODO : enregistrer le listener, avec skipListener()
```

📖 [Intercepting Step Execution : SkipListener](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/intercepting-execution.html#skipListener) · [`ChunkOrientedStepBuilder.skipListener`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#skipListener%28org.springframework.batch.core.listener.SkipListener%29)

```hint
`@Override public void onSkipInRead(Throwable error) { if (error instanceof FlatFileParseException e) { log.warn("Ligne {} ignorée à la lecture : {}", e.getLineNumber(), e.getInput()); } }`, et la même forme pour `onSkipInProcess(Contact contact, Throwable error)`, avec `error.getMessage()` et `contact`. Dans le step : `.skipListener(new SkippedLineLogger())`.
```

Le contrôle suivant lance le job dans un dossier temporaire et cherche dans le journal les sept lignes ignorées :

```verify
D=~/byte-layers/java/contacts-batch
[ -f "$D/src/main/java/com/example/contacts/SkippedLineLogger.java" ] || { echo "Il manque SkippedLineLogger.java dans com/example/contacts."; exit 1; }
grep -q "skipListener" "$D/src/main/java/com/example/contacts/ImportJobConfig.java" || { echo "Le listener n'est pas enregistré sur le step : ajoutez .skipListener(new SkippedLineLogger())."; exit 1; }
D=~/byte-layers/java/contacts-batch
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar input.file=input/contacts-2026-11.csv > app.log 2>&1
q() { java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "$1" | sed -n 2p | sed 's/ *$//'; }
grep -q "status: \[COMPLETED\]" app.log || { echo "Le job ne finit pas en COMPLETED :"; grep -E "Caused by|status: " app.log | head -3; exit 1; }
for n in 2346 13580; do grep "SkippedLineLogger" app.log | grep -q "$n" || { echo "Le journal ne cite pas la ligne $n, ignorée à la lecture : onSkipInRead doit écrire getLineNumber()."; exit 1; }; done
grep "SkippedLineLogger" app.log | grep -q "laura.mathieu.2345@example.net;0639986749;Tours;37000" || { echo "Le journal ne montre pas le texte de la ligne 2346 : onSkipInRead doit écrire getInput()."; exit 1; }
for m in anais.marchand.5678example.net nathan.morin.8080 hugo.petit.11111@ "paul guerin 16000" lea.richard.19191; do grep "SkippedLineLogger" app.log | grep -q "$m" || { echo "Le journal ne cite pas le contact ignoré « $m » : onSkipInProcess doit écrire le contact."; exit 1; }; done
cd / && rm -rf "$T"
echo "Le listener journalise les sept lignes ignorées : deux à la lecture, cinq au traitement."
```

````solution
`src/main/java/com/example/contacts/SkippedLineLogger.java` :

```java
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.listener.SkipListener;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;

public class SkippedLineLogger implements SkipListener<Contact, Contact> {

    private static final Logger log = LoggerFactory.getLogger(SkippedLineLogger.class);

    @Override
    public void onSkipInRead(Throwable error) {
        if (error instanceof FlatFileParseException e) {
            log.warn("Ligne {} ignorée à la lecture : {}", e.getLineNumber(), e.getInput());
        }
    }

    @Override
    public void onSkipInProcess(Contact contact, Throwable error) {
        log.warn("Contact ignoré ({}) : {}", error.getMessage(), contact);
    }
}
```

`src/main/java/com/example/contacts/ImportJobConfig.java` :

```java
package com.example.contacts;

import javax.sql.DataSource;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.database.JdbcBatchItemWriter;
import org.springframework.batch.infrastructure.item.database.builder.JdbcBatchItemWriterBuilder;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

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
                .build();
    }

    @Bean
    public JdbcBatchItemWriter<Contact> contactWriter(DataSource dataSource) {
        return new JdbcBatchItemWriterBuilder<Contact>()
                .dataSource(dataSource)
                .sql("INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name)"
                        + " VALUES (:lastname, :firstname, :email, :phone, :city, :zipCode, :groupName)")
                .beanMapped()
                .build();
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, JdbcBatchItemWriter<Contact> contactWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(contactWriter)
                .faultTolerant()
                .skip(FlatFileParseException.class)
                .skip(InvalidContactException.class)
                .skipLimit(10)
                .skipListener(new SkippedLineLogger())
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
J=~/byte-layers/java/contacts-batch/src/main/java/com/example/contacts && cat > "$J/SkippedLineLogger.java" <<'EOF'
package com.example.contacts;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.listener.SkipListener;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;

public class SkippedLineLogger implements SkipListener<Contact, Contact> {

    private static final Logger log = LoggerFactory.getLogger(SkippedLineLogger.class);

    @Override
    public void onSkipInRead(Throwable error) {
        if (error instanceof FlatFileParseException e) {
            log.warn("Ligne {} ignorée à la lecture : {}", e.getLineNumber(), e.getInput());
        }
    }

    @Override
    public void onSkipInProcess(Contact contact, Throwable error) {
        log.warn("Contact ignoré ({}) : {}", error.getMessage(), contact);
    }
}
EOF
cat > "$J/ImportJobConfig.java" <<'EOF'
package com.example.contacts;

import javax.sql.DataSource;
import org.springframework.batch.core.configuration.annotation.StepScope;
import org.springframework.batch.core.job.Job;
import org.springframework.batch.core.job.builder.JobBuilder;
import org.springframework.batch.core.repository.JobRepository;
import org.springframework.batch.core.step.Step;
import org.springframework.batch.core.step.builder.StepBuilder;
import org.springframework.batch.infrastructure.item.database.JdbcBatchItemWriter;
import org.springframework.batch.infrastructure.item.database.builder.JdbcBatchItemWriterBuilder;
import org.springframework.batch.infrastructure.item.file.FlatFileItemReader;
import org.springframework.batch.infrastructure.item.file.FlatFileParseException;
import org.springframework.batch.infrastructure.item.file.builder.FlatFileItemReaderBuilder;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.io.FileSystemResource;
import org.springframework.transaction.PlatformTransactionManager;

@Configuration
public class ImportJobConfig {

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
                .build();
    }

    @Bean
    public JdbcBatchItemWriter<Contact> contactWriter(DataSource dataSource) {
        return new JdbcBatchItemWriterBuilder<Contact>()
                .dataSource(dataSource)
                .sql("INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name)"
                        + " VALUES (:lastname, :firstname, :email, :phone, :city, :zipCode, :groupName)")
                .beanMapped()
                .build();
    }

    @Bean
    public Step importStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            FlatFileItemReader<Contact> contactReader, JdbcBatchItemWriter<Contact> contactWriter) {
        return new StepBuilder("importStep", jobRepository)
                .<Contact, Contact>chunk(500)
                .transactionManager(transactionManager)
                .reader(contactReader)
                .processor(new ContactProcessor())
                .writer(contactWriter)
                .faultTolerant()
                .skip(FlatFileParseException.class)
                .skip(InvalidContactException.class)
                .skipLimit(10)
                .skipListener(new SkippedLineLogger())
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

Relancez l'import sur une base vide, pour voir le listener au travail :

```exec
cd ~/byte-layers/java/contacts-batch && rm -rf data && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv
```

Les sept lignes ignorées apparaissent dans le journal, au niveau `WARN` (noms de classes raccourcis) :

```text
WARN ... SkippedLineLogger : Ligne 2346 ignorée à la lecture : mathieu;Laura;laura.mathieu.2345@example.net;0639986749;Tours;37000
WARN ... SkippedLineLogger : Contact ignoré (adresse mail invalide : anais.marchand.5678example.net) : Contact[lastname=Marchand, firstname=Anaïs, email=anais.marchand.5678example.net, phone=, city=Lille, zipCode=59000, groupName=Amis]
WARN ... SkippedLineLogger : Contact ignoré (nom vide) : Contact[lastname=, firstname=Nathan, email= nathan.morin.8080@example.org, phone=0639982724, city=Nantes, zipCode=44000, groupName=Famille]
WARN ... SkippedLineLogger : Contact ignoré (adresse mail invalide : hugo.petit.11111@) : Contact[lastname=  Petit , firstname=Hugo, email=hugo.petit.11111@, phone=06 39 98 99 07, city=Strasbourg, zipCode=67000, groupName=Clients]
WARN ... SkippedLineLogger : Ligne 13580 ignorée à la lecture :   André ;Yanis;yanis.andre.13579@example.com;0639984097;Annecy;74000;Clients;VIP
WARN ... SkippedLineLogger : Contact ignoré (adresse mail invalide : paul guerin 16000@example.com) : Contact[lastname=Guérin, firstname=Paul, email= paul guerin 16000@example.com, phone=06 39 98 52 82, city=Poitiers, zipCode=86000, groupName=Famille]
WARN ... SkippedLineLogger : Contact ignoré (nom vide) : Contact[lastname=   , firstname=Léa, email=lea.richard.19191@example.net, phone=0639984114, city=Paris, zipCode=75011, groupName=Amis]
```

Le processor reçoit le contact tel que lu, avant normalisation : c'est lui que le listener affiche, espaces compris. Ce journal est la liste à renvoyer à l'équipe qui produit le fichier.

> ⚖️ **Et une erreur à l'écriture ?** Une erreur de lecture ou de traitement vise un seul élément. Une erreur à l'écriture vise le chunk entier : le writer reçoit les 500 contacts d'un coup, et la base refuse le lot sans dire toujours lequel. Si cette exception est déclarée dans `skip`, Spring Batch annule le chunk puis le rejoue **élément par élément**, une transaction chacun, pour isoler le fautif : le *chunk scanning*. Ici, aucune erreur d'écriture n'est déclarée ignorable : l'étape 06 montre ce qui se passe alors. 📖 [Skipping Write Failures and Chunk Scanning](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/configuring-skip.html#skippingWriteFailures)
