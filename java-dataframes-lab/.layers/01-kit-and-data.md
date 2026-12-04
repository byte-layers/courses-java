---
title: "01 - Poser le kit et télécharger les données"
description: "Vérifier le JDK, créer le projet Maven du kit (lanceur mvnw, pom avec Tablesaw et DuckDB, classe Explore), télécharger le Fichier des prénoms et le Code officiel géographique de l'Insee en contrôlant leur empreinte, puis lancer le kit une première fois."
---

Cette étape prépare le terrain : le projet Maven, les données de l'Insee et un premier lancement. Elle est entièrement un **support** : vous pouvez lancer ses blocs avec ▶ sans tout comprendre, le sujet du lab commence à l'étape 02.

## 01.1 - Vérifier le JDK

Le projet se compile en Java 25. Affichez la version de votre JDK :

```exec
java -version
```

La première ligne doit commencer par `java version "25` ou `openjdk version "25` (par exemple `java version "25.0.2" 2026-01-20 LTS`). Avec une version plus ancienne, la compilation échouera : installez un JDK 25, par exemple depuis [Adoptium](https://adoptium.net/temurin/releases/?version=25), puis rouvrez le terminal.

## 01.2 - Créer le projet Maven du kit

Le kit tient en quatre fichiers, posés en un seul bloc dans `~/byte-layers/java/dataframes` :

- le **Maven Wrapper** : le script `mvnw` télécharge lui-même la bonne version de Maven au premier lancement, ce qui évite d'installer Maven. Le script vient de Maven Central, dans sa forme « script seul » ; `maven-wrapper.properties` dit quelle version de Maven télécharger, ici la 3.10.2 ;
- le `pom.xml`, qui déclare les deux bibliothèques du lab et une façon de lancer une classe avec les bonnes options de la JVM ;
- la classe `Explore`, que vous remplirez à l'étape 02 ; pour l'instant, elle affiche seulement la version de Java.

```exec
mkdir -p ~/byte-layers/java/dataframes/.mvn/wrapper ~/byte-layers/java/dataframes/src/main/java/com/example/dataframes && cd ~/byte-layers/java/dataframes && curl -fsSLo wrapper.zip https://repo.maven.apache.org/maven2/org/apache/maven/wrapper/maven-wrapper-distribution/3.3.4/maven-wrapper-distribution-3.3.4-only-script.zip && unzip -qo wrapper.zip mvnw mvnw.cmd && rm wrapper.zip && chmod +x mvnw
cat > .mvn/wrapper/maven-wrapper.properties <<'EOF'
wrapperVersion=3.3.4
distributionType=only-script
distributionUrl=https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/3.10.2/apache-maven-3.10.2-bin.zip
EOF
cat > pom.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<project xmlns="http://maven.apache.org/POM/4.0.0"
         xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
         xsi:schemaLocation="http://maven.apache.org/POM/4.0.0 https://maven.apache.org/xsd/maven-4.0.0.xsd">
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.example</groupId>
  <artifactId>dataframes</artifactId>
  <version>1.0</version>

  <properties>
    <maven.compiler.release>25</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
    <!-- la classe lancée par exec:exec, et la taille maximale du tas -->
    <main>Explore</main>
    <heap>1g</heap>
  </properties>

  <dependencies>
    <dependency>
      <groupId>tech.tablesaw</groupId>
      <artifactId>tablesaw-core</artifactId>
      <version>0.44.4</version>
    </dependency>
    <dependency>
      <groupId>org.duckdb</groupId>
      <artifactId>duckdb_jdbc</artifactId>
      <version>2.0.1.0</version>
    </dependency>
    <dependency>
      <groupId>org.slf4j</groupId>
      <artifactId>slf4j-nop</artifactId>
      <version>2.0.20</version>
    </dependency>
  </dependencies>

  <build>
    <plugins>
      <plugin>
        <groupId>org.codehaus.mojo</groupId>
        <artifactId>exec-maven-plugin</artifactId>
        <version>3.6.3</version>
        <configuration>
          <executable>${java.home}/bin/java</executable>
          <arguments>
            <argument>-Xmx${heap}</argument>
            <argument>--enable-native-access=ALL-UNNAMED</argument>
            <argument>--sun-misc-unsafe-memory-access=allow</argument>
            <argument>-classpath</argument>
            <classpath/>
            <argument>com.example.dataframes.${main}</argument>
          </arguments>
        </configuration>
      </plugin>
    </plugins>
  </build>
</project>
EOF
cat > src/main/java/com/example/dataframes/Explore.java <<'EOF'
package com.example.dataframes;

public class Explore {
    public static void main(String[] args) {
        System.out.println("Java " + Runtime.version() + " : le kit est prêt.");
    }
}
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p …/.mvn/wrapper …/src/main/java/com/example/dataframes` | crée le dossier du projet, celui du Wrapper et celui des classes, parents compris |
> | `curl -fsSLo wrapper.zip <url>` | télécharge l'archive du Wrapper : `-f` échoue sur une erreur HTTP, `-sS` reste silencieux sauf erreur, `-L` suit les redirections, `-o` écrit dans le fichier |
> | `unzip -qo wrapper.zip mvnw mvnw.cmd` | n'extrait que les deux lanceurs, `mvnw` (macOS, Linux, Git Bash) et `mvnw.cmd` (Windows), sans question si les fichiers existent |
> | `chmod +x mvnw` | rend le script exécutable |
> | `&&` | ne passe à la commande suivante que si la précédente a réussi |
> | `cat > fichier <<'EOF'` … `EOF` | écrit dans le fichier tout le texte jusqu'à la ligne `EOF`, trois fois ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter `$` dans le texte |

Ce que le `pom.xml` apporte :

| Élément du `pom.xml` | Ce qu'il apporte |
|---|---|
| `tablesaw-core` 0.44.4 | **Tablesaw**, la bibliothèque de dataframes : tables, colonnes typées, lecture CSV, filtres, agrégations, jointures |
| `duckdb_jdbc` 2.0.1.0 | **DuckDB** et son pilote JDBC, pour l'étape 07 : une base SQL qui tourne dans le processus Java, sans serveur |
| `slf4j-nop` | Tablesaw écrit ses journaux par SLF4J ; sans implémentation, SLF4J affiche `No SLF4J providers were found` et jette les messages. `slf4j-nop` dit explicitement qu'on n'en veut pas |
| `exec-maven-plugin` | `exec:exec` lance la classe dans une JVM à part, avec les arguments listés : c'est là que se règlent les options ci-dessous |
| propriété `main` | le nom de la classe à lancer, `Explore` par défaut ; `-Dmain=Top` en lance une autre |
| propriété `heap` | la taille maximale du tas (`-Xmx`), `1g` par défaut ; l'étape 07 la fait varier |

Les deux options de la JVM répondent à des avertissements réels de Java 25, que le lab traite au lieu de les laisser défiler :

| Option | Sans elle, Java affiche | Pourquoi |
|---|---|---|
| `--enable-native-access=ALL-UNNAMED` | `WARNING: A restricted method in java.lang.System has been called` … `Use --enable-native-access=ALL-UNNAMED to avoid a warning` | DuckDB est écrit en C++ : son pilote charge une bibliothèque native. Depuis Java 24, ce chargement avertit tant qu'on ne l'a pas autorisé ; une version future le refusera |
| `--sun-misc-unsafe-memory-access=allow` | `WARNING: A terminally deprecated method in sun.misc.Unsafe has been called` … `sun.misc.Unsafe::invokeCleaner will be removed in a future release` | Tablesaw dépend de la bibliothèque classgraph 4.8.168, qui appelle une méthode de `sun.misc.Unsafe` promise à la suppression. L'option l'autorise sans avertir ; le jour où Java la retire, il faudra une version de Tablesaw qui ne s'en sert plus |

📖 [JEP 472 : Enabling native access](https://openjdk.org/jeps/472#Enabling-native-access) · [JEP 471 : Allowing use of the memory-access methods](https://openjdk.org/jeps/471#Allowing-use-of-the-memory-access-methods-in-sun-misc-Unsafe) · [SLF4J : No SLF4J providers](https://www.slf4j.org/codes.html#noProviders)

Voici le projet obtenu ; chaque étape y ajoutera une classe dans `src/main/java/com/example/dataframes/` :

```text
~/byte-layers/java/dataframes/
├── mvnw, mvnw.cmd, .mvn/wrapper/maven-wrapper.properties    le lanceur Maven
├── pom.xml
└── src/main/java/com/example/dataframes/Explore.java
```

Cochez quand le rôle de chaque dépendance et de chaque option est clair :

```acknowledge
J'ai lu ce que le pom.xml apporte
```

## 01.3 - Télécharger les données et contrôler leur empreinte

Le lab analyse deux fichiers publics de l'Insee, sous [Licence Ouverte 2.0](https://www.insee.fr/fr/information/2008466#titre-bloc-10), qui autorise la réutilisation à condition de citer la source :

| Fichier | Ce qu'il contient | Source |
|---|---|---|
| `dpt2022.csv` (dans `dpt2022_csv.zip`, 13,8 Mo ; 81 Mo et 3 835 768 lignes une fois dézippé) | les prénoms des enfants nés en France de 1900 à 2022, par sexe, année et département de naissance | Source : Insee, [Fichier des prénoms, édition 2023](https://www.insee.fr/fr/statistiques/7633685), paru le 4 juillet 2023 |
| `v_departement_2026.csv`, `v_region_2026.csv` | les départements et les régions, avec leurs codes et leurs noms | Source : Insee, [Code officiel géographique au 1er janvier 2026](https://www.insee.fr/fr/information/8740222) |

Le lab ne copie pas ces fichiers : vous les téléchargez depuis le site de l'Insee. Pour être sûr d'analyser exactement les mêmes octets que le lab, on contrôle leur **empreinte** SHA-256 : un fichier modifié d'un seul octet en donne une tout autre. Le bloc suivant écrit les trois empreintes attendues dans `data/SHA256SUMS`, télécharge les trois fichiers, compare les empreintes, puis dézippe le fichier des prénoms :

```exec
mkdir -p ~/byte-layers/java/dataframes/data && cd ~/byte-layers/java/dataframes/data && cat > SHA256SUMS <<'EOF'
1263efc384a5eb5b9a768df342d05aec1f612e2be4d60d4cd911ff9b136ddf0b  dpt2022_csv.zip
513900ca23edc682ef9b912d7bfc317129eac3a7d71ff19bc22b40ea4838e6eb  v_departement_2026.csv
d903566d9c0d263389d279baea6761917b7460749a07bec8ba37dd8f2ff7d98a  v_region_2026.csv
EOF
curl -fsSLO https://www.insee.fr/fr/statistiques/fichier/7633685/dpt2022_csv.zip && curl -fsSLO https://www.insee.fr/fr/statistiques/fichier/8740222/v_departement_2026.csv && curl -fsSLO https://www.insee.fr/fr/statistiques/fichier/8740222/v_region_2026.csv && sha256sum -c SHA256SUMS && unzip -qo dpt2022_csv.zip
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `cat > SHA256SUMS <<'EOF'` … `EOF` | écrit les empreintes attendues, une ligne par fichier |
> | `curl -fsSLO <url>` | télécharge un fichier ; `-O` (majuscule) garde le nom qu'il a dans l'adresse |
> | `sha256sum -c SHA256SUMS` | recalcule l'empreinte de chaque fichier et la compare à la liste |
> | `&& unzip -qo dpt2022_csv.zip` | dézippe le fichier des prénoms, seulement si les trois contrôles ont réussi |

Les trois lignes du contrôle doivent dire `OK` :

```text
dpt2022_csv.zip: OK
v_departement_2026.csv: OK
v_region_2026.csv: OK
```

Sur un macOS plus ancien qui n'a pas `sha256sum`, `shasum -a 256 -c SHA256SUMS` fait la même chose. Une ligne `FAILED` veut dire que le fichier téléchargé n'est pas celui du lab (téléchargement coupé, fichier republié) : supprimez-le et relancez le bloc.

## 01.4 - Lancer le kit

La commande qui lance une classe du projet servira à chaque étape. La première fois, `mvnw` télécharge Maven puis les dépendances du `pom.xml` : comptez une à deux minutes.

```exec
cd ~/byte-layers/java/dataframes && ./mvnw -q compile exec:exec
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `./mvnw` | le lanceur Maven du projet (sous Windows, `./mvnw.cmd` si `./mvnw` ne se lance pas) |
> | `-q` | n'affiche que les erreurs de Maven et la sortie du programme |
> | `compile` | compile les classes de `src/main/java` |
> | `exec:exec` | lance la classe de la propriété `main` dans une JVM, avec les options du `pom.xml` |

La sortie tient en une ligne, par exemple avec le JDK de test (un autre JDK 25 affiche une autre chaîne de version) :

```text
Java 25.0.2+10-LTS-69 : le kit est prêt.
```

Pour lancer une autre classe, on ajoute `-Dmain=<NomDeLaClasse>`, qui remplace la valeur de la propriété `main` : `./mvnw -q compile exec:exec -Dmain=Top` lancera la classe `Top` de l'étape 03.
