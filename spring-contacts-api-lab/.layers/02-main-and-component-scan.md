---
title: "02 - La classe main : @SpringBootApplication et @ComponentScan"
description: "Lire les trois annotations que regroupe @SpringBootApplication, écrire un premier contrôleur /hello dans le paquet racine, puis le déplacer hors de ce paquet et constater que Spring ne le trouve plus : le périmètre de @ComponentScan."
---

Dans le TP, `App.java` créait chaque objet. Ici, la classe `main` n'en crée aucun : elle démarre Spring, qui cherche lui-même les classes à instancier. Cette étape montre **où** il les cherche. La première section est un **support** ; la seconde est un **objectif**, avec une expérience.

## 02.1 - Lire `@SpringBootApplication`

Ouvrez `src/main/java/com/example/contacts/ContactsApiApplication.java`, tel que l'Initializr l'a généré :

```java
@SpringBootApplication
public class ContactsApiApplication {

	public static void main(String[] args) {
		SpringApplication.run(ContactsApiApplication.class, args);
	}

}
```

`SpringApplication.run` crée le **conteneur** de Spring (l'`ApplicationContext`), qui fabrique et relie les objets de l'application, les **beans**. L'annotation `@SpringBootApplication` en regroupe trois :

| Annotation | Ce qu'elle fait |
|---|---|
| `@SpringBootConfiguration` | la classe est une classe de configuration (une `@Configuration`) : elle peut déclarer des beans |
| `@EnableAutoConfiguration` | active l'auto-configuration : les beans déduits des bibliothèques présentes (la `DataSource` pour H2, Tomcat pour le web…) |
| `@ComponentScan` | parcourt **le paquet de cette classe et ses sous-paquets**, ici `com.example.contacts`, et crée un bean pour chaque classe annotée `@Component` ou l'une de ses variantes : `@Service`, `@Repository`, `@Controller`, `@RestController` |

C'est pourquoi la classe `main` se place dans le paquet **racine** : tout ce qui est en dessous est trouvé, ce qui est à côté ne l'est pas.

```text
src/main/java/com/example/
├── contacts/                         paquet de ContactsApiApplication : parcouru
│   ├── ContactsApiApplication.java
│   ├── web/                          sous-paquet : parcouru
│   ├── service/                      sous-paquet : parcouru
│   └── repository/                   sous-paquet : parcouru
└── hello/                            à côté, pas en dessous : ignoré
```

Le bit [Le conteneur Spring : qui crée vos objets ?](https://byte-layers.com/fr/bits/spring-ioc-container) montre le conteneur au travail.

```acknowledge
J'ai lu les trois annotations de @SpringBootApplication
```

## 02.2 - Un contrôleur trouvé, puis perdu

<!-- goal: implement, run, observe -->

Un **contrôleur** reçoit les requêtes HTTP. `@RestController` en fait un bean (c'est une variante de `@Component`) dont les méthodes renvoient directement le corps de la réponse ; `@GetMapping("/chemin")` associe une méthode à un `GET` sur ce chemin.

🚧 **À écrire** : créez `src/main/java/com/example/contacts/web/HelloController.java`, dans un nouveau sous-paquet `web`, à partir de ce squelette.

```java
package com.example.contacts.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

// TODO : l'annotation @RestController
public class HelloController {

    // TODO : @GetMapping sur le chemin "/hello"
    public String hello() {
        return "Bonjour";
    }
}
```

📖 [Declaring a controller : `@RestController`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann.html) · [Mapping requests : `@GetMapping`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-requestmapping.html)

```hint
`@RestController` se place au-dessus de `public class HelloController`, et `@GetMapping("/hello")` au-dessus de la méthode `hello()`.
```

Relancez l'application dans son terminal :

```bash
cd ~/byte-layers/java/contacts-api && ./mvnw spring-boot:run
```

Dans l'autre terminal, appelez la route :

```bash
curl http://localhost:8481/hello
```

La réponse est `Bonjour`. Vous n'avez écrit aucun `new HelloController()` : `@ComponentScan` a trouvé la classe dans `com.example.contacts.web`, Spring l'a instanciée et a enregistré sa route.

> **🧪 Manip — sortir le contrôleur du paquet racine**
>
> 1. Arrêtez l'application (Ctrl+C). Déplacez `HelloController.java` dans un dossier `src/main/java/com/example/hello/`, et changez sa première ligne en `package com.example.hello;` (l'IDE fait les deux avec un *Refactor > Move*).
> 2. Relancez `./mvnw spring-boot:run`, puis `curl http://localhost:8481/hello`.
> 3. Observez la réponse : `{"timestamp":"…","status":404,"error":"Not Found","path":"/hello"}`.
>
> *Observé : la classe compile, mais Spring ne la voit plus. `com.example.hello` n'est pas sous `com.example.contacts`, le paquet de la classe `main` : `@ComponentScan` ne la parcourt pas, aucun bean n'est créé, la route n'existe pas.*
>
> Remettez le contrôleur dans `com/example/contacts/web/`, avec `package com.example.contacts.web;`, et supprimez le dossier `com/example/hello/`.

Le contrôle suivant construit l'application, la démarre sur le port 8482 et appelle `/hello` :

```verify
D=~/byte-layers/java/contacts-api
F="$D/src/main/java/com/example/contacts/web/HelloController.java"
[ -f "$F" ] || { echo "Il n'y a pas de HelloController.java dans com/example/contacts/web/ : remettez-le dans ce paquet."; exit 1; }
[ -d "$D/src/main/java/com/example/hello" ] && { echo "Le dossier com/example/hello existe encore : supprimez-le, le contrôleur doit être dans com/example/contacts/web."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
BODY=$(curl -s http://localhost:8482/hello)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
[ "$BODY" = "Bonjour" ] || { echo "GET /hello doit répondre Bonjour ; réponse : $BODY"; exit 1; }
cd / && rm -rf "$T"
echo "Spring a trouvé HelloController : GET /hello répond Bonjour."
```

````solution
`src/main/java/com/example/contacts/web/HelloController.java` :

```java
package com.example.contacts.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HelloController {

    @GetMapping("/hello")
    public String hello() {
        return "Bonjour";
    }
}
```

La même chose, écrite par une commande :

```bash
mkdir -p ~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/web && rm -rf ~/byte-layers/java/contacts-api/src/main/java/com/example/hello && cat > ~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/web/HelloController.java <<'EOF'
package com.example.contacts.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HelloController {

    @GetMapping("/hello")
    public String hello() {
        return "Bonjour";
    }
}
EOF
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `mkdir -p …/web` | crée le dossier du paquet `web`, et ses parents s'il le faut |
> | `rm -rf …/com/example/hello` | supprime le dossier de l'expérience, s'il existe |
> | `cat > …/HelloController.java <<'EOF'` … `EOF` | écrit dans le fichier tout le texte jusqu'à la ligne `EOF` ; les guillemets autour du premier `EOF` empêchent le shell d'interpréter `$` dans le texte |
````
