---
title: "07 - Un rapport de fin, à vous"
description: "Partie moins guidée : ajouter au job un second step, de type tasklet, qui écrit après l'import le nombre de contacts par groupe dans output/contacts-par-groupe.csv. Puis le récapitulatif, et le nettoyage."
---

Vous avez écrit chaque pièce d'un step orienté chunks, guidé. Cette étape ajoute au job un second step, d'une autre sorte, avec moins d'aide : un cahier des charges, des liens vers la documentation, un indice et la solution en recours, mais pas de squelette. La section est un **objectif**.

## 07.1 - Un second step : le rapport par groupe

<!-- goal: implement, configure, run -->

Tous les steps ne lisent pas des éléments un par un. Pour une action unique, appeler une requête, déplacer un fichier, écrire un rapport, Spring Batch propose le step **tasklet** : un objet qui implémente l'interface `Tasklet`, dont la méthode `execute` fait tout le travail, dans une transaction, puis rend `RepeatStatus.FINISHED` pour dire qu'elle a fini.

Le cahier des charges :

| | Attendu |
|---|---|
| le step | `reportStep`, un tasklet, exécuté **après** `importStep`, dans le même job |
| le fichier | `output/contacts-par-groupe.csv`, dans le dossier du projet ; le dossier `output` est créé s'il n'existe pas |
| son contenu | une ligne d'en-tête `groupe;contacts`, puis une ligne par groupe de la table `contact`, triée par nom de groupe : le groupe, un point-virgule, son nombre de contacts |
| le journal | une ligne qui dit où le rapport est écrit |

Après l'import de novembre sur une base vide, le fichier doit contenir exactement ceci :

```text
groupe;contacts
Amis;4983
Clients;5189
Famille;4868
Travail;4953
```

🚧 **À écrire** : une classe dans `src/main/java/com/example/contacts/GroupReportTasklet.java`, un bean `reportStep` dans `ImportJobConfig.java`, et le job qui enchaîne les deux steps. Spring Boot fournit déjà un bean `JdbcTemplate` sur la base, que la classe peut recevoir par son constructeur.

📖 [TaskletStep](https://docs.spring.io/spring-batch/reference/step/tasklet.html#exampleTaskletImplementation) · [Controlling Step Flow : Sequential Flow, `next`](https://docs.spring.io/spring-batch/reference/step/controlling-flow.html#SequentialFlow) · [`JdbcTemplate` : Querying (SELECT)](https://docs.spring.io/spring-framework/reference/data-access/jdbc/core.html#jdbc-JdbcTemplate-examples-query) · [`Files.write`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/nio/file/Files.html#write%28java.nio.file.Path,java.lang.Iterable,java.nio.file.OpenOption...%29)

```hint
Une piste par pièce. Les nombres viennent d'un `GROUP BY` sur la colonne `group_name` de la table `contact`, que `JdbcTemplate.query` transforme en lignes de texte avec un `RowMapper`. Le fichier s'écrit avec `Files.createDirectories` et `Files.write`. Le step se construit avec la méthode `tasklet` de `StepBuilder`, et le job enchaîne les deux steps avec `next`.
```

Lancez l'import de novembre sur une base vide, puis lisez le rapport :

```bash
cd ~/byte-layers/java/contacts-batch && rm -rf data && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-11.csv && cat output/contacts-par-groupe.csv
```

Le journal montre les deux steps, l'un après l'autre : `Executing step: [importStep]`, puis `Executing step: [reportStep]`.

Le contrôle suivant lance le job dans un dossier temporaire, puis compare le rapport au contenu attendu et lit le statut des deux steps :

```verify
D=~/byte-layers/java/contacts-batch
grep -q "reportStep" "$D/src/main/java/com/example/contacts/ImportJobConfig.java" || { echo "ImportJobConfig.java n'a pas de step reportStep."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target data output
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-batch-0.0.1-SNAPSHOT.jar input.file=input/contacts-2026-11.csv > app.log 2>&1
grep -q "status: \[COMPLETED\]" app.log || { echo "Le job ne finit pas en COMPLETED :"; grep -E "Caused by|status: " app.log | head -3; exit 1; }
[ -f output/contacts-par-groupe.csv ] || { echo "Le job n'écrit pas output/contacts-par-groupe.csv."; exit 1; }
printf 'groupe;contacts\nAmis;4983\nClients;5189\nFamille;4868\nTravail;4953\n' > expected.csv
diff <(tr -d '\r' < output/contacts-par-groupe.csv) expected.csv > diff.txt || { echo "Le rapport ne correspond pas à l'attendu (à gauche le vôtre) :"; cat diff.txt; exit 1; }
S=$(java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "SELECT LISTAGG(STEP_NAME || ':' || STATUS, ',') WITHIN GROUP (ORDER BY STEP_EXECUTION_ID) FROM BATCH_STEP_EXECUTION" | sed -n 2p | sed 's/ *$//')
[ "$S" = "importStep:COMPLETED,reportStep:COMPLETED" ] || { echo "On attend importStep puis reportStep, tous deux COMPLETED ; trouvé : $S"; exit 1; }
cd / && rm -rf "$T"
echo "Le job enchaîne importStep et reportStep, et écrit le rapport par groupe."
```

````solution
`src/main/java/com/example/contacts/GroupReportTasklet.java` :

```java
package com.example.contacts;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.scope.context.ChunkContext;
import org.springframework.batch.core.step.StepContribution;
import org.springframework.batch.core.step.tasklet.Tasklet;
import org.springframework.batch.infrastructure.repeat.RepeatStatus;
import org.springframework.jdbc.core.JdbcTemplate;

public class GroupReportTasklet implements Tasklet {

    private static final Logger log = LoggerFactory.getLogger(GroupReportTasklet.class);

    private final JdbcTemplate jdbcTemplate;

    public GroupReportTasklet(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public RepeatStatus execute(StepContribution contribution, ChunkContext chunkContext) throws Exception {
        List<String> lines = new ArrayList<>();
        lines.add("groupe;contacts");
        lines.addAll(jdbcTemplate.query(
                "SELECT group_name, COUNT(*) AS total FROM contact GROUP BY group_name ORDER BY group_name",
                (row, rowNum) -> row.getString("group_name") + ";" + row.getLong("total")));
        Path report = Path.of("output/contacts-par-groupe.csv");
        Files.createDirectories(report.getParent());
        Files.write(report, lines);
        log.info("Rapport écrit dans {} : {}", report, lines);
        return RepeatStatus.FINISHED;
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
import org.springframework.jdbc.core.JdbcTemplate;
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
    public Step reportStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            JdbcTemplate jdbcTemplate) {
        return new StepBuilder("reportStep", jobRepository)
                .tasklet(new GroupReportTasklet(jdbcTemplate), transactionManager)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep, Step reportStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .next(reportStep)
                .build();
    }
}
```

La même chose, écrite par une commande :

```bash
J=~/byte-layers/java/contacts-batch/src/main/java/com/example/contacts && cat > "$J/GroupReportTasklet.java" <<'EOF'
package com.example.contacts;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.batch.core.scope.context.ChunkContext;
import org.springframework.batch.core.step.StepContribution;
import org.springframework.batch.core.step.tasklet.Tasklet;
import org.springframework.batch.infrastructure.repeat.RepeatStatus;
import org.springframework.jdbc.core.JdbcTemplate;

public class GroupReportTasklet implements Tasklet {

    private static final Logger log = LoggerFactory.getLogger(GroupReportTasklet.class);

    private final JdbcTemplate jdbcTemplate;

    public GroupReportTasklet(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public RepeatStatus execute(StepContribution contribution, ChunkContext chunkContext) throws Exception {
        List<String> lines = new ArrayList<>();
        lines.add("groupe;contacts");
        lines.addAll(jdbcTemplate.query(
                "SELECT group_name, COUNT(*) AS total FROM contact GROUP BY group_name ORDER BY group_name",
                (row, rowNum) -> row.getString("group_name") + ";" + row.getLong("total")));
        Path report = Path.of("output/contacts-par-groupe.csv");
        Files.createDirectories(report.getParent());
        Files.write(report, lines);
        log.info("Rapport écrit dans {} : {}", report, lines);
        return RepeatStatus.FINISHED;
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
import org.springframework.jdbc.core.JdbcTemplate;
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
    public Step reportStep(JobRepository jobRepository, PlatformTransactionManager transactionManager,
            JdbcTemplate jdbcTemplate) {
        return new StepBuilder("reportStep", jobRepository)
                .tasklet(new GroupReportTasklet(jdbcTemplate), transactionManager)
                .build();
    }

    @Bean
    public Job importContactsJob(JobRepository jobRepository, Step importStep, Step reportStep) {
        return new JobBuilder("importContactsJob", jobRepository)
                .start(importStep)
                .next(reportStep)
                .build();
    }
}
EOF
```
````

> ⚖️ **Deux steps, et la reprise.** Si `importStep` échoue, le job s'arrête là : `reportStep` ne tourne pas, et aucun rapport partiel n'est écrit. Si c'est `reportStep` qui échoue, la reprise ne rejoue pas `importStep` : un step `COMPLETED` n'est pas réexécuté par défaut, seul le step en échec repart. C'est le réglage `allowStartIfComplete`, à `false` par défaut. 📖 [Restarting a Completed Step](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/restart.html#allowStartIfComplete)

## Récap

- **Spring Batch** organise un traitement par lots en **Job** fait de **Steps**. Un step **orienté chunks** lit les éléments un par un (`ItemReader`), les traite (`ItemProcessor`) et les écrit par paquets (`ItemWriter`) ; chaque **chunk** est une transaction, annulée avec la position du reader si le step a reçu le gestionnaire de transactions de la base ; sans lui, un `ResourcelessTransactionManager` ne gère aucune transaction réelle, et un chunk en échec n'est plus annulé.
- Le **JobRepository** garde l'état dans les tables `BATCH_*` ; avec le starter **batch-jdbc**, une base durable et `initialize-schema: always`, cet état survit à l'arrêt de l'application.
- Une **JobInstance** est un job et ses **JobParameters** identifiants ; chaque lancement est une **JobExecution**. Une instance `COMPLETED` refuse d'être relancée (`JobInstanceAlreadyCompleteException`), une instance `FAILED` reprend.
- **`faultTolerant()`**, **`skip`** et **`skipLimit`** écartent les lignes fausses dans une limite, comptées dans `BATCH_STEP_EXECUTION` ; un **`SkipListener`** dit lesquelles.
- Après une panne, relancer avec les **mêmes paramètres** reprend au premier chunk non validé, grâce à la position du reader notée dans le contexte d'exécution au même commit que les données : aucun doublon. Un step **tasklet** fait une action unique, comme un rapport de fin.

Pour aller plus loin : tester le job avec `spring-boot-starter-batch-jdbc-test`, déjà dans le `pom.xml` (`@SpringBatchTest`, `JobOperatorTestUtils`), régler des nouvelles tentatives (`retry`, `retryLimit`) pour les erreurs passagères, ou valider les paramètres d'entrée avec un `JobParametersValidator`.

## 🧹 Nettoyage

Le projet est dans `~/byte-layers/java/contacts-batch`, le dépôt du cours dans `~/byte-layers/java/courses-java`. Supprimez-les si vous n'en avez plus besoin :

```exec
rm -rf ~/byte-layers/java/contacts-batch ~/byte-layers/java/courses-java
```

Les dépendances téléchargées par Maven restent dans `~/.m2`, partagées avec vos autres projets Maven ; vous pouvez les laisser.
