---
title: "05 - Agréger avec summarize ... by, puis croiser avec pivot"
description: "Écrire TopNames : les prénoms les plus donnés de 1900 à 2022, par summarize(nombre, sum).by(preusuel, sexe), en gardant les lignes sans année. Puis Trends : un tableau croisé prénom par décennie avec pivot, où une case vide dit qu'un prénom n'était pas encore donné."
---

Les deux questions de cette étape ne portent plus sur des lignes mais sur des **totaux** : quels prénoms ont été les plus donnés en 123 ans, et comment quatre prénoms ont évolué de décennie en décennie. C'est le `GROUP BY` du SQL ; Tablesaw l'écrit `summarize(...).by(...)`. Les deux sections sont des **objectifs**.

## 05.1 - Les prénoms les plus donnés depuis 1900

<!-- goal: implement, run, observe -->

`summarize(colonne, fonction).by(colonnes...)` regroupe les lignes qui ont les mêmes valeurs dans les colonnes de `by`, et applique la fonction d'agrégation à la colonne de chaque groupe. Les fonctions (`sum`, `mean`, `count`, `max`…) sont des constantes de `AggregateFunctions`, qu'on importe en statique. Le résultat est une nouvelle table : une ligne par groupe, et une colonne nommée d'après la fonction et la colonne agrégée, `Mean [nombre]` pour une moyenne, `Sum [nombre]` pour une somme.

L'exemple du tableau calcule une moyenne par département ; votre question demande un total par prénom et par sexe.

| Geste | Tablesaw | pandas | SQL |
|---|---|---|---|
| agrégat par groupe | `t.summarize("nombre", mean).by("dpt")` | `df.groupby("dpt")["nombre"].mean()` | `select dpt, avg(nombre) … group by dpt` |
| retirer des lignes | `t.dropWhere(t.intColumn("nombre").isLessThan(5))` | `df[~(df.nombre < 5)]` | `where not nombre < 5` |

Le passage des lignes aux groupes, sur un exemple réduit (une somme par département, valeurs inventées) :

```text
 avant : une ligne par enregistrement        après : une ligne par groupe
 dpt | nombre                                dpt | Sum [nombre]
 31  |     12  ─┐                            31  |           42
 31  |     30  ─┘ même groupe, additionnés   75  |            8
 75  |      8  ── seul dans son groupe
```

`dropWhere` est l'inverse de `where` : il garde les lignes qui **ne** vérifient **pas** la `Selection`. Ici, le total d'un prénom inclut ses lignes sans année (section 04.2) : on ne retire que `_PRENOMS_RARES`.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/TopNames.java` à partir de ce squelette.

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        // TODO : real, sans les prénoms rares regroupés, avec dropWhere()
        // TODO : totals, le total des naissances par prénom et par sexe,
        // avec summarize(), la fonction sum et by()
        // TODO : afficher les dix plus grands totaux, avec
        // sortDescendingOn() et first()
    }
}
```

📖 [Tablesaw : Computing subtotals with by()](https://jtablesaw.github.io/tablesaw/userguide/reducing#computing-subtotals-with-by) · [`Summarizer.by`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/aggregate/Summarizer.html#by%28java.lang.String...%29) · [Tablesaw : where() et dropWhere()](https://jtablesaw.github.io/tablesaw/userguide/filters#where)

```hint
`Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));`, puis `Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");` et `System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));`.
```

Lancez la classe depuis le dossier du projet, en la choisissant avec `-Dmain` :

```bash
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec -Dmain=TopNames
```

Les dix totaux s'affichent, du plus grand au plus petit :

```text
 preusuel  |  sexe  |  Sum [nombre]  |
--------------------------------------
    MARIE  |     2  |       2231909  |
     JEAN  |     1  |       1912567  |
   PIERRE  |     1  |        892207  |
   MICHEL  |     1  |        820497  |
    ANDRÉ  |     1  |        712160  |
   JEANNE  |     2  |        562730  |
 PHILIPPE  |     1  |        538657  |
    LOUIS  |     1  |        532504  |
     RENÉ  |     1  |        516233  |
    ALAIN  |     1  |        506965  |
```

`MARIE` a été donné à plus de 2,2 millions de filles nées en France depuis 1900. La structure de `totals` montrerait que `Sum [nombre]` est une colonne `DOUBLE` : `sum` rend toujours un nombre à virgule, même sur des entiers ; pandas, lui, garde un entier.

Le contrôle suivant lance `TopNames` et lit le classement :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/TopNames.java" ] || { echo "Il manque TopNames.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=TopNames 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "TopNames ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "_PRENOMS_RARES" && { echo "Le classement contient _PRENOMS_RARES : retirez ces lignes avec dropWhere."; exit 1; }
echo "$OUT" | grep -qE "^ *MARIE +\| +2 +\| +2231909 +\|" || { echo "MARIE doit être en tête avec 2231909 naissances (le total garde les lignes sans année)."; exit 1; }
echo "$OUT" | grep -qE "^ *ALAIN +\| +1 +\| +506965 +\|" || { echo "Le classement doit avoir 10 lignes, jusqu'à ALAIN (506965)."; exit 1; }
echo "Les totaux sont justes : MARIE, JEAN, PIERRE en tête depuis 1900."
```

````solution
`src/main/java/com/example/dataframes/TopNames.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));
        Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");
        System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/TopNames.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class TopNames {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        Table real = names.dropWhere(names.stringColumn("preusuel").isEqualTo("_PRENOMS_RARES"));
        Table totals = real.summarize("nombre", sum).by("preusuel", "sexe");
        System.out.println(totals.sortDescendingOn("Sum [nombre]").first(10));
    }
}
EOF
```
````

## 05.2 - Un tableau croisé : quatre prénoms par décennie

<!-- goal: implement, run, observe -->

Un **tableau croisé** range un agrégat selon deux axes : une ligne par prénom, une colonne par décennie, et dans chaque case le total des naissances. `pivot(lignes, colonnes, valeurs, fonction)` le construit en une méthode.

L'exemple du tableau croise d'autres axes, les départements et le sexe ; à vous de croiser les prénoms et les décennies.

| Geste | Tablesaw | pandas |
|---|---|---|
| tableau croisé | `t.pivot("dpt", "sexe", "nombre", sum)` | `df.pivot_table(index="dpt", columns="sexe", values="nombre", aggfunc="sum")` |
| garder certaines valeurs | `t.stringColumn("dpt").isIn("31", "75")` | `df[df.dpt.isin(["31", "75"])]` |

Cette fois, on travaille par décennie : les lignes sans année sont retirées dès le chargement, comme décidé en 04.2. La décennie se calcule comme dans `Decades`.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/Trends.java`, sans squelette cette fois. Elle charge la table sans ses lignes incomplètes, lui ajoute la colonne `decennie`, garde les quatre prénoms `MARIE`, `JEAN`, `EMMA` et `KEVIN` (`isIn`), puis affiche leur tableau croisé (`pivot`) : une ligne par prénom, une colonne par décennie, et dans chaque case le total des naissances.

📖 [`Table.pivot`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#pivot%28java.lang.String,java.lang.String,java.lang.String,tech.tablesaw.aggregate.AggregateFunction%29) · [`StringColumn.isIn`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/StringColumn.html#isIn%28java.lang.String...%29)

```hint
`Table names = BirthNames.load().dropRowsWithMissingValues();`, la ligne `addColumns` de `Decades`, puis `Table four = names.where(names.stringColumn("preusuel").isIn("MARIE", "JEAN", "EMMA", "KEVIN"));` et `System.out.println(four.pivot("preusuel", "decennie", "nombre", sum));`. N'oubliez pas l'import statique de `sum`.
```

Lancez la classe avec `-Dmain=Trends` : une ligne par prénom, une colonne par décennie.

```text
                                                             Pivot: preusuel x decennie
 preusuel  |   1900   |   1910   |   1920   |   1930   |   1940   |   1950   |   1960   |  1970   |  1980   |  1990   |  2000   |  2010   |  2020  |
----------------------------------------------------------------------------------------------------------------------------------------------------
     EMMA  |    7953  |    5225  |    3795  |    1403  |     319  |     189  |     168  |    334  |   1600  |  18215  |  66878  |  49078  |  9836  |
     JEAN  |  174682  |  175370  |  303869  |  339908  |  421079  |  277190  |  122315  |  37464  |  28368  |  13080  |   8797  |   7675  |  1752  |
    KEVIN  |          |          |          |          |          |      41  |      71  |   1700  |  43801  |  83879  |  19877  |   1965  |   250  |
    MARIE  |  499943  |  334808  |  325982  |  249877  |  266987  |  218155  |  108326  |  53994  |  74486  |  69773  |  39849  |  11755  |  1706  |
```

`EMMA` revient dans les années 1990 après un creux de cinquante ans ; `KEVIN` apparaît dans les années 1950 et culmine dans les années 1990. Ses cinq premières cases sont **vides** : aucune ligne `KEVIN` n'existe pour ces décennies, et le tableau croisé ne peut pas dire mieux que « pas de valeur ». Ce manquant-là signifie zéro naissance publiée, ou moins de 3 par an (retirées en 04.2) ; pandas l'afficherait `NaN`, et `fill_value=0` le remplacerait.

La décennie 2020 ne compte que 2020 à 2022 : elle n'est pas comparable aux autres.

Le contrôle suivant lance `Trends` et lit le tableau croisé :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/Trends.java" ] || { echo "Il manque Trends.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Trends 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Trends ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -qE "preusuel +\| +1900 +\| +1910 +\|" || { echo "Le tableau doit avoir une colonne par décennie, de 1900 à 2020 (pivot sur decennie)."; exit 1; }
echo "$OUT" | grep -qE "^ *KEVIN +\| +\| +\| +\| +\| +\| +41 +\|" || { echo "La ligne KEVIN doit commencer par cinq cases vides, puis 41 dans les années 1950."; exit 1; }
echo "$OUT" | grep -qE "^ *MARIE +\| +499943 +\|" || { echo "La ligne MARIE doit commencer par 499943 (années 1900)."; exit 1; }
[ "$(echo "$OUT" | grep -cE "^ *(MARIE|JEAN|EMMA|KEVIN) +\|")" = "4" ] || { echo "Le tableau doit avoir exactement quatre lignes : MARIE, JEAN, EMMA, KEVIN."; exit 1; }
echo "Le tableau croisé est juste : quatre prénoms, une colonne par décennie, des cases vides pour KEVIN avant 1950."
```

````solution
`src/main/java/com/example/dataframes/Trends.java` :

```java
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class Trends {
    public static void main(String[] args) {
        Table names = BirthNames.load().dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie"));
        Table four = names.where(names.stringColumn("preusuel").isIn("MARIE", "JEAN", "EMMA", "KEVIN"));
        System.out.println(four.pivot("preusuel", "decennie", "nombre", sum));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Trends.java <<'EOF'
package com.example.dataframes;

import static tech.tablesaw.aggregate.AggregateFunctions.sum;

import tech.tablesaw.api.Table;

public class Trends {
    public static void main(String[] args) {
        Table names = BirthNames.load().dropRowsWithMissingValues();
        names.addColumns(names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie"));
        Table four = names.where(names.stringColumn("preusuel").isIn("MARIE", "JEAN", "EMMA", "KEVIN"));
        System.out.println(four.pivot("preusuel", "decennie", "nombre", sum));
    }
}
EOF
```
````
