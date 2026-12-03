"""Petits outils pour écrire une leçon bl-scenes en Python (skill byte-layers-scenes).

    import sys; sys.path.insert(0, "<chemin du skill>/scripts")
    from scene_kit import G, L, at, scene, send, wait, write

    lesson = {"format": "bl-scenes/0.3", "id": "demo", "title": "Démo", "lang": "fr", "kit": "feuillete",
              "entities": [...], "steps": [...]}
    write(lesson, "lessons/demo/lesson.json", "…/assets/demo.scene.json")
"""
import json
import os


def G(sx, sy):
    """Position par coordonnées d'écran : sx vers la droite, sy vers le bas.

    Une rangée horizontale = même sy. Une unité de sy vaut moitié moins de pixels qu'une unité de sx :
    écarter les rangées de 8 à 10 en sy, les blocs voisins de 3,5 à 4,5 en sx.
    """
    return [round((sy + sx) / 2, 3), round((sy - sx) / 2, 3)]


def at(id, sx, sy, **changes):
    """Élément de show (ou de set) qui place une entité du catalogue en G(sx, sy), avec des changements."""
    e = {"id": id, "at": G(sx, sy)}
    e.update(changes)
    return e


def L(a, b, **kw):
    """Lien de a vers b (label, dashed, weight : part du trafic spread)."""
    d = {"from": a, "to": b}
    d.update(kw)
    return d


def scene(say=None, ms=None, **kw):
    """Action scene : show, hide, set, link, unlink, hud ; say en fait un temps du pas à pas."""
    d = {"do": "scene"}
    d.update(kw)
    if say:
        d["say"] = say
    if ms:
        d["ms"] = ms
    return d


def send(path, label=None, reply=None, kind=None, explain=None, tone=None):
    """Un paquet sur le trajet ; explain : une phrase par saut, plus une pour la réponse ; tone : sa couleur."""
    d = {"do": "send", "path": path}
    for k, v in (("label", label), ("reply", reply), ("kind", kind), ("explain", explain), ("tone", tone)):
        if v is not None:
            d[k] = v
    return d


def wait(ms):
    return {"do": "wait", "ms": ms}


def hud(label, value, tone="keep"):
    """Encart pour scene(hud=[…]) : value None le retire ; tone None retire la couleur, omis la garde."""
    d = {"label": label, "value": value}
    if tone != "keep":
        d["tone"] = tone
    return d


def traffic(path, gap=380, fallback=None, only=None, **kw):
    """Trafic continu (flux spread) : le dernier saut suit les liens pleins vers des cibles non estompées."""
    d = {"path": path, "spread": only or True, "gap": gap}
    if fallback:
        d["fallback"] = fallback
    d.update(kw)
    return d


def flat_hosts(lesson):
    """Remplace chaque plateau hôte (`layer` qui porte des blocs, jamais relié) par un socle plat en pointillés (`zone`), et pose ses enfants au sol.

    Le moteur peint liens et paquets sous les entités : un trajet vers un bloc posé sur un plateau passerait sous le
    plateau, invisible (retour de Boris, 2026-11-30). Sur un socle plat, liens et paquets restent visibles. Le titre du
    plateau devient l'étiquette du socle ; une note posée par étape s'y ajoute (« Node.js · le plus ancien ») ; le
    `detail` et le `sub` d'un plateau sont perdus (un socle n'en a pas). Contrôle : tools/checks/hidden_packets.py.
    """
    ents = lesson.get("entities", [])
    # un socle ne se relie pas : seuls les plateaux qui portent des blocs et ne sont jamais visés deviennent des socles
    hosts = {e.get("in") for e in ents}
    aimed = set()
    for st in lesson.get("steps", []):
        ls = list(st.get("links", []))
        for a in st.get("script", []):
            ls += a.get("link", [])
            if a.get("do") == "send":
                aimed.update(r.split(":")[0] for r in a["path"])
        for l in ls:
            aimed.update(r.split(":")[0] for r in (l.get("path") or [l["from"], l["to"]]))
    layers = {e["id"]: e for e in ents if e.get("kind") == "layer" and e["id"] in hosts and e["id"] not in aimed}
    if not layers:
        return lesson
    titles = {i: e.get("title", "") for i, e in layers.items()}

    def label(i, note=None):
        t = titles[i]
        return (f"{t} · {note}" if note else t)[:40]

    def patch(d):
        if not isinstance(d, dict) or d.get("id") not in layers:
            return d
        i = d["id"]
        out = {k: v for k, v in d.items() if k in ("id", "at", "in", "tone", "dim")}
        if "title" in d and d["title"]:
            titles[i] = d["title"]
        if "note" in d or "title" in d:
            out["label"] = label(i, d.get("note"))
        if isinstance(out.get("at"), list):
            out["at"] = out["at"][:2]
        return out

    new = []
    for e in ents:
        if e["id"] in layers:
            z = {"id": e["id"], "kind": "zone", "at": e["at"][:2], "size": e["size"][:2], "label": label(e["id"], e.get("note"))}
            for k in ("in", "tone"):
                if k in e:
                    z[k] = e[k]
            new.append(z)
        else:
            if e.get("in") in layers and len(e.get("at", [])) == 3:
                e = dict(e, at=[e["at"][0], e["at"][1], 0])
            new.append(e)
    lesson["entities"] = new
    for st in lesson.get("steps", []):
        for key in ("show", "set"):
            if key in st:
                st[key] = [patch(x) for x in st[key]]
        for a in st.get("script", []):
            for key in ("show", "set"):
                if key in a:
                    a[key] = [patch(x) for x in a[key]]
    return lesson


def write(lesson, *paths):
    """Écrit la leçon (JSON indenté, UTF-8) à chaque chemin."""
    for out in paths:
        d = os.path.dirname(out)
        if d:
            os.makedirs(d, exist_ok=True)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(lesson, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("écrit", out)
