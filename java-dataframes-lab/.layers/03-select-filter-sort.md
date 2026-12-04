---
title: "03 - Sélectionner, filtrer et trier : les prénoms de 2022 en Haute-Garonne"
description: "Écrire la classe Top : filtrer les lignes avec where et une Selection combinée par and, écarter la valeur spéciale _PRENOMS_RARES, trier avec sortDescendingOn, garder trois colonnes avec selectColumns et dix lignes avec first. Puis comprendre pourquoi LÉO s'affiche LÃO : l'encodage deviné à la lecture, et l'imposer en UTF-8."
---

Première question posée aux données : **quels prénoms ont été les plus donnés en 2022 en Haute-Garonne** (département 31) ? Elle demande les trois gestes de base d'un dataframe : garder certaines lignes, les trier, garder certaines colonnes. Les deux sections sont des **objectifs**.

## 03.1 - Les dix prénoms les plus donnés en 2022 dans le 31

<!-- goal: implement, run, observe -->

Dans Tablesaw, un filtre se construit à partir des colonnes. `names.intColumn("annais").isEqualTo(2022)` ne rend pas une table, mais une **`Selection`** : la liste des numéros de lignes qui vérifient la condition. Deux `Selection` se combinent avec `and`, `or`, `andNot`, et `table.where(selection)` rend une nouvelle table avec ces seules lignes. La table d'origine n'est pas modifiée.

Les exemples du tableau posent une autre question que la vôtre (les lignes de filles qui comptent plus de 100 naissances) : à vous de les transposer.

| Geste | Tablesaw | pandas |
|---|---|---|
| filtrer | `t.where(t.intColumn("sexe").isEqualTo(2).and(t.intColumn("nombre").isGreaterThan(100)))` | `df[(df.sexe == 2) & (df.nombre > 100)]` |
| écarter une valeur | `t.stringColumn("dpt").isNotEqualTo("75")` dans la `Selection` | `df[df.dpt != "75"]` |
| trier | `t.sortAscendingOn("annais")`, ou `sortDescendingOn` du plus grand au plus petit | `df.sort_values("annais")`, ou `ascending=False` |
| garder des colonnes | `t.selectColumns("annais", "dpt")` | `df[["annais", "dpt"]]` |
| garder les n premières lignes | `t.first(5)` | `df.head(5)` |

Chaque méthode rend une nouvelle `Table` : elles s'enchaînent, comme les méthodes d'un `Stream`.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/Top.java` à partir de ce squelette. La table affichée a trois colonnes, dans cet ordre : `preusuel`, `sexe`, `nombre`.

```java
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Top {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        // TODO : filtrer l'année et le département, avec where() et une
        // Selection combinée par and()
        // TODO : trier par naissances décroissantes, avec sortDescendingOn()
        // TODO : garder le prénom, le sexe et le nombre, puis dix lignes,
        // avec selectColumns() et first()
        // TODO : afficher la table obtenue
    }
}
```

📖 [Tablesaw : where()](https://jtablesaw.github.io/tablesaw/userguide/filters#where) · [Tablesaw : combiner des Selection](https://jtablesaw.github.io/tablesaw/userguide/filters#4-selections-are-readily-combined-using-and-or-and-andnot) · [Tablesaw : Ascending and descending sorts](https://jtablesaw.github.io/tablesaw/userguide/sorting#ascending-and-descending-sorts) · [`Table.selectColumns`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#selectColumns%28java.lang.String...%29)

```hint
`names.where(names.intColumn("annais").isEqualTo(2022).and(names.stringColumn("dpt").isEqualTo("31")))`, puis `.sortDescendingOn("nombre").selectColumns("preusuel", "sexe", "nombre").first(10)`. `"31"` est entre guillemets : `dpt` est une colonne de texte depuis l'étape 02.
```

Lancez la classe depuis le dossier du projet, en la choisissant avec `-Dmain` :

```bash
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec -Dmain=Top
```

Les dix lignes du palmarès s'affichent, triées par naissances :

```text
    preusuel     |  sexe  |  nombre  |
--------------------------------------
 _PRENOMS_RARES  |     2  |     510  |
 _PRENOMS_RARES  |     1  |     493  |
        GABRIEL  |     1  |     131  |
          LOUIS  |     1  |     121  |
           LÃO  |     1  |     112  |
...
```

Les deux premières lignes ne sont pas des prénoms. `_PRENOMS_RARES` est l'autre valeur spéciale de l'Insee : elle regroupe, pour chaque sexe, année et département, les prénoms trop rares pour être publiés. Ce n'est pas un manquant (la ligne compte de vraies naissances, à une vraie date), mais ce n'est pas un prénom non plus : pour un classement des prénoms, on l'écarte.

🚧 **À écrire** : ajoutez à la `Selection` une troisième condition qui écarte `_PRENOMS_RARES`, avec `isNotEqualTo`.

📖 [Tablesaw : String filters](https://jtablesaw.github.io/tablesaw/userguide/filters#string-filters) · [`StringColumn.isNotEqualTo`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/StringColumn.html#isNotEqualTo%28java.lang.String%29)

```hint
Un troisième `.and(...)` dans la `Selection` : `.and(names.stringColumn("preusuel").isNotEqualTo("_PRENOMS_RARES"))`.
```

Relancez : `GABRIEL` (131 naissances) arrive en tête, devant `LOUIS` (121). Le prénom suivant s'affiche `LÃO` : la section 03.2 s'en occupe.

Le contrôle suivant lance `Top` et lit le classement :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/Top.java" ] || { echo "Il manque Top.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Top 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Top ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "_PRENOMS_RARES" && { echo "Le classement contient encore _PRENOMS_RARES : écartez-le avec isNotEqualTo."; exit 1; }
echo "$OUT" | grep -qE "preusuel +\| +sexe +\| +nombre +\| *$" || { echo "La table doit avoir trois colonnes, dans l'ordre preusuel, sexe, nombre (selectColumns)."; exit 1; }
ROWS=$(echo "$OUT" | grep -cE "^ *[^ |]+ +\| +[12] +\| +[0-9]+ +\| *$")
[ "$ROWS" = "10" ] || { echo "On attend 10 lignes (first(10)), la sortie en a $ROWS."; exit 1; }
FIRST=$(echo "$OUT" | grep -E "^ *[^ |]+ +\| +[12] +\| +[0-9]+ +\| *$" | head -1)
echo "$FIRST" | grep -qE "^ *GABRIEL +\| +1 +\| +131 +\|" || { echo "La première ligne doit être GABRIEL, 131 naissances ; on lit : $FIRST"; exit 1; }
echo "Le classement de 2022 en Haute-Garonne est juste : GABRIEL en tête, sans _PRENOMS_RARES."
```

````solution
`src/main/java/com/example/dataframes/Top.java` :

```java
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Top {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table top = names
                .where(names.intColumn("annais").isEqualTo(2022)
                        .and(names.stringColumn("dpt").isEqualTo("31"))
                        .and(names.stringColumn("preusuel").isNotEqualTo("_PRENOMS_RARES")))
                .sortDescendingOn("nombre")
                .selectColumns("preusuel", "sexe", "nombre")
                .first(10);
        System.out.println(top);
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Top.java <<'EOF'
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Top {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table top = names
                .where(names.intColumn("annais").isEqualTo(2022)
                        .and(names.stringColumn("dpt").isEqualTo("31"))
                        .and(names.stringColumn("preusuel").isNotEqualTo("_PRENOMS_RARES")))
                .sortDescendingOn("nombre")
                .selectColumns("preusuel", "sexe", "nombre")
                .first(10);
        System.out.println(top);
    }
}
EOF
```
````

## 03.2 - Lire le fichier en UTF-8

<!-- goal: implement, run, observe -->

> ⚠️ **Piège — `LÃO` au lieu de `LÉO`.**
> - *Symptôme :* les prénoms accentués s'affichent mal : `LÃO`, `MAÃL`, `RAPHAÃL`. Et `names.stringColumn("preusuel").isEqualTo("LÉO")` ne trouve aucune ligne.
> - *Cause :* le fichier est en **UTF-8**, où `É` s'écrit sur deux octets. Quand on lui donne un nom de fichier, Tablesaw 0.44.4 **devine** l'encodage sur les 9 999 premiers octets (méthode `Source.getCharSet`, avec la bibliothèque ICU). Ici, ces octets sont des lignes `_PRENOMS_RARES` et des prénoms sans accent : il conclut à ISO-8859-1, et chaque octet du `É` devient un caractère. La documentation de Tablesaw annonce de l'UTF-8 par défaut ; le code de la version 0.44.4 fait autrement.
> - *Correctif :* dire l'encodage au lieu de le laisser deviner, avec une `Source` construite sur le fichier et un `Charset`.

`Source` est l'objet que lit Tablesaw : un fichier, un flux ou un `Reader`. `CsvReadOptions.builder` accepte une `Source` à la place du nom de fichier.

🚧 **À écrire** : dans `src/main/java/com/example/dataframes/BirthNames.java`, construisez les options à partir d'une `Source` en UTF-8 au lieu du nom de fichier.

```java
// TODO : une Source sur new File("data/dpt2022.csv"),
// avec StandardCharsets.UTF_8 ; passez-la à CsvReadOptions.builder(...)
```

📖 [`Source(File, Charset)`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/io/Source.html#%3Cinit%3E%28java.io.File,java.nio.charset.Charset%29) · [Tablesaw : Handling alternate encodings](https://jtablesaw.github.io/tablesaw/userguide/importing_data#handling-alternate-encodings) · [le code de `Source.getCharSet` en 0.44.4](https://github.com/jtablesaw/tablesaw/blob/v0.44.4/core/src/main/java/tech/tablesaw/io/Source.java#L121)

```hint
`Source source = new Source(new File("data/dpt2022.csv"), StandardCharsets.UTF_8);` puis `CsvReadOptions.builder(source)`. Imports : `java.io.File`, `java.nio.charset.StandardCharsets`, `tech.tablesaw.io.Source`. En pandas, `encoding="utf-8"` est la valeur par défaut de `read_csv`.
```

Relancez `Top` : le classement est le même, avec ses accents.

```text
 preusuel  |  sexe  |  nombre  |
--------------------------------
  GABRIEL  |     1  |     131  |
    LOUIS  |     1  |     121  |
      LÉO  |     1  |     112  |
     NOAH  |     1  |      99  |
     ALBA  |     2  |      97  |
    LUCAS  |     1  |      92  |
   ARTHUR  |     1  |      87  |
     MAËL  |     1  |      87  |
  RAPHAËL  |     1  |      82  |
     ADAM  |     1  |      82  |
```

Le titre de la table a disparu : construite sur une `Source`, elle n'a plus le nom du fichier. C'est sans conséquence ici.

Le contrôle suivant relance `Top` et cherche les prénoms accentués :

```verify
D=~/byte-layers/java/dataframes
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Top 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Top ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -qE "^ *LÉO +\| +1 +\| +112 +\|" || { echo "LÉO doit apparaître avec 112 naissances : lisez le fichier en UTF-8 dans BirthNames."; exit 1; }
echo "$OUT" | grep -qE "^ *MAËL +\|" || { echo "MAËL doit apparaître avec son tréma."; exit 1; }
echo "Le fichier est lu en UTF-8 : LÉO, MAËL et RAPHAËL ont leurs accents."
```

````solution
`src/main/java/com/example/dataframes/BirthNames.java` :

```java
package com.example.dataframes;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        Source source = new Source(new File("data/dpt2022.csv"), StandardCharsets.UTF_8);
        CsvReadOptions options = CsvReadOptions.builder(source)
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/BirthNames.java <<'EOF'
package com.example.dataframes;

import java.io.File;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.Source;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        Source source = new Source(new File("data/dpt2022.csv"), StandardCharsets.UTF_8);
        CsvReadOptions options = CsvReadOptions.builder(source)
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}
EOF
```
````
