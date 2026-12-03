"""Scènes du bit « Java côté serveur aujourd'hui : à côté de Spring » (courses-java/java-frameworks-today), kit plan (2D).

Dessin, une règle par sorte :
- un moment de la vie de l'application (la compilation, le démarrage) = un plateau `layer` neutre (n) ;
- un travail du framework (scanner les classes, lire les annotations, préparer l'injection, créer les proxies)
  = une boîte rose (r) quand il se fait au démarrage, verte (g) quand il est fait à la compilation ;
  la même boîte glisse d'un plateau à l'autre ;
- une spécification (Jakarta EE, MicroProfile) = un plateau jaune (y) qui porte ses API (boîtes jaunes) ;
- un framework ou un serveur = une boîte pervenche (v) ;
- un fichier produit (jar, exécutable) = une boîte bleue (b) ;
- Quarkus : une annotation standard = une boîte jaune (y), l'extension qui la prépare au build = une boîte verte (g).
Lecture de haut en bas : la compilation au-dessus, le démarrage dessous.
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


T = (8.5, 1.8)
# Places des quatre travaux : au démarrage (y = 5..9) ou à la compilation (y = -7..-3)
RUN = {"scan": (-4.6, 4.5), "refl": (4.6, 4.5), "di": (-4.6, 8), "proxy": (4.6, 8)}
BUILD = {"scan": (-4.6, -7), "refl": (4.6, -7), "di": (-4.6, -3.5), "proxy": (4.6, -3.5)}
ents = [
    ent("build", "layer", (0, -5.5), (21, 7), "n", title="à la compilation"),
    ent("run", "layer", (0, 6.5), (21, 8), "n", title="au démarrage, à chaque instance",
        detail="Ce qui se fait au **démarrage** se refait à chaque lancement, sur chaque instance de l'application."),
    ent("compile", "node", (0, -5.5), (9, 1.8), "b", title="javac : le bytecode"),
    ent("scan", "node", RUN["scan"], T, "r", title="scanner les classes"),
    ent("refl", "node", RUN["refl"], T, "r", title="lire les annotations", sub="par réflexion"),
    ent("di", "node", RUN["di"], T, "r", title="calculer l'injection"),
    ent("proxy", "node", RUN["proxy"], T, "r", title="générer les proxies"),
    ent("ready", "node", (0, 13), (10, 1.8), "g", title="prête à répondre"),
    # Standards
    ent("jee", "layer", (-5.5, -3), (10, 12), "y", title="Jakarta EE",
        detail="**Jakarta EE** : des spécifications (des API et leurs règles), écrites en commun à la fondation Eclipse."),
    ent("cdi", "node", (0, -2.5), (8, 1.6), "y", parent="jee", title="CDI"),
    ent("jpa", "node", (0, 0), (8, 1.6), "y", parent="jee", title="Persistence (JPA)"),
    ent("rest", "node", (0, 2.5), (8, 1.6), "y", parent="jee", title="RESTful Web Services"),
    ent("mp", "layer", (5.5, -3), (10, 12), "y", title="MicroProfile",
        detail="**MicroProfile** : des API pour les microservices, en plus d'un petit socle Jakarta EE."),
    ent("mpcfg", "node", (0, -2.5), (8, 1.6), "y", parent="mp", title="Config"),
    ent("mphealth", "node", (0, 0), (8, 1.6), "y", parent="mp", title="Health"),
    ent("mpmetrics", "node", (0, 2.5), (8, 1.6), "y", parent="mp", title="Telemetry"),
    ent("impls", "node", (0, 7), (21, 2), "v", title="des implémentations", sub="Open Liberty, WildFly, Payara, Helidon MP…"),
    # Frameworks
    ent("fw", "node", (0, -11.5), (12, 2), "v", title="Spring Boot"),
    # Quarkus
    ent("qcdi", "node", (-7, -12.5), (6.6, 2.2), "y", title="@Inject", sub="CDI"),
    ent("qrest", "node", (0, -12.5), (6.6, 2.2), "y", title="@Path", sub="Jakarta REST"),
    ent("qcfg", "node", (7, -12.5), (6.6, 2.2), "y", title="@ConfigProperty", sub="MicroProfile Config"),
    ent("qarc", "node", (-7, -5.5), (6.4, 2), "g", title="ArC", sub="injection câblée"),
    ent("qroutes", "node", (0, -5.5), (6.4, 2), "g", title="extension REST", sub="routes enregistrées"),
    ent("qconf", "node", (7, -5.5), (6.4, 2), "g", title="extension Config", sub="configuration lue"),
    ent("qstart", "node", (0, 6.5), (12, 2), "r", title="créer les objets"),
    # Natif
    ent("jar", "node", (-5, -6), (8, 2), "b", title="app.jar", sub="+ une JVM"),
    ent("aot", "node", (5, -6), (8, 2), "v", title="traitement AOT", sub="Spring, Quarkus, Micronaut"),
    ent("ni", "node", (0, -1), (14, 2), "n", title="native-image (GraalVM)", sub="analyse tout depuis le main"),
    ent("exe", "node", (0, 4), (14, 2), "b", title="un exécutable", sub="sans JVM à installer"),
    ent("rules", "node", (0, 9), (20, 2.2), "r", title="monde fermé", sub="réflexion à déclarer, classpath figé"),
]

steps = [{
    "id": "startup", "label": "Le démarrage", "title": "Au démarrage, un framework classique découvre l'application",
    "body": ["Scanner, lire les annotations, préparer l'injection : refait à chaque lancement."],
    "hud": [{"label": "au démarrage", "value": "0 / 4"}],
    "show": ["build", "compile", "run"],
    "links": [],
    "script": [
        wait(700),
        scene(say="À la compilation, `javac` produit le bytecode. Le framework, lui, n'a encore rien regardé.",
              set=[{"id": "compile", "label": "fait"}]),
        wait(700),
        scene(say="Au démarrage, il **scanne** les classes et **lit leurs annotations** par réflexion.",
              show=["scan", "refl"], hud=[hud("au démarrage", "2 / 4", "r")]),
        wait(700),
        scene(say="Puis il **calcule** qui reçoit quoi et **génère des proxies** (transactions, repositories).",
              show=["di", "proxy"], hud=[hud("au démarrage", "4 / 4", "r")]),
        wait(700),
        scene(say="Alors seulement l'application répond. Chaque nouvelle instance, chaque redémarrage refait ce travail.",
              show=["ready"], link=[L("run", "ready")]),
        wait(2400),
    ],
}, {
    "id": "standards", "label": "Les standards", "title": "Jakarta EE et MicroProfile : des spécifications, plusieurs implémentations",
    "body": ["Une spécification décrit une API ; plusieurs produits l'implémentent."],
    "hud": [{"label": "spécifications", "value": "—"}],
    "show": ["jee", "cdi", "jpa", "rest"],
    "links": [],
    "script": [
        wait(700),
        scene(say="**Jakarta EE** est la suite de Java EE : des **spécifications** comme CDI, JPA ou les services REST.",
              hud=[hud("spécifications", "Jakarta EE", "y")]),
        wait(800),
        scene(say="**MicroProfile** (2016) ajoute ce qu'un microservice demande : configuration, état de santé, télémétrie.",
              show=["mp", "mpcfg", "mphealth", "mpmetrics"], hud=[hud("spécifications", "+ MicroProfile", "y")]),
        wait(800),
        scene(say="Des **implémentations** concurrentes les mettent en œuvre : le code écrit pour l'API reste le même.",
              show=["impls"], link=[L("jee", "impls"), L("mp", "impls")]),
        wait(2400),
    ],
}, {
    "id": "buildtime", "label": "À la compilation", "title": "Micronaut prépare à la compilation, Helidon allège",
    "body": ["Le travail rose passe à la compilation : le démarrage n'a plus qu'à créer les objets."],
    "hud": [{"label": "au démarrage", "value": "4 / 4"}],
    "show": ["build", "compile", "run", "scan", "refl", "di", "proxy", "ready"],
    "links": [L("run", "ready")],
    "script": [
        wait(700),
        scene(say="**Micronaut** (2018) lit les annotations **pendant la compilation**, avec des processeurs d'annotations.",
              set=[{"id": "scan", "at": list(BUILD["scan"]), "tone": "g"}, {"id": "refl", "at": list(BUILD["refl"]), "tone": "g", "sub": "par le compilateur"}],
              hud=[hud("au démarrage", "2 / 4", "b")]),
        wait(800),
        scene(say="Il y prépare aussi l'injection et les proxies : au démarrage, il ne reste qu'à créer les objets.",
              set=[{"id": "di", "at": list(BUILD["di"]), "tone": "g"}, {"id": "proxy", "at": list(BUILD["proxy"]), "tone": "g"}],
              hud=[hud("au démarrage", "créer les objets", "g")]),
        wait(800),
        scene(say="**Helidon** (Oracle, 2018) allège autrement : **SE** est une API Java explicite, où le code déclare lui-même ses routes ; **MP** offre MicroProfile et l'injection.",
              set=[{"id": "ready", "label": "démarrage plus court"}]),
        wait(2400),
    ],
}, {
    "id": "quarkus", "label": "Quarkus", "title": "Quarkus : les standards, préparés à la compilation",
    "body": ["Le code s'écrit avec les API standard ; les extensions de Quarkus les préparent au build."],
    "hud": [{"label": "au démarrage", "value": "—"}],
    "show": ["qcdi"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Avec **Quarkus**, le code s'écrit avec les **API standard** : `@Inject` (CDI), `@Path` (Jakarta REST), `@ConfigProperty` (MicroProfile Config).",
              show=["qrest", "qcfg"]),
        wait(800),
        scene(say="Au **build**, une **extension** par API lit ces annotations et prépare son travail : ArC câble l'injection, REST enregistre les routes, la configuration est lue.",
              show=["build", "qarc", "qroutes", "qconf"],
              link=[L("qcdi", "qarc"), L("qrest", "qroutes"), L("qcfg", "qconf")]),
        send(["qcdi", "qarc"], tone="g", label="préparé"),
        wait(600),
        scene(say="Au démarrage, il reste à **créer les objets** à partir de ce que le build a préparé.",
              show=["run", "qstart"], link=[L("qarc", "qstart"), L("qroutes", "qstart"), L("qconf", "qstart")],
              hud=[hud("au démarrage", "créer les objets", "g")]),
        wait(700),
        scene(say="Puis l'application répond. Une extension accepte aussi une partie des annotations de Spring (`@Autowired`, `@Service`), pour faciliter une migration.",
              show=["ready"], link=[L("qstart", "ready")],
              set=[{"id": "qcdi", "sub": "ou @Autowired (extension Spring)"}]),
        wait(2400),
    ],
}, {
    "id": "native", "label": "Image native", "title": "L'image native : un exécutable, au prix d'un monde fermé",
    "body": ["GraalVM compile toute l'application en un exécutable ; Spring Boot 3 le fait aussi."],
    "hud": [{"label": "livrable", "value": "jar + JVM"}],
    "show": ["jar"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Sur la JVM, on livre un **jar** et on l'exécute avec une JVM, qui charge et optimise le code en marchant.",
              set=[{"id": "jar", "label": "java -jar"}]),
        wait(700),
        scene(say="**native-image** (GraalVM) analyse l'application depuis son `main` et en fait un **exécutable** de la plateforme.",
              show=["ni", "exe"], link=[L("jar", "ni"), L("ni", "exe")], hud=[hud("livrable", "exécutable", "b")]),
        send(["jar", "ni", "exe"], tone="b", label="build"),
        scene(say="Il démarre beaucoup plus vite et prend moins de mémoire. En échange, le **monde est fermé** : la réflexion se déclare, le classpath est figé, le build est plus long.",
              show=["rules"], link=[L("exe", "rules")]),
        wait(800),
        scene(say="Pour Spring, c'est le **traitement AOT** (*ahead-of-time*, préparé au build) de Spring Boot 3 (2022), venu du projet expérimental Spring Native.",
              show=["aot"], link=[L("aot", "ni")]),
        wait(2400),
    ],
}]

lesson = {"format": "bl-scenes/0.3", "id": "java-frameworks-today", "title": "Java côté serveur aujourd'hui", "lang": "fr",
          "kit": "plan",
          "legend": [{"tone": "r", "label": "au démarrage"}, {"tone": "g", "label": "à la compilation"},
                     {"tone": "y", "label": "spécification"}, {"tone": "v", "label": "framework"},
                     {"tone": "b", "label": "fichier produit"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "today.scene.json", "java-frameworks-today"))
