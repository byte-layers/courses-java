---
title: "06 - Joindre une seconde table, puis exporter en CSV : les naissances de 2022 par région"
description: "Écrire Regions : les naissances de 2022 par département, jointes au Code officiel géographique par joinOn ... with ... rightJoinColumns. Voir la jointure interne perdre la Corse en silence et la jointure externe gauche la montrer, réparer la table de référence avec appendRow, puis agréger par région, joindre les noms des régions et écrire le résultat avec write().csv."
---

Le Fichier des prénoms ne connaît que des codes de département. Pour compter les naissances **par région**, il faut une seconde table qui dit à quelle région appartient chaque département : c'est `v_departement_2026.csv`, téléchargé à l'étape 01. Relier deux tables par une colonne commune, c'est une **jointure**, le `JOIN` du SQL. Les trois sections sont des **objectifs**, de moins en moins guidés.

## 06.1 - Joindre les départements, et voir ce qui ne trouve pas sa place

<!-- goal: implement, run, observe -->

Voici les premières lignes de la table des départements :

```text
"DEP","REG","CHEFLIEU","TNCC","NCC","NCCENR","LIBELLE"
"01","84","01053","5","AIN","Ain","Ain"
"02","32","02408","5","AISNE","Aisne","Aisne"
```

`DEP` est le code du département, `REG` celui de sa région, `LIBELLE` son nom. Les deux codes sont des identifiants, avec des zéros (`01`) et des lettres (`2A`) : comme `dpt` à l'étape 02, on impose leur type `STRING`. Le séparateur est la virgule, celui par défaut ; l'Insee indique que ses fichiers du Code officiel géographique sont en UTF-8.

Dans Tablesaw, une jointure part de la table de gauche : `joinOn("dpt")` nomme sa colonne de jointure, `with(table)` donne la table de droite, `rightJoinColumns("DEP")` nomme la colonne de droite quand elle s'appelle autrement, `type(...)` choisit le type de jointure, et `join()` rend la table jointe.

L'exemple du tableau relie deux tables imaginaires, des ventes et des clients ; à vous de relier les naissances et les départements.

| Geste | Tablesaw | pandas | SQL |
|---|---|---|---|
| jointure interne | `sales.joinOn("client").with(clients).rightJoinColumns("ID").join()` | `sales.merge(clients, left_on="client", right_on="ID")` | `sales join clients on sales.client = clients.ID` |
| jointure externe gauche | `….type(JoinType.LEFT_OUTER).join()` | `sales.merge(clients, …, how="left")` | `sales left join clients on …` |
| renommer une colonne | `t.column("Mean [nombre]").setName("moyenne")` | `df.rename(columns={…})` | `as moyenne` |

Une jointure **interne** ne garde que les lignes qui trouvent une correspondance des deux côtés ; une jointure **externe gauche** garde toutes les lignes de gauche, et laisse vides les colonnes de droite quand rien ne correspond. Sur un exemple réduit :

```text
 gauche            droite             interne                 externe gauche
 code | n          CODE | nom         code | n | nom          code | n | nom
 a    | 5          a    | Alpha       a    | 5 | Alpha        a    | 5 | Alpha
 b    | 3          c    | Gamma       c    | 7 | Gamma        b    | 3 |
 c    | 7                             (b a disparu)           c    | 7 | Gamma
```

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/Regions.java` à partir de ce squelette.

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        // TODO : births, les naissances de 2022 par département, avec
        // where(), summarize() et by() ; leur colonne renommée
        // naissances, avec setName()
        // TODO : departments, la table des départements lue en UTF-8,
        // codes en texte, avec une Source et columnTypesPartial()
        // TODO : joined, births jointe aux départements, avec joinOn(),
        // with(), rightJoinColumns(), type() et JoinType.LEFT_OUTER
        // TODO : afficher la forme de joined, puis ses lignes sans
        // région, avec shape() et isMissing()
    }
}
```

📖 [`Table.joinOn`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#joinOn%28java.lang.String...%29) · [`DataFrameJoiner.with`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/joining/DataFrameJoiner.html#with%28tech.tablesaw.api.Table...%29) · [`DataFrameJoiner.rightJoinColumns`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/joining/DataFrameJoiner.html#rightJoinColumns%28java.lang.String...%29) · [`DataFrameJoiner.type`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/joining/DataFrameJoiner.html#type%28tech.tablesaw.joining.JoinType%29) · [`JoinType.LEFT_OUTER`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/joining/JoinType.html#LEFT_OUTER)

```hint
`Table births = names.where(names.intColumn("annais").isEqualTo(2022)).summarize("nombre", sum).by("dpt");` puis `births.column("Sum [nombre]").setName("naissances");`. La table des départements : `Table.read().csv(CsvReadOptions.builder(new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8)).columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)))`. La jointure : `births.joinOn("dpt").with(departments).rightJoinColumns("DEP").type(JoinType.LEFT_OUTER).join()`. Les lignes sans région : `joined.where(joined.stringColumn("REG").isMissing())`.
```

Lancez la classe avec `-Dmain=Regions` :

```text
 summary: 100 rows X 8 cols
                                      summary
 dpt  |  naissances  |  REG  |  CHEFLIEU  |  TNCC  |  NCC  |  NCCENR  |  LIBELLE  |
-----------------------------------------------------------------------------------
  20  |        1718  |       |            |        |       |          |           |
```

Les 100 départements de 2022 sont là, mais le `20` n'a trouvé aucune région. Le Fichier des prénoms code **20** toutes les naissances en Corse, alors que le Code officiel géographique connaît **2A** (Corse-du-Sud) et **2B** (Haute-Corse) : la clé n'existe pas à droite.

> **🧪 Manip — la jointure interne perd la Corse sans rien dire**
>
> 1. Retirez `.type(JoinType.LEFT_OUTER)` : sans type, Tablesaw fait une jointure interne.
> 2. Relancez `Regions`.
> 3. Lisez la forme de la table : `99 rows X 8 cols`, et plus aucune ligne sans région.
>
> *Observé : la ligne `20` a disparu, et avec elle les 1 718 naissances de Corse, sans erreur ni avertissement. La jointure externe gauche a rendu le problème **visible** : une case manquante qu'on peut compter, au lieu d'une ligne en moins qu'on ne voit pas.*
>
> Remettez `.type(JoinType.LEFT_OUTER)`.

Le contrôle suivant lance `Regions` et cherche la ligne de la Corse :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/Regions.java" ] || { echo "Il manque Regions.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Regions 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Regions ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "100 rows X 8 cols" || { echo "La table jointe doit garder les 100 départements (jointure externe gauche) : on attend 100 rows X 8 cols."; exit 1; }
echo "$OUT" | grep -qE "^ *20 +\| +1718(\.0)? +\| +\|" || { echo "On attend la ligne du département 20, 1718 naissances, sans région (affichez les lignes où REG est manquant)."; exit 1; }
echo "La jointure garde les 100 départements, et montre que le 20 n'a pas de région."
```

````solution
`src/main/java/com/example/dataframes/Regions.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();
        System.out.println(joined.shape());
        System.out.println(joined.where(joined.stringColumn("REG").isMissing()));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Regions.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();
        System.out.println(joined.shape());
        System.out.println(joined.where(joined.stringColumn("REG").isMissing()));
    }
}
EOF
```
````

## 06.2 - Réparer la table de référence

<!-- goal: implement, run, observe -->

Deux façons de faire trouver sa région au `20` : modifier les données des naissances (mais elles ne disent pas si l'enfant est né en 2A ou en 2B), ou compléter la **table de référence** avec une ligne `20` qui pointe vers la région Corse. La seconde ne fausse rien : la Corse entière est dans une seule région, dont le code est dans `v_region_2026.csv`.

🚧 **À écrire** : dans `src/main/java/com/example/dataframes/Regions.java`, avant la jointure, ajoutez aux départements une ligne pour le code `20`, rattachée à la région Corse, avec `appendRow()`.

📖 [`Table.appendRow`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#appendRow%28%29) · [`Row.setString`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Row.html#setString%28java.lang.String,java.lang.String%29)

```hint
`appendRow()` ajoute une ligne vide à la fin de la table et rend un `Row`, dont `setString(colonne, valeur)` remplit une case ; la Corse a le code région `94`. `Row corsica = departments.appendRow();` puis trois appels : `corsica.setString("DEP", "20");`, `corsica.setString("REG", "94");`, `corsica.setString("LIBELLE", "Corse");`. Import : `tech.tablesaw.api.Row`. En pandas, on ajouterait une ligne avec `pd.concat`.
```

Relancez `Regions` : la table jointe a toujours 100 lignes, et la table des lignes sans région n'a plus que son en-tête.

```text
 summary: 100 rows X 8 cols
                                      summary
 dpt  |  naissances  |  REG  |  CHEFLIEU  |  TNCC  |  NCC  |  NCCENR  |  LIBELLE  |
-----------------------------------------------------------------------------------
```

Le contrôle suivant relance `Regions` et vérifie que plus aucun département ne reste sans région :

```verify
D=~/byte-layers/java/dataframes
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Regions 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Regions ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "100 rows X 8 cols" || { echo "La table jointe doit avoir 100 lignes et 8 colonnes."; exit 1; }
echo "$OUT" | grep -qE "^ *20 +\| +1718(\.0)? +\| +\|" && { echo "Le département 20 n'a toujours pas de région : ajoutez la ligne 20, 94, Corse aux départements, avant la jointure."; exit 1; }
echo "$OUT" | grep -qE "^ *dpt +\| +naissances +\| +REG +\|" || { echo "Gardez l'affichage des lignes de joined sans région : il doit montrer une table vide."; exit 1; }
LEFT=$(echo "$OUT" | sed -n '/^ *dpt  *| *naissances/,$p' | tail -n +3 | grep -c "|")
[ "$LEFT" = "0" ] || { echo "Il reste $LEFT ligne(s) sans région dans joined."; exit 1; }
echo "Le département 20 a trouvé sa région : la table des lignes sans REG est vide."
```

````solution
`src/main/java/com/example/dataframes/Regions.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Row;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));
        Row corsica = departments.appendRow();
        corsica.setString("DEP", "20");
        corsica.setString("REG", "94");
        corsica.setString("LIBELLE", "Corse");

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();
        System.out.println(joined.shape());
        System.out.println(joined.where(joined.stringColumn("REG").isMissing()));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Regions.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Row;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));
        Row corsica = departments.appendRow();
        corsica.setString("DEP", "20");
        corsica.setString("REG", "94");
        corsica.setString("LIBELLE", "Corse");

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();
        System.out.println(joined.shape());
        System.out.println(joined.where(joined.stringColumn("REG").isMissing()));
    }
}
EOF
```
````

## 06.3 - Agréger par région, nommer les régions, exporter en CSV

<!-- goal: implement, run, observe -->

Il reste à additionner les naissances par région, à joindre `v_region_2026.csv` pour avoir le nom de chaque région, et à écrire le résultat dans un fichier. Les deux premiers gestes reprennent ceux de 05.1 et 06.1 ; deux méthodes sont nouvelles :

| Geste | Tablesaw | pandas |
|---|---|---|
| écrire un CSV | `t.write().csv("out/fichier.csv")` | `df.to_csv("out/fichier.csv", index=False)` |
| convertir une colonne `DOUBLE` en entiers | `t.doubleColumn("x").asIntColumn()` | `df["x"].astype(int)` |

`summarize` rend un `DOUBLE` (section 05.1) : écrit tel quel, le CSV contiendrait `131735.0`. `replaceColumn(nom, colonne)` remplace une colonne par une autre.

🚧 **À écrire** : à la fin du `main` de `src/main/java/com/example/dataframes/Regions.java`, à la place des deux affichages :

- `byRegion` : la somme de `naissances` de `joined`, par `REG`, dont la colonne `Sum [naissances]` est remplacée par sa version entière nommée `naissances` ;
- `regions` : `v_region_2026.csv`, du dossier `data`, lu en UTF-8, avec `REG` en `STRING` ;
- `result` : la jointure (interne, cette fois : chaque région a son nom) de `byRegion` avec les colonnes `REG` et `LIBELLE` de `regions`, triée par `naissances` décroissantes, et affichée ;
- le fichier `naissances-2022-regions.csv`, écrit avec `write().csv` dans un dossier `out` créé juste avant (`new File("out").mkdirs()`).

📖 [Tablesaw : Export](https://jtablesaw.github.io/tablesaw/userguide/tables#export) · [`DataFrameWriter.csv`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/io/DataFrameWriter.html#csv%28java.lang.String%29) · [`DoubleColumn.asIntColumn`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/DoubleColumn.html#asIntColumn%28%29) · [`Table.replaceColumn`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#replaceColumn%28java.lang.String,tech.tablesaw.columns.Column%29)

```hint
`Table byRegion = joined.summarize("naissances", sum).by("REG");` puis `byRegion.replaceColumn("Sum [naissances]", byRegion.doubleColumn("Sum [naissances]").asIntColumn().setName("naissances"));`. Les régions se lisent comme les départements, avec `Map.of("REG", ColumnType.STRING)`. La jointure : `byRegion.joinOn("REG").with(regions.selectColumns("REG", "LIBELLE")).join().sortDescendingOn("naissances")`. Enfin `new File("out").mkdirs();` et `result.write().csv("out/naissances-2022-regions.csv");`.
```

Relancez `Regions` : la table s'affiche, puis le fichier est écrit dans `out/`. Affichez son début :

```bash
head -4 ~/byte-layers/java/dataframes/out/naissances-2022-regions.csv
```

L'en-tête, puis les trois régions qui ont le plus de naissances :

```text
REG,naissances,LIBELLE
11,131735,Île-de-France
84,62679,Auvergne-Rhône-Alpes
32,50119,Hauts-de-France
```

Les 18 régions y sont, la Corse comprise (1 718 naissances), et leur total, 535 514, est celui des 100 départements : aucune naissance de 2022 ne s'est perdue entre les deux jointures.

Le contrôle suivant lance `Regions` dans une copie du projet, puis lit le fichier qu'elle écrit :

```verify
D=~/byte-layers/java/dataframes
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Regions 2>&1); RC=$?
F="$T/out/naissances-2022-regions.csv"
CSV=$(cat "$F" 2>/dev/null)
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Regions ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
[ -n "$CSV" ] || { echo "Regions n'a pas écrit out/naissances-2022-regions.csv."; exit 1; }
[ "$(echo "$CSV" | head -1)" = "REG,naissances,LIBELLE" ] || { echo "La première ligne du CSV doit être REG,naissances,LIBELLE ; on lit : $(echo "$CSV" | head -1)"; exit 1; }
[ "$(echo "$CSV" | sed -n 2p)" = "11,131735,Île-de-France" ] || { echo "La deuxième ligne doit être 11,131735,Île-de-France (tri décroissant, naissances en entiers) ; on lit : $(echo "$CSV" | sed -n 2p)"; exit 1; }
echo "$CSV" | grep -q "^94,1718,Corse$" || { echo "La Corse (94, 1718 naissances) doit être dans le fichier."; exit 1; }
[ "$(echo "$CSV" | wc -l | tr -d ' ')" = "19" ] || { echo "Le fichier doit avoir 19 lignes : l'en-tête et les 18 régions."; exit 1; }
echo "Le fichier out/naissances-2022-regions.csv a ses 18 régions, de l'Île-de-France à la Corse."
```

````solution
`src/main/java/com/example/dataframes/Regions.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Row;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));
        Row corsica = departments.appendRow();
        corsica.setString("DEP", "20");
        corsica.setString("REG", "94");
        corsica.setString("LIBELLE", "Corse");

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();

        Table byRegion = joined.summarize("naissances", sum).by("REG");
        byRegion.replaceColumn("Sum [naissances]",
                byRegion.doubleColumn("Sum [naissances]").asIntColumn().setName("naissances"));
        Source regionSource = new Source(new File("data/v_region_2026.csv"), StandardCharsets.UTF_8);
        Table regions = Table.read().csv(CsvReadOptions.builder(regionSource)
                .columnTypesPartial(Map.of("REG", ColumnType.STRING)));
        Table result = byRegion.joinOn("REG").with(regions.selectColumns("REG", "LIBELLE")).join()
                .sortDescendingOn("naissances");
        System.out.println(result);

        new File("out").mkdirs();
        result.write().csv("out/naissances-2022-regions.csv");
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Regions.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Row;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;
import tech.tablesaw.joining.JoinType;

public class Regions {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table births = names.where(names.intColumn("annais").isEqualTo(2022))
                .summarize("nombre", sum).by("dpt");
        births.column("Sum [nombre]").setName("naissances");

        Source source = new Source(new File("data/v_departement_2026.csv"), StandardCharsets.UTF_8);
        Table departments = Table.read().csv(CsvReadOptions.builder(source)
                .columnTypesPartial(Map.of("DEP", ColumnType.STRING, "REG", ColumnType.STRING)));
        Row corsica = departments.appendRow();
        corsica.setString("DEP", "20");
        corsica.setString("REG", "94");
        corsica.setString("LIBELLE", "Corse");

        Table joined = births.joinOn("dpt").with(departments).rightJoinColumns("DEP")
                .type(JoinType.LEFT_OUTER).join();

        Table byRegion = joined.summarize("naissances", sum).by("REG");
        byRegion.replaceColumn("Sum [naissances]",
                byRegion.doubleColumn("Sum [naissances]").asIntColumn().setName("naissances"));
        Source regionSource = new Source(new File("data/v_region_2026.csv"), StandardCharsets.UTF_8);
        Table regions = Table.read().csv(CsvReadOptions.builder(regionSource)
                .columnTypesPartial(Map.of("REG", ColumnType.STRING)));
        Table result = byRegion.joinOn("REG").with(regions.selectColumns("REG", "LIBELLE")).join()
                .sortDescendingOn("naissances");
        System.out.println(result);

        new File("out").mkdirs();
        result.write().csv("out/naissances-2022-regions.csv");
    }
}
EOF
```
````
