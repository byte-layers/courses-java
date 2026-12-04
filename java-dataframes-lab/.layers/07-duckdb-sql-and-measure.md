---
title: "07 - La même question en SQL avec DuckDB, puis mesurer"
description: "Écrire TopNamesSql : le palmarès des prénoms de l'étape 05, en une requête SQL que DuckDB exécute directement sur le fichier CSV, depuis JDBC, et dont le résultat revient dans une Table Tablesaw. Puis écrire Measure, chronométrer et peser les deux versions, et voir laquelle tient dans un tas de 64 Mo."
---

Le palmarès de l'étape 05 tient en trois gestes Tablesaw : charger, retirer `_PRENOMS_RARES`, `summarize ... by`. Vous connaissez une autre façon de poser la même question : une requête SQL avec `GROUP BY`. **DuckDB** est une base SQL qui tourne **dans votre processus**, sans serveur à installer, et qui sait lire un fichier CSV comme une table. Le pilote JDBC est déjà dans le `pom.xml` du kit (`duckdb_jdbc`). Les deux sections sont des **objectifs**.

## 07.1 - Interroger le CSV en SQL, depuis JDBC

<!-- goal: implement, run, observe -->

Trois éléments sont propres à DuckDB, le reste est du JDBC et du SQL que vous connaissez :

| Geste | DuckDB | Tablesaw | pandas |
|---|---|---|---|
| ouvrir une base en mémoire | `DriverManager.getConnection("jdbc:duckdb:")` | | |
| lire un CSV comme une table | `from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])` | `Table.read().csv(...)` | `pd.read_csv(..., na_values=[...])` |
| total par groupe | `select preusuel, sexe, sum(nombre) … group by preusuel, sexe` | `summarize("nombre", sum).by("preusuel", "sexe")` | `df.groupby(["preusuel", "sexe"])["nombre"].sum()` |
| un `ResultSet` vers une `Table` | | `Table.read().db(rows, "top")` | `pd.read_sql(...)` |

L'URL `jdbc:duckdb:`, sans nom de fichier, ouvre une base **en mémoire**, qui disparaît à la fermeture de la connexion. `read_csv` détecte seul le séparateur et les types ; l'option `nullstr` joue le rôle de `missingValueIndicator`. Sur ce fichier, DuckDB trouve le `;`, et un `DESCRIBE` de la requête montre les types qu'il a choisis : `sexe`, `annais` et `nombre` en `BIGINT`, `preusuel` et `dpt` en `VARCHAR`. `dpt` reste du texte sans qu'on le lui demande ; c'est un constat sur ce fichier, que la documentation ne promet pas : si votre code en dépend, imposez le type avec l'option `types`.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/TopNamesSql.java` à partir de ce squelette.

```java
package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        // TODO : sql, un bloc de texte """ : les 10 couples preusuel, sexe
        // qui ont le plus de naissances (sum(nombre) as total), lus par
        // read_csv sur data/dpt2022.csv avec nullstr = ['XXXX', 'XX'],
        // sans la ligne _PRENOMS_RARES, triés par total décroissant
        // TODO : un try-with-resources : Connection par DriverManager sur
        // "jdbc:duckdb:", Statement, puis ResultSet par executeQuery(sql)
        // TODO : afficher Table.read().db(rows, "top")
    }
}
```

📖 [DuckDB : Opening a connection (Java)](https://duckdb.org/docs/2.0/clients/java/overview.html#opening-a-connection) · [DuckDB : paramètres de `read_csv`](https://duckdb.org/docs/2.0/data/csv/overview.html#parameters) · [DuckDB : détection des types](https://duckdb.org/docs/2.0/data/csv/auto_detection.html#type-detection) · [Tablesaw : Importing from a database](https://jtablesaw.github.io/tablesaw/userguide/importing_data#importing-from-a-database)

```hint
La requête : `select preusuel, sexe, sum(nombre) as total from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX']) where preusuel <> '_PRENOMS_RARES' group by preusuel, sexe order by total desc limit 10`. Puis `try (Connection connection = DriverManager.getConnection("jdbc:duckdb:"); Statement statement = connection.createStatement(); ResultSet rows = statement.executeQuery(sql)) { System.out.println(Table.read().db(rows, "top")); }`.
```

Lancez la classe avec `-Dmain=TopNamesSql`. Si votre requête écrit `sum(nombre)` tel quel, elle s'arrête :

```text
Exception in thread "main" java.lang.IllegalStateException: No column type found for 1111 as specified for column total
```

> ⚠️ **Piège — une somme trop grande pour JDBC.** Sur ce fichier, DuckDB rend `sum(nombre)` dans le type `HUGEINT`, un entier de 128 bits ([types entiers de DuckDB](https://duckdb.org/docs/2.0/sql/data_types/numeric.html#fixed-width-integer-types)). JDBC ne connaît pas d'entier aussi large : le pilote annonce la colonne avec le code `1111`, qui est [`java.sql.Types.OTHER`](https://docs.oracle.com/en/java/javase/25/docs/api/constant-values.html#java.sql.Types.OTHER), « un type propre à cette base », et Tablesaw ne sait pas en faire une colonne. Convertissez la somme en `bigint`, l'entier de 64 bits que JDBC lit comme un `long` : `sum(nombre)::bigint as total`.

Une fois la conversion faite :

```text
               top               
 preusuel  |  sexe  |   total   |
---------------------------------
    MARIE  |     2  |  2231909  |
     JEAN  |     1  |  1912567  |
   PIERRE  |     1  |   892207  |
   ...
    ALAIN  |     1  |   506965  |
```

Le même palmarès qu'en 05.1, au chiffre près, et la colonne `total` est déjà un entier. La différence est ailleurs : Tablesaw a chargé les 3,8 millions de lignes dans le tas Java avant de les grouper ; DuckDB a lu le fichier et n'a rendu à Java que les dix lignes du résultat.

Le contrôle suivant lance `TopNamesSql` et lit le palmarès :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/TopNamesSql.java" ] || { echo "Il manque TopNamesSql.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=TopNamesSql 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "TopNamesSql ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "_PRENOMS_RARES" && { echo "La ligne _PRENOMS_RARES doit être écartée par la clause where."; exit 1; }
echo "$OUT" | grep -qE "preusuel +\| +sexe +\| +total +\|" || { echo "On attend les colonnes preusuel, sexe, total."; exit 1; }
echo "$OUT" | grep -qE "^ *MARIE +\| +2 +\| +2231909 +\|" || { echo "La première ligne doit être MARIE, 2, 2231909 (somme convertie en bigint, tri décroissant)."; exit 1; }
echo "$OUT" | grep -qE "^ *ALAIN +\| +1 +\| +506965 +\|" || { echo "La dixième ligne doit être ALAIN, 1, 506965 (limit 10)."; exit 1; }
echo "DuckDB rend le même palmarès que Tablesaw, MARIE en tête."
```

````solution
`src/main/java/com/example/dataframes/TopNamesSql.java` :

```java
package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        String sql = """
                select preusuel, sexe, sum(nombre)::bigint as total
                from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])
                where preusuel <> '_PRENOMS_RARES'
                group by preusuel, sexe
                order by total desc
                limit 10
                """;
        try (Connection connection = DriverManager.getConnection("jdbc:duckdb:");
             Statement statement = connection.createStatement();
             ResultSet rows = statement.executeQuery(sql)) {
            System.out.println(Table.read().db(rows, "top"));
        }
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/TopNamesSql.java <<'EOF'
package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        String sql = """
                select preusuel, sexe, sum(nombre)::bigint as total
                from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])
                where preusuel <> '_PRENOMS_RARES'
                group by preusuel, sexe
                order by total desc
                limit 10
                """;
        try (Connection connection = DriverManager.getConnection("jdbc:duckdb:");
             Statement statement = connection.createStatement();
             ResultSet rows = statement.executeQuery(sql)) {
            System.out.println(Table.read().db(rows, "top"));
        }
    }
}
EOF
```
````

## 07.2 - Chronométrer et peser les deux versions

<!-- goal: implement, run, measure -->

Pour comparer, il faut deux nombres par version : le **temps** du programme entier, lecture comprise, et la **mémoire du tas Java** encore occupée à la fin. Deux classes standard les donnent, `System` pour le temps et `Runtime` pour la mémoire de la JVM. Un ramasse-miettes demandé juste avant la mesure évite de compter les objets déjà abandonnés.

📖 [`System.nanoTime`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/System.html#nanoTime%28%29) · [`Runtime.totalMemory`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Runtime.html#totalMemory%28%29) · [`Runtime.freeMemory`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/lang/Runtime.html#freeMemory%28%29)

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/Measure.java`, appelé à la fin de `TopNames` et de `TopNamesSql`.

```java
package com.example.dataframes;

public class Measure {
    public static void report(String label, long start) {
        // TODO : ms, le temps écoulé depuis start, en millisecondes,
        // avec System.nanoTime()
        // TODO : usedMb, le tas occupé en Mo après un ramasse-miettes,
        // avec System.gc(), totalMemory() et freeMemory()
        // TODO : afficher une ligne au format
        // <label> : <ms> ms, <usedMb> Mo de tas occupés
    }
}
```

Dans `src/main/java/com/example/dataframes/TopNames.java` et `src/main/java/com/example/dataframes/TopNamesSql.java`, mesurez `main` du début à la fin avec `Measure.report`, sous les libellés `DuckDB` et `Tablesaw, <nombre de lignes> lignes en mémoire`.

```hint
`totalMemory()` est le tas réservé par la JVM, `freeMemory()` sa partie libre : la différence est le tas occupé. `long ms = (System.nanoTime() - start) / 1_000_000;`, puis `Runtime runtime = Runtime.getRuntime(); System.gc(); long usedMb = (runtime.totalMemory() - runtime.freeMemory()) / 1_000_000;` et `System.out.println(label + " : " + ms + " ms, " + usedMb + " Mo de tas occupés");`. Dans `TopNames` et `TopNamesSql`, la première ligne de `main` est `long start = System.nanoTime();`, et la dernière `Measure.report("DuckDB", start);` ou `Measure.report("Tablesaw, " + names.rowCount() + " lignes en mémoire", start);`.
```

Lancez les deux classes, l'une après l'autre :

```bash
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec -Dmain=TopNames
./mvnw -q compile exec:exec -Dmain=TopNamesSql
```

Sur la machine de test (les temps varient d'un lancement à l'autre) :

```text
Tablesaw, 3835767 lignes en mémoire : 4917 ms, 136 Mo de tas occupés
DuckDB : 2657 ms, 6 Mo de tas occupés
```

La table Tablesaw occupe **136 Mo** de tas pour un fichier de 81 Mo : 3,8 millions de valeurs par colonne, rangées en tableaux typés. DuckDB laisse le tas presque vide. Attention à ce que ce nombre ne dit pas : DuckDB est écrit en C++ et travaille dans la **mémoire native** du processus, hors du tas Java, que `Runtime` ne voit pas. La comparaison honnête est « ce que chaque version demande au tas Java », pas « ce que chaque version consomme ».

> **🧪 Manip — un tas de 64 Mo**
>
> Le `pom.xml` du kit passe `-Xmx${heap}` à la JVM, `1g` par défaut. Relancez les deux classes avec un tas de 64 Mo :
>
> ```bash
> ./mvnw -q compile exec:exec -Dmain=TopNames -Dheap=64m
> ./mvnw -q compile exec:exec -Dmain=TopNamesSql -Dheap=64m
> ```
>
> *Observé : `TopNames` s'arrête pendant la lecture du fichier, avec `java.lang.OutOfMemoryError: Java heap space` (la pile montre `IntColumn.append`, appelé par le lecteur CSV) ; `TopNamesSql` répond comme avant. Une table Tablesaw doit tenir entière dans le tas ; une requête DuckDB, non.*

Le contrôle suivant lance les deux classes, puis `TopNamesSql` avec un tas de 64 Mo :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/Measure.java" ] || { echo "Il manque Measure.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT1=$(./mvnw -q compile exec:exec -Dmain=TopNames 2>&1); RC1=$?
OUT2=$(./mvnw -q exec:exec -Dmain=TopNamesSql -Dheap=64m 2>&1); RC2=$?
cd / && rm -rf "$T"
[ $RC1 -eq 0 ] || { echo "TopNames ne compile pas ou s'arrête sur une erreur :"; echo "$OUT1" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT1" | grep -qE "^Tablesaw, 3835767 lignes en mémoire : [0-9]+ ms, [0-9]+ Mo de tas occupés$" || { echo "TopNames doit finir par : Tablesaw, 3835767 lignes en mémoire : <n> ms, <n> Mo de tas occupés"; exit 1; }
[ $RC2 -eq 0 ] || { echo "TopNamesSql ne tourne pas avec un tas de 64 Mo :"; echo "$OUT2" | grep -E "Exception|Error" | head -5; exit 1; }
echo "$OUT2" | grep -qE "^DuckDB : [0-9]+ ms, [0-9]+ Mo de tas occupés$" || { echo "TopNamesSql doit finir par : DuckDB : <n> ms, <n> Mo de tas occupés"; exit 1; }
echo "Les deux versions sont mesurées : $(echo "$OUT1" | tail -1) ; avec 64 Mo de tas, $(echo "$OUT2" | tail -1)."
```

````solution
`src/main/java/com/example/dataframes/Measure.java` :

```java
package com.example.dataframes;

public class Measure {
    public static void report(String label, long start) {
        long ms = (System.nanoTime() - start) / 1_000_000;
        Runtime runtime = Runtime.getRuntime();
        System.gc();
        long usedMb = (runtime.totalMemory() - runtime.freeMemory()) / 1_000_000;
        System.out.println(label + " : " + ms + " ms, " + usedMb + " Mo de tas occupés");
    }
}
```

`src/main/java/com/example/dataframes/TopNamesSql.java` :

```java
package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        long start = System.nanoTime();
        String sql = """
                select preusuel, sexe, sum(nombre)::bigint as total
                from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])
                where preusuel <> '_PRENOMS_RARES'
                group by preusuel, sexe
                order by total desc
                limit 10
                """;
        try (Connection connection = DriverManager.getConnection("jdbc:duckdb:");
             Statement statement = connection.createStatement();
             ResultSet rows = statement.executeQuery(sql)) {
            System.out.println(Table.read().db(rows, "top"));
        }
        Measure.report("DuckDB", start);
    }
}
```

`src/main/java/com/example/dataframes/TopNames.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        long start = System.nanoTime();
        Table names = BirthNames.load();
        Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));
        Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");
        System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));
        Measure.report("Tablesaw, " + names.rowCount() + " lignes en mémoire", start);
    }
}
```

La même chose, écrite par une commande :

```bash
J=~/byte-layers/java/dataframes/src/main/java/com/example/dataframes
cat > $J/Measure.java <<'EOF'
package com.example.dataframes;

public class Measure {
    public static void report(String label, long start) {
        long ms = (System.nanoTime() - start) / 1_000_000;
        Runtime runtime = Runtime.getRuntime();
        System.gc();
        long usedMb = (runtime.totalMemory() - runtime.freeMemory()) / 1_000_000;
        System.out.println(label + " : " + ms + " ms, " + usedMb + " Mo de tas occupés");
    }
}
EOF
cat > $J/TopNamesSql.java <<'EOF'
package com.example.dataframes;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import tech.tablesaw.api.Table;

public class TopNamesSql {
    public static void main(String[] args) throws SQLException {
        long start = System.nanoTime();
        String sql = """
                select preusuel, sexe, sum(nombre)::bigint as total
                from read_csv('data/dpt2022.csv', nullstr = ['XXXX', 'XX'])
                where preusuel <> '_PRENOMS_RARES'
                group by preusuel, sexe
                order by total desc
                limit 10
                """;
        try (Connection connection = DriverManager.getConnection("jdbc:duckdb:");
             Statement statement = connection.createStatement();
             ResultSet rows = statement.executeQuery(sql)) {
            System.out.println(Table.read().db(rows, "top"));
        }
        Measure.report("DuckDB", start);
    }
}
EOF
cat > $J/TopNames.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        long start = System.nanoTime();
        Table names = BirthNames.load();
        Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));
        Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");
        System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));
        Measure.report("Tablesaw, " + names.rowCount() + " lignes en mémoire", start);
    }
}
EOF
```
````

Ces mesures sont celles d'un seul lancement : elles comptent le chargement des classes et la compilation à la volée, pas le démarrage de la JVM (`start` est pris dans `main`), et varient d'une machine et d'un lancement à l'autre. Elles suffisent à voir un ordre de grandeur, pas à départager deux outils au pourcentage près ; pour cela, il faut répéter les mesures, avec un outil comme [JMH](https://openjdk.org/projects/code-tools/jmh/).

> ⚖️ **Quand les données grossissent.** Tablesaw, comme pandas, garde la table entière **en mémoire** : c'est simple et rapide tant qu'elle tient dans le tas, et le palier est net, on vient de le voir. Au-delà, DuckDB sait travailler **hors mémoire** : quand une requête dépasse sa limite, il écrit ses résultats intermédiaires sur disque ([DuckDB : larger-than-memory workloads](https://duckdb.org/docs/2.0/guides/performance/how_to_tune_workloads.html#larger-than-memory-workloads-out-of-core-processing)), sur une seule machine. Quand une machine ne suffit plus, **Spark** répartit les DataFrames et le SQL sur une grappe de machines ([Spark : Datasets and DataFrames](https://spark.apache.org/docs/latest/sql-programming-guide.html#datasets-and-dataframes)), au prix d'une infrastructure à faire tourner. Les gestes restent les mêmes d'un outil à l'autre : filtrer, grouper, joindre.
