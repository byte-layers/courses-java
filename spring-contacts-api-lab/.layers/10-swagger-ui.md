---
title: "10 - Documenter l'API avec Swagger UI"
description: "Ajouter la dépendance springdoc-openapi au pom.xml : la description OpenAPI de l'API est générée depuis les contrôleurs, sur /v3/api-docs, et Swagger UI l'affiche sur /swagger-ui.html. Lui donner un titre avec @OpenAPIDefinition, puis essayer une route depuis l'interface."
---

L'API a cinq routes, et seuls ceux qui ont lu le code les connaissent. **OpenAPI** est un format standard qui décrit une API REST : ses chemins, ses paramètres, ses corps, ses réponses. **Swagger UI** est une page web qui affiche cette description et permet d'appeler chaque route. Avec **springdoc-openapi**, la description se déduit des contrôleurs déjà écrits, sans une ligne de plus. La section est un **objectif**.

## 10.1 - Ajouter springdoc et donner un titre à l'API

<!-- goal: install, configure, observe -->

springdoc n'est pas un starter de Spring Boot : c'est un projet à part, absent du formulaire de l'Initializr, et le parent de Boot ne fixe pas sa version. Sa dépendance porte donc une `<version>`, à choisir selon la version de Boot : la ligne 3.x de springdoc vise Spring Boot 4. Le lab utilise la 3.2.1.

| Élément | Valeur |
|---|---|
| `groupId` | `org.springdoc` |
| `artifactId` | `springdoc-openapi-starter-webmvc-ui` : la description OpenAPI pour Spring MVC, et Swagger UI |
| `version` | `3.2.1` |

Par défaut, la description s'intitule `OpenAPI definition`, en version `v0`. L'annotation `@OpenAPIDefinition`, posée sur une classe de configuration comme la classe `main`, lui donne un titre et une version, avec un `@Info(title = …, version = …)`.

🚧 **À écrire** : ajoutez la dépendance au `pom.xml`, dans `<dependencies>`. Puis, dans `ContactsApiApplication.java`, ajoutez sous `@SpringBootApplication` une `@OpenAPIDefinition` dont l'`info` a le titre `API des contacts` et la version `v1`.

📖 [springdoc-openapi : Getting Started](https://springdoc.org/#getting-started) · [Swagger : `@OpenAPIDefinition` et `@Info`](https://github.com/swagger-api/swagger-core/wiki/Swagger-2.X---Annotations#openapidefinition)

```hint
La dépendance : `<dependency>` avec les trois éléments du tableau, à côté des autres. L'annotation : `@OpenAPIDefinition(info = @Info(title = "API des contacts", version = "v1"))`, avec les imports `io.swagger.v3.oas.annotations.OpenAPIDefinition` et `io.swagger.v3.oas.annotations.info.Info`.
```

Relancez l'application : `mvnw` télécharge springdoc au premier lancement. Ouvrez [http://localhost:8481/swagger-ui.html](http://localhost:8481/swagger-ui.html) : l'adresse redirige vers `/swagger-ui/index.html`, et la page affiche **API des contacts**, `v1`, avec les routes de `contact-controller`, et `/hello` de l'étape 02 dans `hello-controller`.

Ce contrôleur d'essai n'a plus de rôle : le supprimer est facultatif, aucun contrôle ne le demande.

Dépliez `POST /api/v1/contacts`, cliquez **Try it out**, modifiez le corps d'exemple, puis **Execute** : la page montre la commande `curl` équivalente, puis le code `201` et la réponse. La description brute, en JSON, est sur [http://localhost:8481/v3/api-docs](http://localhost:8481/v3/api-docs).

> 💡 **Remarque.** En production, on n'expose pas forcément Swagger UI ni `/v3/api-docs` : `springdoc.swagger-ui.enabled=false` et `springdoc.api-docs.enabled=false` les coupent, par exemple dans un profil `prod`.

Le contrôle suivant démarre l'application sur le port 8482, lit le titre dans `/v3/api-docs` et ouvre Swagger UI :

```verify
D=~/byte-layers/java/contacts-api
grep -q "<artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>" "$D/pom.xml" || { echo "Le pom.xml n'a pas la dépendance springdoc-openapi-starter-webmvc-ui."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
DOCS=$(curl -s http://localhost:8482/v3/api-docs)
UI=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/swagger-ui/index.html)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
echo "$DOCS" | grep -q '"title":"API des contacts"' || { echo "Le titre de /v3/api-docs n'est pas « API des contacts » : vérifiez @OpenAPIDefinition. Début de la réponse : $(echo "$DOCS" | head -c 150)"; exit 1; }
echo "$DOCS" | grep -q '"/api/v1/contacts/{id}"' || { echo "/v3/api-docs ne décrit pas /api/v1/contacts/{id}."; exit 1; }
[ "$UI" = "200" ] || { echo "Swagger UI ne répond pas sur /swagger-ui/index.html (code $UI)."; exit 1; }
cd / && rm -rf "$T"
echo "L'API se décrit sur /v3/api-docs (« API des contacts », v1) et s'essaie dans Swagger UI."
```

````solution
`pom.xml`, la dépendance à ajouter dans `<dependencies>` :

```xml
		<dependency>
			<groupId>org.springdoc</groupId>
			<artifactId>springdoc-openapi-starter-webmvc-ui</artifactId>
			<version>3.2.1</version>
		</dependency>
```

`src/main/java/com/example/contacts/ContactsApiApplication.java` :

```java
package com.example.contacts;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@OpenAPIDefinition(info = @Info(title = "API des contacts", version = "v1"))
public class ContactsApiApplication {

	public static void main(String[] args) {
		SpringApplication.run(ContactsApiApplication.class, args);
	}

}
```

La même chose, écrite par une commande : la première insère la dépendance avant celle de H2, la seconde réécrit la classe `main`.

```bash
cd ~/byte-layers/java/contacts-api && sed -i.bak 's#<groupId>com.h2database</groupId>#<groupId>org.springdoc</groupId><artifactId>springdoc-openapi-starter-webmvc-ui</artifactId><version>3.2.1</version></dependency><dependency><groupId>com.h2database</groupId>#' pom.xml && rm pom.xml.bak
```

> 🔍 **Comprendre la commande `sed`**
> - `sed -i.bak '…' pom.xml` modifie `pom.xml` sur place et garde une copie `pom.xml.bak`, que `rm` supprime ensuite ; le suffixe `.bak` rend la commande valable sous macOS comme sous Linux ;
> - `s#avant#après#` remplace le texte `avant` par `après` ; le séparateur est `#` parce que le texte contient des `/` ;
> - le texte cherché est l'ouverture de la dépendance H2, `<groupId>com.h2database</groupId>` ; il est remplacé par la dépendance springdoc complète, fermée par `</dependency>`, suivie d'une nouvelle ouverture `<dependency>` et du même `groupId` H2 : la dépendance de H2 reste entière, juste après celle de springdoc.

```bash
cat > ~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/ContactsApiApplication.java <<'EOF'
package com.example.contacts;

import io.swagger.v3.oas.annotations.OpenAPIDefinition;
import io.swagger.v3.oas.annotations.info.Info;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;

@SpringBootApplication
@OpenAPIDefinition(info = @Info(title = "API des contacts", version = "v1"))
public class ContactsApiApplication {

	public static void main(String[] args) {
		SpringApplication.run(ContactsApiApplication.class, args);
	}

}
EOF
```
````
