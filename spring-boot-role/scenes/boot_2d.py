"""Scènes 2D du bit « Ce que Spring Boot ajoute à Spring » (courses-java/spring-boot-role), kit plan.

- « before » : Spring seul, tout reste à faire : versions des dépendances, beans d'infrastructure, serveur à installer ;
- « starters » : spring-boot-starter-webmvc tire Tomcat embarqué et Jackson, versions fixées par le parent ;
- « autoconfig » : au démarrage, chaque auto-configuration teste ses conditions ; H2 présent et pas d'url = base en mémoire ;
  H2 retiré = échec « Failed to configure a DataSource » ;
- « jar » : un seul jar exécutable, Tomcat dedans, java -jar.
Sorties relevées sur Spring Boot 4.2.0, JDK 25, le 2026-12-03 (rapport --debug, dependency:tree, unzip -l du jar).

Dessin : votre projet = jaune (y) ; Spring Boot = vert (g) ; bibliothèque tirée = bleu (b) ; à faire à la main = neutre (n) ; erreur = rouge (r).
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
    # ---- before
    ent("sp", "layer", (0, 0), (26, 13), "n", title="Spring seul : à vous de tout fournir"),
    ent("app0", "node", (0, -4.2), (9, 2.2), "y", parent="sp", title="votre application", sub="contrôleurs, services"),
    ent("deps", "node", (-8, 1.2), (7, 2.4), "n", parent="sp", title="dépendances", sub="chaque version, compatible"),
    ent("infra", "node", (0, 1.2), (7, 2.4), "n", parent="sp", title="beans d'infrastructure", sub="DataSource, EntityManagerFactory…"),
    ent("srv", "node", (8, 1.2), (7, 2.4), "n", parent="sp", title="serveur", sub="Tomcat installé, .war déployé"),
    # ---- starters
    ent("pom", "node", (-9, 0), (8, 3.2), "y", title="pom.xml", sub="spring-boot-starter-webmvc"),
    ent("par", "node", (-9, -5), (8, 2.2), "g", title="parent 4.2.0", sub="fixe les versions"),
    ent("st", "node", (1, 0), (8, 2.4), "g", title="starter-webmvc", sub="un besoin : le web"),
    ent("tom", "node", (10, -4), (7, 2.2), "b", title="tomcat-embed-core", sub="11.0.27"),
    ent("jack", "node", (10, 0), (7, 2.2), "b", title="jackson-databind", sub="3.1.8"),
    ent("mvc", "node", (10, 4), (7, 2.2), "b", title="spring-webmvc", sub="Spring MVC"),
    # ---- autoconfig
    ent("cp", "layer", (-8, 0), (11, 12), "y", title="classpath et réglages"),
    ent("h2", "node", (0, -3), (8, 2.2), "b", parent="cp", title="h2-2.5.252.jar", sub="pilote H2 présent"),
    ent("nourl", "node", (0, 1.5), (8, 2.2), "n", parent="cp", title="spring.datasource.url", sub="absente"),
    ent("ac", "node", (4, -1), (8, 3.2), "g", title="DataSourceAutoConfiguration", sub="@ConditionalOnClass…"),
    ent("ds", "node", (12, -1), (6.5, 2.4), "g", title="bean dataSource", sub="jdbc:h2:mem:…"),
    ent("fail", "node", (12, 4), (7.5, 2.6), "r", title="APPLICATION FAILED", sub="Failed to configure a DataSource"),
    # ---- jar
    ent("jar", "layer", (-3, 0), (16, 12), "y", title="contacts-0.0.1-SNAPSHOT.jar"),
    ent("cls", "node", (-3.5, -3), (7, 2.2), "y", parent="jar", title="BOOT-INF/classes", sub="votre code"),
    ent("lib", "node", (3.5, -3), (7, 2.2), "b", parent="jar", title="BOOT-INF/lib", sub="68 jars"),
    ent("tc", "node", (3.5, 2), (7, 2.2), "b", parent="jar", title="tomcat-embed-core", sub="le serveur, dedans"),
    ent("mf", "node", (-3.5, 2), (7, 2.2), "g", parent="jar", title="MANIFEST.MF", sub="Start-Class"),
    ent("cmd", "node", (10, 0), (7.5, 2.4), "n", title="java -jar", sub="rien d'autre à installer"),
    ent("http", "node", (10, 5), (7.5, 2.2), "g", title="Tomcat started", sub="port 8080"),
]

steps = [
    {
        "id": "before", "label": "Spring seul", "title": "Avec Spring seul, trois choses restent à faire",
        "body": ["Le conteneur câble vos beans ; le reste de l'application, c'est encore vous."],
        "hud": [{"label": "à la main", "value": "—"}],
        "show": ["sp", "app0"],
        "script": [
            wait(700),
            scene(say="Choisir chaque **dépendance** et une version compatible avec les autres.", show=["deps"],
                  link=[L("app0", "deps")], ms=400, hud=[hud("à la main", "1", "n")]),
            wait(700),
            scene(say="Déclarer les **beans d'infrastructure** : la `DataSource`, l'`EntityManagerFactory`, les transactions.",
                  show=["infra"], link=[L("app0", "infra")], ms=400, hud=[hud("à la main", "2", "n")]),
            wait(700),
            scene(say="Installer un **serveur** Tomcat et y déployer l'application, en fichier `.war`.",
                  show=["srv"], link=[L("app0", "srv")], ms=400, hud=[hud("à la main", "3", "n")]),
            wait(2400),
        ],
    },
    {
        "id": "starters", "label": "Starters", "title": "Un starter : une dépendance pour un besoin",
        "body": ["Vous déclarez le besoin, le starter tire les bibliothèques ; le parent fixe leurs versions."],
        "hud": [{"label": "versions écrites", "value": "—"}],
        "show": ["pom", "par"],
        "links": [L("par", "pom", dashed=True)],
        "script": [
            wait(700),
            scene(say="Le `pom.xml` déclare **un** starter, sans version : le **parent** `spring-boot-starter-parent` la donne.",
                  show=["st"], link=[L("pom", "st")], ms=400, hud=[hud("versions écrites", "0", "g")]),
            send(["pom", "st"], tone="y", label="dépendance"),
            scene(say="Le starter tire **Tomcat embarqué**, **Jackson** pour le JSON et **Spring MVC**.",
                  show=["tom", "jack", "mvc"], link=[L("st", "tom"), L("st", "jack"), L("st", "mvc")], ms=400),
            send(["st", "tom"], tone="b", label="tire"),
            send(["st", "jack"], tone="b", label="tire"),
            send(["st", "mvc"], tone="b", label="tire"),
            wait(2400),
        ],
    },
    {
        "id": "autoconfig", "label": "Auto-configuration", "title": "Une auto-configuration crée un bean si ses conditions passent",
        "body": ["H2 présent, aucune url : Spring Boot crée une base en mémoire."],
        "hud": [{"label": "DataSource", "value": "—"}],
        "show": ["cp", "h2", "nourl", "ac"],
        "script": [
            wait(700),
            scene(say="Au démarrage, `DataSourceAutoConfiguration` teste ses **conditions** : les classes JDBC sont là, aucune `DataSource` déclarée.",
                  link=[L("h2", "ac"), L("nourl", "ac", dashed=True)]),
            send(["h2", "ac"], tone="b", label="pilote trouvé"),
            scene(say="Le pilote **H2** est sur le classpath et aucune url n'est réglée : elle crée une base **en mémoire**.",
                  show=["ds"], link=[L("ac", "ds")], ms=400, hud=[hud("DataSource", "jdbc:h2:mem:…", "g")]),
            send(["ac", "ds"], tone="g", label="crée"),
            wait(1200),
            scene(say="On retire H2 du `pom.xml` : plus de pilote, et toujours aucune url : l'application **refuse de démarrer**.",
                  hide=["ds", "h2"], show=["fail"], link=[L("ac", "fail")], ms=400, hud=[hud("DataSource", "aucune", "r")]),
            send(["ac", "fail"], tone="r", label="pas d'url"),
            wait(2400),
        ],
    },
    {
        "id": "jar", "label": "Jar exécutable", "title": "Un jar qui contient tout, serveur compris",
        "body": ["`./mvnw package` produit un jar ; `java -jar` le lance, Tomcat démarre dedans."],
        "hud": [{"label": "à installer", "value": "—"}],
        "show": ["jar", "cls", "lib", "tc", "mf"],
        "links": [L("lib", "tc", dashed=True)],
        "script": [
            wait(700),
            scene(say="Le jar range **votre code** et les **68 bibliothèques** dont il dépend, Tomcat compris.",
                  hud=[hud("à installer", "aucun", "g")]),
            wait(900),
            scene(say="`java -jar` lit le **manifeste**, qui donne la classe à lancer : votre `ContactsApplication`.",
                  show=["cmd"], link=[L("cmd", "mf")], ms=400),
            send(["cmd", "mf"], tone="n", label="java -jar"),
            scene(say="Spring démarre, puis **Tomcat embarqué** écoute sur le port 8080.",
                  show=["http"], link=[L("tc", "http")], ms=400),
            send(["tc", "http"], tone="g", label="démarre"),
            wait(2400),
        ],
    },
]

lesson = {"format": "bl-scenes/0.3", "id": "spring-boot-role-2d", "title": "Ce que Spring Boot ajoute",
          "lang": "fr", "kit": "plan",
          "legend": [{"tone": "y", "label": "votre projet"}, {"tone": "g", "label": "Spring Boot"},
                     {"tone": "b", "label": "bibliothèque"}, {"tone": "n", "label": "à faire à la main"},
                     {"tone": "r", "label": "erreur"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "boot-2d.scene.json", "spring-boot-role-2d"))
