---
title: "06 - Les repositories Spring Data JPA : requête dérivée, JPQL, SQL natif"
description: "Écrire ContactRepository comme une interface qui étend JpaRepository, sans implémentation : la hiérarchie CrudRepository, ListCrudRepository, JpaRepository. Ajouter une requête dérivée du nom de la méthode, une @Query en JPQL et une @Query en SQL natif, puis ContactGroupRepository seul."
---

Dans le TP, `ContactRepositoryJpa` implémentait chaque méthode avec l'`EntityManager` : `em.find`, `em.persist`, une requête JPQL, une transaction autour. **Spring Data JPA** écrit cette classe à votre place : vous déclarez une **interface**, et Spring génère au démarrage un objet qui l'implémente. Les deux sections sont des **objectifs** ; la seconde reprend le motif de la première, sans squelette.

## 06.1 - `ContactRepository`, et trois façons d'écrire une requête

<!-- goal: implement -->

Une interface qui étend `JpaRepository<Contact, Long>` (l'entité, puis le type de son identifiant) hérite d'une hiérarchie de méthodes prêtes :

| Interface | Ce qu'elle ajoute |
|---|---|
| `Repository<T, ID>` | rien : elle marque l'interface comme un repository |
| `CrudRepository<T, ID>` | `save`, `findById` (un `Optional`), `findAll`, `count`, `existsById`, `deleteById`… |
| `ListCrudRepository<T, ID>` | les mêmes, avec des `List` au lieu d'`Iterable` |
| `PagingAndSortingRepository<T, ID>`, `ListPagingAndSortingRepository<T, ID>` | `findAll(Sort)`, `findAll(Pageable)` : le tri et la pagination |
| `JpaRepository<T, ID>` | tout ce qui précède, plus ce qui est propre à JPA : `flush`, `saveAndFlush`, `deleteAllInBatch`… |

Pas de `@Repository` sur l'interface, et pas de classe d'implémentation : au démarrage, Spring Data cherche les interfaces de repository sous le paquet de la classe `main`, crée pour chacune un objet qui l'implémente (un *proxy*) et l'enregistre comme bean. Le journal le dit : `Found 0 JPA repository interfaces` à l'étape 01, bientôt `Found 2`.

Au-delà des méthodes héritées, une requête s'écrit de trois façons :

| Façon | Exemple | Quand |
|---|---|---|
| **requête dérivée** | `findByLastnameContainingIgnoreCase(String part)` | Spring Data lit le **nom** de la méthode (`findBy`, la propriété, un mot-clé comme `Containing`, `IgnoreCase`, `OrderBy`) et écrit la requête |
| **`@Query` en JPQL** | `@Query("SELECT c FROM Contact c WHERE …")` | une requête que le nom ne sait pas dire ; JPQL parle d'entités et de champs Java, comme dans le TP |
| **`@Query` en SQL natif** | `@Query(value = "SELECT * FROM contact WHERE …", nativeQuery = true)` | du SQL propre à la base : une fonction, une syntaxe que JPQL n'a pas ; il parle de tables et de colonnes |

Un paramètre de la méthode s'écrit `:nom` dans la requête. Spring Boot compile avec l'option `-parameters`, donc le nom du paramètre Java suffit ; sans elle, on ajoute `@Param("nom")` devant le paramètre.

🚧 **À écrire** : créez `src/main/java/com/example/contacts/repository/ContactRepository.java` à partir de ce squelette.

```java
package com.example.contacts.repository;

import com.example.contacts.entity.Contact;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

// TODO : étendre JpaRepository, avec l'entité et le type de son id
public interface ContactRepository {

    // TODO (dérivée) : les contacts dont lastname contient part, sans
    // tenir compte de la casse ; mots-clés Containing et IgnoreCase
    List<Contact> findByLastname(String part);

    // TODO (JPQL) : @Query, les contacts dont le groupe s'appelle name,
    // triés par lastname ; le groupe se lit c.group.name
    List<Contact> findByGroupName(String name);

    // TODO (SQL natif) : @Query avec nativeQuery = true, les lignes de
    // contact dont l'email finit par @ suivi de domain ;
    // LIKE CONCAT('%@', :domain)
    List<Contact> findByEmailDomain(String domain);
}
```

📖 [Spring Data : Core concepts, la hiérarchie des repositories](https://docs.spring.io/spring-data/jpa/reference/repositories/core-concepts.html) · [Query creation, les mots-clés des requêtes dérivées](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.query-methods.query-creation) · [Using `@Query`](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.query-methods.at-query) · [Native Queries](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html#jpa.query-methods.at-query.native)

```hint
`public interface ContactRepository extends JpaRepository<Contact, Long>`. La méthode dérivée se renomme `findByLastnameContainingIgnoreCase`. La JPQL : `@Query("SELECT c FROM Contact c WHERE c.group.name = :name ORDER BY c.lastname")`. La native : `@Query(value = "SELECT * FROM contact WHERE email LIKE CONCAT('%@', :domain)", nativeQuery = true)`.
```

> ⚖️ **Et les procédures stockées ?** Une méthode annotée `@Procedure("nom_de_la_procedure")` appelle une procédure stockée de la base, ses paramètres devenant ceux de la procédure. Pour des critères qui se combinent à l'exécution (un formulaire de recherche à cinq champs facultatifs), Spring Data propose aussi les *Specifications*, construites sur l'API Criteria de JPA. 📖 [Stored Procedures](https://docs.spring.io/spring-data/jpa/reference/jpa/stored-procedures.html) · [Specifications](https://docs.spring.io/spring-data/jpa/reference/jpa/specifications.html)

Le contrôle suivant copie votre projet dans un dossier temporaire, y ajoute un test `@DataJpaTest` (une base H2 neuve, Flyway et vos repositories, sans le serveur web) et appelle les trois requêtes sur le jeu de données de `V2__seed.sql` :

```verify
D=~/byte-layers/java/contacts-api
[ -f "$D/src/main/java/com/example/contacts/repository/ContactRepository.java" ] || { echo "Il manque ContactRepository.java dans com/example/contacts/repository."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target src/test/java/com/example/contacts/LabCheck*.java && mkdir -p src/test/java/com/example/contacts
cat > src/test/java/com/example/contacts/LabCheckTest.java <<'JAVA'
package com.example.contacts;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.example.contacts.repository.ContactRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;

@DataJpaTest
class LabCheckTest {
    @Autowired ContactRepository contacts;

    @Test
    void queries() {
        assertEquals(3, contacts.count(), "contacts.count() après V2__seed.sql");
        assertEquals(1, contacts.findByLastnameContainingIgnoreCase("PET").size(), "findByLastnameContainingIgnoreCase(\"PET\") doit trouver Petit");
        assertEquals("Durand", contacts.findByGroupName("Travail").get(0).getLastname(), "findByGroupName(\"Travail\") doit rendre Durand puis Petit, triés par lastname");
        assertEquals(2, contacts.findByGroupName("Travail").size(), "findByGroupName(\"Travail\")");
        assertEquals(2, contacts.findByEmailDomain("acme.test").size(), "findByEmailDomain(\"acme.test\")");
    }
}
JAVA
./mvnw -q test -Dtest=LabCheckTest -Dsurefire.failIfNoSpecifiedTests=false > test.log 2>&1 || { echo "Le contrôle échoue :"; grep -E "ERROR\]|expected|AssertionFailed|cannot find symbol|does not exist" test.log | head -5; exit 1; }
cd / && rm -rf "$T"
echo "ContactRepository répond : requête dérivée, JPQL et SQL natif."
```

````solution
`src/main/java/com/example/contacts/repository/ContactRepository.java` :

```java
package com.example.contacts.repository;

import com.example.contacts.entity.Contact;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface ContactRepository extends JpaRepository<Contact, Long> {

    List<Contact> findByLastnameContainingIgnoreCase(String part);

    @Query("SELECT c FROM Contact c WHERE c.group.name = :name ORDER BY c.lastname")
    List<Contact> findByGroupName(String name);

    @Query(value = "SELECT * FROM contact WHERE email LIKE CONCAT('%@', :domain)", nativeQuery = true)
    List<Contact> findByEmailDomain(String domain);
}
```

La même chose, écrite par une commande :

```bash
R=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/repository && mkdir -p "$R" && cat > "$R/ContactRepository.java" <<'EOF'
package com.example.contacts.repository;

import com.example.contacts.entity.Contact;
import java.util.List;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

public interface ContactRepository extends JpaRepository<Contact, Long> {

    List<Contact> findByLastnameContainingIgnoreCase(String part);

    @Query("SELECT c FROM Contact c WHERE c.group.name = :name ORDER BY c.lastname")
    List<Contact> findByGroupName(String name);

    @Query(value = "SELECT * FROM contact WHERE email LIKE CONCAT('%@', :domain)", nativeQuery = true)
    List<Contact> findByEmailDomain(String domain);
}
EOF
```
````

## 06.2 - `ContactGroupRepository`, à vous

<!-- goal: implement -->

Le service de l'étape suivante devra retrouver un groupe par son nom, « Travail » par exemple, et ce nom peut ne correspondre à aucun groupe.

🚧 **À écrire** : créez `ContactGroupRepository.java` dans le même paquet : un repository de `ContactGroup`, avec une requête dérivée `findByName` qui rend un `Optional<ContactGroup>`.

```hint
Le même motif que `ContactRepository` : `extends JpaRepository<ContactGroup, Long>`, et une seule méthode, `Optional<ContactGroup> findByName(String name);`. Une requête dérivée peut rendre un `Optional` quand elle attend au plus un résultat.
```

Relancez l'application : le journal dit `Found 2 JPA repository interfaces`.

Le contrôle suivant rejoue le même test, avec en plus `findByName` sur un groupe qui existe et un qui n'existe pas :

```verify
D=~/byte-layers/java/contacts-api
R="$D/src/main/java/com/example/contacts/repository"
[ -f "$R/ContactRepository.java" ] || { echo "Il manque ContactRepository.java dans com/example/contacts/repository."; exit 1; }
[ -f "$R/ContactGroupRepository.java" ] || { echo "Il manque ContactGroupRepository.java dans com/example/contacts/repository."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target src/test/java/com/example/contacts/LabCheck*.java && mkdir -p src/test/java/com/example/contacts
cat > src/test/java/com/example/contacts/LabCheckTest.java <<'JAVA'
package com.example.contacts;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;

@DataJpaTest
class LabCheckTest {
    @Autowired ContactRepository contacts;
    @Autowired ContactGroupRepository groups;

    @Test
    void queries() {
        assertEquals(3, contacts.count(), "contacts.count() après V2__seed.sql");
        assertEquals(1, contacts.findByLastnameContainingIgnoreCase("PET").size(), "findByLastnameContainingIgnoreCase(\"PET\") doit trouver Petit");
        assertEquals("Durand", contacts.findByGroupName("Travail").get(0).getLastname(), "findByGroupName(\"Travail\") doit rendre Durand puis Petit, triés par lastname");
        assertEquals(2, contacts.findByGroupName("Travail").size(), "findByGroupName(\"Travail\")");
        assertEquals(2, contacts.findByEmailDomain("acme.test").size(), "findByEmailDomain(\"acme.test\")");
        assertTrue(groups.findByName("Famille").isPresent(), "groups.findByName(\"Famille\")");
        assertTrue(groups.findByName("Amis").isEmpty(), "groups.findByName(\"Amis\") doit être vide");
    }
}
JAVA
./mvnw -q test -Dtest=LabCheckTest -Dsurefire.failIfNoSpecifiedTests=false > test.log 2>&1 || { echo "Le contrôle échoue :"; grep -E "ERROR\]|expected|AssertionFailed|cannot find symbol|does not exist" test.log | head -5; exit 1; }
cd / && rm -rf "$T"
echo "Les deux repositories répondent : requête dérivée, JPQL, SQL natif et findByName."
```

````solution
`src/main/java/com/example/contacts/repository/ContactGroupRepository.java` :

```java
package com.example.contacts.repository;

import com.example.contacts.entity.ContactGroup;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ContactGroupRepository extends JpaRepository<ContactGroup, Long> {

    Optional<ContactGroup> findByName(String name);
}
```

La même chose, écrite par une commande :

```bash
R=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/repository && mkdir -p "$R" && cat > "$R/ContactGroupRepository.java" <<'EOF'
package com.example.contacts.repository;

import com.example.contacts.entity.ContactGroup;
import java.util.Optional;
import org.springframework.data.jpa.repository.JpaRepository;

public interface ContactGroupRepository extends JpaRepository<ContactGroup, Long> {

    Optional<ContactGroup> findByName(String name);
}
EOF
```
````
