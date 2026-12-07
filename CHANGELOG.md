# Changelog

Un tag `<dossier>/vN` = une version publiée.

## Bits agnostiques — 2026-12-08

Retour de Boris : un bit se lit dans n'importe quelle stack. Phrases qui nommaient le parcours ou la stack, supposaient un geste fait ailleurs ou reprenaient l'exemple d'un autre contenu, réécrites ; « La suite : » remplacé par un lien qui dit son sujet (règle et contrôle `bit-agnostic`, layers-platform#309).

- `java-frameworks-today` v2
- `spring-boot-configuration` v2
- `spring-history` v2

## 2026-12-04 — spring-batch-import-lab v2

Descriptions des étapes 03, 05 et 06 réécrites : elles donnaient l'issue des expériences (JobInstanceAlreadyCompleteException, arrêt à la première ligne fausse, panne au 25e chunk et reprise à la ligne 12 002). Aucun bloc exec, verify ou solution modifié.

## 2026-12-04 — java-dataframes-lab v2

Descriptions des étapes 02, 03, 05 et 06 réécrites : elles donnaient les arguments (summarize(nombre, sum).by(preusuel, sexe)), la chaîne de jointure et l'issue des expériences (zéro perdu, encodage, Corse perdue). Aucun bloc exec, verify ou solution modifié.

## 2026-12-04 — java-dataframes-lab v1

Lab dataframes Java (contrat 2da7479) : 8 étapes + kit (projet Maven, solutions) ; Tablesaw 0.44.4, DuckDB 2.0.1.0, Fichier des prénoms Insee 2023 + COG 2026 téléchargés avec empreintes. Lint strict propre (1 avertissement beginner-block voulu), rejeu 15/15 (must-fail-first), relecture notée 75 (guidage 0) puis 83,3 après corrections.

## 2026-12-04 — spring-batch-import-lab v1

Lab Spring Batch (contrat 2da7479) : 7 étapes + kit (2 CSV de 20 000 contacts, générateur, schéma, solutions). Lint strict propre, rejeu 14/14 (must-fail-first), relecture notée 76,7 puis 86,7 après corrections.

## 2026-12-04 — v1 publiée

Tags `<dossier>/v1` sur 147d807 pour les 7 contenus et `stacks/spring-boot-intro/v1` ; créés et publiés dans /admin le 2026-12-04 à la demande de Boris (pages publiques en 200).

## Historique

- 2026-12-03 : contrats validés par Boris (7 contenus de la stack spring-boot-intro), contenus à écrire.
- 2026-12-04 : 7 contenus écrits (spring-history, java-frameworks-today, spring-ioc-container, spring-boot-role, spring-boot-configuration, flyway-migrations, spring-contacts-api-lab) et la stack spring-boot-intro ; lint strict propre, rejeu du lab 16/16, relecture notée .
