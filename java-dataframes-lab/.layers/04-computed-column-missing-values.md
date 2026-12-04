---
title: "04 - Une colonne calculée, et les valeurs manquantes"
description: "Écrire la classe Decades : calculer une colonne decennie à partir de annais avec map, l'ajouter à la table avec addColumns, voir le manquant se propager. Puis compter les valeurs manquantes avec missingValueCounts, supprimer les lignes incomplètes avec dropRowsWithMissingValues, et mesurer ce que cette suppression retire."
---

Pour suivre un prénom dans le temps, l'année est trop fine : on veut la **décennie**, 1900, 1910… Elle n'est pas dans le fichier, on la **calcule** à partir de `annais`. Le calcul va croiser les valeurs manquantes déclarées à l'étape 02. Les deux sections sont des **objectifs**.

## 04.1 - Calculer la décennie

<!-- goal: implement, run, observe -->

Une **colonne calculée** se fabrique à partir d'une autre colonne, puis s'ajoute à la table. `map` applique une fonction à chaque valeur d'une colonne et rend une nouvelle colonne du même type ; `addColumns` l'ajoute à la table, en dernière position. Contrairement à `where`, `addColumns` **modifie** la table sur laquelle on l'appelle.

L'exemple du tableau calcule autre chose, le nombre de naissances arrondi à la dizaine inférieure ; la décennie se calcule de la même façon, à partir de l'année.

| Geste | Tablesaw | pandas |
|---|---|---|
| calculer une colonne | `t.intColumn("nombre").map(n -> n / 10 * 10).setName("dizaines")` | `df["nombre"] // 10 * 10` |
| l'ajouter à la table | `t.addColumns(colonne)` | `df["dizaines"] = …` |

`n / 10 * 10` est une division entière, qui arrondit vers le bas : `127 / 10` vaut `12`, fois 10, `120`.

🚧 **À écrire** : créez `src/main/java/com/example/dataframes/Decades.java` à partir de ce squelette.

```java
package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        // TODO : une colonne decennie calculée à partir de l'année,
        // avec map() et setName()
        // TODO : l'ajouter à names avec addColumns
        // TODO : afficher first(3) et last(3)
    }
}
```

📖 [Tablesaw : Adding the new columns to the table](https://jtablesaw.github.io/tablesaw/userguide/mapping#adding-the-new-columns-to-the-table) · [`AbstractColumn.map`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/columns/AbstractColumn.html#map%28java.util.function.Function%29) · [`Table.addColumns`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#addColumns%28tech.tablesaw.columns.Column...%29)

```hint
`IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");` puis `names.addColumns(decade);`. `setName` rend la colonne elle-même, ce qui permet de l'enchaîner.
```

Lancez la classe depuis le dossier du projet, en la choisissant avec `-Dmain` :

```bash
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec -Dmain=Decades
```

Les trois premières et les trois dernières lignes ont une colonne de plus :

```text
 sexe  |     preusuel     |  annais  |  dpt  |  nombre  |  decennie  |
----------------------------------------------------------------------
    1  |  _PRENOMS_RARES  |    1900  |   02  |       7  |      1900  |
    1  |  _PRENOMS_RARES  |    1900  |   04  |       9  |      1900  |
    1  |  _PRENOMS_RARES  |    1900  |   05  |       8  |      1900  |

 sexe  |  preusuel  |  annais  |  dpt  |  nombre  |  decennie  |
----------------------------------------------------------------
    2  |      ZYNA  |    2013  |   93  |       3  |      2010  |
    2  |      ZYNA  |          |       |      74  |            |
    2  |     ZYNEB  |          |       |     129  |            |
```

Sur les deux dernières lignes, `annais` est manquant, et `decennie` aussi : `map` ne reçoit que les valeurs présentes, et laisse le manquant manquant. Le manquant **se propage** à ce qu'on calcule à partir de lui, sans planter et sans inventer de valeur.

Le contrôle suivant lance `Decades` et lit les décennies affichées :

```verify
D=~/byte-layers/java/dataframes
[ -f "$D/src/main/java/com/example/dataframes/Decades.java" ] || { echo "Il manque Decades.java dans src/main/java/com/example/dataframes."; exit 1; }
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Decades 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Decades ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -qE "nombre +\| +decennie +\|" || { echo "La table doit avoir une dernière colonne nommée decennie."; exit 1; }
echo "$OUT" | grep -qE "1900 +\| +02 +\| +7 +\| +1900 +\|" || { echo "La première ligne (1900) doit avoir la décennie 1900 : affichez first(3)."; exit 1; }
echo "$OUT" | grep -qE "2013 +\| +93 +\| +3 +\| +2010 +\|" || { echo "La ligne de 2013 doit avoir la décennie 2010 : affichez last(3)."; exit 1; }
echo "La colonne decennie est calculée : 1900 pour 1900, 2010 pour 2013, vide quand l'année manque."
```

````solution
`src/main/java/com/example/dataframes/Decades.java` :

```java
package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Decades.java <<'EOF'
package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.first(3));
        System.out.println(names.last(3));
    }
}
EOF
```
````

## 04.2 - Compter les valeurs manquantes, et décider quoi en faire

<!-- goal: implement, run, observe -->

Avant d'agréger par décennie, il faut décider du sort des lignes sans année. Trois méthodes aident à le faire en connaissance de cause :

| Geste | Tablesaw | pandas |
|---|---|---|
| compter les manquants de chaque colonne | `t.missingValueCounts()` | `df.isna().sum()` |
| supprimer les lignes qui ont un manquant | `t.dropRowsWithMissingValues()` | `df.dropna()` |
| additionner une colonne | `t.intColumn("nombre").sum()` (rend un `double`) | `df["nombre"].sum()` |

🚧 **À écrire** : dans `src/main/java/com/example/dataframes/Decades.java`, remplacez l'affichage de `first(3)` et `last(3)` par :

```java
// TODO : afficher missingValueCounts() de names
// TODO : complete, la table names sans ses lignes incomplètes,
// avec dropRowsWithMissingValues
// TODO : afficher le nombre de lignes de names et de complete (rowCount)
// TODO : afficher la somme de nombre dans names, puis dans complete
// (sum() rend un double : convertissez-le en long pour l'affichage)
```

📖 [`Table.missingValueCounts`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#missingValueCounts%28%29) · [`Table.dropRowsWithMissingValues`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/Table.html#dropRowsWithMissingValues%28%29) · [`NumericColumn.sum`](https://javadoc.io/static/tech.tablesaw/tablesaw-core/0.44.4/tech/tablesaw/api/NumericColumn.html#sum%28%29)

```hint
`System.out.println(names.missingValueCounts());`, puis `Table complete = names.dropRowsWithMissingValues();`. Pour les sommes : `(long) names.intColumn("nombre").sum()` et la même chose sur `complete`.
```

Relancez `Decades` : les manquants de chaque colonne, puis les quatre nombres.

```text
 Missing Values [preusuel]  |  Missing Values [decennie]  |  Missing Values [dpt]  |  Missing Values [sexe]  |  Missing Values [annais]  |  Missing Values [nombre]  |
----------------------------------------------------------------------------------------------------------------------------------------------------------------------
                         0  |                      39333  |                 39333  |                      0  |                    39333  |                        0  |
Lignes : 3835767, complètes : 3796434
Naissances, toutes les lignes : 88150250
Naissances, lignes complètes : 79045578
```

Les 39 333 lignes incomplètes ne sont que 1 % des lignes, mais elles portent 9 104 672 naissances, **10 %** du total : ce sont les naissances des prénoms peu donnés, une fois regroupées. Supprimer les manquants n'est jamais neutre ; le bon choix dépend de la question :

- pour une analyse **par décennie ou par département**, ces lignes ne peuvent aller nulle part : on les retire, et on sait qu'on perd 10 % des naissances, surtout celles des prénoms rares ;
- pour le **total d'un prénom** sur toutes les années, elles comptent : on les garde. C'est ce que fera l'étape 05.

> ⚖️ **Supprimer, remplacer ou garder.** Remplacer un manquant par une valeur (la moyenne, `0`, l'année la plus fréquente) est l'autre option classique, `fillna` en pandas, `set(selection, valeur)` en Tablesaw. Ici ce serait inventer une année de naissance : on ne le fait pas.

Le contrôle suivant lance `Decades` et cherche les quatre nombres :

```verify
D=~/byte-layers/java/dataframes
T=$(mktemp -d) && cp -R "$D/pom.xml" "$D/mvnw" "$D/.mvn" "$D/src" "$T" && ln -s "$D/data" "$T/data" && cd "$T"
OUT=$(./mvnw -q compile exec:exec -Dmain=Decades 2>&1); RC=$?
cd / && rm -rf "$T"
[ $RC -eq 0 ] || { echo "Decades ne compile pas ou s'arrête sur une erreur :"; echo "$OUT" | grep -E "ERROR.*\.java|Exception" | head -5; exit 1; }
echo "$OUT" | grep -q "Missing Values \[decennie\]" || { echo "La sortie doit contenir missingValueCounts(), avec la colonne decennie."; exit 1; }
echo "$OUT" | grep -q "3796434" || { echo "On attend 3796434 lignes complètes (dropRowsWithMissingValues, puis rowCount)."; exit 1; }
echo "$OUT" | grep -q "88150250" || { echo "On attend la somme de nombre sur toutes les lignes : 88150250."; exit 1; }
echo "$OUT" | grep -q "79045578" || { echo "On attend la somme de nombre sur les lignes complètes : 79045578."; exit 1; }
echo "Les manquants sont comptés : 39333 lignes, qui portent 10 % des naissances."
```

````solution
`src/main/java/com/example/dataframes/Decades.java` :

```java
package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.missingValueCounts());

        Table complete = names.dropRowsWithMissingValues();
        System.out.println("Lignes : " + names.rowCount() + ", complètes : " + complete.rowCount());
        System.out.println("Naissances, toutes les lignes : " + (long) names.intColumn("nombre").sum());
        System.out.println("Naissances, lignes complètes : " + (long) complete.intColumn("nombre").sum());
    }
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes/Decades.java <<'EOF'
package com.example.dataframes;

import tech.tablesaw.api.IntColumn;
import tech.tablesaw.api.Table;

public class Decades {
    public static void main(String[] args) {
        Table names = BirthNames.load();
        IntColumn decade = names.intColumn("annais").map(year -> year / 10 * 10).setName("decennie");
        names.addColumns(decade);
        System.out.println(names.missingValueCounts());

        Table complete = names.dropRowsWithMissingValues();
        System.out.println("Lignes : " + names.rowCount() + ", complètes : " + complete.rowCount());
        System.out.println("Naissances, toutes les lignes : " + (long) names.intColumn("nombre").sum());
        System.out.println("Naissances, lignes complètes : " + (long) complete.intColumn("nombre").sum());
    }
}
EOF
```
````
