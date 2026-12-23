"""Prüfung einzelner Teil-Dateien der Spielfigur (Baukasten, 01.12.2026) – eigenständig, braucht nur basis.blend neben dem Ordner teile/.

    blender -b --python-exit-code 1 -P <pfad>/check_part.py -- <figur>/teile/Hat_hardhat.blend [weitere.blend …]
    blender -b --python-exit-code 1 <figur>/teile/Hat_hardhat.blend -P <pfad>/check_part.py     (geöffnete Datei prüfen)
    (<figur> = Ordner mit basis.blend, <pfad> = Ordner dieses Skripts; Community-Repo: tools/ und figur/)
Optionen nach „--“: --streng (Warnungen zählen als Fehler), --vorlage (leeres Teil erlaubt), --erlaube-bild NAME (Bild genehmigt).

Ausgabe: je Befund eine Zeile `FEHLER/ERROR|WARNUNG/WARNING|HINWEIS/NOTE <datei>: …` (darunter, wo vorhanden, `EN: …` auf Englisch),
am Ende `ERGEBNIS: OK` und `RESULT: OK` bzw. `ERGEBNIS: n Fehler` und `RESULT: n error(s)`; Endcode 1 bei Fehlern
(für die CI des öffentlichen Community-Repos). `check_objects()` wird auch von export_player.py benutzt (gleiche Regeln wie beim Export).

Geprüft wird: Namensschema <Platz>_<id>_<Teil> (Datei = Teil-ID = Sammlungsname), keine „.001“-Namen, Skelett (Parent + Armature-Modifikator auf
den Link aus basis.blend), Gewichte (jeder Punkt ≥ 1 Knochen-Gewicht, ≤ 4 Einflüsse, Summe 1), Stoffdicke (Hüllen mit offenen Rändern brauchen
Solidify, Even Offset aus), Polygonbudget je Platz, keine gepackten fremden Bilder, keine eigenen Skelette/Aktionen/Kameras, Transformationen
angewendet, Netz (lose Punkte, Nullflächen, doppelte Punkte, Normalen), Materialien (Principled BSDF, Name M_<Objekt>), Namenskollisionen mit der Basis.
"""
import math
import os
import re
import sys

import bmesh
import bpy
from mathutils import kdtree

SKELETT = "Player"
PLAETZE = ("Top", "Bottom", "Shoes", "Hat", "Acc", "Held", "HeldL", "Under", "Hair", "Prop")
HAIR_STILE = ("Short", "Buzzed", "Bob", "Long", "Curly", "Bun", "Ponytail", "Beard", "Moustache")
CLOTH = ("Top_", "Bottom_", "Shoes_", "Hat_", "Acc_")   # Hüllen: ohne Stoffdicke wirkt Kleidung „aufgemalt“ (wie in export_player.py)
# Polygonbudget je Platz = Dreiecke des Teils im Export (mit Solidify). Richtwert: 1,25 × größtes vorhandenes Teil des Platzes (Stand 01.12.2026:
# Acc 5568 Mittens, Bottom 13760 Joggers, Hair 58036 Bob, Hat 5856 Hardhat, Held 194 Coffee, HeldL 192 Blueprint, Prop 428 Ruler,
# Shoes 8168 Gummistiefel, Top 26232 Onesie, Under 16312 Langarm). Darüber = Fehler, ab 80 % Warnung.
# Fassungen eines Teils je Oberteil-Dicke (cosmetics.json „top_variant“): Objekte mit dieser Endung ersetzen die Grundfassung
FASSUNGEN = ("Snug", "Jacket", "Puffy")
BUDGET_TRIS = {"Acc": 7000, "Bottom": 17200, "Hair": 72600, "Hat": 7400, "Held": 250, "HeldL": 250, "Prop": 550, "Shoes": 10300, "Top": 32800, "Under": 20400}
ERLAUBTE_BILDER = {"T_Hawaii", "T_Plaid", "T_Stains"}   # eigene 256-px-Muster des Projekts (Hawaii, Karo, Ölflecken)
MAX_BILD_PX = 512
MAX_EINFLUESSE = 4
EPS = 1e-6


# Englische Fassung der Meldungen (Community-Repo ist zweisprachig): (Muster der deutschen Meldung, englischer Text mit \\1 …).
# Meldungen ohne Treffer erscheinen nur auf Deutsch.
EN = [
    (r"^ohne Skelett \(Armature-Modifikator fehlt\): (.*)$", r"no armature: Armature modifier missing on \1"),
    (r"^(\d+) Punkte ohne Gewicht \(Summe ≠ 1\): (.*)$", r"\1 vertices without bone weight (sum is not 1): \2"),
    (r"^(\d+) Punkte mit mehr als (\d+) Einflüssen \(Export kürzt, bis zu (\d+) % des Gewichts gehen verloren\): (.*)$",
     r"\1 vertices with more than \2 influences (export keeps the 4 strongest, up to \3 % of the weight is lost): \4"),
    (r"^ohne Stoffdicke: (.*)$", r"no cloth thickness (Solidify modifier missing): \1"),
    (r"^Solidify mit Even Offset \(verursacht Spieße an Schnittkanten\): (.*)$", r"Solidify with Even Offset (causes spikes at cut edges): \1"),
    (r"^Solidify-Dicke ([\d.,]+) mm ungewöhnlich \(Stoff 6–11 mm\): (.*)$", r"unusual Solidify thickness \1 mm (cloth is 6-11 mm): \2"),
    (r"^(\d+) lose Punkte: (.*)$", r"\1 loose vertices: \2"),
    (r"^(\d+) Flächen ohne Fläche \(Nullflächen\): (.*)$", r"\1 zero-area faces: \2"),
    (r"^(\d+) doppelte Punkte \(Abstand < 0,01 mm\): (.*)$", r"\1 duplicate vertices (closer than 0.01 mm): \2"),
    (r"^Normalen zeigen nach innen \(negatives Volumen\): (.*)$", r"normals point inwards (negative volume): \1"),
    (r"^Platz „(.*)“ unbekannt \(erlaubt: (.*)\)$", r"unknown slot '\1' (allowed: \2)"),
    (r"^Teil-ID „(.*)“: nur Kleinbuchstaben und Ziffern, kein Unterstrich \(Dateiname (.*)\)$",
     r"part id '\1': lower-case letters and digits only, no underscore (file name \2)"),
    (r"^Objekt (.*): Typ (.*) nicht erlaubt .*$", r"object \1: type \2 not allowed (meshes only; held items may have a steam socket Steam_<id>)"),
    (r"^Objektname „(.*)“ passt nicht zum Schema (.*) \(Teil beginnt .* z\. B\. (.*)\)$",
     r"object name '\1' does not match the scheme \2 (the part name starts with a capital letter, e.g. \3)"),
    (r"^Skelett „(.*)“ ist nicht als Library-Link .*$", r"armature '\1' is not a library link from basis.blend (File > Link > basis.blend > Object > Player)"),
    (r"^Skelett kommt aus (.*), erwartet basis.blend$", r"armature comes from \1, expected basis.blend"),
    (r"^Link auf die Basis ist nicht relativ .*$", r"the link to the base is not relative (File > External Data > Make Paths Relative)"),
    (r"^basis.blend nicht gefunden: (.*)$", r"basis.blend not found: \1"),
    (r"^Genau eine eigene Sammlung namens „(.*)“ .* gefunden: (.*)$", r"exactly one own collection named '\1' (= file name) expected, found: \2"),
    (r"^Objekte außerhalb der Teil-Sammlung: (.*)$", r"objects outside the part collection: \1"),
    (r"^Eigene (.*)-Daten (.*) gehören nicht in ein Teil .*$", r"own \1 data \2 does not belong in a part (armature, actions and preview live in basis.blend)"),
    (r"^(.*)-Namen mit „\.001“ \(Duplikat umbenennen\): (.*)$", r"\1 names ending in .001 (rename the duplicate): \2"),
    (r"^Mesh-Datenblöcke mit „\.001“ im Namen .*$", r"mesh data blocks with .001 in the name (note only, object names count)"),
    (r"^Parent von (.*) muss das Skelett „(.*)“ sein .*$", r"the parent of \1 must be the armature '\2' (object parent)"),
    (r"^Armature-Modifikator von (.*) muss auf „(.*)“ zeigen .*$", r"the Armature modifier of \1 must point to '\2' and use vertex groups"),
    (r"^Armature-Modifikator von (.*) muss als letzter stehen .*$", r"the Armature modifier of \1 must be the last modifier (Solidify before it)"),
    (r"^Transformation von (.*) nicht angewendet .*$", r"transform of \1 not applied (Object > Apply > All Transforms; clear parent inverse)"),
    (r"^Modifikator (.*) \((.*)\) an (.*) wird beim Export angewendet .*$", r"modifier \1 (\2) on \3 is applied on export - mind the polygon budget"),
    (r"^Material fehlt: (.*)$", r"material missing: \1"),
    (r"^Material (.*) ohne Principled BSDF .*$", r"material \1 has no Principled BSDF (only its values reach the glTF export)"),
    (r"^Materialname (.*) ≠ (M_.*) \(Schema M_<Objektname>\)$", r"material name \1 should be \2 (scheme M_<object name>)"),
    (r"^Bild (.*) liegt als externe Datei \((.*)\); gepackt oder weglassen$", r"image \1 is an external file (\2); pack it or remove it"),
    (r"^Fremdes gepacktes Bild (.*): nur genehmigte Bilder .*$", r"foreign packed image \1: only approved images allowed; ask the maintainers (own work only, no third-party textures)"),
    (r"^Bild (.*) (\d+x\d+) zu groß \(höchstens (\d+) px\)$", r"image \1 \2 is too large (max \3 px)"),
    (r"^Erzeugtes Bild (.*) wird nicht exportiert .*$", r"generated image \1 is not exported - pack or remove it"),
    (r"^Polygonbudget überschritten: (\d+) Dreiecke, erlaubt (\d+) für Platz (.*)$", r"polygon budget exceeded: \1 triangles, \2 allowed for slot \3"),
    (r"^(\d+) Dreiecke = (\d+) % des Budgets \((\d+)\) für Platz (.*)$", r"\1 triangles = \2 % of the budget (\3) for slot \4"),
    (r"^(.*)-Namen kollidieren mit der Basis: (.*)$", r"\1 names clash with the base: \2"),
]


def english(msg):
    for pattern, repl in EN:
        if re.match(pattern, msg):
            return re.sub(pattern, repl, msg)
    return None


class Report:
    def __init__(self, label="", streng=False):
        self.label = label
        self.streng = streng
        self.errors = []
        self.warnings = []

    def _say(self, kind, msg):
        print(kind, self.label + msg)
        en = english(msg)
        if en:
            print("    EN:", en)

    def err(self, msg):
        self.errors.append(msg)
        self._say("FEHLER/ERROR", msg)

    def warn(self, msg):
        (self.errors if self.streng else self.warnings).append(msg)
        self._say("FEHLER/ERROR" if self.streng else "WARNUNG/WARNING", msg)

    def info(self, msg):
        self._say("HINWEIS/NOTE", msg)


def bone_names(player):
    return {b.name for b in player.data.bones}


def find_player():
    """Das Skelett: im Teil der Link aus der Basis, im zusammengesetzten Export das lokale Objekt."""
    cands = [o for o in bpy.data.objects if o.name == SKELETT and o.type == 'ARMATURE']
    cands.sort(key=lambda o: o.library is None)   # Link zuerst
    return cands[0] if cands else None


def check_objects(objs, player, rep, influences=True):
    """Regeln, die auch der Export prüft: jedes Mesh am Skelett, Gewichte, Stoffdicke (+ Solidify-Einstellung).

    Mehr als 4 Einflüsse je Punkt kürzt der glTF-Export auf die 4 stärksten (und normiert) – harmlos für das Spiel, aber die Blender-Vorschau
    weicht dann ab. Darum nur Warnung (95 der 258 Objekte der Quelle, v. a. Hände/Schultern, haben bis zu 11); `influences=False` im Export."""
    bones = bone_names(player) if player is not None else set()
    for o in objs:
        if o.type != 'MESH':
            continue
        arm_mods = [m for m in o.modifiers if m.type == 'ARMATURE']
        if not arm_mods:
            rep.err("ohne Skelett (Armature-Modifikator fehlt): " + o.name)
            continue
        names = [vg.name for vg in o.vertex_groups]
        bad_sum, too_many, dropped = [], 0, 0.0
        for v in o.data.vertices:
            w = sorted((g.weight for g in v.groups if names[g.group] in bones and g.weight > 0), reverse=True)
            if abs(sum(w) - 1.0) > 0.01:
                bad_sum.append(v.index)
            if len(w) > MAX_EINFLUESSE:
                too_many += 1
                dropped = max(dropped, sum(w[MAX_EINFLUESSE:]) / sum(w))
        if bad_sum:
            rep.err("%d Punkte ohne Gewicht (Summe ≠ 1): %s" % (len(bad_sum), o.name))
        if too_many and influences:
            rep.warn("%d Punkte mit mehr als %d Einflüssen (Export kürzt, bis zu %d %% des Gewichts gehen verloren): %s" % (
                too_many, MAX_EINFLUESSE, round(100 * dropped), o.name))
        sols = [m for m in o.modifiers if m.type == 'SOLIDIFY']
        if o.name.startswith(CLOTH) and not o.name.endswith("Lens") and not sols:
            bm = bmesh.new()
            bm.from_mesh(o.data)
            if any(e.is_boundary for e in bm.edges):
                rep.err("ohne Stoffdicke: " + o.name)
            bm.free()
        for m in sols:
            if m.use_even_offset and o.name.startswith(CLOTH + ("Under_",)):   # Haare dürfen (Volumen), Kleidung nicht (Spieße)
                rep.err("Solidify mit Even Offset (verursacht Spieße an Schnittkanten): " + o.name)
            elif m.use_even_offset:
                spike = solidify_spike(o)
                if spike > 4 * abs(m.thickness):
                    rep.err("Solidify mit Even Offset wirft Spieße bis %.0f mm (Knicke im Netz, z. B. nach der Passform; Even Offset aus "
                            "oder Netz glätten): %s" % (1000 * spike, o.name))
            if not 0.002 <= abs(m.thickness) <= 0.03:
                rep.warn("Solidify-Dicke %.1f mm ungewöhnlich (Stoff 6–11 mm): %s" % (m.thickness * 1000, o.name))


def solidify_spike(o):
    """Weitester Versatz eines Punkts durch die Modifikatoren außer Armature (m): Solidify mit Even Offset teilt an Knicken durch einen
    kleinen Kosinus und wirft einzelne Punkte meterweit hinaus (lange Haare 23.12.2026: 5 m, dünner Strich quer durchs Bild)."""
    arm = [m for m in o.modifiers if m.type == 'ARMATURE' and m.show_viewport]
    for m in arm:
        m.show_viewport = False
    try:
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
        me = e.to_mesh()
        n0 = len(o.data.vertices)
        P0 = [v.co.copy() for v in o.data.vertices]
        far = 0.0
        for i, v in enumerate(me.vertices[:2 * n0]):
            far = max(far, (v.co - P0[i % n0]).length)
        e.to_mesh_clear()
    finally:
        for m in arm:
            m.show_viewport = True
    return far


def check_mesh_hygiene(o, rep):
    """Netz dicht und sauber: lose Punkte, Nullflächen, doppelte Punkte, Normalen nach innen (nur Hinweise/Warnungen)."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    loose = sum(1 for v in bm.verts if not v.link_edges)
    zero = sum(1 for f in bm.faces if f.calc_area() < 1e-10)
    if loose:
        rep.warn("%d lose Punkte: %s" % (loose, o.name))
    if zero:
        rep.warn("%d Flächen ohne Fläche (Nullflächen): %s" % (zero, o.name))
    if len(bm.verts) <= 60000:
        kd = kdtree.KDTree(len(bm.verts))
        for i, v in enumerate(bm.verts):
            kd.insert(v.co, i)
        kd.balance()
        dup = sum(1 for i, v in enumerate(bm.verts) if any(j > i for _, j, _ in kd.find_range(v.co, 1e-5)))
        if dup:
            rep.warn("%d doppelte Punkte (Abstand < 0,01 mm): %s" % (dup, o.name))
    if bm.faces and not any(e.is_boundary or not e.is_manifold for e in bm.edges):
        if bm.calc_volume(signed=True) < 0:
            rep.warn("Normalen zeigen nach innen (negatives Volumen): " + o.name)
    bm.free()


def expected_prefix(pid):
    platz, _, ident = pid.partition("_")
    return platz, ident


def check_names(pid, objs, rep):
    platz, ident = expected_prefix(pid)
    if platz not in PLAETZE:
        rep.err("Platz „%s“ unbekannt (erlaubt: %s)" % (platz, ", ".join(PLAETZE)))
        return
    if not re.fullmatch(r"[a-z0-9]+", ident):
        rep.err("Teil-ID „%s“: nur Kleinbuchstaben und Ziffern, kein Unterstrich (Dateiname %s_<id>.blend)" % (ident, platz))
    for o in objs:
        n = o.name
        if o.type == 'EMPTY' and platz in ("Held", "HeldL") and n == "Steam_" + ident:
            continue   # Dampf-Sockel am Handknochen
        if o.type not in ('MESH', 'EMPTY') or (o.type == 'EMPTY' and not n.startswith("Steam_")):
            rep.err("Objekt %s: Typ %s nicht erlaubt (nur Meshes, bei Gegenständen Dampf-Sockel Steam_<id>)" % (n, o.type))
            continue
        if platz == "Hair":
            ok = re.fullmatch(r"Hair_%s[A-Za-z0-9]*" % ident.capitalize(), n) is not None
        else:
            ok = re.fullmatch(r"%s_[A-Z][A-Za-z0-9]*" % re.escape(pid), n) is not None
        if not ok:
            rep.err("Objektname „%s“ passt nicht zum Schema %s_<Teil> (Teil beginnt mit Großbuchstaben, z. B. %s_Main)" % (
                n, pid if platz != "Hair" else "Hair_" + ident.capitalize(), pid))


def check_part_file(path, rep, vorlage=False, extra_images=()):
    """Eine geöffnete Teil-Datei prüfen. Rückgabe: Anzahl Dreiecke."""
    pid = os.path.splitext(os.path.basename(path))[0]
    player = find_player()
    local_objs = [o for o in bpy.data.objects if o.library is None]
    local_cols = [c for c in bpy.data.collections if c.library is None]
    meshes = [o for o in local_objs if o.type == 'MESH']
    # --- Basis-Link
    if player is None or player.library is None:
        rep.err("Skelett „%s“ ist nicht als Library-Link aus basis.blend eingebunden (Datei → Verknüpfen → basis.blend → Object → Player)" % SKELETT)
    else:
        lib_path = os.path.normpath(bpy.path.abspath(player.library.filepath))
        if os.path.basename(lib_path) != "basis.blend":
            rep.err("Skelett kommt aus %s, erwartet basis.blend" % os.path.basename(lib_path))
        if not player.library.filepath.startswith("//"):
            rep.err("Link auf die Basis ist nicht relativ (Datei → Extern → Pfade relativ machen)")
        if not os.path.isfile(lib_path):
            rep.err("basis.blend nicht gefunden: " + lib_path)
        else:
            _check_collisions(lib_path, rep)
    # --- Sammlung und Objekte
    if len(local_cols) != 1 or (local_cols[0].name != pid and not vorlage):
        rep.err("Genau eine eigene Sammlung namens „%s“ (= Dateiname) erwartet, gefunden: %s" % (pid, [c.name for c in local_cols]))
    if not local_objs:
        (rep.info if vorlage else rep.err)("Teil enthält keine Objekte")
    if local_cols:
        stray = [o.name for o in local_objs if not any(o.name in c.objects for c in local_cols)]
        if stray:
            rep.err("Objekte außerhalb der Teil-Sammlung: %s" % stray)
    if not vorlage:
        check_names(pid, local_objs, rep)
    # --- fremde Datenblöcke
    for coll, label in ((bpy.data.armatures, "Skelett"), (bpy.data.actions, "Aktion"), (bpy.data.cameras, "Kamera"), (bpy.data.lights, "Licht")):
        own = [i.name for i in coll if i.library is None]
        if own:
            rep.err("Eigene %s-Daten %s gehören nicht in ein Teil (Skelett, Aktionen und Vorschau liegen in basis.blend)" % (label, own))
    # --- Namen
    for coll, label in ((bpy.data.objects, "Objekt"), (bpy.data.materials, "Material"), (bpy.data.collections, "Sammlung")):
        bad = [i.name for i in coll if i.library is None and re.search(r"\.\d{3}$", i.name)]
        if bad:
            rep.err("%s-Namen mit „.001“ (Duplikat umbenennen): %s" % (label, bad))
    bad = [i.name for i in bpy.data.meshes if i.library is None and re.search(r"\.\d{3}$", i.name)]
    if bad:
        rep.info("Mesh-Datenblöcke mit „.001“ im Namen (nur Hinweis, Objektnamen zählen): %s" % bad[:5])
    # --- Skelett-Bezug, Transformationen, Materialien
    for o in meshes:
        if player is not None:
            if o.parent != player or o.parent_type != 'OBJECT':
                rep.err("Parent von %s muss das Skelett „%s“ sein (Objekt-Parent)" % (o.name, SKELETT))
            mods = o.modifiers
            arm = [m for m in mods if m.type == 'ARMATURE']
            if arm and (arm[0].object != player or not arm[0].use_vertex_groups):
                rep.err("Armature-Modifikator von %s muss auf „%s“ zeigen und Vertex-Gruppen nutzen" % (o.name, SKELETT))
            if arm and mods[-1].type != 'ARMATURE':
                rep.err("Armature-Modifikator von %s muss als letzter stehen (Solidify davor)" % o.name)
        if o.location.length > 1e-5 or any(abs(a) > 1e-5 for a in o.rotation_euler) or any(abs(a - 1) > 1e-5 for a in o.scale) or \
                any(abs(a - b) > 1e-5 for ra, rb in zip(o.matrix_parent_inverse, ((1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))) for a, b in zip(ra, rb)):
            rep.err("Transformation von %s nicht angewendet (Objekt → Anwenden → Alle Transformationen; Parent-Inverse zurücksetzen)" % o.name)
        for m in mods_other(o):
            rep.warn("Modifikator %s (%s) an %s wird beim Export angewendet – Polygonbudget beachten" % (m.name, m.type, o.name))
        if not o.material_slots or any(s.material is None for s in o.material_slots):
            rep.err("Material fehlt: " + o.name)
        for s in o.material_slots:
            mat = s.material
            if mat is None:
                continue
            if mat.library is None and not any(n.type == 'BSDF_PRINCIPLED' for n in (mat.node_tree.nodes if mat.node_tree else [])):
                rep.err("Material %s ohne Principled BSDF (nur dessen Werte gehen in die glTF-Ausgabe)" % mat.name)
            base = next((o.name[:-len(f)] for f in FASSUNGEN if o.name.endswith(f)), o.name)   # Fassung teilt das Material
            if mat.library is None and mat.name not in ("M_" + o.name, "M_" + base):
                rep.warn("Materialname %s ≠ M_%s (Schema M_<Objektname>)" % (mat.name, o.name))
        check_mesh_hygiene(o, rep)
    check_objects(meshes, player, rep)
    # --- Bilder
    for im in bpy.data.images:
        if im.library is not None or im.name in ("Render Result", "Viewer Node"):
            continue
        if im.source == 'FILE' and im.packed_file is None:
            rep.err("Bild %s liegt als externe Datei (%s); gepackt oder weglassen" % (im.name, im.filepath))
        elif im.packed_file is not None:
            if im.name not in ERLAUBTE_BILDER and im.name not in extra_images:
                rep.err("Fremdes gepacktes Bild %s: nur genehmigte Bilder (%s); Herkunft/Lizenz mit dem Maintainer klären, dann --erlaube-bild" % (
                    im.name, ", ".join(sorted(ERLAUBTE_BILDER))))
            if max(im.size) > MAX_BILD_PX:
                rep.err("Bild %s %dx%d zu groß (höchstens %d px)" % (im.name, im.size[0], im.size[1], MAX_BILD_PX))
        elif im.source == 'GENERATED':
            rep.warn("Erzeugtes Bild %s wird nicht exportiert – packen oder entfernen" % im.name)
    # --- Polygonbudget
    dg = bpy.context.evaluated_depsgraph_get()
    tris = 0
    per_variant = {}   # Fassungen je Oberteil-Dicke (Endung Snug/Jacket/Puffy): im Spiel ist nur eine sichtbar → größte zählt
    for o in meshes:
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        v = next((s for s in FASSUNGEN if o.name.endswith(s)), None)
        if v:
            per_variant[v] = per_variant.get(v, 0) + len(me.loop_triangles)
        else:
            tris += len(me.loop_triangles)
        oe.to_mesh_clear()
    if per_variant:   # Grundfassung (ohne Endung) gegen die größte Fassung
        tris = max([tris] + list(per_variant.values()))
    platz = expected_prefix(pid)[0]
    budget = BUDGET_TRIS.get(platz)
    if budget is not None and not vorlage:
        if tris > budget:
            rep.err("Polygonbudget überschritten: %d Dreiecke, erlaubt %d für Platz %s" % (tris, budget, platz))
        elif tris > 0.8 * budget:
            rep.warn("%d Dreiecke = %d %% des Budgets (%d) für Platz %s" % (tris, round(100 * tris / budget), budget, platz))
    return tris


def mods_other(o):
    return [m for m in o.modifiers if m.type not in ('ARMATURE', 'SOLIDIFY')]


def _check_collisions(basis_path, rep):
    """Eigene Datenblöcke dürfen nicht so heißen wie Datenblöcke der Basis (Blender würde beim Zusammensetzen „.001“ anhängen)."""
    with bpy.data.libraries.load(basis_path) as (src, _dst):
        base = {"Objekt": set(src.objects), "Material": set(src.materials), "Mesh": set(src.meshes), "Sammlung": set(src.collections),
                "Bild": set(src.images)}
    own = {"Objekt": bpy.data.objects, "Material": bpy.data.materials, "Mesh": bpy.data.meshes, "Sammlung": bpy.data.collections,
           "Bild": bpy.data.images}
    for label, coll in own.items():
        clash = sorted(i.name for i in coll if i.library is None and i.name in base[label])
        if clash:
            rep.err("%s-Namen kollidieren mit der Basis: %s" % (label, clash))


def run(paths, streng=False, vorlage=False, extra_images=()):
    total_err = 0
    for path in paths:
        label = os.path.basename(path) + ": "
        rep = Report(label, streng)
        if path != bpy.data.filepath:
            bpy.ops.wm.open_mainfile(filepath=path)
        tris = check_part_file(path, rep, vorlage, extra_images)
        print("%s%d Fehler/errors, %d Warnungen/warnings, %d Dreiecke/triangles" % (label, len(rep.errors), len(rep.warnings), tris))
        total_err += len(rep.errors)
    print("ERGEBNIS: OK" if total_err == 0 else "ERGEBNIS: %d Fehler" % total_err)
    print("RESULT: OK" if total_err == 0 else "RESULT: %d error(s)" % total_err)
    return total_err


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opts = [a for a in argv if a.startswith("--")]
    extra = [argv[i + 1] for i, a in enumerate(argv) if a == "--erlaube-bild" and i + 1 < len(argv)]
    paths = [os.path.abspath(a) for a in argv if a.endswith(".blend")] or [bpy.data.filepath]
    if not paths[0]:
        raise SystemExit("keine Datei: .blend nach „--“ angeben oder Datei beim Start öffnen")
    errors = run(paths, streng="--streng" in opts, vorlage="--vorlage" in opts, extra_images=extra)
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
