"""Scènes 2D du bit « Le conteneur Spring » (courses-java/spring-ioc-container), kit plan.

Fil : une application de contacts écrite en Java sans framework (JPA seul), où AppConsole écrit tous les `new` à la main.
- « byhand » : AppConsole crée l'EntityManager, le repository, le service ; c'est lui qui relie tout ;
- « container » : on décrit les objets (métadonnées), le conteneur les crée, les relie et les garde (un seul de chaque) ;
- « metadata » : trois façons d'écrire la même description (XML, classe Java @Bean, annotations), un seul conteneur ;
- « missing » : un bean demandé que personne n'a décrit, l'application refuse de démarrer.
Sorties citées : relevées sur Spring Boot 4.2.0 / Spring Framework 7.1.0, JDK 25 (2026-12-03).

Dessin : votre code = jaune (y) ; Spring = vert (g) ; description (métadonnées) = violet (v) ; erreur = rouge (r).
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import flat_hosts, L, scene, send, wait, write, hud


def ent(id, kind, at, size=None, tone=None, parent=None, **kw):
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone: d["tone"] = tone
    if size: d["size"] = list(size) + [1]
    if parent: d["in"] = parent
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


ents = [
    # ---- byhand : AppConsole fait tout
    ent("tp", "layer", (0, 0), (26, 13), "n", title="sans framework : tout à la main"),
    ent("main", "node", (0, -4.2), (11, 2.2), "y", parent="tp", title="AppConsole.run()", sub="écrit chaque new",
        detail="Sans framework, `AppConsole` crée **lui-même** chaque objet, dans le bon ordre, et passe chacun au suivant."),
    ent("em", "node", (-8, 1.5), (7, 2.2), "y", parent="tp", title="EntityManager", sub="emf.createEntityManager()"),
    ent("repo", "node", (0, 1.5), (7, 2.2), "y", parent="tp", title="ContactRepositoryJpa", sub="new …(em)"),
    ent("svc", "node", (8, 1.5), (7, 2.2), "y", parent="tp", title="ContactService", sub="new …(repo)"),
    # ---- container
    ent("meta", "node", (-10, 0), (6.5, 3), "v", title="description", sub="quels objets, reliés à quoi",
        detail="Les **métadonnées de configuration** : vous dites quels objets existent et de quoi chacun a besoin."),
    ent("ctn", "layer", (4, 0), (17, 12), "g", title="conteneur Spring (ApplicationContext)",
        detail="Le **conteneur** lit la description, crée les objets, leur passe leurs dépendances et les garde."),
    ent("brepo", "node", (-3.5, -2.5), (7, 2.2), "y", parent="ctn", title="contactRepository", sub="bean"),
    ent("bsvc", "node", (3.5, 2.5), (7, 2.2), "y", parent="ctn", title="contactService", sub="bean"),
    ent("app", "node", (-10, 5.5), (6.5, 2.2), "y", title="votre code", sub="getBean / injection"),
    # ---- metadata : trois écritures
    ent("xml", "node", (-9, -4.5), (8, 2.2), "v", title="beans.xml", sub="<bean> + <constructor-arg>"),
    ent("jcfg", "node", (-9, 0), (8, 2.2), "v", title="AppConfig.java", sub="@Configuration + @Bean"),
    ent("ann", "node", (-9, 4.5), (8, 2.2), "v", title="vos classes", sub="@Repository, @Service"),
    ent("ctn2", "node", (5, 0), (10, 3.2), "g", title="conteneur", sub="contactRepository, contactService"),
    # ---- missing
    ent("ctn3", "layer", (-4, 0), (16, 11), "g", title="au démarrage"),
    ent("msvc", "node", (0, -2.5), (9, 2.2), "y", parent="ctn3", title="ContactService", sub="@Service, demande un repository"),
    ent("mrepo", "node", (0, 2.5), (9, 2.2), "n", parent="ctn3", title="ContactRepository", sub="sans @Repository : inconnu"),
    ent("err", "node", (9, 0), (9, 3.2), "r", title="APPLICATION FAILED TO START", sub="required a bean of type … not found"),
]

steps = [
    {
        "id": "byhand", "label": "À la main", "title": "Sans framework, AppConsole crée et relie chaque objet",
        "body": ["Trois new dans le bon ordre : c'est votre code qui assemble l'application."],
        "hud": [{"label": "objets créés par", "value": "—"}],
        "show": ["tp", "main"],
        "script": [
            wait(700),
            scene(say="`AppConsole` ouvre d'abord un **EntityManager**.", show=["em"], link=[L("main", "em")], ms=400),
            send(["main", "em"], tone="y", label="createEntityManager()"),
            scene(say="Puis il crée le **repository** et lui passe l'EntityManager.", show=["repo"],
                  link=[L("main", "repo"), L("repo", "em", dashed=True)], ms=400),
            send(["main", "repo"], tone="y", label="new …RepositoryJpa(em)"),
            scene(say="Enfin le **service**, à qui il passe le repository.", show=["svc"],
                  link=[L("main", "svc"), L("svc", "repo", dashed=True)], ms=400),
            send(["main", "svc"], tone="y", label="new ContactService(repo)"),
            scene(say="Ajouter une classe, changer d'implémentation : il faut **retoucher ce code d'assemblage**.",
                  hud=[hud("objets créés par", "votre code", "y")]),
            wait(2400),
        ],
    },
    {
        "id": "container", "label": "Conteneur", "title": "Vous décrivez, le conteneur crée et relie",
        "body": ["L'inversion de contrôle : ce n'est plus votre code qui fait les new."],
        "hud": [{"label": "objets créés par", "value": "—"}, {"label": "contactService", "value": "—"}],
        "show": ["meta", "ctn"],
        "script": [
            wait(700),
            scene(say="Le conteneur lit la description et crée d'abord le **repository**, qui ne dépend de rien ici.",
                  show=["brepo"], link=[L("meta", "brepo")], ms=400),
            send(["meta", "brepo"], tone="v", label="lit la description"),
            wait(500),
            scene(say="Puis le **service** : il voit qu'il lui faut un repository et lui passe celui qu'il a créé.",
                  show=["bsvc"], link=[L("bsvc", "brepo", label="injecté")], ms=400,
                  hud=[hud("objets créés par", "Spring", "g")]),
            send(["brepo", "bsvc"], tone="g", label="injection"),
            scene(say="Ces objets gérés s'appellent des **beans**. Votre code demande `ContactService` : il reçoit le bean prêt.",
                  show=["app"], link=[L("app", "bsvc")]),
            send(["app", "bsvc"], tone="y", label="getBean(ContactService)", reply="le bean"),
            scene(say="Redemandé, c'est **le même objet** : un seul exemplaire par bean, par défaut (singleton).",
                  hud=[hud("contactService", "un seul exemplaire", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "metadata", "label": "XML, Java, annotations", "title": "Trois écritures de la même description",
        "body": ["XML, classe Java ou annotations : le conteneur obtient les mêmes beans."],
        "hud": [{"label": "beans obtenus", "value": "—"}],
        "show": ["ctn2"],
        "script": [
            wait(600),
            scene(say="L'écriture historique : un fichier **XML**, une balise `<bean>` par objet.", show=["xml"],
                  link=[L("xml", "ctn2")], ms=400),
            send(["xml", "ctn2"], tone="v", label="<bean>"),
            scene(say="Une **classe Java** marquée `@Configuration`, une méthode `@Bean` par objet.", show=["jcfg"],
                  link=[L("jcfg", "ctn2")], ms=400),
            send(["jcfg", "ctn2"], tone="v", label="@Bean"),
            scene(say="Ou des **annotations** sur vos classes, que Spring trouve en parcourant vos paquets.", show=["ann"],
                  link=[L("ann", "ctn2")], ms=400),
            send(["ann", "ctn2"], tone="v", label="@Service"),
            scene(say="Trois écritures, le même résultat : deux beans, le service relié au repository.",
                  hud=[hud("beans obtenus", "les mêmes", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "missing", "label": "Bean manquant", "title": "Un bean demandé, mais jamais décrit",
        "body": ["Le conteneur vérifie tout au démarrage : il refuse de démarrer plutôt que d'échouer plus tard."],
        "hud": [{"label": "démarrage", "value": "—"}],
        "show": ["ctn3", "msvc", "mrepo"],
        "script": [
            wait(700),
            scene(say="`ContactService` porte `@Service` : le conteneur veut le créer, et son constructeur demande un `ContactRepository`.",
                  link=[L("msvc", "mrepo", dashed=True)]),
            wait(900),
            scene(say="Mais `ContactRepository` a perdu son `@Repository` : **aucun bean** de ce type n'est décrit.",
                  show=["err"], link=[L("ctn3", "err")], ms=400, hud=[hud("démarrage", "échec", "r")]),
            send(["ctn3", "err"], tone="r", label="bean introuvable"),
            scene(say="Le message nomme la classe, le paramètre et le type qui manque : on remet l'annotation, et ça démarre.",
                  hide=["err"], set=[{"id": "mrepo", "tone": "y", "sub": "@Repository : bean"}],
                  hud=[hud("démarrage", "ok", "g")]),
            wait(2400),
        ],
    },
]

lesson = {"format": "bl-scenes/0.3", "id": "spring-ioc-container-2d", "title": "Le conteneur Spring",
          "lang": "fr", "kit": "plan",
          "legend": [{"tone": "y", "label": "votre code"}, {"tone": "g", "label": "Spring"},
                     {"tone": "v", "label": "métadonnées"}, {"tone": "r", "label": "erreur"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "ioc-2d.scene.json", "spring-ioc-container-2d"))
