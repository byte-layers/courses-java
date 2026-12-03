"""Scènes du bit « Les migrations avec Flyway » (courses-java/flyway-migrations), kit plan.

Choix du kit : chaque étape se lit comme un schéma à plat (un nom de fichier découpé, un dossier de migrations
face à la table d'historique, des lignes de table) avec un terminal à côté : plan 2D, plus haut que large.

L'exemple : une bibliothèque, une table `books`, puis un ISBN (V2), puis une table `loans` (V3) ;
la colonne `published_year`, ajoutée d'abord dans V2 par erreur, puis par V4 (rien que SQLite ne sache faire).
Dessin de chaque sorte :
- une migration = un fichier `file` jaune `y` ; appliquée = vert `g` ; modifiée après coup = rose `r` ;
- la table d'historique = un `store` bleu `b` ; ses lignes (étape table) = des `node` neutres ;
- le dossier de migrations = une `zone` en pointillés ; le terminal montre la vraie sortie.
Lecture : le dossier à gauche ; à droite, flyway au-dessus de la table d'historique (presque carré, lisible à 390 px comme sur grand écran).

Sorties vérifiées le 2026-12-03, rejouées le 2026-12-04 (exemple V2/V4 changé) avec flyway/flyway:13.13.0-alpine sur SQLite 3.50 (docker), colonnes réduites
pour tenir dans le terminal : info (Pending, Success), migrate, validate (checksum mismatch), migration
répétable rejouée (Superseded). Checksums réels de flyway_schema_history.
"""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "tools" / "scenes"))
from paths import outputs
from scene_kit import L, scene, send, wait, write, hud


def ent(id, kind, at, size=None, tone=None, parent=None, **kw):
    d = {"id": id, "kind": kind, "at": list(at)}
    if tone: d["tone"] = tone
    if size: d["size"] = list(size)
    if parent: d["in"] = parent
    d.update({k: v for k, v in kw.items() if v is not None})
    return d


def typ(t): return {"do": "type", "text": t}
def out(t, as_=None):
    d = {"do": "output", "text": t}
    if as_: d["as"] = as_
    return d


TERM = {"kind": "terminal", "title": "terminal", "prompt": "vous@poste", "cwd": "~/library"}
FILE = (8.0, 1.6)

ents = [
    # étape naming : le nom découpé
    ent("nv", "node", (-7.5, 0), (2.4, 2.4), "v", title="V", sub="versionnée"),
    ent("n2", "node", (-4.0, 0), (2.4, 2.4), "y", title="2", sub="la version"),
    ent("nu", "node", (-0.5, 0), (2.4, 2.4), "n", title="__", sub="deux _"),
    ent("nd", "node", (4.0, 0), (4.4, 2.4), "n", title="add_isbn", sub="description"),
    ent("ns", "node", (8.5, 0), (2.4, 2.4), "n", title=".sql", sub="du SQL"),
    ent("norder", "node", (0.5, 4.2), (18.4, 2.0), "n", title="ordre : 1 < 2 < 2.5 < 10",
        sub="comparé comme des nombres, pas comme du texte"),
    # étapes history / checksum / repeatable : le dossier et la base
    ent("dir", "zone", (-5.2, 0), (9.6, 13.0), label="dossier des migrations"),
    ent("v1", "file", (0, -4.0), FILE, "y", parent="dir", title="V1__create_books.sql"),
    ent("v2", "file", (0, -1.6), FILE, "y", parent="dir", title="V2__add_isbn.sql"),
    ent("v3", "file", (0, 0.8), FILE, "y", parent="dir", title="V3__create_loans.sql"),
    ent("v4", "file", (0, 3.2), FILE, "y", parent="dir", title="V4__add_published_year.sql"),
    ent("rv", "file", (0, 5.6), FILE, "y", parent="dir", title="R__books_view.sql"),
    ent("fw", "program", (5.0, -3.0), (3.2, 2.0), "i", title="flyway"),
    ent("hist", "store", (5.0, 2.4), (8.0, 3.0), "b", title="flyway_schema_history", sub="vide"),
    # étape table : les lignes
    ent("hdr", "node", (0, -4.2), (20.0, 1.6), "i", title="version · script · checksum"),
    ent("r1", "node", (0, -2.2), (20.0, 1.6), "g", title="1 · V1__create_books.sql · 2029607394"),
    ent("r2", "node", (0, -0.2), (20.0, 1.6), "g", title="2 · V2__add_isbn.sql · -1661851900"),
    ent("r3", "node", (0, 1.8), (20.0, 1.6), "g", title="3 · V3__create_loans.sql · -824705043"),
]

steps = [
    {
        "id": "naming", "label": "le nom", "title": "Le nom du fichier porte la version",
        "body": ["Flyway lit la version et la description dans le nom du fichier."],
        "show": ["nv", "n2", "nu", "nd", "ns"],
        "script": [
            wait(600),
            scene(say="**V** : une migration **versionnée**, appliquée une seule fois.", set=[{"id": "nv", "label": "préfixe"}]),
            scene(say="**2** : sa **version**. Chiffres, avec un point ou un `_` pour 2.5 ou 2_5.", set=[{"id": "n2", "label": "version"}]),
            scene(say="**Deux** tirets bas séparent la version de la description.", set=[{"id": "nu", "label": "séparateur"}]),
            scene(say="La description devient « add isbn » dans l'historique : les `_` deviennent des espaces.", set=[{"id": "nd", "label": "« add isbn »"}]),
            scene(show=["norder"], say="Les versions se comparent **comme des nombres** : 10 vient après 2."),
            wait(2200),
        ],
    },
    {
        "id": "history", "label": "migrate", "title": "migrate applique ce qui manque, dans l'ordre",
        "body": ["info montre l'état, migrate applique les migrations en attente et les note."],
        "hud": [{"label": "version schéma", "value": "vide"}],
        "show": ["dir", "fw", "v1", "v2", "hist"],
        "links": [L("fw", "hist")],
        "widgets": [TERM],
        "script": [
            wait(500),
            typ("flyway info"),
            out("| 1 | create books | Pending |"),
            out("| 2 | add isbn     | Pending |"),
            scene(say="`info` compare le dossier à l'historique : **deux migrations en attente**.",
                  set=[{"id": "v1", "label": "Pending"}, {"id": "v2", "label": "Pending"}]),
            typ("flyway migrate"),
            out('Creating Schema History table "main"."flyway_schema_history"'),
            out('Migrating schema "main" to version "1 - create books"'),
            out('Migrating schema "main" to version "2 - add isbn"'),
            send(["fw", "hist"], tone="g", label="V1, V2"),
            scene(say="`migrate` crée la table d'historique, applique **V1 puis V2** et note chacune.",
                  set=[{"id": "v1", "tone": "g", "label": None}, {"id": "v2", "tone": "g", "label": None},
                       {"id": "hist", "sub": "2 lignes"}],
                  hud=[hud("version schéma", "2", "g")]),
            scene(show=["v3"], say="Un collègue ajoute **V3** dans le dossier."),
            typ("flyway migrate"),
            out('Current version of schema "main": 2'),
            out('Migrating schema "main" to version "3 - create loans"'),
            send(["fw", "hist"], tone="g", label="V3"),
            scene(say="Au lancement suivant, Flyway n'applique **que V3** : V1 et V2 sont déjà notées.",
                  set=[{"id": "v3", "tone": "g"}, {"id": "hist", "sub": "3 lignes"}],
                  hud=[hud("version schéma", "3", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "table", "label": "l'historique", "title": "La table flyway_schema_history garde la trace",
        "body": ["Une ligne par migration appliquée, avec l'empreinte de son fichier."],
        "show": ["hdr"],
        "script": [
            wait(500),
            scene(show=["r1"], say="Une **ligne par migration** appliquée : sa version, son fichier…"),
            scene(show=["r2", "r3"], say="… dans l'ordre où elles ont été appliquées."),
            scene(say="La colonne **checksum** : un nombre calculé sur le **contenu** du fichier.",
                  set=[{"id": "hdr", "label": "checksum"}]),
            scene(say="Une autre colonne, **success**, vaut 1 : la migration est passée en entier.", set=[{"id": "r3", "label": "success = 1"}]),
            wait(2400),
        ],
    },
    {
        "id": "checksum", "label": "fichier modifié", "title": "Une migration appliquée ne se modifie pas",
        "body": ["Flyway recalcule l'empreinte de chaque fichier et la compare à l'historique."],
        "hud": [{"label": "version schéma", "value": "3", "tone": "g"}],
        "show": ["dir", "fw", {"id": "v1", "tone": "g"}, {"id": "v2", "tone": "g"}, {"id": "v3", "tone": "g"},
                 {"id": "hist", "sub": "3 lignes"}],
        "links": [L("fw", "hist")],
        "widgets": [TERM],
        "script": [
            wait(500),
            scene(say="Quelqu'un **modifie V2**, déjà appliquée : il y ajoute une colonne `published_year`.",
                  set=[{"id": "v2", "tone": "r", "label": "modifiée"}]),
            typ("flyway validate"),
            out("ERROR: Validate failed: Migrations have failed validation", "error"),
            out("Migration checksum mismatch for migration version 2", "error"),
            out("-> Applied to database : -1661851900"),
            out("-> Resolved locally    : -1322617532"),
            scene(say="Les deux empreintes diffèrent : Flyway **refuse**, `validate` comme `migrate`.",
                  set=[{"id": "hist", "label": "refusé : checksum"}],
                  hud=[hud("version schéma", "3, bloquée", "r")]),
            scene(say="Le remède : **remettre V2** tel qu'il était…",
                  set=[{"id": "v2", "tone": "g", "label": None}, {"id": "hist", "label": None}],
                  hud=[hud("version schéma", "3", "g")]),
            scene(show=["v4"], say="… et écrire la nouvelle colonne dans une **nouvelle** migration, V4."),
            typ("flyway migrate"),
            out('Migrating schema "main" to version "4 - add published year"'),
            send(["fw", "hist"], tone="g", label="V4"),
            scene(say="V4 passe partout, sur chaque base, comme les autres.",
                  set=[{"id": "v4", "tone": "g"}, {"id": "hist", "sub": "4 lignes"}],
                  hud=[hud("version schéma", "4", "g")]),
            wait(2400),
        ],
    },
    {
        "id": "repeatable", "label": "R__", "title": "Les migrations répétables",
        "body": ["Une migration R__ n'a pas de version : elle est rejouée quand son contenu change."],
        "hud": [{"label": "version schéma", "value": "4", "tone": "g"}],
        "show": ["dir", "fw", {"id": "v1", "tone": "g"}, {"id": "v2", "tone": "g"}, {"id": "v3", "tone": "g"},
                 {"id": "v4", "tone": "g"}, {"id": "hist", "sub": "4 lignes"}],
        "links": [L("fw", "hist")],
        "widgets": [TERM],
        "script": [
            wait(500),
            scene(show=["rv"], say="**R__books_view.sql** recrée une vue : pas de version, seulement une description."),
            typ("flyway migrate"),
            out('Migrating schema "main" with repeatable migration "books view"'),
            send(["fw", "hist"], tone="g", label="R"),
            scene(say="Elle passe **après** les migrations versionnées, et Flyway note son empreinte.",
                  set=[{"id": "rv", "tone": "g"}]),
            scene(say="On **modifie** la vue : la répétable, elle, peut changer.",
                  set=[{"id": "rv", "tone": "y", "label": "modifiée"}]),
            typ("flyway migrate"),
            out('Migrating schema "main" with repeatable migration "books view"'),
            send(["fw", "hist"], tone="g", label="R, rejouée"),
            scene(say="Empreinte différente : Flyway la **rejoue**. L'ancienne ligne passe en *Superseded*.",
                  set=[{"id": "rv", "tone": "g", "label": "rejouée"}]),
            wait(2400),
        ],
    },
]

lesson = {"format": "bl-scenes/0.3", "id": "flyway-migrations", "title": "Les migrations avec Flyway", "lang": "fr",
          "kit": "plan",
          "legend": [{"tone": "y", "label": "migration"}, {"tone": "b", "label": "historique"},
                     {"tone": "g", "label": "appliquée"}, {"tone": "r", "label": "modifiée"}],
          "entities": ents, "steps": steps}
write(lesson, *outputs(HERE, "flyway.scene.json", "flyway-migrations"))
