---
title: "11 - Les groupes, à vous"
description: "Partie moins guidée : exposer les groupes avec le même découpage en couches, sans squelette. GET /api/v1/groups rend les groupes, GET /api/v1/groups/{name}/contacts les contacts d'un groupe par la requête JPQL de l'étape 06, ou 404. Puis le récapitulatif, et le nettoyage."
---

Vous avez écrit chaque couche une fois, guidé. Cette étape vous en fait écrire trois autres pour une nouvelle ressource, les **groupes**, avec moins d'aide : pas de squelette, un indice et la solution en recours. Tout ce qu'il faut a déjà servi aux étapes 06 à 09. La section est un **objectif**.

## 11.1 - Exposer les groupes

<!-- goal: implement, run -->

Deux routes, sous `/api/v1/groups` :

| Requête | Réponse |
|---|---|
| `GET /api/v1/groups` | `200` et `[{"id":1,"name":"Famille"},{"id":2,"name":"Travail"}]` |
| `GET /api/v1/groups/Travail/contacts` | `200` et les contacts du groupe, au format `ContactResponse`, triés par nom : Durand, puis Petit |
| `GET /api/v1/groups/Amis/contacts` | `404` : le groupe n'existe pas (un groupe qui existe sans contact rendrait `[]`) |

🚧 **À écrire** : trois classes, une par couche.

- `web/dto/GroupResponse.java` : un record `GroupResponse(Long id, String name)`, avec un `from(ContactGroup)` ;
- `service/GroupService.java` : un `@Service` qui reçoit les deux repositories par son constructeur, avec `findAll()` et `findContacts(String name)` ; ce dernier rend un `Optional<List<Contact>>`, vide si le groupe n'existe pas ; il se sert de `findByName` et de `findByGroupName`, la requête JPQL ;
- `web/GroupController.java` : le contrôleur des deux routes, qui convertit en DTO.

📖 [Mapping requests : `@GetMapping` et `@PathVariable`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-requestmapping.html#mvc-ann-requestmapping-uri-templates) · [`Optional.map`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Optional.html#map%28java.util.function.Function%29)

```hint
`findContacts` : `return groups.findByName(name).map(group -> contacts.findByGroupName(group.getName()));`. Dans le contrôleur, la route des contacts rend un `ResponseEntity<List<ContactResponse>>` : `ResponseEntity.of(service.findContacts(name).map(found -> found.stream().map(ContactResponse::from).toList()))`. Le `{name}` du chemin se reçoit avec `@PathVariable String name`.
```

Relancez l'application, puis appelez vos routes :

```bash
curl http://localhost:8481/api/v1/groups
curl http://localhost:8481/api/v1/groups/Travail/contacts
curl -i http://localhost:8481/api/v1/groups/Amis/contacts
```

Les réponses doivent être celles du tableau.

Le contrôle suivant démarre l'application sur le port 8482 et appelle les trois requêtes du tableau :

```verify
D=~/byte-layers/java/contacts-api
[ -f "$D/src/main/java/com/example/contacts/web/GroupController.java" ] || { echo "Il manque GroupController.java dans com/example/contacts/web."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
GRPS=$(curl -s http://localhost:8482/api/v1/groups)
WORK=$(curl -s http://localhost:8482/api/v1/groups/Travail/contacts)
NONE=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/api/v1/groups/Amis/contacts)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
echo "$GRPS" | grep -q '"name":"Famille"' && echo "$GRPS" | grep -q '"name":"Travail"' || { echo "GET /api/v1/groups doit rendre Famille et Travail. Réponse : $GRPS"; exit 1; }
echo "$WORK" | grep -q '"lastname":"Durand".*"lastname":"Petit"' || { echo "GET /api/v1/groups/Travail/contacts doit rendre Durand puis Petit. Réponse : $WORK"; exit 1; }
echo "$WORK" | grep -q '"group":"Travail"' || { echo "Les contacts du groupe doivent être au format ContactResponse (\"group\":\"Travail\"). Réponse : $WORK"; exit 1; }
[ "$NONE" = "404" ] || { echo "GET /api/v1/groups/Amis/contacts doit répondre 404, il répond $NONE."; exit 1; }
cd / && rm -rf "$T"
echo "Les groupes sont exposés : la liste, les contacts d'un groupe, et 404 pour un groupe inconnu."
```

````solution
`src/main/java/com/example/contacts/web/dto/GroupResponse.java` :

```java
package com.example.contacts.web.dto;

import com.example.contacts.entity.ContactGroup;

public record GroupResponse(Long id, String name) {

    public static GroupResponse from(ContactGroup group) {
        return new GroupResponse(group.getId(), group.getName());
    }
}
```

`src/main/java/com/example/contacts/service/GroupService.java` :

```java
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.entity.ContactGroup;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class GroupService {

    private final ContactGroupRepository groups;
    private final ContactRepository contacts;

    public GroupService(ContactGroupRepository groups, ContactRepository contacts) {
        this.groups = groups;
        this.contacts = contacts;
    }

    public List<ContactGroup> findAll() {
        return groups.findAll();
    }

    public Optional<List<Contact>> findContacts(String name) {
        return groups.findByName(name).map(group -> contacts.findByGroupName(group.getName()));
    }
}
```

`src/main/java/com/example/contacts/web/GroupController.java` :

```java
package com.example.contacts.web;

import com.example.contacts.service.GroupService;
import com.example.contacts.web.dto.ContactResponse;
import com.example.contacts.web.dto.GroupResponse;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/groups")
public class GroupController {

    private final GroupService service;

    public GroupController(GroupService service) {
        this.service = service;
    }

    @GetMapping
    public List<GroupResponse> list() {
        return service.findAll().stream().map(GroupResponse::from).toList();
    }

    @GetMapping("/{name}/contacts")
    public ResponseEntity<List<ContactResponse>> contacts(@PathVariable String name) {
        return ResponseEntity.of(service.findContacts(name)
                .map(found -> found.stream().map(ContactResponse::from).toList()));
    }
}
```

La même chose, écrite par une commande :

```bash
J=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts && cat > "$J/web/dto/GroupResponse.java" <<'EOF'
package com.example.contacts.web.dto;

import com.example.contacts.entity.ContactGroup;

public record GroupResponse(Long id, String name) {

    public static GroupResponse from(ContactGroup group) {
        return new GroupResponse(group.getId(), group.getName());
    }
}
EOF
cat > "$J/service/GroupService.java" <<'EOF'
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.entity.ContactGroup;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class GroupService {

    private final ContactGroupRepository groups;
    private final ContactRepository contacts;

    public GroupService(ContactGroupRepository groups, ContactRepository contacts) {
        this.groups = groups;
        this.contacts = contacts;
    }

    public List<ContactGroup> findAll() {
        return groups.findAll();
    }

    public Optional<List<Contact>> findContacts(String name) {
        return groups.findByName(name).map(group -> contacts.findByGroupName(group.getName()));
    }
}
EOF
cat > "$J/web/GroupController.java" <<'EOF'
package com.example.contacts.web;

import com.example.contacts.service.GroupService;
import com.example.contacts.web.dto.ContactResponse;
import com.example.contacts.web.dto.GroupResponse;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/groups")
public class GroupController {

    private final GroupService service;

    public GroupController(GroupService service) {
        this.service = service;
    }

    @GetMapping
    public List<GroupResponse> list() {
        return service.findAll().stream().map(GroupResponse::from).toList();
    }

    @GetMapping("/{name}/contacts")
    public ResponseEntity<List<ContactResponse>> contacts(@PathVariable String name) {
        return ResponseEntity.of(service.findContacts(name)
                .map(found -> found.stream().map(ContactResponse::from).toList()));
    }
}
EOF
```
````

## Récap

- **Spring Initializr** génère un projet prêt à lancer ; le parent `spring-boot-starter-parent` fixe les versions, et chaque **starter** apporte ses bibliothèques **et** leur auto-configuration : base, pool, Flyway, Hibernate et Tomcat ont démarré sans une ligne de configuration.
- **`@SpringBootApplication`** regroupe la configuration, l'auto-configuration et **`@ComponentScan`**, qui parcourt le paquet de la classe `main` et ses sous-paquets : une classe en dehors n'est pas vue. Les entités ont leur propre scan, sur le même périmètre.
- La configuration vit dans **`application.yaml`** ; le schéma dans des migrations **Flyway** versionnées ; **`ddl-auto: validate`** fait vérifier les entités contre ce schéma au démarrage.
- **Spring Data JPA** implémente une interface de repository : requêtes dérivées du nom, `@Query` en JPQL ou en SQL natif. Le service est un **`@Service`** transactionnel, qui reçoit ses dépendances **par son constructeur**.
- Le contrôleur `@RestController` expose `/api/v1/…` avec des **DTO** : le format de l'API ne dépend plus des entités, sans récursion ni champ technique ; **`@Valid`** filtre les requêtes, `ResponseEntity` choisit le code ; **springdoc** décrit le tout dans Swagger UI.

Pour aller plus loin : tester chaque couche (`@DataJpaTest`, des tests du service sans Spring grâce au constructeur, `@WebMvcTest` pour le contrôleur), rendre les erreurs `400` plus lisibles avec un `@RestControllerAdvice`, ou passer la base sur PostgreSQL.

## 🧹 Nettoyage

Arrêtez l'application (Ctrl+C dans son terminal). Le projet est dans `~/byte-layers/java/contacts-api` ; supprimez-le si vous n'en avez plus besoin :

```exec
rm -rf ~/byte-layers/java/contacts-api
```

Les dépendances téléchargées par Maven restent dans `~/.m2`, partagées avec vos autres projets Maven ; vous pouvez les laisser.
