---
title: "03 - La configuration en YAML, et la console H2"
description: "Remplacer application.properties par application.yaml : le port, une base H2 en mémoire au nom fixe, la console web de H2 et l'affichage du SQL. Puis ouvrir la console H2 dans le navigateur et s'y connecter."
---

Dans le TP, l'adresse de la base, l'utilisateur et le mot de passe étaient dans `persistence.xml`. Avec Spring Boot, ils vont dans le fichier de configuration de l'application, comme le port de l'étape 01. Les deux sections de cette étape sont des **objectifs**.

## 03.1 - Passer la configuration en YAML

<!-- goal: configure -->

Spring Boot lit `application.properties` **ou** `application.yaml` dans `src/main/resources`. Les deux disent la même chose ; le YAML range les propriétés en arbre, ce qui évite de répéter les préfixes quand elles se multiplient. Les deux lignes actuelles s'écrivent ainsi dans chaque format :

```properties
spring.application.name=contacts-api
server.port=8481
```

En YAML, les mêmes deux propriétés deviennent un arbre, un niveau par morceau de la clé :

```yaml
spring:
  application:
    name: contacts-api

server:
  port: 8481
```

Chaque point de la clé devient un niveau, indenté de deux espaces ; jamais de tabulation en YAML. Si les deux fichiers existent, Spring Boot les lit tous les deux et `.properties` l'emporte : on n'en garde qu'un. Le bit [Régler une application Spring Boot](https://byte-layers.com/fr/bits/spring-boot-configuration) montre l'ordre complet des sources de configuration.

Le fichier doit maintenant dire aussi où est la base, et ouvrir sa console :

| Propriété | Valeur | Pourquoi |
|---|---|---|
| `spring.datasource.url` | `jdbc:h2:mem:contacts` | une base H2 **en mémoire**, au nom fixe : au lieu du nom tiré au hasard de l'étape 01, vous pourrez vous y connecter depuis la console |
| `spring.h2.console.enabled` | `true` | ouvre la console web de H2 sur `/h2-console` |
| `spring.jpa.show-sql` | `true` | Hibernate affiche dans le journal chaque requête SQL qu'il envoie |

L'utilisateur et le mot de passe n'ont pas besoin d'être écrits : pour une base H2, Boot prend l'utilisateur `sa` et un mot de passe vide.

🚧 **À écrire** : supprimez `src/main/resources/application.properties`, et créez à sa place `src/main/resources/application.yaml` avec les deux propriétés actuelles et les trois du tableau.

📖 [Working With YAML](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.yaml) · [Configure a DataSource](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.datasource.configuration) · [H2 Web Console](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.h2-web-console)

```hint
Sous `spring:`, quatre branches côte à côte : `application:` (avec `name`), `datasource:` (avec `url`), `h2:` puis `console:` (avec `enabled: true`), et `jpa:` (avec `show-sql: true`). `server:` reste au premier niveau, sans indentation.
```

Le contrôle suivant vérifie les fichiers, puis démarre l'application sur le port 8482 : il lit dans le journal l'adresse de la base et ouvre la console.

```verify
D=~/byte-layers/java/contacts-api/src/main/resources
[ -f "$D/application.properties" ] && { echo "application.properties existe encore : supprimez-le, il l'emporterait sur le YAML."; exit 1; }
[ -f "$D/application.yaml" ] || { echo "Il n'y a pas de application.yaml dans src/main/resources."; exit 1; }
grep -qE "show-sql:[[:space:]]*['\"]?true" "$D/application.yaml" || { echo "application.yaml n'active pas show-sql (jpa: puis show-sql: true)."; exit 1; }
T=$(mktemp -d) && cp -R ~/byte-layers/java/contacts-api/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/h2-console/)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
grep -q "Started ContactsApiApplication" app.log || { echo "L'application ne démarre pas (le YAML est-il bien indenté ?) :"; grep -E "APPLICATION FAILED|Caused by|Reason" app.log | head -3; exit 1; }
grep -qE "url=jdbc:h2:mem:contacts( |;)" app.log || { echo "La base n'est pas jdbc:h2:mem:contacts : vérifiez spring.datasource.url."; exit 1; }
grep -q "\[contacts-api\]" app.log || { echo "Le nom de l'application n'est plus contacts-api : vérifiez spring.application.name."; exit 1; }
[ "$CODE" = "200" ] || { echo "La console H2 ne répond pas sur /h2-console/ (code $CODE) : vérifiez spring.h2.console.enabled."; exit 1; }
cd / && rm -rf "$T"
echo "La configuration est en YAML : base jdbc:h2:mem:contacts, console H2 ouverte."
```

````solution
`src/main/resources/application.yaml` :

```yaml
spring:
  application:
    name: contacts-api
  datasource:
    url: jdbc:h2:mem:contacts
  h2:
    console:
      enabled: true
  jpa:
    show-sql: true

server:
  port: 8481
```

La même chose, écrite par une commande :

```bash
cd ~/byte-layers/java/contacts-api/src/main/resources && rm -f application.properties && cat > application.yaml <<'EOF'
spring:
  application:
    name: contacts-api
  datasource:
    url: jdbc:h2:mem:contacts
  h2:
    console:
      enabled: true
  jpa:
    show-sql: true

server:
  port: 8481
EOF
```
````

## 03.2 - Se connecter à la console H2

<!-- goal: run, observe -->

Relancez l'application dans son terminal (Ctrl+C si elle tourne encore, puis la même commande) :

```bash
cd ~/byte-layers/java/contacts-api && ./mvnw spring-boot:run
```

Le journal annonce maintenant la base au nom fixe, et la console :

```text
... H2 console available at '/h2-console'. Database available at 'jdbc:h2:mem:contacts'
... HikariPool-1 - Added connection conn0: url=jdbc:h2:mem:contacts user=SA
```

Ouvrez [http://localhost:8481/h2-console](http://localhost:8481/h2-console). Dans le formulaire, mettez `jdbc:h2:mem:contacts` dans **JDBC URL**, `sa` dans **User Name**, laissez **Password** vide, puis **Connect**. La colonne de gauche montre le schéma `PUBLIC`, et une seule table : `flyway_schema_history`. Flyway l'a créée au démarrage pour noter les migrations appliquées ; elle n'en note encore aucune, puisqu'il n'y en a pas.

> 💡 **Remarque.** La base vit dans la mémoire de l'application : chaque redémarrage repart d'une base vide. C'est voulu ici, Flyway la reconstruira à chaque fois. Pour la garder entre deux lancements, H2 sait écrire dans un fichier (`jdbc:h2:file:./data/contacts`) ; une vraie base, PostgreSQL par exemple, demande seulement de changer la dépendance `h2` et ces trois propriétés : URL, utilisateur, mot de passe.

```acknowledge
Je me suis connecté à la console H2 et j'ai vu la table flyway_schema_history
```
