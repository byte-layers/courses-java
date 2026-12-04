---
title: "08 - À vous : deux agrégats derrière une API Spring Boot"
description: "Partie moins guidée : générer un projet Spring Boot, y ajouter Tablesaw, charger le fichier une fois au démarrage dans un service, et exposer deux agrégats en JSON, les naissances d'un prénom par décennie et le palmarès d'une année, par un @RestController. Puis tout nettoyer."
---

Une analyse devient utile quand d'autres peuvent l'interroger. Cette étape met deux agrégats des étapes précédentes derrière une API REST : les naissances d'un prénom **par décennie** (04 et 05.2) et le **palmarès d'une année** (03 et 05.1). Elle est **moins guidée** : vous connaissez les bases de Spring Boot, et chaque geste Tablesaw a déjà été écrit ; il n'y a ni squelette ni `TODO`, seulement ce que l'API doit répondre. La première section est un **support**, les deux suivantes des **objectifs**.

## 08.1 - Générer le projet

Le projet `names-api` est généré par Spring Initializr, avec la seule dépendance `web`, dans `~/byte-layers/java/names-api` :

```exec
mkdir -p ~/byte-layers/java && cd ~/byte-layers/java && curl -s https://start.spring.io/starter.zip -d type=maven-project -d language=java -d bootVersion=4.2.0 -d javaVersion=25 -d groupId=com.example -d artifactId=names-api -d name=names-api -d packageName=com.example.namesapi -d dependencies=web -o names-api.zip && unzip -q names-api.zip -d names-api && rm names-api.zip && ls names-api
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `curl -s https://start.spring.io/starter.zip` | appelle l'API de Spring Initializr, sans barre de progression |
> | `-d bootVersion=4.2.0 -d javaVersion=25` | Spring Boot 4.2.0, compilé en Java 25 |
> | `-d groupId=… -d artifactId=names-api -d packageName=com.example.namesapi` | les coordonnées Maven et le paquet racine |
> | `-d dependencies=web` | le starter web : Spring MVC, Tomcat et Jackson pour le JSON |
> | `-o names-api.zip && unzip -q … -d names-api && rm names-api.zip` | enregistre l'archive, la décompresse dans `names-api`, puis la supprime |

📖 [Spring Initializr](https://start.spring.io)

## 08.2 - Ajouter Tablesaw au projet

<!-- goal: install -->

Le projet généré ne connaît pas Tablesaw.

🚧 **À écrire** : ajoutez la dépendance `tech.tablesaw:tablesaw-core`, version `0.44.4`, la même que dans le kit, au `pom.xml` de `names-api`. Spring Boot ne gère pas la version de Tablesaw : elle s'écrit dans la dépendance.

📖 [Maven : Dependency Mechanism](https://maven.apache.org/guides/introduction/introduction-to-dependency-mechanism.html#Introduction_to_the_Dependency_Mechanism) · [tablesaw-core 0.44.4 sur Maven Central](https://central.sonatype.com/artifact/tech.tablesaw/tablesaw-core/0.44.4)

```hint
Dans `<dependencies>`, un bloc `<dependency>` avec `<groupId>tech.tablesaw</groupId>`, `<artifactId>tablesaw-core</artifactId>` et `<version>0.44.4</version>`.
```

Le contrôle suivant lit le `pom.xml` et résout ses dépendances :

```verify
D=~/byte-layers/java/names-api
[ -f "$D/pom.xml" ] || { echo "Il n'y a pas de pom.xml dans $D : relancez la génération de 08.1."; exit 1; }
grep -B1 -A1 "<artifactId>tablesaw-core</artifactId>" "$D/pom.xml" | grep -q "<groupId>tech.tablesaw</groupId>" || { echo "Le pom.xml n'a pas la dépendance tech.tablesaw:tablesaw-core."; exit 1; }
grep -A1 "<artifactId>tablesaw-core</artifactId>" "$D/pom.xml" | grep -q "<version>0.44.4</version>" || { echo "La dépendance tablesaw-core doit avoir la version 0.44.4."; exit 1; }
cd "$D" && OUT=$(./mvnw -q dependency:tree -Dincludes=tech.tablesaw 2>&1) || { echo "Maven ne résout pas les dépendances :"; echo "$OUT" | grep ERROR | head -3; exit 1; }
echo "Tablesaw 0.44.4 est une dépendance de names-api."
```

````solution
`pom.xml` :

```xml
		<dependency>
			<groupId>tech.tablesaw</groupId>
			<artifactId>tablesaw-core</artifactId>
			<version>0.44.4</version>
		</dependency>
```

La même chose, écrite par une commande, qui insère le bloc juste après la première balise `<dependencies>` :

```bash
cd ~/byte-layers/java/names-api && perl -0pi -e 's#<dependencies>#<dependencies>\n\t\t<dependency>\n\t\t\t<groupId>tech.tablesaw</groupId>\n\t\t\t<artifactId>tablesaw-core</artifactId>\n\t\t\t<version>0.44.4</version>\n\t\t</dependency>#' pom.xml
```
````

## 08.3 - Exposer deux agrégats

<!-- goal: implement, run, observe -->

L'API a deux routes, sur le port **8483** :

| Route | Réponse |
|---|---|
| `GET /api/names/{name}/decades` | les naissances du prénom, par décennie croissante : `[{"decade":1950,"births":41}, …]` ; le prénom s'accepte en minuscules |
| `GET /api/years/{year}/top` | les 10 prénoms les plus donnés cette année-là : `[{"name":"GABRIEL","sex":1,"births":4885}, …]` |

Les contraintes, qui reprennent les décisions des étapes précédentes :

- le fichier `dpt2022.csv` de l'étape 01 est lu **une seule fois**, au démarrage, dans un bean `@Service`, avec les options de `BirthNames` (séparateur, valeurs manquantes, `dpt` en texte, UTF-8) ;
- les lignes `_PRENOMS_RARES` et les lignes incomplètes sont retirées, comme en 05.2 : ces agrégats sont par décennie et par année ;
- le chemin du fichier vient de la configuration, une propriété `names.file` de `application.properties`, injectée avec `@Value` ; il s'écrit à partir de la variable d'environnement `HOME` : `${HOME}/byte-layers/java/dataframes/data/dpt2022.csv` ;
- les réponses sont des records Java, `DecadeCount(int decade, long births)` et `NameCount(String name, int sex, long births)`, que Jackson écrit en JSON ;
- la colonne `Sum [nombre]` est un `DOUBLE` : convertissez-la en `long` pour les records.

Vous écrivez `NamesService.java`, `DecadeCount.java`, `NameCount.java` et `NamesController.java` dans `src/main/java/com/example/namesapi`, et vous complétez `src/main/resources/application.properties`, qui est de la configuration et non le sujet :

```properties
spring.application.name=names-api
names.file=${HOME}/byte-layers/java/dataframes/data/dpt2022.csv
server.port=8483
```

`${HOME}` est résolu par Spring à partir des variables d'environnement, comme toute propriété.

📖 [Spring Boot : Property Placeholders](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.files.property-placeholders) · [Spring : `@Value`](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/value-annotations.html) · [Spring MVC : URI patterns](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-requestmapping.html#mvc-ann-requestmapping-uri-templates) · [Tablesaw : Tables](https://jtablesaw.github.io/tablesaw/userguide/tables#getting-table-metadata)

```hint
Le constructeur du service reçoit `@Value("${names.file}") String file`, lit la table comme `BirthNames` le fait avec ce chemin, applique `dropWhere` puis `dropRowsWithMissingValues`, et ajoute la colonne `decennie` de 04.1. La méthode des décennies filtre sur `name.toUpperCase()`, puis `summarize("nombre", sum).by("decennie").sortOn("decennie")`, et, pour passer d'une `Table` à une liste, `Table.stream()` rend un flux de `Row` dont `getInt`, `getDouble` et `getString` lisent une case : `stream().map(row -> new DecadeCount(row.getInt("decennie"), (long) row.getDouble("Sum [nombre]"))).toList()`. Le contrôleur : `@RestController`, `@RequestMapping("/api")`, deux `@GetMapping` avec `@PathVariable`, et le service injecté par constructeur.
```

Lancez l'application depuis `~/byte-layers/java/names-api` ; elle occupe son terminal :

```bash
cd ~/byte-layers/java/names-api && ./mvnw spring-boot:run
```

Quand le journal affiche `Started NamesApiApplication`, ouvrez un second terminal et interrogez les deux routes :

```bash
curl -s localhost:8483/api/names/kevin/decades
curl -s localhost:8483/api/years/2022/top
```

Dans le second terminal, les deux réponses arrivent en JSON :

```text
[{"decade":1950,"births":41},{"decade":1960,"births":71},{"decade":1970,"births":1700},{"decade":1980,"births":43801},{"decade":1990,"births":83879},{"decade":2000,"births":19877},{"decade":2010,"births":1965},{"decade":2020,"births":250}]
[{"name":"GABRIEL","sex":1,"births":4885},{"name":"LÉO","sex":1,"births":4078},{"name":"RAPHAËL","sex":1,"births":3794},…]
```

Les 41 KEVIN des années 1950 sont ceux du tableau croisé de 05.2. Trois choses à regarder dans le journal et les réponses :

- le démarrage prend quelques secondes de plus qu'une application vide : c'est la lecture des 3,8 millions de lignes, faite une fois, avant que Tomcat ne réponde ; chaque requête ne fait ensuite qu'un filtre et un `summarize` en mémoire ;
- le journal affiche `WARNING: A terminally deprecated method in sun.misc.Unsafe has been called`, venu de `classgraph`, une dépendance de Tablesaw : c'est l'avertissement que le `pom.xml` du kit traitait avec `--sun-misc-unsafe-memory-access=allow` (étape 01). Ici, la même option se passerait par `-Dspring-boot.run.jvmArguments=--sun-misc-unsafe-memory-access=allow` ([paramètre `jvmArguments` du plugin](https://docs.spring.io/spring-boot/maven-plugin/run.html#run.run-goal.parameter-details.jvm-arguments)) ; l'avertissement n'empêche rien de fonctionner ;
- un prénom inconnu rend `[]` avec le code 200, et une année qui n'est pas un nombre (`/api/years/abc/top`) rend 400 : Spring refuse de convertir `abc` en `int`.

Arrêtez l'application avec `Ctrl+C`.

Le contrôle suivant construit le jar dans une copie du projet, le lance sur le port 8484, interroge les deux routes, puis l'arrête :

```verify
D=~/byte-layers/java/names-api
[ -f "$D/src/main/java/com/example/namesapi/NamesController.java" ] || { echo "Il manque NamesController.java dans src/main/java/com/example/namesapi."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && cd "$T"
OUT=$(./mvnw -q package -DskipTests 2>&1) || { cd / && rm -rf "$T"; echo "names-api ne compile pas :"; echo "$OUT" | grep -E "ERROR.*\.java" | head -5; exit 1; }
JAR=$(ls target/names-api-*.jar | grep -v original | head -1)
java -jar "$JAR" --server.port=8484 > "$T/app.log" 2>&1 &
PID=$!
for i in $(seq 1 40); do curl -fs localhost:8484/api/years/2022/top > /dev/null && break; kill -0 $PID 2>/dev/null || break; sleep 1; done
DEC=$(curl -s localhost:8484/api/names/kevin/decades)
TOP=$(curl -s localhost:8484/api/years/2022/top)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
LOG=$(grep -E "ERROR|Exception" "$T/app.log" | head -3)
cd / && rm -rf "$T"
[ -n "$TOP" ] || { echo "L'application ne répond pas sur /api/years/2022/top :"; echo "$LOG"; exit 1; }
echo "$DEC" | grep -q '^\[{"decade":1950,"births":41},{"decade":1960,"births":71}' || { echo "/api/names/kevin/decades doit commencer par [{\"decade\":1950,\"births\":41},{\"decade\":1960,\"births\":71} ; on lit : $(echo "$DEC" | head -c 120)"; exit 1; }
echo "$DEC" | grep -q '{"decade":2020,"births":250}\]$' || { echo "La dernière décennie de KEVIN doit être {\"decade\":2020,\"births\":250}."; exit 1; }
echo "$TOP" | grep -q '^\[{"name":"GABRIEL","sex":1,"births":4885},{"name":"LÉO","sex":1,"births":4078}' || { echo "/api/years/2022/top doit commencer par GABRIEL (4885) puis LÉO (4078) ; on lit : $(echo "$TOP" | head -c 120)"; exit 1; }
[ "$(echo "$TOP" | grep -o '"name"' | wc -l | tr -d ' ')" = "10" ] || { echo "/api/years/2022/top doit rendre 10 prénoms."; exit 1; }
echo "L'API répond : KEVIN par décennie, et le palmarès 2022 mené par GABRIEL."
```

````solution
`application.properties` est donné dans la consigne ; la commande en bas de la solution l'écrit aussi.

`src/main/java/com/example/namesapi/DecadeCount.java` :

```java
package com.example.namesapi;

public record DecadeCount(int decade, long births) {
}
```

`src/main/java/com/example/namesapi/NameCount.java` :

```java
package com.example.namesapi;

public record NameCount(String name, int sex, long births) {
}
```

`src/main/java/com/example/namesapi/NamesService.java` :

```java
package com.example.namesapi;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

@Service
public class NamesService {

    private final Table names;

    public NamesService(@Value("${names.file}") String file) {
        CsvReadOptions options = CsvReadOptions
                .builder(new Source(new File(file), StandardCharsets.UTF_8))
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        Table all = Table.read().csv(options);
        names = all.dropWhere(all.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"))
                .dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(y -> y / 10 * 10).setName("decennie"));
    }

    public List<DecadeCount> decades(String name) {
        Table one = names.where(names.stringColumn("preusuel").isEqualTo(name.toUpperCase()));
        Table byDecade = one.summarize("nombre", sum).by("decennie").sortOn("decennie");
        return byDecade.stream()
                .map(row -> new DecadeCount(row.getInt("decennie"), (long) row.getDouble("Sum [nombre]")))
                .toList();
    }

    public List<NameCount> top(int year) {
        Table oneYear = names.where(names.intColumn("annais").isEqualTo(year));
        Table byName = oneYear.summarize("nombre", sum).by("preusuel", "sexe")
                .sortDescendingOn("Sum [nombre]").first(10);
        return byName.stream()
                .map(row -> new NameCount(row.getString("preusuel"), row.getInt("sexe"),
                        (long) row.getDouble("Sum [nombre]")))
                .toList();
    }
}
```

`src/main/java/com/example/namesapi/NamesController.java` :

```java
package com.example.namesapi;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class NamesController {

    private final NamesService service;

    public NamesController(NamesService service) {
        this.service = service;
    }

    @GetMapping("/names/{name}/decades")
    public List<DecadeCount> decades(@PathVariable String name) {
        return service.decades(name);
    }

    @GetMapping("/years/{year}/top")
    public List<NameCount> top(@PathVariable int year) {
        return service.top(year);
    }
}
```

La même chose, écrite par une commande :

```bash
P=~/byte-layers/java/names-api/src/main
cat > $P/resources/application.properties <<'EOF'
spring.application.name=names-api
names.file=${HOME}/byte-layers/java/dataframes/data/dpt2022.csv
server.port=8483
EOF
J=$P/java/com/example/namesapi
cat > $J/DecadeCount.java <<'EOF'
package com.example.namesapi;

public record DecadeCount(int decade, long births) {
}
EOF
cat > $J/NameCount.java <<'EOF'
package com.example.namesapi;

public record NameCount(String name, int sex, long births) {
}
EOF
cat > $J/NamesService.java <<'EOF'
package com.example.namesapi;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Map;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

@Service
public class NamesService {

    private final Table names;

    public NamesService(@Value("${names.file}") String file) {
        CsvReadOptions options = CsvReadOptions
                .builder(new Source(new File(file), StandardCharsets.UTF_8))
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        Table all = Table.read().csv(options);
        names = all.dropWhere(all.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"))
                .dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(y -> y / 10 * 10).setName("decennie"));
    }

    public List<DecadeCount> decades(String name) {
        Table one = names.where(names.stringColumn("preusuel").isEqualTo(name.toUpperCase()));
        Table byDecade = one.summarize("nombre", sum).by("decennie").sortOn("decennie");
        return byDecade.stream()
                .map(row -> new DecadeCount(row.getInt("decennie"), (long) row.getDouble("Sum [nombre]")))
                .toList();
    }

    public List<NameCount> top(int year) {
        Table oneYear = names.where(names.intColumn("annais").isEqualTo(year));
        Table byName = oneYear.summarize("nombre", sum).by("preusuel", "sexe")
                .sortDescendingOn("Sum [nombre]").first(10);
        return byName.stream()
                .map(row -> new NameCount(row.getString("preusuel"), row.getInt("sexe"),
                        (long) row.getDouble("Sum [nombre]")))
                .toList();
    }
}
EOF
cat > $J/NamesController.java <<'EOF'
package com.example.namesapi;

import java.util.List;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api")
public class NamesController {

    private final NamesService service;

    public NamesController(NamesService service) {
        this.service = service;
    }

    @GetMapping("/names/{name}/decades")
    public List<DecadeCount> decades(@PathVariable String name) {
        return service.decades(name);
    }

    @GetMapping("/years/{year}/top")
    public List<NameCount> top(@PathVariable int year) {
        return service.top(year);
    }
}
EOF
```
````

## Ce qu'il faut retenir

| Geste | Tablesaw | pandas | SQL (DuckDB) |
|---|---|---|---|
| charger un CSV | `Table.read().csv(CsvReadOptions…)` | `pd.read_csv(…)` | `from read_csv('…')` |
| imposer un type | `columnTypesPartial(Map.of("dpt", STRING))` | `dtype={"dpt": str}` | `types = {'dpt': 'VARCHAR'}` |
| filtrer | `t.where(t.intColumn("annais").isEqualTo(2022))` | `df[df["annais"] == 2022]` | `where annais = 2022` |
| trier | `sortDescendingOn("nombre")` | `sort_values("nombre", ascending=False)` | `order by nombre desc` |
| colonne calculée | `map(…)` puis `addColumns` | `df["x"] = …` | `select …, annais // 10 * 10` |
| valeurs manquantes | `missingValueCounts()`, `dropRowsWithMissingValues()` | `isna().sum()`, `dropna()` | `count(*) - count(col)`, `where col is not null` |
| total par groupe | `summarize("nombre", sum).by("preusuel")` | `groupby("preusuel")["nombre"].sum()` | `group by preusuel` |
| tableau croisé | `pivot(…)` | `pivot_table(…)` | `pivot` |
| jointure | `joinOn("dpt").with(b).rightJoinColumns("DEP")` | `merge(b, left_on=…, right_on=…)` | `join b on …` |
| écrire un CSV | `write().csv(…)` | `to_csv(…)` | `copy … to '…'` |

- Un **dataframe** est une table rangée par colonnes typées ; les types se déduisent d'un échantillon, et un identifiant numérique (`dpt`) s'impose en texte pour ne pas perdre ses zéros.
- Lire un fichier, c'est aussi choisir son **séparateur**, ses **valeurs manquantes** et son **encodage** : Tablesaw ne devine pas toujours juste.
- Une valeur manquante se **propage** ; la supprimer retire ici 10 % des naissances : on décide selon la question.
- Une **jointure interne** perd en silence les lignes sans correspondance ; la **jointure externe gauche** les montre.
- Une table Tablesaw tient **entière dans le tas** ; DuckDB lit le fichier et ne rend que le résultat.

📖 Les formes SQL de la dernière colonne : [`read_csv` et son option `types`](https://duckdb.org/docs/2.0/data/csv/overview.html#parameters) · [`PIVOT`](https://duckdb.org/docs/2.0/sql/statements/pivot.html#simplified-pivot-syntax) · [`COPY … TO`](https://duckdb.org/docs/2.0/sql/statements/copy.html#copy--to)

```acknowledge
J'ai relu le tableau des équivalences.
```

## 🧹 Nettoyage

Arrêtez l'application si elle tourne encore (`Ctrl+C`). Les deux projets et les données téléchargées sont dans `~/byte-layers/java` ; supprimez-les si vous n'en avez plus besoin :

```exec
rm -rf ~/byte-layers/java/dataframes ~/byte-layers/java/names-api
```
