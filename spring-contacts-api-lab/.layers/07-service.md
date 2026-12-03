---
title: "07 - Le service : @Service, @Transactional, et l'injection par constructeur"
description: "Écrire ContactService, un bean @Service qui reçoit les deux repositories et ouvre les transactions avec @Transactional. D'abord avec @Autowired sur les attributs, puis par constructeur, la forme recommandée : pourquoi, et ce que Lombok peut écrire à votre place."
---

Dans le TP, `ContactService` recevait son repository par le constructeur, et `AppConsole` l'assemblait : `new ContactService(new ContactRepositoryJpa(em))`. Ici, c'est le conteneur qui fournit les repositories au service : il les **injecte**. Il y a deux façons courantes de le lui demander ; vous écrivez les deux, dans l'ordre. Les deux sections sont des **objectifs**.

## 07.1 - Le service, injecté par attribut

<!-- goal: implement -->

`@Service` fait de la classe un bean, trouvé par `@ComponentScan` comme le contrôleur de l'étape 02 ; c'est une variante de `@Component` qui dit son rôle. `@Autowired` sur un attribut demande au conteneur d'y mettre le bean du bon type, ici le proxy de repository créé par Spring Data.

`@Transactional` remplace les `begin` / `commit` / `rollback` du TP : Spring ouvre une transaction à l'entrée de la méthode, la valide à la sortie, l'annule sur une exception non vérifiée (`RuntimeException`). Posé sur la classe avec `readOnly = true`, il couvre les lectures : Hibernate sait alors qu'aucune écriture n'est attendue et ne compare plus les entités chargées à leur état initial à la fin de la transaction ; posé sur une méthode, il la passe en lecture-écriture. Dans `update`, le contact chargé est **géré** par JPA : modifier ses champs suffit, Hibernate envoie l'`UPDATE` au moment du `commit`, sans appel à `save`.

🚧 **À écrire** : créez `src/main/java/com/example/contacts/service/ContactService.java` à partir de ce squelette, et complétez les `TODO`.

```java
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

// TODO : @Service, et @Transactional(readOnly = true) pour toute la classe
public class ContactService {

    // TODO : @Autowired sur les deux attributs
    private ContactRepository contacts;
    private ContactGroupRepository groups;

    public List<Contact> findAll() {
        return contacts.findAll();
    }

    public Optional<Contact> findById(Long id) {
        return contacts.findById(id);
    }

    public List<Contact> search(String part) {
        return contacts.findByLastnameContainingIgnoreCase(part);
    }

    public List<Contact> findByEmailDomain(String domain) {
        return contacts.findByEmailDomain(domain);
    }

    // TODO : @Transactional sur create, update et delete
    public Contact create(Contact contact, String groupName) {
        // TODO : le groupe trouvé par groups.findByName, ou null ; puis save
    }

    public Optional<Contact> update(Long id, Contact changes, String groupName) {
        // TODO : findById, puis recopier lastname, firstname, email, tel
        // et le groupe dans le contact trouvé ; Optional.empty() sinon
    }

    public boolean delete(Long id) {
        // TODO : false si existsById est faux ; sinon deleteById, et true
    }
}
```

📖 [Using `@Autowired`](https://docs.spring.io/spring-framework/reference/core/beans/annotation-config/autowired.html) · [Using `@Transactional`](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html) · [Stereotype annotations : `@Service`](https://docs.spring.io/spring-framework/reference/core/beans/classpath-scanning.html#beans-stereotype-annotations)

```hint
`create` : `contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));` puis `return contacts.save(contact);`. `update` : `return contacts.findById(id).map(contact -> { contact.setLastname(changes.getLastname()); … ; return contact; });`. `delete` : `if (!contacts.existsById(id)) return false; contacts.deleteById(id); return true;`.
```

Le contrôle suivant copie votre projet dans un dossier temporaire et y ajoute un test : une base neuve, vos repositories et votre service, qui crée, modifie puis supprime un contact.

```verify
D=~/byte-layers/java/contacts-api
F="$D/src/main/java/com/example/contacts/service/ContactService.java"
[ -f "$F" ] || { echo "Il manque ContactService.java dans com/example/contacts/service."; exit 1; }
grep -q "@Service" "$F" || { echo "ContactService n'a pas l'annotation @Service."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target src/test/java/com/example/contacts/LabCheck*.java && mkdir -p src/test/java/com/example/contacts
cat > src/test/java/com/example/contacts/LabCheckTest.java <<'JAVA'
package com.example.contacts;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;

@DataJpaTest
@Import(ContactService.class)
class LabCheckTest {
    @Autowired ContactService service;

    @Test
    void lifecycle() {
        Contact c = new Contact();
        c.setLastname("Bernard");
        c.setFirstname("Hugo");
        Contact saved = service.create(c, "Famille");
        assertEquals("Famille", saved.getGroup().getName(), "create(contact, \"Famille\") doit rattacher le groupe Famille");
        assertEquals(4, service.findAll().size(), "findAll() après create");
        Contact changes = new Contact();
        changes.setLastname("Bernard");
        changes.setFirstname("Hugo");
        changes.setTel("0700000000");
        assertEquals("0700000000", service.update(saved.getId(), changes, "Travail").get().getTel(), "update doit recopier tel");
        assertTrue(service.update(999L, changes, null).isEmpty(), "update sur un id inconnu doit rendre Optional.empty()");
        assertTrue(service.delete(saved.getId()), "delete sur un id existant doit rendre true");
        assertFalse(service.delete(saved.getId()), "delete sur un id déjà supprimé doit rendre false");
    }
}
JAVA
./mvnw -q test -Dtest=LabCheckTest -Dsurefire.failIfNoSpecifiedTests=false > test.log 2>&1 || { echo "Le contrôle échoue :"; grep -E "ERROR\]|expected|AssertionFailed|cannot find symbol|missing return" test.log | head -5; exit 1; }
cd / && rm -rf "$T"
echo "ContactService crée, modifie et supprime un contact, dans des transactions."
```

````solution
`src/main/java/com/example/contacts/service/ContactService.java` :

```java
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ContactService {

    @Autowired
    private ContactRepository contacts;

    @Autowired
    private ContactGroupRepository groups;

    public List<Contact> findAll() {
        return contacts.findAll();
    }

    public Optional<Contact> findById(Long id) {
        return contacts.findById(id);
    }

    public List<Contact> search(String part) {
        return contacts.findByLastnameContainingIgnoreCase(part);
    }

    public List<Contact> findByEmailDomain(String domain) {
        return contacts.findByEmailDomain(domain);
    }

    @Transactional
    public Contact create(Contact contact, String groupName) {
        contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
        return contacts.save(contact);
    }

    @Transactional
    public Optional<Contact> update(Long id, Contact changes, String groupName) {
        return contacts.findById(id).map(contact -> {
            contact.setLastname(changes.getLastname());
            contact.setFirstname(changes.getFirstname());
            contact.setEmail(changes.getEmail());
            contact.setTel(changes.getTel());
            contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
            return contact;
        });
    }

    @Transactional
    public boolean delete(Long id) {
        if (!contacts.existsById(id)) {
            return false;
        }
        contacts.deleteById(id);
        return true;
    }
}
```

La même chose, écrite par une commande :

```bash
S=~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/service && mkdir -p "$S" && cat > "$S/ContactService.java" <<'EOF'
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ContactService {

    @Autowired
    private ContactRepository contacts;

    @Autowired
    private ContactGroupRepository groups;

    public List<Contact> findAll() {
        return contacts.findAll();
    }

    public Optional<Contact> findById(Long id) {
        return contacts.findById(id);
    }

    public List<Contact> search(String part) {
        return contacts.findByLastnameContainingIgnoreCase(part);
    }

    public List<Contact> findByEmailDomain(String domain) {
        return contacts.findByEmailDomain(domain);
    }

    @Transactional
    public Contact create(Contact contact, String groupName) {
        contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
        return contacts.save(contact);
    }

    @Transactional
    public Optional<Contact> update(Long id, Contact changes, String groupName) {
        return contacts.findById(id).map(contact -> {
            contact.setLastname(changes.getLastname());
            contact.setFirstname(changes.getFirstname());
            contact.setEmail(changes.getEmail());
            contact.setTel(changes.getTel());
            contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
            return contact;
        });
    }

    @Transactional
    public boolean delete(Long id) {
        if (!contacts.existsById(id)) {
            return false;
        }
        contacts.deleteById(id);
        return true;
    }
}
EOF
```
````

## 07.2 - Passer à l'injection par constructeur

<!-- goal: implement -->

Le service marche, mais l'injection par attribut a trois défauts :

- **un test sans Spring devient malcommode** : pour écrire `new ContactService(…)` avec un faux repository, il faut un constructeur ; des attributs privés remplis par `@Autowired` ne se renseignent que par le conteneur ou par réflexion (`ReflectionTestUtils`, `@InjectMocks` de Mockito) ;
- **les attributs ne peuvent pas être `final`** : rien ne garantit qu'ils sont remplis, ni qu'ils ne changent pas ;
- **les dépendances se cachent** : on ne voit pas, à la signature, ce dont la classe a besoin ; une classe qui en accumule dix ne se remarque pas.

Avec l'**injection par constructeur**, les attributs deviennent `final` et un constructeur les reçoit. Quand une classe a **un seul** constructeur, Spring l'utilise sans `@Autowired`. C'est la forme recommandée par la documentation de Spring, et celle du TP : seul l'assembleur a changé.

🚧 **À écrire** : passez `ContactService.java` à l'injection **par constructeur** : plus aucun `@Autowired`, des attributs qui ne changent plus après la construction, et un seul constructeur qui reçoit les deux repositories.

📖 [Constructor-based Dependency Injection](https://docs.spring.io/spring-framework/reference/core/beans/dependencies/factory-collaborators.html#beans-constructor-injection) · [Lombok : `@RequiredArgsConstructor`](https://projectlombok.org/features/constructor)

```hint
Le début de la classe devient : `private final ContactRepository contacts;`, `private final ContactGroupRepository groups;`, puis `public ContactService(ContactRepository contacts, ContactGroupRepository groups) { this.contacts = contacts; this.groups = groups; }`. Les méthodes ne changent pas.
```

> 💡 **Remarque.** Lombok peut écrire ce constructeur : `@RequiredArgsConstructor` sur la classe génère un constructeur avec chaque attribut `final`. Le code ne montre plus le constructeur, mais le conteneur s'en sert de la même façon.

Le contrôle suivant vérifie qu'il ne reste aucun `@Autowired` dans le service, que les attributs sont `final`, puis rejoue le test de la section précédente :

```verify
D=~/byte-layers/java/contacts-api
F="$D/src/main/java/com/example/contacts/service/ContactService.java"
[ -f "$F" ] || { echo "Il manque ContactService.java."; exit 1; }
grep -q "@Autowired" "$F" && { echo "ContactService contient encore @Autowired : l'injection doit passer par le constructeur."; exit 1; }
grep -q "private final ContactRepository" "$F" || { echo "L'attribut ContactRepository n'est pas private final."; exit 1; }
grep -q "private final ContactGroupRepository" "$F" || { echo "L'attribut ContactGroupRepository n'est pas private final."; exit 1; }
T=$(mktemp -d) && cp -R "$D"/. "$T" && cd "$T" && rm -rf target src/test/java/com/example/contacts/LabCheck*.java && mkdir -p src/test/java/com/example/contacts
cat > src/test/java/com/example/contacts/LabCheckTest.java <<'JAVA'
package com.example.contacts;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.example.contacts.entity.Contact;
import com.example.contacts.service.ContactService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.context.annotation.Import;

@DataJpaTest
@Import(ContactService.class)
class LabCheckTest {
    @Autowired ContactService service;

    @Test
    void lifecycle() {
        Contact c = new Contact();
        c.setLastname("Bernard");
        c.setFirstname("Hugo");
        Contact saved = service.create(c, "Famille");
        assertEquals(4, service.findAll().size(), "findAll() après create");
        assertTrue(service.delete(saved.getId()), "delete sur un id existant doit rendre true");
    }
}
JAVA
./mvnw -q test -Dtest=LabCheckTest -Dsurefire.failIfNoSpecifiedTests=false > test.log 2>&1 || { echo "Le contrôle échoue :"; grep -E "ERROR\]|expected|AssertionFailed|cannot find symbol|No qualifying bean" test.log | head -5; exit 1; }
cd / && rm -rf "$T"
echo "ContactService reçoit ses repositories par son constructeur."
```

````solution
`src/main/java/com/example/contacts/service/ContactService.java`, le début de la classe ; les méthodes ne changent pas :

```java
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ContactService {

    private final ContactRepository contacts;
    private final ContactGroupRepository groups;

    public ContactService(ContactRepository contacts, ContactGroupRepository groups) {
        this.contacts = contacts;
        this.groups = groups;
    }
```

La même chose, écrite par une commande : elle réécrit le fichier entier, attributs `final` et constructeur compris.

```bash
cat > ~/byte-layers/java/contacts-api/src/main/java/com/example/contacts/service/ContactService.java <<'EOF'
package com.example.contacts.service;

import com.example.contacts.entity.Contact;
import com.example.contacts.repository.ContactGroupRepository;
import com.example.contacts.repository.ContactRepository;
import java.util.List;
import java.util.Optional;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@Transactional(readOnly = true)
public class ContactService {

    private final ContactRepository contacts;
    private final ContactGroupRepository groups;

    public ContactService(ContactRepository contacts, ContactGroupRepository groups) {
        this.contacts = contacts;
        this.groups = groups;
    }

    public List<Contact> findAll() {
        return contacts.findAll();
    }

    public Optional<Contact> findById(Long id) {
        return contacts.findById(id);
    }

    public List<Contact> search(String part) {
        return contacts.findByLastnameContainingIgnoreCase(part);
    }

    public List<Contact> findByEmailDomain(String domain) {
        return contacts.findByEmailDomain(domain);
    }

    @Transactional
    public Contact create(Contact contact, String groupName) {
        contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
        return contacts.save(contact);
    }

    @Transactional
    public Optional<Contact> update(Long id, Contact changes, String groupName) {
        return contacts.findById(id).map(contact -> {
            contact.setLastname(changes.getLastname());
            contact.setFirstname(changes.getFirstname());
            contact.setEmail(changes.getEmail());
            contact.setTel(changes.getTel());
            contact.setGroup(groupName == null ? null : groups.findByName(groupName).orElse(null));
            return contact;
        });
    }

    @Transactional
    public boolean delete(Long id) {
        if (!contacts.existsById(id)) {
            return false;
        }
        contacts.deleteById(id);
        return true;
    }
}
EOF
```
````
