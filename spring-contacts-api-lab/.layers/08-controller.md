---
title: "08 - Le contrôleur /api/v1/contacts, et la récursion JSON"
description: "Écrire ContactController : @RestController, @RequestMapping(\"/api/v1/contacts\"), deux GET avec @RequestParam et @PathVariable, ResponseEntity pour le 404. Renvoyer les entités telles quelles, rencontrer la récursion infinie entre Contact et Address, la lire dans le journal, puis la couper avec @JsonIgnore."
---

Le service sait lire et écrire les contacts ; il reste à les exposer en HTTP. Dans le TP, `AppConsole` lisait le clavier et appelait le service ; ici, un **contrôleur** reçoit les requêtes et Jackson, la bibliothèque JSON apportée par le starter web, écrit les réponses. Les deux sections sont des **objectifs**.

## 08.1 - Les deux routes de lecture

<!-- goal: implement, run -->

Une API REST range ses routes par **ressource**, au pluriel, et chaque verbe HTTP dit l'action :

| Requête | Ce qu'elle fait | Réponse |
|---|---|---|
| `GET /api/v1/contacts` | la liste ; `?q=pet` filtre par nom, `?domain=acme.test` par domaine d'email | `200` et un tableau |
| `GET /api/v1/contacts/2` | un contact | `200`, ou `404` s'il n'existe pas |
| `POST`, `PUT`, `DELETE` | créer, modifier, supprimer | à l'étape 09 |

Le préfixe `/api/v1` **versionne** l'API : le jour où le format des réponses change d'une façon qui casserait les clients, la nouvelle forme s'expose sous `/api/v2`, et `/api/v1` continue de servir les anciens.

Les annotations du contrôleur :

| Annotation | Rôle |
|---|---|
| `@RequestMapping("/api/v1/contacts")` sur la classe | le préfixe commun à toutes les routes de la classe |
| `@GetMapping` / `@GetMapping("/{id}")` | une méthode par route ; `{id}` est un morceau variable du chemin |
| `@PathVariable Long id` | reçoit ce morceau, converti en `Long` |
| `@RequestParam(required = false) String q` | reçoit le paramètre `?q=` de l'URL, ou `null` s'il manque |

Pour le `404`, la méthode rend un **`ResponseEntity`**, la réponse complète : statut, en-têtes, corps. `ResponseEntity.of(optional)` rend `200` avec le contenu de l'`Optional`, ou `404` s'il est vide. Le contrôleur reçoit le service par son constructeur, comme le service reçoit ses repositories.

🚧 **À écrire** : créez `src/main/java/com/example/contacts/web/ContactController.java` à partir de ce squelette. Pour l'instant, les méthodes renvoient les entités telles quelles.

```java
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
// TODO : @RequestMapping avec le préfixe "/api/v1/contacts"
public class ContactController {

    private final ContactService service;

    // TODO : le constructeur qui reçoit le ContactService

    // TODO : @GetMapping ; deux @RequestParam(required = false), q et domain
    public List<Contact> list(String q, String domain) {
        // TODO : search(q) si q est donné, sinon findByEmailDomain(domain)
        // si domain est donné, sinon findAll()
    }

    // TODO : @GetMapping("/{id}"), et @PathVariable sur id
    public ResponseEntity<Contact> get(Long id) {
        // TODO : ResponseEntity.of, sur service.findById(id)
    }
}
```

📖 [URI patterns et `@PathVariable`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-requestmapping.html#mvc-ann-requestmapping-uri-templates) · [`@RequestParam`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/requestparam.html) · [`ResponseEntity`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/responseentity.html)

```hint
Sur la classe, `@RequestMapping("/api/v1/contacts")`. Le constructeur : `public ContactController(ContactService service) { this.service = service; }`. La liste : `public List<Contact> list(@RequestParam(required = false) String q, @RequestParam(required = false) String domain)`, avec deux `if`. Le détail : `public ResponseEntity<Contact> get(@PathVariable Long id) { return ResponseEntity.of(service.findById(id)); }`.
```

Relancez l'application, puis demandez un contact qui n'existe pas, avec `-i`, qui affiche aussi la ligne de statut et les en-têtes de la réponse :

```bash
curl -i http://localhost:8481/api/v1/contacts/99
```

La première ligne est `HTTP/1.1 404`, et aucun corps ne suit les en-têtes : `ResponseEntity.of` a reçu un `Optional` vide. La liste attend la section suivante.

Le contrôle suivant démarre l'application sur le port 8482 et appelle un contact qui n'existe pas : votre route doit répondre `404` avec un corps vide, celui de `ResponseEntity.of`. Une route absente répondrait aussi `404`, mais avec le corps d'erreur de Spring.

```verify
D=~/byte-layers/java/contacts-api
F="$D/src/main/java/com/example/contacts/web/ContactController.java"
[ -f "$F" ] || { echo "Il manque ContactController.java dans com/example/contacts/web."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
CODE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/api/v1/contacts/99)
BODY=$(curl -s http://localhost:8482/api/v1/contacts/99)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
[ "$CODE" = "404" ] || { echo "GET /api/v1/contacts/99 doit répondre 404, il répond $CODE."; exit 1; }
[ -z "$BODY" ] || { echo "Le 404 vient de Spring, pas de votre route : la route GET /api/v1/contacts/{id} n'est pas déclarée (corps reçu : $BODY)."; exit 1; }
cd / && rm -rf "$T"
echo "ContactController répond : 404 pour un contact qui n'existe pas."
```

````solution
`src/main/java/com/example/contacts/web/ContactController.java` :

```java
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/contacts")
public class ContactController {

    private final ContactService service;

    public ContactController(ContactService service) {
        this.service = service;
    }

    @GetMapping
    public List<Contact> list(@RequestParam(required = false) String q,
                              @RequestParam(required = false) String domain) {
        if (q != null) {
            return service.search(q);
        }
        if (domain != null) {
            return service.findByEmailDomain(domain);
        }
        return service.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Contact> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id));
    }
}
```

La même chose, écrite par une commande :

```bash
W=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/web && mkdir -p "$W" && cat > "$W/ContactController.java" <<'EOF'
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/contacts")
public class ContactController {

    private final ContactService service;

    public ContactController(ContactService service) {
        this.service = service;
    }

    @GetMapping
    public List<Contact> list(@RequestParam(required = false) String q,
                              @RequestParam(required = false) String domain) {
        if (q != null) {
            return service.search(q);
        }
        if (domain != null) {
            return service.findByEmailDomain(domain);
        }
        return service.findAll();
    }

    @GetMapping("/{id}")
    public ResponseEntity<Contact> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id));
    }
}
EOF
```
````

## 08.2 - La récursion infinie, puis `@JsonIgnore`

<!-- goal: run, observe, debug -->

Relancez l'application, puis demandez la liste :

```bash
curl -i http://localhost:8481/api/v1/contacts
```

La réponse est une erreur : `HTTP/1.1 500`, et un corps `{"timestamp":"…","status":500,"error":"Internal Server Error","path":"/api/v1/contacts"}`. La cause est dans le journal de l'application :

```text
... Resolved [org.springframework.http.converter.HttpMessageNotWritableException: Could not write JSON: Document nesting depth (501) exceeds the maximum allowed (500, from `StreamWriteConstraints.getMaxNestingDepth()`)]
```

Jackson écrit un objet en suivant ses getters. Pour un `Contact`, il écrit `getAddresses()` ; pour chaque `Address`, il écrit `getContact()`, le même contact, qui a ses adresses, qui ont leur contact… La relation dans les deux sens, utile en JPA, est une boucle pour le JSON. Jackson s'arrête à 500 niveaux d'imbrication.

Le correctif le plus court coupe la boucle d'un côté : **`@JsonIgnore`** sur un champ dit à Jackson de ne pas l'écrire. Côté `Address`, le contact est déjà connu, puisque l'adresse est écrite à l'intérieur de lui.

🚧 **À écrire** : dans `Address.java`, faites **ignorer** par Jackson le champ `contact`, celui qui remonte vers le contact, avec l'annotation `@JsonIgnore`. L'import est `com.fasterxml.jackson.annotation.JsonIgnore` : Spring Boot 4 utilise Jackson 3, dont les annotations ont gardé leur ancien paquet.

📖 [Jackson : `@JsonIgnore`](https://www.javadoc.io/doc/com.fasterxml.jackson.core/jackson-annotations/latest/com/fasterxml/jackson/annotation/JsonIgnore.html)

```hint
Deux lignes : `import com.fasterxml.jackson.annotation.JsonIgnore;` avec les autres imports, et `@JsonIgnore` juste au-dessus de `@ManyToOne` dans `Address`.
```

Relancez, puis redemandez la liste, et un contact seul :

```bash
curl -i http://localhost:8481/api/v1/contacts
```

La liste répond maintenant `200`. Le contact seul :

```bash
curl http://localhost:8481/api/v1/contacts/2
```

La réponse est un objet JSON, sur une ligne :

```text
{"addresses":[{"city":"Toulouse","id":2,"street":"3 allée Jean Jaurès","zipCode":"31000"},{"city":"Nantes","id":3,"street":"8 quai de la Fosse","zipCode":"44000"}],"email":"karim.durand@acme.test","firstname":"Karim","group":{"id":2,"name":"Travail"},"id":2,"lastname":"Durand","tel":"0611223344"}
```

La boucle est coupée. Mais regardez ce que l'API expose : les identifiants techniques des adresses, le groupe comme un objet, des champs rangés par ordre alphabétique (Jackson 3 le fait par défaut). Le format de l'API **est** maintenant celui des entités : renommer un champ JPA change le JSON que reçoivent les clients. L'étape suivante sépare les deux.

Le contrôle suivant démarre l'application sur le port 8482 et vérifie que la liste répond `200` avec les trois contacts, puis les deux filtres :

```verify
D=~/byte-layers/java/contacts-api
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
LIST=$(curl -s -w "\n%{http_code}" http://localhost:8482/api/v1/contacts)
Q=$(curl -s "http://localhost:8482/api/v1/contacts?q=pet")
DOM=$(curl -s "http://localhost:8482/api/v1/contacts?domain=acme.test")
kill $PID 2>/dev/null; wait $PID 2>/dev/null
[ "$(echo "$LIST" | tail -1)" = "200" ] || { echo "GET /api/v1/contacts répond $(echo "$LIST" | tail -1) : la récursion est-elle coupée par @JsonIgnore sur Address.contact ?"; grep -o "Could not write JSON[^]]*" app.log | head -1; exit 1; }
N=$(echo "$LIST" | head -1 | grep -o '"lastname"' | wc -l | tr -d ' ')
[ "$N" = "3" ] || { echo "La liste doit contenir 3 contacts, elle en contient $N."; exit 1; }
echo "$Q" | grep -q '"Petit"' || { echo "GET ?q=pet doit rendre Sophie Petit. Réponse : $Q"; exit 1; }
[ "$(echo "$DOM" | grep -o '"lastname"' | wc -l | tr -d ' ')" = "2" ] || { echo "GET ?domain=acme.test doit rendre 2 contacts. Réponse : $DOM"; exit 1; }
cd / && rm -rf "$T"
echo "La liste répond 200 avec les 3 contacts ; ?q= et ?domain= filtrent."
```

````solution
`src/main/java/com/example/contacts/entity/Address.java` :

```java
package com.example.contacts.entity;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class Address {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String street;
    private String city;
    private String zipCode;

    @JsonIgnore
    @ManyToOne
    @JoinColumn(name = "contact_id")
    private Contact contact;
}
```

La même chose, écrite par une commande :

```bash
cat > ~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/entity/Address.java <<'EOF'
package com.example.contacts.entity;

import com.fasterxml.jackson.annotation.JsonIgnore;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class Address {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String street;
    private String city;
    private String zipCode;

    @JsonIgnore
    @ManyToOne
    @JoinColumn(name = "contact_id")
    private Contact contact;
}
EOF
```
````
