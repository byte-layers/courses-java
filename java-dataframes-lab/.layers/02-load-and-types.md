---
title: "02 - Charger un CSV dans une Table, et typer ses colonnes"
description: "Lire le Fichier des prénoms dans une Table avec Table.read().csv, puis faire connaissance avec elle : structure(), premières et dernières lignes. Voir les types que Tablesaw déduit, déclarer les valeurs spéciales du fichier comme manquantes, et imposer le type d'une colonne quand la déduction ne convient pas."
---

Un **dataframe** est une table **en mémoire**, rangée par **colonnes** : chaque colonne a un nom et un seul type (entier, texte, date…), et toutes ont le même nombre de lignes. C'est le `DataFrame` de pandas ; dans Tablesaw, c'est la classe `Table`, faite de colonnes `IntColumn`, `StringColumn`, `DoubleColumn`… Les deux sections sont des **objectifs**.

## 02.1 - Lire le fichier et regarder sa structure

<!-- goal: implement, run, observe -->

Quatre méthodes servent à lire une table, puis à faire connaissance avec elle :

| Tablesaw | pandas | Ce qu'elle affiche |
|---|---|---|
| `Table.read().csv("fichier.csv")` | `pd.read_csv("fichier.csv")` | lit le fichier et rend une `Table` |
| `table.shape()` | `df.shape` | le nombre de lignes et de colonnes |
| `table.structure()` | `df.dtypes` | chaque colonne, avec son type |
| `table.first(3)` | `df.head(3)` | une table des trois premières lignes |

Une `Table` s'affiche avec `System.out.println` : son `toString()` la met en forme.

🚧 **À écrire** : remplacez le contenu de `Explore.java` par ce squelette, puis complétez la méthode `main`.

```java
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Explore {
    public static void main(String[] args) {
        // TODO : lire le fichier des prénoms dans une Table,
        // avec Table.read().csv()
        // TODO : afficher la forme, les types des colonnes et les
        // premières lignes, avec shape(), structure() et first()
    }
}
```

📖 [Tablesaw : Importing data](https://jtablesaw.github.io/tablesaw/userguide/importing_data#importing-data) · [Tablesaw : Getting table metadata](https://jtablesaw.github.io/tablesaw/userguide/tables#getting-table-metadata)

```hint
`Table names = Table.read().csv("data/dpt2022.csv");`, puis un `System.out.println` pour chacun : `names.shape()`, `names.structure()`, `names.first(3)`. Le chemin `data/…` est relatif au dossier d'où vous lancez `./mvnw`, la racine du projet.
```

Lancez la classe depuis la racine du projet :

```bash
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec
```

La lecture prend deux secondes environ, puis la sortie commence ainsi :

```text
dpt2022.csv: 3835767 rows X 1 cols
                  Structure of dpt2022.csv
 Index  |            Column Name            |  Column Type  |
-------------------------------------------------------------
     0  |  sexe;preusuel;annais;dpt;nombre  |       STRING  |
```

Les 3 835 767 lignes sont là, mais en **une seule colonne** : Tablesaw sépare les champs par une virgule, et l'Insee les sépare par un point-virgule. Tout est lu comme un seul texte. Le séparateur se règle dans les **options de lecture**, un objet `CsvReadOptions` construit par `CsvReadOptions.builder("fichier")`, avec une méthode par réglage, puis `build()`.

🚧 **À écrire** : lisez le fichier avec des options de lecture qui fixent le séparateur.

```java
// TODO : des options de lecture qui fixent le séparateur, avec
// CsvReadOptions.builder(), separator() et build()
// TODO : lire le fichier avec ces options, par Table.read().csv()
```

📖 [`CsvReadOptions.Builder.separator`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/io/csv/CsvReadOptions.Builder.html#separator%28java.lang.Character%29) · [Tablesaw : Text files](https://jtablesaw.github.io/tablesaw/userguide/importing_data#text-files-csv-tab-delimited-fixed-width-field-etc)

```hint
`CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv").separator(';').build();` puis `Table.read().csv(options)`. L'import : `tech.tablesaw.io.csv.CsvReadOptions`. En pandas, c'est le paramètre `sep=";"` de `pd.read_csv`.
```

Relancez : cette fois, la table a cinq colonnes.

```text
dpt2022.csv: 3835767 rows X 5 cols
        Structure of dpt2022.csv
 Index  |  Column Name  |  Column Type  |
-----------------------------------------
     0  |         sexe  |      INTEGER  |
     1  |     preusuel  |       STRING  |
     2  |       annais  |       STRING  |
     3  |          dpt  |       STRING  |
     4  |       nombre  |      INTEGER  |
                       dpt2022.csv
 sexe  |     preusuel     |  annais  |  dpt  |  nombre  |
---------------------------------------------------------
    1  |  _PRENOMS_RARES  |    1900  |   02  |       7  |
    1  |  _PRENOMS_RARES  |    1900  |   04  |       9  |
    1  |  _PRENOMS_RARES  |    1900  |   05  |       8  |
```

Une ligne dit : en 1900, dans le département 02, 7 garçons (`sexe` 1 ; 2 pour les filles) ont reçu un prénom du groupe `_PRENOMS_RARES`. Les types ont été **déduits** : Tablesaw lit un échantillon de chaque colonne et choisit le type le plus précis qui convient à toutes les valeurs lues.

Le contrôle suivant copie le projet dans un dossier temporaire, lance `Explore` et lit sa sortie :

```verify
D=~/byte-layers/java/dataframes
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Explore 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Explore ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "3835767 rows X 5 cols" || { echo "La table doit avoir 3835767 lignes et 5 colonnes : vérifiez le séparateur. Début de la sortie :"; echo "$OUT" | head -3; exit 1; }
echo "$OUT" | grep -qE "preusuel +\| +STRING" || { echo "La sortie doit contenir la structure de la table (structure())."; exit 1; }
echo "Le fichier est lu en 5 colonnes : sexe, preusuel, annais, dpt, nombre."
```

````solution
`src/main/java/com/example/dataframes/Explore.java` :

```java
package com.example.dataframes;

import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class Explore {
    public static void main(String[] args) {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .build();
        Table names = Table.read().csv(options);
        System.out.println(names.shape());
        System.out.println(names.structure());
        System.out.println(names.first(3));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Explore.java <<'EOF'
package com.example.dataframes;

import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class Explore {
    public static void main(String[] args) {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .build();
        Table names = Table.read().csv(options);
        System.out.println(names.shape());
        System.out.println(names.structure());
        System.out.println(names.first(3));
    }
}
EOF
```
````

## 02.2 - Des types déduits aux types imposés

<!-- goal: implement, run, observe -->

`annais` (l'année) et `dpt` (le département) sont lus comme du texte, `STRING`, alors qu'on attend des années en nombres. Regardez la fin du fichier :

```exec
tail -3 ~/byte-layers/java/dataframes/data/dpt2022.csv
```

Les trois dernières lignes ne ressemblent pas aux autres :

```text
2;ZYNA;2013;93;3
2;ZYNA;XXXX;XX;74
2;ZYNEB;XXXX;XX;129
```

`XXXX` et `XX` sont des **valeurs spéciales** de l'Insee. Un prénom donné moins de 3 fois une année n'est pas publié pour cette année-là : ses naissances sont regroupées, pour chaque prénom et chaque sexe, sur une ligne dont l'année vaut `XXXX` et le département `XX`. Ces lignes comptent de vraies naissances, mais sans année ni département connus : ce sont des **valeurs manquantes**. Une seule valeur `XXXX` suffit à faire de `annais` une colonne de texte.

Tablesaw reconnaît déjà quelques écritures du manquant (la case vide, `NA`, `NaN`, `null`…) ; `missingValueIndicator(...)` en ajoute d'autres. Une valeur manquante n'est ni `0` ni `""` : c'est l'absence de valeur, affichée comme une case vide.

Les options de lecture vont servir à chaque étape : on les range dans une classe `BirthNames`, dont la méthode `load()` rend la table prête à l'emploi.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/BirthNames.java` à partir de ce squelette, qui reprend vos options de 02.1, et écrivez son premier `TODO`. Puis, dans `Explore.java`, prenez la table de `BirthNames.load()` et affichez ses types, ses premières et ses dernières lignes.

```java
package com.example.dataframes;

import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                // TODO : déclarer les deux codes spéciaux de l'Insee
                // comme manquants, avec missingValueIndicator()
                // TODO : imposer le type texte au département,
                // avec columnTypesPartial()
                .build();
        return Table.read().csv(options);
    }
}
```

📖 [Tablesaw : Handling missing data](https://jtablesaw.github.io/tablesaw/userguide/importing_data#handling-missing-data) · [`CsvReadOptions.Builder.missingValueIndicator`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/io/csv/CsvReadOptions.Builder.html#missingValueIndicator%28java.lang.String...%29)

```hint
`.missingValueIndicator("XXXX", "XX")`, entre `.separator(';')` et `.build()`. Dans `Explore` : `Table names = BirthNames.load();`, puis trois `System.out.println`, pour `names.structure()`, `names.first(3)` et `names.last(3)`. En pandas, c'est `pd.read_csv(..., na_values=["XXXX", "XX"])`.
```

> **🧪 Manip — un code département qui perd son zéro**
>
> 1. Avec le seul `missingValueIndicator`, lancez `./mvnw -q compile exec:exec`.
> 2. Lisez la structure et les premières lignes :
>
> ```text
>      2  |       annais  |      INTEGER  |
>      3  |          dpt  |      INTEGER  |
>  sexe  |     preusuel     |  annais  |  dpt  |  nombre  |
>     1  |  _PRENOMS_RARES  |    1900  |    2  |       7  |
> ```
>
> 3. Comparez avec le fichier : la ligne disait `02`.
>
> *Observé : sans `XXXX`, `annais` devient bien un entier. Mais sans `XX`, toutes les valeurs de `dpt` ressemblent aussi à des nombres : Tablesaw en fait un `INTEGER`, et `02` devient `2`. Or un code département est un **identifiant**, pas une quantité : `01` à `09` perdent leur zéro, et le Code officiel géographique de l'étape 06 a des codes `2A` et `2B` (la Corse) qui ne sont pas des nombres du tout. Une jointure sur `dpt` ne trouverait plus les départements 01 à 09.*

La déduction se trompe sur `dpt` : on **impose** son type. `columnTypesPartial` reçoit une `Map` du nom de colonne vers son `ColumnType` ; les colonnes absentes de la `Map` gardent leur type déduit.

🚧 **À écrire** : le second `TODO` de `BirthNames`.

📖 [Tablesaw : Column types](https://jtablesaw.github.io/tablesaw/userguide/importing_data#column-types) · [`CsvReadOptions.Builder.columnTypesPartial`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/io/csv/CsvReadOptions.Builder.html#columnTypesPartial%28java.util.Map%29)

```hint
`.columnTypesPartial(Map.of("dpt", ColumnType.STRING))`. En pandas, c'est `dtype={"dpt": str}`.
```

Relancez : `annais` est un `INTEGER`, `dpt` un `STRING`, la première ligne a retrouvé `02`, et les deux dernières montrent des cases vides là où le fichier disait `XXXX` et `XX`.

```text
     2  |       annais  |      INTEGER  |
     3  |          dpt  |       STRING  |
...
    1  |  _PRENOMS_RARES  |    1900  |   02  |       7  |
...
    2  |      ZYNA  |    2013  |   93  |       3  |
    2  |      ZYNA  |          |       |      74  |
    2  |     ZYNEB  |          |       |     129  |
```

> ⚖️ **Échantillon ou fichier entier.** Tablesaw déduit les types sur un échantillon des lignes. Une valeur rare, absente de l'échantillon, peut faire échouer la lecture plus loin : l'option `sample(false)` fait lire toutes les valeurs, plus lentement. Imposer les types des colonnes qui comptent reste le plus sûr, et accélère la lecture d'un gros fichier.

Le contrôle suivant lance `Explore` et lit la structure et la première ligne :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/BirthNames.java" ] || { echo "Il manque BirthNames.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Explore 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Explore ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -qE "annais +\| +INTEGER" || { echo "annais doit être un INTEGER : déclarez XXXX comme valeur manquante."; exit 1; }
echo "$OUT" | grep -qE "dpt +\| +STRING" || { echo "dpt doit être un STRING : imposez son type avec columnTypesPartial."; exit 1; }
echo "$OUT" | grep -qE "1900 +\| +02 +\|" || { echo "La première ligne doit montrer le département 02, avec son zéro (affichez first(3))."; exit 1; }
echo "$OUT" | grep -qE "ZYNEB +\| +\| +\| +129 +\|" || { echo "La dernière ligne (ZYNEB, 129) doit avoir l'année et le département vides : déclarez XXXX et XX manquants, et affichez last(3)."; exit 1; }
echo "Les types sont justes : annais en entier, dpt en texte avec ses zéros, XXXX et XX manquants."
```

````solution
`src/main/java/com/example/dataframes/BirthNames.java` :

```java
package com.example.dataframes;

import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}
```

`src/main/java/com/example/dataframes/Explore.java` :

```java
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Explore {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        System.out.println(names.structure());
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}
```

La même chose, écrite par une commande :

```bash
J=~/byte-layers/java/dataframes/src/main/java/com/example/dataframes && cat > "$J/BirthNames.java" <<'EOF'
package com.example.dataframes;

import java.util.Map;
import tech.tablesaw.api.ColumnType;
import tech.tablesaw.api.Table;
import tech.tablesaw.io.csv.CsvReadOptions;

public class BirthNames {
    public static Table load() {
        CsvReadOptions options = CsvReadOptions.builder("data/dpt2022.csv")
                .separator(';')
                .missingValueIndicator("XXXX", "XX")
                .columnTypesPartial(Map.of("dpt", ColumnType.STRING))
                .build();
        return Table.read().csv(options);
    }
}
EOF
cat > "$J/Explore.java" <<'EOF'
package com.example.dataframes;

import tech.tablesaw.api.Table;

public class Explore {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        System.out.println(names.structure());
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}
EOF
```
````
