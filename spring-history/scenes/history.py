"""Scènes du bit « D'où vient Spring » (courses-java/spring-history), kit plan (2D).

Dessin, une règle par sorte :
- un serveur ou un conteneur qui fait tourner l'application = un plateau `layer` neutre (n) ;
- le conteneur Spring = un plateau pervenche (v) ;
- le code métier, celui qui compte pour l'équipe = une boîte verte (g) ;
- le code imposé par la plateforme (interfaces, recherches JNDI) = une boîte rose (r) ;
- un fichier de configuration XML = une boîte jaune (y) ;
- ce qu'un framework fournit tout fait = une boîte bleue (b).
Lecture de haut en bas : l'application dans son serveur ; le texte est dans les boîtes.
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


B = (8, 2)
ents = [
    # J2EE
    ent("as", "layer", (0, 0), (20, 16), "n", title="serveur d'applications J2EE",
        detail="Un **serveur d'applications** (WebLogic, WebSphere, JBoss…) héberge les EJB : transactions, sécurité, accès distant."),
    ent("ejb", "node", (-4.5, -4), B, "g", parent="as", title="ContactBean", sub="le code métier"),
    ent("ifaces", "node", (4.5, -4), B, "r", parent="as", title="interfaces home + remote", sub="imposées par EJB 2"),
    ent("dd", "node", (-4.5, 1), B, "y", parent="as", title="ejb-jar.xml", sub="descripteur de déploiement"),
    ent("jndi", "node", (4.5, 1), B, "r", parent="as", title="recherche JNDI", sub="pour trouver un EJB"),
    ent("client", "program", (0, 11), (10, 2), "b", title="code appelant"),
    # Spring 1
    ent("tomcat", "layer", (0, 0), (20, 16), "n", title="Tomcat, simple conteneur web",
        detail="Un **conteneur web** comme Tomcat ne sait pas faire tourner des EJB : il exécute des servlets. Spring y suffit."),
    ent("ctx", "layer", (0, -1), (17, 11), "v", parent="tomcat", title="conteneur Spring",
        detail="Le **conteneur Spring** crée les objets et leur passe leurs dépendances (bit « Le conteneur Spring »)."),
    ent("svc", "node", (-4, -1.5), (6.5, 2), "g", parent="ctx", title="ContactService", sub="un POJO"),
    ent("dao", "node", (4, -1.5), (6.5, 2), "g", parent="ctx", title="ContactDao", sub="un POJO"),
    ent("tx", "node", (0, 3), (12, 1.8), "b", parent="ctx", title="transactions déclarées", sub="sans EJB"),
    ent("xml", "node", (0, 11), (12, 2), "y", title="applicationContext.xml", sub="qui crée quoi, qui reçoit qui"),
    # Annotations
    ent("ee", "layer", (-5.5, 0), (10, 18), "n", title="Java EE, le standard"),
    ent("ee5", "node", (0, -4.5), (8, 2.4), "b", parent="ee", title="Java EE 5 · 2006", sub="annotations, EJB 3, JPA"),
    ent("ee6", "node", (0, 1.5), (8, 2.4), "b", parent="ee", title="Java EE 6 · 2009", sub="CDI : l'injection standard"),
    ent("sp", "layer", (5.5, 0), (10, 18), "v", title="Spring, le framework"),
    ent("sp25", "node", (0, -4.5), (8, 2.4), "b", parent="sp", title="Spring 2.5 · 2007", sub="@Component, @Autowired"),
    ent("sp30", "node", (0, 1.5), (8, 2.4), "b", parent="sp", title="Spring 3.0 · 2009", sub="aussi en Java : @Configuration"),
    ent("xmlless", "node", (0, 12), (20, 2), "y", title="moins de XML, plus d'annotations"),
    # Boot
    ent("jar", "layer", (0, 0), (20, 17), "n", title="app.jar, lancé par java -jar",
        detail="Un seul fichier : l'application, ses bibliothèques et le serveur web. Pas de serveur à installer avant."),
    ent("code", "node", (0, -5), (14, 2), "g", parent="jar", title="ton code", sub="contrôleurs, services, entités"),
    ent("starters", "node", (-4.5, -0.5), (8, 2.2), "b", parent="jar", title="starters", sub="un groupe de dépendances"),
    ent("auto", "node", (4.5, -0.5), (8, 2.2), "b", parent="jar", title="auto-configuration", sub="des réglages par défaut"),
    ent("embedded", "node", (0, 4), (14, 2), "b", parent="jar", title="serveur web embarqué", sub="Tomcat, dans le jar"),
    ent("ask", "node", (0, 12), (20, 2), "y", title="2012 : une demande, SPR-9888", sub="démarrer depuis un main()"),
    # Aujourd'hui
    ent("t17", "node", (0, -7.5), (18, 2.2), "b", title="2017 · Spring Framework 5", sub="WebFlux, le web réactif"),
    ent("t22", "node", (0, -2.5), (18, 2.2), "b", title="2022 · Spring Boot 3", sub="Java 17, jakarta.*, images natives"),
    ent("t25", "node", (0, 2.5), (18, 2.2), "b", title="2025 · Spring Boot 4", sub="sur Spring Framework 7"),
    ent("t26", "node", (0, 7.5), (18, 2.2), "g", title="2026 · Spring Boot 4.2", sub="novembre 2026"),
]

steps = [{
    "id": "j2ee", "label": "J2EE", "title": "J2EE et les EJB 2 : beaucoup de code autour du métier",
    "body": ["Le code métier tient dans une classe ; la plateforme en exige bien plus autour."],
    "hud": [{"label": "fichiers à créer", "value": "1"}],
    "show": ["as", "ejb", "client"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le **code métier** de l'équipe : une classe `ContactBean`, qui crée et cherche des contacts.",
              set=[{"id": "ejb", "label": "métier"}]),
        wait(700),
        scene(say="EJB 2 exige aussi deux **interfaces** : une pour créer le bean (home), une pour l'appeler (remote).",
              show=["ifaces"], hud=[hud("fichiers à créer", "3", "r")]),
        wait(700),
        scene(say="Et un **descripteur XML** qui déclare le bean, ses transactions, sa sécurité.",
              show=["dd"], hud=[hud("fichiers à créer", "4", "r")]),
        wait(700),
        scene(say="Pour appeler le bean, le code fait une **recherche JNDI** dans le serveur, puis passe par l'interface.",
              show=["jndi"], link=[L("client", "jndi"), L("jndi", "ifaces"), L("ifaces", "ejb")]),
        send(["client", "jndi", "ifaces", "ejb"], tone="b", label="appel"),
        scene(say="Tester `ContactBean` seul ? Il lui faut le serveur d'applications. Chaque essai passe par un déploiement.",
              set=[{"id": "ejb", "label": "à déployer pour tester"}]),
        wait(2200),
    ],
}, {
    "id": "spring1", "label": "Spring 1.0", "title": "Spring 1.0 : des objets Java ordinaires et un conteneur léger",
    "body": ["Des POJO, un fichier XML qui dit qui reçoit qui, et un conteneur qui assemble le tout."],
    "hud": [{"label": "serveur EJB", "value": "requis"}],
    "show": ["tomcat", "ctx", "svc", "dao", "xml"],
    "links": [],
    "script": [
        wait(700),
        scene(say="Le code métier redevient des **POJO** : des classes Java ordinaires, sans interface imposée.",
              hud=[hud("serveur EJB", "inutile", "g")]),
        wait(700),
        scene(say="Un fichier XML décrit les objets à créer et lequel reçoit lequel.",
              link=[L("xml", "ctx")]),
        send(["xml", "ctx"], tone="y", label="lu au démarrage"),
        scene(say="Le **conteneur Spring** crée `ContactDao`, puis le passe à `ContactService` : c'est l'**injection de dépendances**.",
              link=[L("svc", "dao")]),
        send(["svc", "dao"], tone="v", label="injecté"),
        scene(say="Les **transactions** se déclarent aussi, sans EJB. Le tout tourne dans un simple Tomcat, et `ContactService` se teste avec un `new`.",
              show=["tx"]),
        wait(2200),
    ],
}, {
    "id": "annotations", "label": "Annotations", "title": "Java EE et Spring passent aux annotations",
    "body": ["Le standard reprend la légèreté de Spring ; Spring, de son côté, s'éloigne du XML."],
    "hud": [{"label": "configuration", "value": "XML"}],
    "show": ["ee", "sp"],
    "links": [],
    "script": [
        wait(700),
        scene(say="**Java EE 5** (2006) passe aux **annotations** : avec EJB 3, plus d'interface home, le descripteur devient facultatif, la persistance devient **JPA**.",
              show=["ee5"], hud=[hud("configuration", "annotations", "b")]),
        wait(700),
        scene(say="**Spring 2.5** (2007) lit lui aussi des annotations : `@Component` pour déclarer, `@Autowired` pour injecter.",
              show=["sp25"]),
        wait(700),
        scene(say="Fin 2009, **Java EE 6** standardise l'injection avec **CDI**, et **Spring 3.0** peut aussi se configurer par des classes Java (`@Configuration`).",
              show=["ee6", "sp30"]),
        wait(700),
        scene(say="Les deux mondes se ressemblent désormais. Une application Spring reste pourtant à **assembler** : bibliothèques, versions, serveur, réglages.",
              show=["xmlless"], link=[L("ee6", "xmlless"), L("sp30", "xmlless")]),
        wait(2400),
    ],
}, {
    "id": "boot", "label": "Spring Boot", "title": "Spring Boot (2014) : l'assemblage tout fait",
    "body": ["Des dépendances groupées, des réglages par défaut, un serveur dans le jar."],
    "hud": [{"label": "à assembler", "value": "tout"}],
    "show": ["ask", "jar", "code"],
    "links": [],
    "script": [
        wait(700),
        scene(say="En 2012, une demande dans le suivi de Spring : démarrer une application web depuis un simple `main()`, sans serveur à installer.",
              set=[{"id": "ask", "label": "un main()"}]),
        wait(800),
        scene(say="Les **starters** : une dépendance, et Spring Boot amène un groupe de bibliothèques aux versions compatibles.",
              show=["starters"], link=[L("starters", "code")], hud=[hud("à assembler", "moins", "b")]),
        wait(700),
        scene(say="L'**auto-configuration** regarde ce qui est présent et règle le reste par défaut : une base H2 sur le chemin des classes, une source de données est créée.",
              show=["auto"], link=[L("auto", "code")]),
        wait(700),
        scene(say="Le **serveur web est embarqué** : `java -jar app.jar` démarre l'application, Tomcat compris.",
              show=["embedded"], hud=[hud("à assembler", "ton code", "g")]),
        wait(2400),
    ],
}, {
    "id": "today", "label": "Aujourd'hui", "title": "Depuis : le réactif, Jakarta EE, les images natives",
    "body": ["Spring et Spring Boot suivent Java et Jakarta EE, et s'ouvrent à la compilation native."],
    "hud": [{"label": "version", "value": "—"}],
    "show": ["t17"],
    "links": [],
    "script": [
        wait(700),
        scene(say="**Spring Framework 5** (2017) ajoute **WebFlux**, un web réactif et non bloquant, à côté du Spring MVC classique.",
              hud=[hud("version", "Boot 2", "b")]),
        wait(800),
        scene(say="**Spring Boot 3** (2022) exige Java 17, passe de `javax.*` à `jakarta.*`, et sait produire une **image native** avec GraalVM.",
              show=["t22"], link=[L("t17", "t22")], hud=[hud("version", "Boot 3", "b")]),
        wait(800),
        scene(say="**Spring Boot 4** (novembre 2025) repose sur Spring Framework 7.",
              show=["t25"], link=[L("t22", "t25")], hud=[hud("version", "Boot 4", "b")]),
        wait(700),
        scene(say="**Spring Boot 4.2** sort en novembre 2026.",
              show=["t26"], link=[L("t25", "t26")], hud=[hud("version", "Boot 4.2", "g")]),
        wait(2400),
    ],
}]

lesson = {"format": "bl-scenes/0.3", "id": "spring-history", "title": "D'où vient Spring", "lang": "fr", "kit": "plan",
          "legend": [{"tone": "g", "label": "code métier"}, {"tone": "r", "label": "imposé par EJB"},
                     {"tone": "y", "label": "configuration"}, {"tone": "b", "label": "fourni"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "history.scene.json", "spring-history"))
