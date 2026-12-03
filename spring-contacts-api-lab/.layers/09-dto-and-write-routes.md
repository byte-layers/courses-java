---
title: "09 - Des DTO pour l'API : lire, créer, modifier, supprimer"
description: "Séparer le format de l'API de celui des entités avec des records : AddressDto et ContactResponse pour les réponses, ContactRequest validé par @Valid pour les requêtes. Retirer @JsonIgnore, puis ajouter POST (201 et Location), PUT et DELETE (204 ou 404), et voir un 400 sur une requête invalide."
---

À l'étape 08, l'API renvoyait les entités : la récursion a dû être coupée par une annotation JSON posée sur une classe JPA, et le moindre renommage d'un champ changerait le JSON. Un **DTO** (*Data Transfer Object*) est une classe faite pour l'échange : elle dit exactement ce que l'API reçoit et renvoie, et le contrôleur traduit entre elle et l'entité. En Java, un **record** fait un DTO en une ligne : champs `final`, constructeur, accesseurs, `equals` et `toString`. Les deux sections sont des **objectifs**.

## 09.1 - Répondre avec des DTO

<!-- goal: implement -->

La réponse d'un contact devient plate et choisie : le groupe par son seul nom, les adresses sans identifiant technique, et aucun lien de retour vers le contact, donc plus de boucle possible. Les DTO vont dans un sous-paquet `web.dto` : ils appartiennent à la couche web, pas au modèle.

`AddressDto` sert dans les deux sens : `from` le construit depuis une entité pour la réponse, `toEntity` fait l'inverse pour les requêtes de la section suivante. Ses `@NotBlank` serviront à la section suivante. Créez `src/main/java/com/example/contacts/web/dto/AddressDto.java` avec ce contenu :

```java
package com.example.contacts.web.dto;

import com.example.contacts.entity.Address;
import jakarta.validation.constraints.NotBlank;

public record AddressDto(@NotBlank String street, @NotBlank String city, @NotBlank String zipCode) {

    public static AddressDto from(Address address) {
        return new AddressDto(address.getStreet(), address.getCity(), address.getZipCode());
    }

    public Address toEntity() {
        Address address = new Address();
        address.setStreet(street);
        address.setCity(city);
        address.setZipCode(zipCode);
        return address;
    }
}
```

🚧 **À écrire** : créez `ContactResponse.java` dans le même paquet, à partir du squelette ; puis, dans `ContactController.java`, faites rendre aux deux routes des `ContactResponse` au lieu des entités. Enfin, retirez de `Address.java` le `@JsonIgnore` et son import : le DTO suffit.

```java
package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import java.util.List;

public record ContactResponse(
        Long id,
        String lastname,
        String firstname,
        String email,
        String tel,
        String group,
        List<AddressDto> addresses) {

    public static ContactResponse from(Contact contact) {
        // TODO : new ContactResponse(…) avec les champs du contact ; le nom
        // du groupe, ou null ; les adresses passées par AddressDto::from
    }
}
```

Dans le contrôleur, la liste devient `List<ContactResponse>` et le détail `ResponseEntity<ContactResponse>` : la conversion se fait avec `ContactResponse::from`, sur le `Stream` de la liste (`.stream().map(…).toList()`) et sur l'`Optional` du détail (`.map(…)`).

📖 [Java : Record Classes](https://docs.oracle.com/en/java/javase/25/language/records.html) · [`Optional.map`](https://docs.oracle.com/en/java/javase/25/docs/api/java.base/java/util/Optional.html#map%28java.util.function.Function%29)

```hint
`from` : `return new ContactResponse(contact.getId(), contact.getLastname(), contact.getFirstname(), contact.getEmail(), contact.getTel(), contact.getGroup() == null ? null : contact.getGroup().getName(), contact.getAddresses().stream().map(AddressDto::from).toList());`. Dans le contrôleur, gardez la liste trouvée dans une variable `List<Contact> found`, puis `return found.stream().map(ContactResponse::from).toList();` ; le détail : `ResponseEntity.of(service.findById(id).map(ContactResponse::from))`.
```

Relancez l'application, puis demandez à nouveau le contact 2, celui qui a deux adresses :

```bash
curl http://localhost:8481/api/v1/contacts/2
```

La réponse a maintenant la forme du record :

```text
{"id":2,"lastname":"Durand","firstname":"Karim","email":"karim.durand@acme.test","tel":"0611223344","group":"Travail","addresses":[{"street":"3 allée Jean Jaurès","city":"Toulouse","zipCode":"31000"},{"street":"8 quai de la Fosse","city":"Nantes","zipCode":"44000"}]}
```

Les champs suivent l'ordre du record, le groupe est un nom, les adresses n'ont plus d'identifiant : Jackson écrit les composants d'un record dans l'ordre de leur déclaration, alors qu'il rangeait les propriétés de l'entité par ordre alphabétique. Les entités peuvent évoluer sans que ce format bouge.

> ⚖️ **Les adresses sont lues hors du service.** `ContactResponse.from` appelle `getAddresses()` dans le contrôleur, après la fin de la transaction du service. La liste des adresses est `LAZY` : avec JPA seul, on attendrait une `LazyInitializationException`. Ça marche parce que Spring Boot garde la session ouverte jusqu'à la fin de la requête HTTP, le réglage `spring.jpa.open-in-view`, actif par défaut ; c'est l'avertissement `spring.jpa.open-in-view is enabled by default` du journal de l'étape 01. Le prix se voit grâce à `show-sql` : `GET /api/v1/contacts` envoie une requête pour les contacts, puis une par contact pour ses adresses, le problème **N+1** :
>
> ```text
> Hibernate: select c1_0.id,c1_0.email,c1_0.firstname,c1_0.group_id,c1_0.lastname,c1_0.tel from contact c1_0
> Hibernate: select cg1_0.id,cg1_0.name from contact_group cg1_0 where cg1_0.id=?
> Hibernate: select cg1_0.id,cg1_0.name from contact_group cg1_0 where cg1_0.id=?
> Hibernate: select a1_0.contact_id,a1_0.id,a1_0.city,a1_0.street,a1_0.zip_code from address a1_0 where a1_0.contact_id=?
> Hibernate: select a1_0.contact_id,a1_0.id,a1_0.city,a1_0.street,a1_0.zip_code from address a1_0 where a1_0.contact_id=?
> Hibernate: select a1_0.contact_id,a1_0.id,a1_0.city,a1_0.street,a1_0.zip_code from address a1_0 where a1_0.contact_id=?
> ```
>
> Trois contacts : une requête par groupe utilisé, puis une par contact pour ses adresses. En production, on coupe souvent `open-in-view` (`spring.jpa.open-in-view: false`) et le service charge ce qu'il faut en une requête : un `join fetch` en JPQL, ou `@EntityGraph` sur la méthode du repository. Ce lab garde le réglage par défaut.
>
> 📖 [Spring Boot : Open EntityManager in View](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.jpa-and-spring-data.open-entity-manager-in-view) · [Spring Data JPA : `@EntityGraph`](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.entity-graph)

Le contrôle suivant démarre l'application sur le port 8482 et regarde la forme de la réponse :

```verify
D=~/byte-layers/java/contacts-api
[ -f "$D/src/main/java/com/example/contacts/web/dto/ContactResponse.java" ] || { echo "Il manque ContactResponse.java dans com/example/contacts/web/dto."; exit 1; }
grep -q "JsonIgnore" "$D/src/main/java/com/example/contacts/entity/Address.java" && { echo "Address.java contient encore @JsonIgnore : retirez-le, le DTO suffit."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
ONE=$(curl -s http://localhost:8482/api/v1/contacts/2)
LIST=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8482/api/v1/contacts)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
echo "$ONE" | grep -q '"group":"Travail"' || { echo "Le contact 2 doit avoir \"group\":\"Travail\", le nom du groupe. Réponse : $ONE"; exit 1; }
echo "$ONE" | grep -q '"addresses":\[{"street"' || { echo "Les adresses doivent commencer par street, sans id. Réponse : $ONE"; exit 1; }
[ "$LIST" = "200" ] || { echo "GET /api/v1/contacts répond $LIST."; exit 1; }
cd / && rm -rf "$T"
echo "L'API répond avec des ContactResponse : le groupe par son nom, les adresses sans id."
```

````solution
`src/main/java/com/example/contacts/web/dto/ContactResponse.java` :

```java
package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import java.util.List;

public record ContactResponse(
        Long id,
        String lastname,
        String firstname,
        String email,
        String tel,
        String group,
        List<AddressDto> addresses) {

    public static ContactResponse from(Contact contact) {
        return new ContactResponse(
                contact.getId(),
                contact.getLastname(),
                contact.getFirstname(),
                contact.getEmail(),
                contact.getTel(),
                contact.getGroup() == null ? null : contact.getGroup().getName(),
                contact.getAddresses().stream().map(AddressDto::from).toList());
    }
}
```

`src/main/java/com/example/contacts/web/ContactController.java` :

```java
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import com.example.contacts.web.dto.ContactResponse;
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
    public List<ContactResponse> list(@RequestParam(required = false) String q,
                                      @RequestParam(required = false) String domain) {
        List<Contact> found;
        if (q != null) {
            found = service.search(q);
        } else if (domain != null) {
            found = service.findByEmailDomain(domain);
        } else {
            found = service.findAll();
        }
        return found.stream().map(ContactResponse::from).toList();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ContactResponse> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id).map(ContactResponse::from));
    }
}
```

`src/main/java/com/example/contacts/entity/Address.java`, sans `@JsonIgnore` ni son import :

```java
package com.example.contacts.entity;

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

    @ManyToOne
    @JoinColumn(name = "contact_id")
    private Contact contact;
}
```

La même chose, écrite par une commande (avec `AddressDto.java`) :

```bash
J=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts && mkdir -p "$J/web/dto" && cat > "$J/web/dto/AddressDto.java" <<'EOF'
package com.example.contacts.web.dto;

import com.example.contacts.entity.Address;
import jakarta.validation.constraints.NotBlank;

public record AddressDto(@NotBlank String street, @NotBlank String city, @NotBlank String zipCode) {

    public static AddressDto from(Address address) {
        return new AddressDto(address.getStreet(), address.getCity(), address.getZipCode());
    }

    public Address toEntity() {
        Address address = new Address();
        address.setStreet(street);
        address.setCity(city);
        address.setZipCode(zipCode);
        return address;
    }
}
EOF
cat > "$J/web/dto/ContactResponse.java" <<'EOF'
package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import java.util.List;

public record ContactResponse(
        Long id,
        String lastname,
        String firstname,
        String email,
        String tel,
        String group,
        List<AddressDto> addresses) {

    public static ContactResponse from(Contact contact) {
        return new ContactResponse(
                contact.getId(),
                contact.getLastname(),
                contact.getFirstname(),
                contact.getEmail(),
                contact.getTel(),
                contact.getGroup() == null ? null : contact.getGroup().getName(),
                contact.getAddresses().stream().map(AddressDto::from).toList());
    }
}
EOF
cat > "$J/web/ContactController.java" <<'EOF'
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import com.example.contacts.web.dto.ContactResponse;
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
    public List<ContactResponse> list(@RequestParam(required = false) String q,
                                      @RequestParam(required = false) String domain) {
        List<Contact> found;
        if (q != null) {
            found = service.search(q);
        } else if (domain != null) {
            found = service.findByEmailDomain(domain);
        } else {
            found = service.findAll();
        }
        return found.stream().map(ContactResponse::from).toList();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ContactResponse> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id).map(ContactResponse::from));
    }
}
EOF
cat > "$J/entity/Address.java" <<'EOF'
package com.example.contacts.entity;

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

    @ManyToOne
    @JoinColumn(name = "contact_id")
    private Contact contact;
}
EOF
```
````

## 09.2 - Créer, modifier, supprimer

<!-- goal: implement, run, observe -->

Les trois routes d'écriture reçoivent un corps JSON. Il a son propre DTO, `ContactRequest` : l'identifiant n'y figure pas (la base le choisit), le groupe s'y donne par son nom, les adresses par des `AddressDto`. Ses annotations de **Bean Validation** disent ce qu'est une requête valable : `@NotBlank` (ni vide ni blanc), `@Email` (forme d'adresse). Elles ne font rien seules ; `@Valid` devant le paramètre du contrôleur les fait vérifier, et Spring répond `400 Bad Request` sans appeler la méthode si l'une échoue. Créez `src/main/java/com/example/contacts/web/dto/ContactRequest.java` avec ce contenu :

```java
package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import java.util.List;

public record ContactRequest(
        @NotBlank String lastname,
        @NotBlank String firstname,
        @Email String email,
        String tel,
        String group,
        List<@Valid AddressDto> addresses) {

    public Contact toEntity() {
        Contact contact = new Contact();
        contact.setLastname(lastname);
        contact.setFirstname(firstname);
        contact.setEmail(email);
        contact.setTel(tel);
        if (addresses != null) {
            addresses.forEach(a -> contact.addAddress(a.toEntity()));
        }
        return contact;
    }
}
```

`List<@Valid AddressDto>` fait valider aussi chaque adresse. Les codes à rendre suivent l'usage de HTTP :

| Requête | Succès | Échec |
|---|---|---|
| `POST /api/v1/contacts` | `201 Created`, l'en-tête `Location: /api/v1/contacts/<id>` et le contact créé | `400` si la requête est invalide |
| `PUT /api/v1/contacts/{id}` | `200` et le contact modifié (nom, prénom, e-mail, téléphone, groupe ; les adresses envoyées sont ignorées) | `404` si l'id n'existe pas, `400` si invalide |
| `DELETE /api/v1/contacts/{id}` | `204 No Content`, sans corps | `404` si l'id n'existe pas |

> ⚖️ **Un groupe inconnu ne fait pas d'erreur.** Le service cherche le groupe par son nom et met `null` s'il ne le trouve pas : un `POST` avec `"group":"Amis"` crée un contact sans groupe, sans le dire. Une API plus stricte répondrait `400` ; ce lab garde le comportement simple.

Trois annotations de plus suivent le modèle de `@GetMapping` : `@PostMapping`, `@PutMapping` et `@DeleteMapping` lient une méthode au verbe HTTP du même nom. `@RequestBody` devant un paramètre demande à Spring de construire cet objet à partir du corps JSON de la requête, par Jackson ; `@Valid` à côté le fait valider avant l'appel.

🚧 **À écrire** : ajoutez à `ContactController.java` ces trois méthodes, à partir du squelette.

```java
    // TODO : @PostMapping ; le corps avec @Valid et @RequestBody
    public ResponseEntity<ContactResponse> create(ContactRequest request) {
        // TODO : service.create(request.toEntity(), request.group()), puis
        // ResponseEntity.created(URI.create("/api/v1/contacts/" + id))
        // avec .body(ContactResponse.from(…))
    }

    // TODO : @PutMapping("/{id}") ; @PathVariable, @Valid @RequestBody
    public ResponseEntity<ContactResponse> update(Long id, ContactRequest request) {
        // TODO : ResponseEntity.of sur service.update(…), converti en DTO
    }

    // TODO : @DeleteMapping("/{id}") ; @PathVariable
    public ResponseEntity<Void> delete(Long id) {
        // TODO : ResponseEntity.noContent().build() si service.delete rend
        // true, ResponseEntity.notFound().build() sinon
    }
```

📖 [`@RequestBody`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/requestbody.html) · [Validation dans Spring MVC](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-validation.html) · [`ResponseEntity`](https://docs.spring.io/spring-framework/reference/web/webmvc/mvc-controller/ann-methods/responseentity.html) · [Spring Boot : Validation](https://docs.spring.io/spring-boot/reference/io/validation.html)

```hint
`create(@Valid @RequestBody ContactRequest request)` : `Contact created = service.create(request.toEntity(), request.group()); return ResponseEntity.created(URI.create("/api/v1/contacts/" + created.getId())).body(ContactResponse.from(created));`. `update(@PathVariable Long id, @Valid @RequestBody ContactRequest request)` : `return ResponseEntity.of(service.update(id, request.toEntity(), request.group()).map(ContactResponse::from));`. Imports : `jakarta.validation.Valid`, `java.net.URI`, et `PostMapping`, `PutMapping`, `DeleteMapping`, `RequestBody` de `org.springframework.web.bind.annotation`.
```

Relancez, puis créez un contact avec une adresse :

```bash
curl -i -X POST http://localhost:8481/api/v1/contacts -H "Content-Type: application/json" -d '{"lastname":"Bernard","firstname":"Hugo","email":"hugo@example.org","group":"Famille","addresses":[{"street":"1 place du Capitole","city":"Toulouse","zipCode":"31000"}]}'
```

> 🔍 **Comprendre la commande**
>
> | Morceau | Rôle |
> |---|---|
> | `-i` | affiche le statut et les en-têtes de la réponse avant son corps |
> | `-X POST` | la méthode HTTP |
> | `-H "Content-Type: application/json"` | dit au serveur que le corps est du JSON ; sans lui, Spring répond `415` |
> | `-d '{…}'` | le corps de la requête, entre apostrophes pour que le shell ne touche pas aux guillemets |

La réponse commence par `HTTP/1.1 201`, avec `Location: /api/v1/contacts/4`, et finit par le contact créé, son adresse comprise : la cascade de l'étape 05 a enregistré l'adresse avec le contact. Envoyez ensuite une requête invalide, un nom vide et un email mal formé :

```bash
curl -i -X POST http://localhost:8481/api/v1/contacts -H "Content-Type: application/json" -d '{"lastname":"","firstname":"Hugo","email":"pas-un-email"}'
```

`HTTP/1.1 400` : la méthode `create` n'a pas été appelée. Terminez par `curl -i -X DELETE http://localhost:8481/api/v1/contacts/3`, qui répond `204`, puis la même commande une seconde fois : `404`.

Le contrôle suivant démarre l'application sur le port 8482 et joue la vie complète d'un contact : création, requête invalide, modification, suppression, puis les `404`.

```verify
D=~/byte-layers/java/contacts-api
[ -f "$D/src/main/java/com/example/contacts/web/dto/ContactRequest.java" ] || { echo "Il manque ContactRequest.java dans com/example/contacts/web/dto."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
U=http://localhost:8482/api/v1/contacts
POST=$(curl -s -i -X POST $U -H "Content-Type: application/json" -d '{"lastname":"Bernard","firstname":"Hugo","group":"Famille","addresses":[{"street":"1 place du Capitole","city":"Toulouse","zipCode":"31000"}]}')
BAD=$(curl -s -o /dev/null -w "%{http_code}" -X POST $U -H "Content-Type: application/json" -d '{"lastname":"","firstname":"Hugo","email":"pas-un-email"}')
PUT=$(curl -s -X PUT $U/4 -H "Content-Type: application/json" -d '{"lastname":"Bernard","firstname":"Hugo","tel":"0700000000","group":"Travail"}')
PUT404=$(curl -s -o /dev/null -w "%{http_code}" -X PUT $U/99 -H "Content-Type: application/json" -d '{"lastname":"X","firstname":"Y"}')
DEL=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE $U/4)
DEL2=$(curl -s -o /dev/null -w "%{http_code}" -X DELETE $U/4)
kill $PID 2>/dev/null; wait $PID 2>/dev/null
echo "$POST" | head -1 | grep -q " 201" || { echo "POST doit répondre 201. Réponse : $(echo "$POST" | head -1)"; exit 1; }
echo "$POST" | grep -qi "^Location: /api/v1/contacts/4" || { echo "POST doit renvoyer l'en-tête Location: /api/v1/contacts/4."; exit 1; }
echo "$POST" | grep -q '"city":"Toulouse"' || { echo "Le contact créé doit contenir son adresse."; exit 1; }
[ "$BAD" = "400" ] || { echo "Un POST avec un nom vide et un email invalide doit répondre 400 (@Valid), il répond $BAD."; exit 1; }
echo "$PUT" | grep -q '"tel":"0700000000"' || { echo "PUT /4 doit renvoyer le contact modifié. Réponse : $PUT"; exit 1; }
echo "$PUT" | grep -q '"group":"Travail"' || { echo "PUT /4 doit changer le groupe en Travail. Réponse : $PUT"; exit 1; }
[ "$PUT404" = "404" ] || { echo "PUT sur un id inconnu doit répondre 404, il répond $PUT404."; exit 1; }
[ "$DEL" = "204" ] || { echo "DELETE /4 doit répondre 204, il répond $DEL."; exit 1; }
[ "$DEL2" = "404" ] || { echo "Un second DELETE /4 doit répondre 404, il répond $DEL2."; exit 1; }
cd / && rm -rf "$T"
echo "POST 201 avec Location, 400 sur requête invalide, PUT 200 ou 404, DELETE 204 puis 404."
```

````solution
`src/main/java/com/example/contacts/web/ContactController.java` :

```java
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import com.example.contacts.web.dto.ContactRequest;
import com.example.contacts.web.dto.ContactResponse;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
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
    public List<ContactResponse> list(@RequestParam(required = false) String q,
                                      @RequestParam(required = false) String domain) {
        List<Contact> found;
        if (q != null) {
            found = service.search(q);
        } else if (domain != null) {
            found = service.findByEmailDomain(domain);
        } else {
            found = service.findAll();
        }
        return found.stream().map(ContactResponse::from).toList();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ContactResponse> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id).map(ContactResponse::from));
    }

    @PostMapping
    public ResponseEntity<ContactResponse> create(@Valid @RequestBody ContactRequest request) {
        Contact created = service.create(request.toEntity(), request.group());
        return ResponseEntity.created(URI.create("/api/v1/contacts/" + created.getId()))
                .body(ContactResponse.from(created));
    }

    @PutMapping("/{id}")
    public ResponseEntity<ContactResponse> update(@PathVariable Long id,
                                                  @Valid @RequestBody ContactRequest request) {
        return ResponseEntity.of(
                service.update(id, request.toEntity(), request.group()).map(ContactResponse::from));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        return service.delete(id) ? ResponseEntity.noContent().build() : ResponseEntity.notFound().build();
    }
}
```

La même chose, écrite par une commande (avec `ContactRequest.java`) :

```bash
J=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts && cat > "$J/web/dto/ContactRequest.java" <<'EOF'
package com.example.contacts.web.dto;

import com.example.contacts.entity.Contact;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import java.util.List;

public record ContactRequest(
        @NotBlank String lastname,
        @NotBlank String firstname,
        @Email String email,
        String tel,
        String group,
        List<@Valid AddressDto> addresses) {

    public Contact toEntity() {
        Contact contact = new Contact();
        contact.setLastname(lastname);
        contact.setFirstname(firstname);
        contact.setEmail(email);
        contact.setTel(tel);
        if (addresses != null) {
            addresses.forEach(a -> contact.addAddress(a.toEntity()));
        }
        return contact;
    }
}
EOF
cat > "$J/web/ContactController.java" <<'EOF'
package com.example.contacts.web;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import com.example.contacts.web.dto.ContactRequest;
import com.example.contacts.web.dto.ContactResponse;
import jakarta.validation.Valid;
import java.net.URI;
import java.util.List;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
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
    public List<ContactResponse> list(@RequestParam(required = false) String q,
                                      @RequestParam(required = false) String domain) {
        List<Contact> found;
        if (q != null) {
            found = service.search(q);
        } else if (domain != null) {
            found = service.findByEmailDomain(domain);
        } else {
            found = service.findAll();
        }
        return found.stream().map(ContactResponse::from).toList();
    }

    @GetMapping("/{id}")
    public ResponseEntity<ContactResponse> get(@PathVariable Long id) {
        return ResponseEntity.of(service.findById(id).map(ContactResponse::from));
    }

    @PostMapping
    public ResponseEntity<ContactResponse> create(@Valid @RequestBody ContactRequest request) {
        Contact created = service.create(request.toEntity(), request.group());
        return ResponseEntity.created(URI.create("/api/v1/contacts/" + created.getId()))
                .body(ContactResponse.from(created));
    }

    @PutMapping("/{id}")
    public ResponseEntity<ContactResponse> update(@PathVariable Long id,
                                                  @Valid @RequestBody ContactRequest request) {
        return ResponseEntity.of(
                service.update(id, request.toEntity(), request.group()).map(ContactResponse::from));
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        return service.delete(id) ? ResponseEntity.noContent().build() : ResponseEntity.notFound().build();
    }
}
EOF
```
````
