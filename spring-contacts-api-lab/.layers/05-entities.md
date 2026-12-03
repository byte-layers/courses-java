---
title: "05 - Les entités, avec Lombok et JPA, vérifiées au démarrage"
description: "Écrire les entités ContactGroup, Contact et Address avec les annotations JPA et Lombok : @ManyToOne vers le groupe, @OneToMany vers les adresses. Régler ddl-auto sur validate pour qu'Hibernate compare les entités au schéma de Flyway, puis provoquer une erreur de colonne et lire le message."
---

Le schéma existe ; il reste à écrire les **entités** qui le représentent en Java. Elles ressemblent à celle du TP, avec deux différences : pas de `persistence.xml` pour les déclarer, et Hibernate vérifie au démarrage qu'elles correspondent aux tables créées par Flyway. Écrire les entités avant le reste est un bon socle : si la correspondance est fausse, l'application refuse de démarrer, avant la première ligne de code métier. Les deux sections sont des **objectifs**.

## 05.1 - Écrire les trois entités

<!-- goal: implement -->

Spring Boot n'a pas besoin qu'on liste les entités : il fait un **scan d'entités**, à part du `@ComponentScan`, sur le même périmètre, le paquet de la classe `main` et ses sous-paquets. Toute classe `@Entity` qui s'y trouve est gérée par JPA. Les entités vont dans un sous-paquet `entity`.

Autre différence avec le TP : Spring Boot règle Hibernate pour traduire les noms Java en noms SQL, le **camelCase** devenant **snake_case**. Le champ `zipCode` correspond à la colonne `zip_code` sans `@Column(name = …)`, et l'entité `ContactGroup` à la table `contact_group` sans `@Table`.

Lombok génère le code répétitif à la compilation : `@Getter` et `@Setter` les accesseurs, `@NoArgsConstructor` le constructeur sans argument que JPA exige. Voici l'entité la plus simple, `ContactGroup`, complète : créez `src/main/java/com/example/contacts/entity/ContactGroup.java` avec ce contenu.

```java
package com.example.contacts.entity;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class ContactGroup {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;
}
```

Les imports sont en `jakarta.persistence` : depuis Jakarta EE 9, le `javax.persistence` du TP a changé de nom, et Spring Boot 4 ne connaît que `jakarta`.

`Contact` et `Address` portent les deux relations. Chaque adresse appartient à un contact : côté `Address`, un `@ManyToOne` avec la colonne de jointure `contact_id`. Côté `Contact`, la liste des adresses est l'autre bout de la même relation : un `@OneToMany` qui renvoie au champ `contact` d'`Address` par `mappedBy`, sans colonne à lui. Un contact appartient à un groupe : un `@ManyToOne` avec la colonne `group_id`.

🚧 **À écrire** : créez `Contact.java` et `Address.java` dans le même paquet, à partir de ces squelettes. Ajoutez les imports qui manquent (l'IDE les propose).

```java
package com.example.contacts.entity;

// TODO : les annotations de l'entité, comme ContactGroup
public class Contact {

    // TODO : l'identifiant, comme ContactGroup

    private String lastname;
    private String firstname;
    private String email;
    private String tel;

    // TODO : @ManyToOne, avec @JoinColumn(name = "group_id")
    private ContactGroup group;

    // TODO : @OneToMany(mappedBy = "contact"), cascade = CascadeType.ALL
    // et orphanRemoval = true
    private List<Address> addresses = new ArrayList<>();

    public void addAddress(Address address) {
        address.setContact(this);
        addresses.add(address);
    }
}
```

`Address.java` suit le même modèle, avec sa relation vers le contact :

```java
package com.example.contacts.entity;

// TODO : les annotations de l'entité
public class Address {

    // TODO : l'identifiant

    private String street;
    private String city;
    private String zipCode;

    // TODO : @ManyToOne, avec @JoinColumn(name = "contact_id")
    private Contact contact;
}
```

`cascade = CascadeType.ALL` fait suivre aux adresses ce qui arrive au contact : enregistré, il enregistre ses adresses ; supprimé, il les supprime. `orphanRemoval = true` supprime une adresse retirée de la liste. `addAddress` tient les deux bouts de la relation à jour : JPA n'écrit que le côté `@ManyToOne`, celui qui a la colonne.

📖 [Spring Boot : Entity Classes](https://docs.spring.io/spring-boot/reference/data/sql.html#data.sql.jpa-and-spring-data.entity-classes) · [Configure Hibernate Naming Strategy](https://docs.spring.io/spring-boot/how-to/data-access.html#howto.data-access.configure-hibernate-naming-strategy) · [Hibernate : Many-to-one](https://docs.hibernate.org/orm/7.0/userguide/html_single/#associations-many-to-one) · [Hibernate : One-to-many](https://docs.hibernate.org/orm/7.0/userguide/html_single/#associations-one-to-many) · [Lombok : `@Getter` et `@Setter`](https://projectlombok.org/features/GetterSetter)

```hint
Les annotations de classe sont les quatre de `ContactGroup` : `@Entity`, `@Getter`, `@Setter`, `@NoArgsConstructor`. L'identifiant : `@Id` et `@GeneratedValue(strategy = GenerationType.IDENTITY)` sur un `Long id`. Les relations : `@ManyToOne` suivi de `@JoinColumn(name = "group_id")` sur `group` ; `@OneToMany(mappedBy = "contact", cascade = CascadeType.ALL, orphanRemoval = true)` sur `addresses` ; `@ManyToOne` et `@JoinColumn(name = "contact_id")` sur `contact`. Imports : `jakarta.persistence.*` et `java.util.List`, `java.util.ArrayList`. La solution complète est à la fin de l'étape, avec le contrôle.
```

> ⚖️ **Pourquoi pas `@Data` ?** `@Data` de Lombok génère aussi `toString`, `equals` et `hashCode` sur tous les champs. Avec une relation dans les deux sens, `Contact.toString()` appelle `Address.toString()`, qui rappelle `Contact.toString()`… jusqu'au `StackOverflowError` ; et un `equals` sur un identifiant que la base n'a pas encore généré se comporte mal dans un `Set`. Sur une entité, on préfère `@Getter` et `@Setter`.

## 05.2 - Faire vérifier les entités par Hibernate

<!-- goal: configure, debug -->

La propriété `spring.jpa.hibernate.ddl-auto` dit ce qu'Hibernate fait du schéma au démarrage. Sans elle, Spring Boot choisit : `create-drop` pour une base embarquée comme H2 **sans** Flyway, `none` dans tous les autres cas, donc ici. Avec `validate`, Hibernate ne touche à rien : il **compare** chaque entité aux tables et refuse de démarrer à la première différence.

| Valeur | Ce qu'Hibernate fait au démarrage |
|---|---|
| `none` | rien |
| `validate` | compare les entités au schéma, échoue s'ils diffèrent |
| `update` | modifie le schéma pour suivre les entités (le `hbm2ddl.auto=update` du TP) |
| `create`, `create-drop` | recrée le schéma ; `create-drop` le supprime aussi à l'arrêt |

Quand Flyway écrit le schéma, c'est lui seul qui le modifie : `update` ferait deux auteurs pour un même schéma, `validate` en fait un contrôle.

🚧 **À écrire** : faites **contrôler** le schéma par Hibernate au démarrage, sans qu'il le modifie : la propriété `spring.jpa.hibernate.ddl-auto` de `application.yaml`, avec la valeur du tableau qui convient.

📖 [Initialize a Database Using Hibernate](https://docs.spring.io/spring-boot/how-to/data-initialization.html#howto.data-initialization.using-hibernate)

```hint
`hibernate:` se place au même niveau que `show-sql:`, sous `jpa:`, et `ddl-auto: validate` en dessous, indenté de deux espaces de plus.
```

Relancez l'application : elle démarre, Hibernate a trouvé chaque colonne. Pour voir le contrôle au travail, faites-le échouer.

> **🧪 Manip — une colonne qui n'existe pas**
>
> 1. Arrêtez l'application. Dans `Contact.java`, ajoutez `@Column(name = "phone")` au-dessus de `private String tel;` (import `jakarta.persistence.Column`).
> 2. Relancez `./mvnw spring-boot:run`.
> 3. Lisez la fin du journal : `APPLICATION FAILED TO START`, et plus haut, la cause.
>
> ```text
> Caused by: org.hibernate.tool.schema.spi.SchemaManagementException: Schema validation: missing column [phone] in table [contact]
> ```
>
> *Observé : l'entité réclame une colonne `phone` que la migration n'a pas créée. Hibernate le dit au démarrage, avec le nom de la colonne et de la table, au lieu d'une erreur SQL à la première requête.*
>
> Retirez la ligne `@Column(name = "phone")` et son import : l'application redémarre.

La solution qui suit le contrôle donne `Contact.java` et `Address.java` de la section 05.1, puis le fichier `application.yaml` de cette section. Le contrôle suivant vérifie les trois entités et le réglage, puis démarre l'application sur le port 8482 : si une entité ne correspond pas au schéma, le démarrage échoue.

```verify
D=~/byte-layers/java/contacts-api
E="$D/src/main/java/com/example/contacts/entity"
for c in ContactGroup Contact Address; do [ -f "$E/$c.java" ] || { echo "Il manque $c.java dans com/example/contacts/entity."; exit 1; }; done
grep -qE "ddl-auto:[[:space:]]*['\"]?validate" "$D/src/main/resources/application.yaml" || { echo "application.yaml n'a pas ddl-auto: validate (sous jpa: puis hibernate:)."; exit 1; }
for c in ContactGroup Contact Address; do grep -q "@Entity" "$E/$c.java" || { echo "$c.java n'a pas l'annotation @Entity."; exit 1; }; done
grep -q "@ManyToOne" "$E/Address.java" || { echo "Dans Address.java, le champ contact n'a pas de @ManyToOne."; exit 1; }
grep -q "@ManyToOne" "$E/Contact.java" || { echo "Dans Contact.java, le champ group n'a pas de @ManyToOne."; exit 1; }
grep -q "mappedBy" "$E/Contact.java" || { echo "Dans Contact.java, la liste addresses n'a pas de @OneToMany(mappedBy = \"contact\")."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target
./mvnw -q -DskipTests package > build.log 2>&1 || { echo "Le projet ne compile pas :"; grep -E "ERROR" build.log | head -5; exit 1; }
java -jar target/contacts-api-0.0.1-SNAPSHOT.jar --server.port=8482 > app.log 2>&1 & PID=$!
for i in $(seq 1 40); do grep -q -E "Started ContactsApiApplication|APPLICATION FAILED" app.log && break; sleep 1; done
kill $PID 2>/dev/null; wait $PID 2>/dev/null
grep -q "Started ContactsApiApplication" app.log || { echo "L'application ne démarre pas :"; grep -E "Schema validation|Caused by" app.log | tail -2; exit 1; }
cd / && rm -rf "$T"
echo "Hibernate a validé les trois entités contre le schéma de Flyway."
```

````solution
`src/main/java/com/example/contacts/entity/Contact.java` :

```java
package com.example.contacts.entity;

import jakarta.persistence.CascadeType;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OneToMany;
import java.util.ArrayList;
import java.util.List;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class Contact {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String lastname;
    private String firstname;
    private String email;
    private String tel;

    @ManyToOne
    @JoinColumn(name = "group_id")
    private ContactGroup group;

    @OneToMany(mappedBy = "contact", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Address> addresses = new ArrayList<>();

    public void addAddress(Address address) {
        address.setContact(this);
        addresses.add(address);
    }
}
```

`src/main/java/com/example/contacts/entity/Address.java` :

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
    hibernate:
      ddl-auto: validate
    show-sql: true

server:
  port: 8481
```

La même chose, écrite par une commande (avec `ContactGroup.java`) :

```bash
E=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/entity && mkdir -p "$E" && cat > "$E/ContactGroup.java" <<'EOF'
package com.example.contacts.entity;

import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class ContactGroup {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String name;
}
EOF
cat > "$E/Contact.java" <<'EOF'
package com.example.contacts.entity;

import jakarta.persistence.CascadeType;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OneToMany;
import java.util.ArrayList;
import java.util.List;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

@Entity
@Getter
@Setter
@NoArgsConstructor
public class Contact {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private String lastname;
    private String firstname;
    private String email;
    private String tel;

    @ManyToOne
    @JoinColumn(name = "group_id")
    private ContactGroup group;

    @OneToMany(mappedBy = "contact", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Address> addresses = new ArrayList<>();

    public void addAddress(Address address) {
        address.setContact(this);
        addresses.add(address);
    }
}
EOF
cat > "$E/Address.java" <<'EOF'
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
cd ~/byte-layers/java/contacts-api/src/main/resources && cat > application.yaml <<'EOF'
spring:
  application:
    name: contacts-api
  datasource:
    url: jdbc:h2:mem:contacts
  h2:
    console:
      enabled: true
  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: true

server:
  port: 8481
EOF
```
````
