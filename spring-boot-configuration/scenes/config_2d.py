"""Scènes 2D du bit « Régler une application Spring Boot » (courses-java/spring-boot-configuration), kit plan.

Fil : la propriété contacts.greeting (Bonjour) d'une petite application de contacts.
- « file » : persistence.xml (JPA seul) contre application.properties : des clés, lues au démarrage ;
- « profiles » : application-dev.properties s'ajoute quand le profil dev est actif, et gagne ;
- « order » : la même clé dans quatre sources ; la plus haute gagne (fichier < profil < variable d'environnement < ligne de commande).
Valeurs relevées sur Spring Boot 4.2.0, JDK 25, le 2026-12-03 :
  défaut Bonjour ; --spring.profiles.active=dev → Bonjour (dev) ; CONTACTS_GREETING=Salut (+ dev) → Salut ;
  CONTACTS_GREETING=Salut --contacts.greeting=Hello → Hello ; .properties et .yaml au même endroit → .properties gagne.

Dessin : fichier de réglages = jaune (y) ; Spring Boot = vert (g) ; source extérieure au jar = bleu (b) ; ignoré = neutre (n).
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
    # ---- file
    ent("px", "node", (-9, -3), (9, 2.6), "n", title="persistence.xml (JPA seul)", sub="<property name=… value=…/>"),
    ent("ap", "node", (-9, 3), (9, 2.6), "y", title="application.properties", sub="clé=valeur"),
    ent("env", "node", (5, 3), (10, 3.2), "g", title="Environment de Spring", sub="toutes les propriétés"),
    ent("ds", "node", (13, -2), (6, 2.2), "g", title="DataSource", sub="spring.datasource.*"),
    ent("web", "node", (13, 2.5), (6, 2.2), "g", title="Tomcat", sub="server.port"),
    ent("mine", "node", (13, 7), (6, 2.2), "y", title="votre bean", sub="contacts.*"),
    # ---- profiles
    ent("base", "node", (-9, -3), (9.5, 2.6), "y", title="application.properties", sub="greeting=Bonjour"),
    ent("dev", "node", (-9, 3), (9.5, 2.6), "y", title="application-dev.properties", sub="greeting=Bonjour (dev)"),
    ent("run", "node", (3, 0), (8, 3), "g", title="démarrage", sub="profil actif : aucun"),
    ent("out", "node", (12, 0), (6.5, 2.4), "g", title="greeting", sub="Bonjour"),
    # ---- order
    ent("o1", "node", (-7, 6), (10, 2.2), "y", title="application.properties (jar)", sub="Bonjour"),
    ent("o2", "node", (-7, 2.5), (10, 2.2), "y", title="application-dev.properties", sub="Bonjour (dev)"),
    ent("o3", "node", (-7, -1), (10, 2.2), "b", title="variable d'environnement", sub="CONTACTS_GREETING=Salut"),
    ent("o4", "node", (-7, -4.5), (10, 2.2), "b", title="ligne de commande", sub="--contacts.greeting=Hello"),
    ent("res", "node", (7, 1), (8, 3), "g", title="contacts.greeting", sub="—"),
]

steps = [
    {
        "id": "file", "label": "Le fichier", "title": "Des clés dans un fichier, lues au démarrage",
        "body": ["Avec JPA seul, persistence.xml réglait la base ; ici, une ligne clé=valeur par réglage."],
        "hud": [{"label": "fichier lu", "value": "—"}],
        "show": ["px", "ap", "env"],
        "script": [
            wait(700),
            scene(say="Avec JPA seul, `persistence.xml` portait l'url, l'utilisateur, le dialecte : un fichier **par sujet**, en XML.",
                  set=[{"id": "px", "dim": True}]),
            wait(700),
            scene(say="Spring Boot lit un fichier de réglages commun, `application.properties`, et range chaque clé dans son **Environment**.",
                  link=[L("ap", "env")], hud=[hud("fichier lu", "au démarrage", "g")]),
            send(["ap", "env"], tone="y", label="clé=valeur"),
            scene(say="Les auto-configurations y lisent leurs clés : `spring.datasource.*` pour la base, `server.port` pour Tomcat.",
                  show=["ds", "web"], link=[L("env", "ds"), L("env", "web")], ms=400),
            send(["env", "ds"], tone="g", label="spring.datasource.url"),
            send(["env", "web"], tone="g", label="server.port"),
            scene(say="Vos propres clés aussi, avec le préfixe de votre choix : `contacts.greeting`.",
                  show=["mine"], link=[L("env", "mine")], ms=400),
            send(["env", "mine"], tone="y", label="contacts.greeting"),
            wait(2400),
        ],
    },
    {
        "id": "profiles", "label": "Profils", "title": "Un profil ajoute son fichier, qui passe devant",
        "body": ["application-dev.properties n'est lu que si le profil dev est actif."],
        "hud": [{"label": "profil", "value": "—"}],
        "show": ["base", "dev", "run", "out"],
        "links": [L("base", "run"), L("run", "out")],
        "script": [
            wait(700),
            scene(say="Sans profil actif, seul `application.properties` compte : **Bonjour**.",
                  set=[{"id": "dev", "dim": True}], hud=[hud("profil", "default", "n")]),
            send(["base", "run", "out"], tone="y", label="Bonjour"),
            wait(900),
            scene(say="`--spring.profiles.active=dev` : Spring Boot lit aussi `application-dev.properties`.",
                  set=[{"id": "dev", "dim": False}, {"id": "run", "sub": "profil actif : dev"}],
                  link=[L("dev", "run")], hud=[hud("profil", "dev", "g")]),
            send(["dev", "run", "out"], tone="y", label="Bonjour (dev)"),
            scene(say="La clé existe dans les deux fichiers : celle du **profil** gagne.",
                  set=[{"id": "out", "sub": "Bonjour (dev)"}]),
            wait(2400),
        ],
    },
    {
        "id": "order", "label": "Qui gagne", "title": "La même clé dans quatre sources : la plus haute gagne",
        "body": ["Fichier dans le jar, profil, variable d'environnement, ligne de commande."],
        "hud": [{"label": "gagnant", "value": "—"}],
        "show": ["o1", "res"],
        "links": [L("o1", "res")],
        "script": [
            wait(700),
            send(["o1", "res"], tone="y", label="Bonjour"),
            scene(say="Seul le fichier du jar : **Bonjour**.", set=[{"id": "res", "sub": "Bonjour"}],
                  hud=[hud("gagnant", "fichier", "y")]),
            wait(700),
            scene(say="Le profil dev actif : son fichier passe devant, **Bonjour (dev)**.", show=["o2"],
                  link=[L("o2", "res")], set=[{"id": "o1", "dim": True}], ms=400),
            send(["o2", "res"], tone="y", label="Bonjour (dev)"),
            scene(set=[{"id": "res", "sub": "Bonjour (dev)"}], hud=[hud("gagnant", "profil", "y")]),
            wait(700),
            scene(say="Une **variable d'environnement** `CONTACTS_GREETING` passe devant les fichiers, profil compris : **Salut**.",
                  show=["o3"], link=[L("o3", "res")], set=[{"id": "o2", "dim": True}], ms=400),
            send(["o3", "res"], tone="b", label="Salut"),
            scene(set=[{"id": "res", "sub": "Salut"}], hud=[hud("gagnant", "variable", "b")]),
            wait(700),
            scene(say="Un **argument** `--contacts.greeting=Hello` passe devant tout le reste : **Hello**.",
                  show=["o4"], link=[L("o4", "res")], set=[{"id": "o3", "dim": True}], ms=400),
            send(["o4", "res"], tone="b", label="Hello"),
            scene(set=[{"id": "res", "sub": "Hello"}], hud=[hud("gagnant", "argument", "b")]),
            wait(2400),
        ],
    },
]

lesson = {"format": "bl-scenes/0.3", "id": "spring-boot-configuration-2d", "title": "Régler une application Spring Boot",
          "lang": "fr", "kit": "plan",
          "legend": [{"tone": "y", "label": "fichier de réglages"}, {"tone": "g", "label": "Spring Boot"},
                     {"tone": "b", "label": "source hors du jar"}, {"tone": "n", "label": "ignoré"}],
          "entities": ents, "steps": steps}
flat_hosts(lesson)
write(lesson, *outputs(HERE, "config-2d.scene.json", "spring-boot-configuration-2d"))
