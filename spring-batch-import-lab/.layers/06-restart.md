---
title: "06 - Reprendre après un plantage, au bon chunk"
description: "Importer le fichier de décembre, sans effacer la base : une ligne trop longue pour sa colonne fait échouer le writer au 25e chunk, annulé seul. Lire l'état laissé dans le JobRepository, trouver et corriger la ligne, relancer le même job avec les mêmes paramètres : la même JobInstance reprend à la ligne 12 002, sans doublon. Puis voir ce que devient la reprise sans gestionnaire de transactions."
---

Novembre est en base. Décembre arrive, 20 000 nouveaux contacts, et une ligne que personne n'a prévue. Cette étape provoque la panne, puis la reprise. Les deux sections sont des **objectifs**.

## 06.1 - Importer décembre : le job s'arrête au 25ᵉ chunk

<!-- goal: run, observe -->

Lancez l'import du fichier de décembre. Cette fois, **n'effacez pas** `data` : la base garde novembre, et vous voulez voir ce que la panne y laisse.

```exec
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-12.csv
```

Le job finit en `FAILED`. Le journal dit pourquoi, de haut en bas :

```text
ERROR ... ChunkOrientedStep : Chunk write failed with an exception that cannot be skipped
ERROR ... ChunkOrientedStep : Rolling back chunk transaction
ERROR ... AbstractStep      : Encountered an error executing step importStep in job importContactsJob
org.springframework.batch.core.step.FatalStepExecutionException: Unable to process chunk
Caused by: org.springframework.core.retry.RetryException: Retry policy for operation 'Retryable write operation' exhausted; aborting execution
Caused by: org.springframework.dao.DataIntegrityViolationException: PreparedStatementCallback; SQL [INSERT INTO contact (lastname, firstname, email, phone, city, zip_code, group_name) VALUES (?, ?, ?, ?, ?, ?, ?)]; Value too long for column "ZIP_CODE CHARACTER VARYING(5)": "'310000' (6)"; SQL statement:
```

La base a refusé un code postal de six caractères, `310000`, dans une colonne qui en accepte cinq. L'erreur est arrivée au **writer** : ni `FlatFileParseException` ni `InvalidContactException`, donc pas une erreur que le step sait ignorer. Le `RetryException` qui l'enveloppe vient de la politique de nouvelles tentatives (*retry*) du step tolérant, où aucune n'est réglée ; Spring Batch a donc annulé le chunk et arrêté le step.

🚧 **À écrire** : lisez ce que le JobRepository a noté sur les steps. Écrivez dans `queries/steps.sql` une requête qui liste **chaque exécution de step**, dans l'ordre : son numéro, le numéro de l'exécution de job à laquelle elle appartient, son statut, et ses compteurs de contacts lus et écrits, de commits et de rollbacks. Tout est dans `BATCH_STEP_EXECUTION` : `STEP_EXECUTION_ID`, `JOB_EXECUTION_ID`, `STATUS`, `READ_COUNT`, `WRITE_COUNT`, `COMMIT_COUNT`, `ROLLBACK_COUNT`. Jouez-la comme en 03.1 : `./sql "$(cat queries/steps.sql)"`.

📖 [Meta-Data Schema : BATCH_STEP_EXECUTION](https://docs.spring.io/spring-batch/reference/schema-appendix.html#metaDataBatchStepExecution)

```hint
Une seule table, sans jointure : `SELECT STEP_EXECUTION_ID, JOB_EXECUTION_ID, STATUS, READ_COUNT, WRITE_COUNT, COMMIT_COUNT, ROLLBACK_COUNT FROM BATCH_STEP_EXECUTION ORDER BY STEP_EXECUTION_ID;`
```

Le contrôle suivant joue votre requête sur la base du projet et cherche le step de décembre :

```verify
D=~/byte-layers/java/contacts-batch
cd "$D" || exit 1
[ -f queries/steps.sql ] || { echo "Il manque le fichier queries/steps.sql à la racine du projet."; exit 1; }
O=$(./sql "$(cat queries/steps.sql)")
echo "$O" | grep -q "^Error" && { echo "La requête est refusée par H2 :"; echo "$O" | head -2; exit 1; }
H=$(echo "$O" | head -1)
for c in STEP_EXECUTION_ID JOB_EXECUTION_ID STATUS READ_COUNT WRITE_COUNT COMMIT_COUNT ROLLBACK_COUNT; do echo "$H" | grep -q "$c" || { echo "La requête doit renvoyer la colonne $c. En-tête obtenu : $H"; exit 1; }; done
echo "$O" | grep -q "(2 rows" || { echo "Il devrait y avoir deux exécutions de step, novembre et décembre. Sortie :"; echo "$O"; exit 1; }
echo "$O" | grep "FAILED" | grep "12500" | grep -q "12000" || { echo "Le step de décembre devrait être FAILED, avec 12500 contacts lus et 12000 écrits. Sortie :"; echo "$O"; exit 1; }
echo "Votre requête montre le step de décembre en FAILED : 12 500 lus, 12 000 écrits."
```

````solution
`queries/steps.sql` :

```sql
SELECT STEP_EXECUTION_ID, JOB_EXECUTION_ID, STATUS, READ_COUNT, WRITE_COUNT, COMMIT_COUNT, ROLLBACK_COUNT
FROM BATCH_STEP_EXECUTION
ORDER BY STEP_EXECUTION_ID;
```

La même chose, écrite par une commande :

```bash
cd ~/byte-layers/java/contacts-batch && mkdir -p queries && cat > queries/steps.sql <<'EOF'
SELECT STEP_EXECUTION_ID, JOB_EXECUTION_ID, STATUS, READ_COUNT, WRITE_COUNT, COMMIT_COUNT, ROLLBACK_COUNT
FROM BATCH_STEP_EXECUTION
ORDER BY STEP_EXECUTION_ID;
EOF
```
````

Jouée sur la base, la requête montre le step de novembre et celui de décembre :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/steps.sql)"
```

Deux lignes, dans l'ordre des exécutions :

```text
STEP_EXECUTION_ID | JOB_EXECUTION_ID | STATUS    | READ_COUNT | WRITE_COUNT | COMMIT_COUNT | ROLLBACK_COUNT
1                 | 1                | COMPLETED | 19998      | 19993       | 40           | 0
2                 | 2                | FAILED    | 12500      | 12000       | 24           | 1
(2 rows, 27 ms)
```

La ligne 2 est décembre : 24 chunks validés, 12 000 contacts ; le 25ᵉ, contacts 12 001 à 12 500, a été lu, puis annulé en entier au moment de l'écrire. Sur les 40 chunks du fichier :

```text
chunk       1        2           …   24              25               26 … 40
contacts    1-500    501-1000    …   11 501-12 000   12 001-12 500    12 501-20 000
lancement   commit   commit      …   commit          ✘ rollback       jamais lus
read.count  500      1000        …   12000           (reste 12000)
reprise                                              ▶ repart ici, au contact 12 001
```

Après chaque commit, la position du reader (`read.count`) est notée ; le chunk annulé ne l'a pas fait avancer. La table `contact` le confirme, novembre plus 12 000 :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "SELECT COUNT(*) FROM contact"
```

La requête renvoie le nombre de contacts en base, novembre compris :

```text
COUNT(*)
31993
(1 row, 9 ms)
```

Le reader, lui, a noté sa position à chaque commit, dans `BATCH_STEP_EXECUTION_CONTEXT`, sous la clé `contactReader.read.count` : le préfixe est le `name` donné au reader à l'étape 02. Ce contexte est stocké sérialisé, la table ne se lit pas telle quelle ; décodé, celui de l'exécution échouée contient `contactReader.read.count=12000`. Le **même commit** a écrit les 500 contacts du chunk et cette position : c'est pour cela que le step reçoit le gestionnaire de transactions de la base.

> ⚖️ **Retenter ou non ?** Un step tolérant sait aussi **retenter** un élément avant d'abandonner : `retry(Classe.class)` désigne les exceptions qui méritent une nouvelle tentative, `retryLimit(n)` borne le nombre d'essais par élément (et `retryPolicy(…)` permet de tout régler d'un bloc). C'est fait pour une erreur **passagère**, qui peut disparaître si l'on réessaie : un verrou tenu par un autre processus (`DeadlockLoserDataAccessException`), une connexion coupée, un service momentanément indisponible. Le code postal `310000`, lui, est une erreur **de donnée** : la même ligne échouera de la même façon à chaque essai, comme une `FlatFileParseException` à la lecture. La retenter ne ferait que retarder l'échec ; il faut soit l'écarter (`skip`), soit corriger la source et reprendre. 📖 [Configuring Retry Logic](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/retry-logic.html) · [`ChunkOrientedStepBuilder.retry`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#retry%28java.lang.Class...%29) · [`retryLimit`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#retryLimit%28long%29)

```acknowledge
J'ai vu l'exécution FAILED, ses 12 000 contacts écrits et le chunk annulé
```

## 06.2 - Corriger la ligne, puis relancer le même job

<!-- goal: debug, run, observe -->

Le message donne la valeur fautive, pas la ligne. Cherchez-la dans le fichier avec `grep -n`, qui affiche le numéro de chaque ligne trouvée :

```exec
cd ~/byte-layers/java/contacts-batch && grep -n ";310000;" input/contacts-2026-12.csv
```

Une seule ligne correspond, avec son numéro devant :

```text
12346:  François ;Pauline;pauline.francois.32345@example.org;06.39.98.10.83;Toulouse;310000;Amis
```

Une faute de frappe : Toulouse, c'est `31000`. Le contact 12 345 du fichier est bien dans le 25ᵉ chunk.

🚧 **À faire** : corrigez cette ligne dans `input/contacts-2026-12.csv`, avec votre éditeur (`310000` devient `31000`, rien d'autre ne change), puis relancez **le même job, avec les mêmes paramètres** : la même commande qu'en 06.1, toujours sans effacer `data`.

```bash
cd ~/byte-layers/java/contacts-batch && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-12.csv
```

Pour Spring Batch, `input.file=input/contacts-2026-12.csv` désigne l'instance de décembre ; sa dernière exécution est `FAILED`, donc il ne refuse pas le lancement : il crée une **nouvelle exécution de la même instance**, et le step repart de la position notée dans son contexte.

📖 [Spring Boot : Restarting a Stopped or Failed Job](https://docs.spring.io/spring-boot/how-to/batch.html#howto.batch.restarting-a-failed-job) · [Configuring a Job : Restartability](https://docs.spring.io/spring-batch/reference/job/configuring-job.html#restartability)

```hint
Dans l'éditeur, allez à la ligne 12346 (Ctrl+G dans VS Code, Ctrl+G ou Cmd+L dans IntelliJ IDEA) et retirez un `0` à `310000`. Puis rejouez exactement la commande de 06.1 : pas de `rm -rf data`, pas d'autre paramètre.
```

Le contrôle suivant lit **votre** base, celle du dossier du lab : il y cherche les exécutions de l'instance de décembre, la position de reprise et les doublons.

```verify
D=~/byte-layers/java/contacts-batch
cd "$D" || exit 1
grep -q ";310000;" input/contacts-2026-12.csv && { echo "La ligne 12346 de input/contacts-2026-12.csv a encore le code postal 310000 : corrigez-le en 31000."; exit 1; }
[ -f data/contacts.mv.db ] || { echo "La base data/contacts.mv.db n'existe pas : rejouez 05.2 puis 06.1."; exit 1; }
q() { java -cp tools/h2.jar org.h2.tools.Shell -url jdbc:h2:file:./data/contacts -user sa -sql "$1" | sed -n 2p | sed 's/ *$//'; }
S=$(q "SELECT LISTAGG(e.STATUS, ',') WITHIN GROUP (ORDER BY e.JOB_EXECUTION_ID) FROM BATCH_JOB_EXECUTION e JOIN BATCH_JOB_EXECUTION_PARAMS p ON p.JOB_EXECUTION_ID = e.JOB_EXECUTION_ID WHERE p.PARAMETER_NAME = 'input.file' AND p.PARAMETER_VALUE = 'input/contacts-2026-12.csv'")
case "$S" in FAILED*COMPLETED) ;; *) echo "L'instance de décembre doit avoir une exécution FAILED puis une COMPLETED ; trouvé : ${S:-aucune}. Relancez la commande de 06.1, sans effacer data."; exit 1;; esac
I=$(q "SELECT COUNT(DISTINCT e.JOB_INSTANCE_ID) FROM BATCH_JOB_EXECUTION e JOIN BATCH_JOB_EXECUTION_PARAMS p ON p.JOB_EXECUTION_ID = e.JOB_EXECUTION_ID WHERE p.PARAMETER_VALUE = 'input/contacts-2026-12.csv'")
[ "$I" = "1" ] || { echo "Les lancements de décembre devraient viser une seule JobInstance ; trouvé : $I."; exit 1; }
R=$(q "SELECT s.READ_COUNT FROM BATCH_STEP_EXECUTION s JOIN BATCH_JOB_EXECUTION_PARAMS p ON p.JOB_EXECUTION_ID = s.JOB_EXECUTION_ID WHERE p.PARAMETER_VALUE = 'input/contacts-2026-12.csv' AND s.STEP_NAME = 'importStep' AND s.STATUS = 'COMPLETED'")
[ "$R" = "8000" ] || { echo "L'exécution qui a terminé décembre devrait avoir lu 8000 contacts, ceux d'après la reprise ; elle en a lu $R."; exit 1; }
DUP=$(q "SELECT COUNT(*) - COUNT(DISTINCT email) FROM contact")
[ "$DUP" = "0" ] || { echo "La table contact a $DUP doublons d'adresse."; exit 1; }
DEC=$(q "SELECT COUNT(*) FROM contact WHERE CAST(REGEXP_SUBSTR(email, '[0-9]+(?=@)') AS INT) > 20000")
[ "$DEC" = "20000" ] || { echo "La table contact devrait avoir les 20000 contacts de décembre ; elle en a $DEC."; exit 1; }
echo "Décembre a repris au contact 12 001 : 8 000 lus à la reprise, 20 000 contacts en base, aucun doublon."
```

````solution
La correction, puis la relance, écrites par des commandes :

```bash
cd ~/byte-layers/java/contacts-batch && perl -pi -e 's/;310000;/;31000;/' input/contacts-2026-12.csv && ./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-12.csv
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `perl -pi -e '…' fichier` | modifie le fichier sur place : `-p` passe chaque ligne dans l'expression, `-i` réécrit le fichier |
> | `s/;310000;/;31000;/` | remplace `;310000;` par `;31000;` ; les points-virgules évitent de toucher un autre champ |
> | `&& ./mvnw …` | relance le job seulement si la correction a réussi |
````

Le journal de la relance ressemble à un lancement ordinaire : mêmes paramètres, `Executing step: [importStep]`, puis `status: [COMPLETED]`. La différence est dans le JobRepository :

Vos deux requêtes, celle de 03.1 et celle de 06.1, le montrent :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/executions.sql)" && ./sql "$(cat queries/steps.sql)"
```

Trois exécutions de job, et leurs steps :

```text
JOB_NAME          | JOB_INSTANCE_ID | JOB_EXECUTION_ID | STATUS
importContactsJob | 1               | 1                | COMPLETED
importContactsJob | 2               | 2                | FAILED
importContactsJob | 2               | 3                | COMPLETED
(3 rows, 15 ms)
STEP_EXECUTION_ID | JOB_EXECUTION_ID | STATUS    | READ_COUNT | WRITE_COUNT | COMMIT_COUNT | ROLLBACK_COUNT
1                 | 1                | COMPLETED | 19998      | 19993       | 40           | 0
2                 | 2                | FAILED    | 12500      | 12000       | 24           | 1
3                 | 3                | COMPLETED | 8000       | 8000        | 16           | 0
(3 rows, 11 ms)
```

L'exécution 3 appartient à l'instance 2, celle de décembre : c'est une **reprise** (*restart*), pas un nouvel import. Son step a lu **8 000** contacts, pas 20 000 : il a sauté les 12 000 déjà validés et repris au contact 12 001, celui qui ouvrait le chunk annulé. 12 000 + 8 000 : décembre est complet. Reste à prouver qu'aucun contact n'est écrit deux fois.

🚧 **À écrire** : dans `queries/duplicates.sql`, une requête qui renvoie, sur une seule ligne, **deux nombres** : le nombre de lignes de la table `contact`, et le nombre d'adresses `email` distinctes. S'ils sont égaux, il n'y a pas de doublon. Jouez-la avec `./sql "$(cat queries/duplicates.sql)"`.

📖 [H2 : COUNT](https://www.h2database.com/html/functions-aggregate.html#count)

```hint
`COUNT(*)` compte les lignes, `COUNT(DISTINCT email)` les valeurs différentes : `SELECT COUNT(*) AS LIGNES, COUNT(DISTINCT email) AS ADRESSES FROM contact;`
```

Le contrôle suivant joue votre requête et compare les deux nombres :

```verify
D=~/byte-layers/java/contacts-batch
cd "$D" || exit 1
[ -f queries/duplicates.sql ] || { echo "Il manque le fichier queries/duplicates.sql à la racine du projet."; exit 1; }
O=$(./sql "$(cat queries/duplicates.sql)")
echo "$O" | grep -q "^Error" && { echo "La requête est refusée par H2 :"; echo "$O" | head -2; exit 1; }
echo "$O" | grep -q "(1 row" || { echo "La requête doit renvoyer une seule ligne. Sortie :"; echo "$O"; exit 1; }
L=$(echo "$O" | sed -n 2p | tr -d ' ')
[ "$L" = "39993|39993" ] || { echo "Attendu sur la ligne de résultat : 39993 lignes et 39993 adresses distinctes. Trouvé : $L"; exit 1; }
echo "Votre requête le prouve : 39 993 lignes, 39 993 adresses distinctes, aucun doublon."
```

````solution
`queries/duplicates.sql` :

```sql
SELECT COUNT(*) AS LIGNES, COUNT(DISTINCT email) AS ADRESSES FROM contact;
```

La même chose, écrite par une commande :

```bash
cd ~/byte-layers/java/contacts-batch && mkdir -p queries && cat > queries/duplicates.sql <<'EOF'
SELECT COUNT(*) AS LIGNES, COUNT(DISTINCT email) AS ADRESSES FROM contact;
EOF
```
````

Jouée sur la base, la requête renvoie les deux nombres :

```exec
cd ~/byte-layers/java/contacts-batch && ./sql "$(cat queries/duplicates.sql)"
```

Les deux nombres sont égaux, chaque adresse n'est donc écrite qu'une fois :

```text
LIGNES | ADRESSES
39993  | 39993
(1 row, 48 ms)
```

19 993 contacts de novembre et 20 000 de décembre, chacun une seule fois.

> **🧪 Manip — la même reprise, sans gestionnaire de transactions**
>
> La documentation de Spring Batch le dit : sans `transactionManager(…)`, le step d'un `chunk(…)` prend un `ResourcelessTransactionManager`, qui ne gère aucune transaction réelle. Voyez ce que cela coûte, sur une copie du projet.
>
> 1. Copiez le projet, repartez d'une base vide et du fichier de décembre non corrigé :
>    `cp -R ~/byte-layers/java/contacts-batch ~/byte-layers/java/contacts-batch-sans-tx && cd ~/byte-layers/java/contacts-batch-sans-tx && rm -rf data && cp ~/byte-layers/java/courses-java/spring-batch-import-lab/kit/data/contacts-2026-12.csv input/`
> 2. Dans `ImportJobConfig.java` de la copie, supprimez la ligne `.transactionManager(transactionManager)` du step.
> 3. Lancez l'import de décembre (`./mvnw -q spring-boot:run -Dspring-boot.run.arguments=input.file=input/contacts-2026-12.csv`), puis `./sql "SELECT COUNT(*) FROM contact"`.
> 4. Corrigez la ligne 12346 et relancez la même commande.
>
> *Observé : après la panne, la table a **12 499** contacts, alors que `WRITE_COUNT` en annonce 12 000. Sans transaction, chaque `INSERT` du lot a été validé tout seul : les 499 contacts valides du 25ᵉ chunk sont restés en base, et le « rollback » n'a rien annulé. La reprise relit le chunk depuis le contact 12 001 et échoue à son tour, en `FAILED` : `DuplicateKeyException`, sur l'index unique de `email`.*
>
> Supprimez la copie : `rm -rf ~/byte-layers/java/contacts-batch-sans-tx`.

📖 [Configuring a Step : le gestionnaire de transactions](https://docs.spring.io/spring-batch/reference/step/chunk-oriented-processing/configuring.html) · [`ChunkOrientedStepBuilder.transactionManager`](https://docs.spring.io/spring-batch/reference/api/org/springframework/batch/core/step/builder/ChunkOrientedStepBuilder.html#transactionManager%28org.springframework.transaction.PlatformTransactionManager%29)

> ⚖️ **Et un worker maison sur une file RabbitMQ ?** Un consommateur de file, avec Spring AMQP par exemple, traite les messages un par un : l'accusé de réception (*ack*) dit qu'un message est fait, la file garde le reste, une erreur fait redélivrer le message ou l'envoie dans une file de rejet (*dead letter queue*). C'est le bon outil pour un flux continu d'événements indépendants.
>
> Pour un lot qui a un début et une fin, il manque à la file ce que vous venez d'utiliser : une **identité du traitement** (la JobInstance « décembre ») qui refuse de recharger un fichier fait, des **compteurs** lus, écrits, ignorés, une **limite d'erreurs**, une **transaction par paquet** et une **reprise** à la position notée. Sur une file, tout cela s'écrit à la main : une table de suivi, des insertions idempotentes, le décompte des rejets.
>
> Les deux se combinent quand un seul processus ne suffit plus : Spring Batch répartit un step sur plusieurs processus, en *remote chunking* (le manager lit et envoie les chunks à des workers qui les traitent et les écrivent) ou en *remote partitioning* (chaque worker exécute le step entier sur sa part des données). Les messages passent par Spring Integration, sur JMS ou AMQP, donc sur RabbitMQ, et le JobRepository reste la mémoire commune. 📖 [Remote Chunking](https://docs.spring.io/spring-batch/reference/spring-batch-integration/externalizing-execution.html#remote-chunking) · [Remote Partitioning](https://docs.spring.io/spring-batch/reference/spring-batch-integration/externalizing-execution.html#remote-partitioning) · [Scaling and Parallel Processing](https://docs.spring.io/spring-batch/reference/scalability.html#remoteChunking)

> ⚖️ **Un job `FAILED`, un code de sortie 0.** L'application de décembre s'est arrêtée normalement, avec le code de sortie 0, alors que le job a échoué : la méthode `main` générée ne transmet pas le statut du job. Un ordonnanceur (cron, Control-M, un pipeline) ne verrait pas la panne. En écrivant `System.exit(SpringApplication.exit(SpringApplication.run(ContactsBatchApplication.class, args)))`, le code de sortie suit le job : essayé sur ce projet, la panne de décembre sort avec le code 5. 📖 [Spring Boot : Application Exit](https://docs.spring.io/spring-boot/reference/features/spring-application.html#features.spring-application.application-exit) · [Spring Batch : Exit Codes](https://docs.spring.io/spring-batch/reference/job/running.html#exitCodes)
