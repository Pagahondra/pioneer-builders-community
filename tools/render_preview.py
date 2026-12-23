"""Vorschaubild der Figur mit einem Teil / Preview image of the character with a part (Workbench, no GPU needed).

    blender -b --python-exit-code 1 -P tools/render_preview.py -- --part figur/teile/Hat_beanie.blend --out preview.png
    blender -b --python-exit-code 1 -P tools/render_preview.py -- --showcase docs/img          (README images)

Optionen / options (after "--"):
  --part DATEI        Teil-Datei(en); ersetzt das Standard-Teil desselben Platzes / part file(s); replaces the default part of the same slot
  --out DATEI.png     Ausgabe / output (several views are placed side by side)
  --views a,b,c       front, side, back, head, head2 (default: front,side,back)
  --pose AKTION       Aktion der Basis, z. B. CarryR_Tool_Loop / action of the base, e.g. CarryR_Tool_Loop (default: from the part, else rest pose)
  --hide A,B          Körperteile zusätzlich ausblenden / extra body parts to hide (e.g. Body_UpperArm,Body_LowerArm for long sleeves)
  --size N            Höhe in Pixeln / height in px (default 900)
  --showcase ORDNER   die README-Bilder mit den Beispiel-Teilen / the README images with the example parts
Standard-Look / default look: T-Shirt (Under_short), Cargo, Stiefel, Frisur kurz. Unter einem Hut wird die Hut-Variante der Frisur benutzt.
Nicht der Spiel-Look (dort Toon-Shader + Umrisse), nur eine Vorschau mit Materialfarben / not the in-game look, just a flat-colour preview.
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
FIGUR = os.path.join(ROOT, "figur")
BASIS = os.path.join(FIGUR, "basis.blend")
ANIMATIONEN = os.path.join(FIGUR, "animationen.blend")
DEFAULT_LOOK = ["Under_short", "Bottom_cargo", "Shoes_boots", "Hair_short"]
# Körperteile, die ein Teil dieses Platzes im Spiel ausblendet (sonst stechen Haut und Kleidung durch) / body parts hidden by a part of this slot
HIDES = {
    "Top": ["Body_Torso", "Body_Shoulder"], "Under": ["Body_Torso", "Body_Shoulder"],
    "Bottom": ["Body_Hips", "Body_Thigh", "Body_Calf"], "Shoes": ["Body_Foot"],
}
POSES = {  # Name enthält -> Aktion / name contains -> action
    "Held_coffee": "CarryR_Cup_Loop", "Held_thermos": "CarryR_Cup_Loop", "Held_phone": "CarryR_Phone_Loop",
    "Held_": "CarryR_Tool_Loop", "HeldL_clipboard": "CarryL_Clipboard_Loop", "HeldL_": "CarryL_Roll_Loop",
}
VIEWS = {"front": 0.0, "side": 90.0, "back": 180.0, "head": 30.0, "head2": 150.0}   # Grad um die Hochachse / degrees around the vertical axis
BG = (0.96, 0.93, 0.86)


def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    opt = {"part": [], "out": "preview.png", "views": "front,side,back", "pose": None, "hide": "", "size": 900, "showcase": None}
    i = 0
    while i < len(a):
        k = a[i].lstrip("-")
        if k == "part":
            opt["part"].append(a[i + 1])
        elif k in opt:
            opt[k] = a[i + 1]
        else:
            raise SystemExit("unbekannte Option / unknown option: " + a[i])
        i += 2
    opt["size"] = int(opt["size"])
    return opt


def slot_of(pid):
    return pid.split("_")[0]


def public_manifest():
    p = os.path.join(FIGUR, "teile.json")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            return {t["id"]: t for t in json.load(f).get("teile", [])}
    return {}


def part_file(pid):
    return os.path.join(FIGUR, "teile", pid + ".blend")


def assemble(part_ids, extra_hide):
    """Basis öffnen und Teile anhängen (lokal, Skelett neu verbinden) / open the base, append the parts, rebind the armature."""
    bpy.ops.wm.open_mainfile(filepath=BASIS)
    scene = bpy.context.scene
    player = bpy.data.objects["Player"]
    man = public_manifest()
    hides = set(extra_hide)
    added = []
    for pid in part_ids:
        path = part_file(pid)
        with bpy.data.libraries.load(path, link=False) as (src, dst):
            if pid not in src.collections:
                raise SystemExit("Sammlung „%s“ fehlt in %s / collection missing" % (pid, path))
            dst.collections = [pid]
        coll = dst.collections[0]
        for o in list(coll.objects):
            coll.objects.unlink(o)
            scene.collection.objects.link(o)
            o.parent = player
            for m in o.modifiers:
                if m.type == 'ARMATURE':
                    m.object = player
            added.append(o)
        bpy.data.collections.remove(coll)
        hides.update(man.get(pid, {}).get("verdeckt_koerper", HIDES.get(slot_of(pid), [])))
    # Fassungen wie im Spiel: je Oberteil-Dicke (bulk/top_variant) und je Bein (legs_variant) nur eine sichtbar /
    # variants as in the game: one fit per top thickness (bulk/top_variant) and per legs state (legs_variant)
    tops = [p for p in part_ids if slot_of(p) in ("Top", "Under")]
    bulk = next((man[p]["bulk"] for p in tops if man.get(p, {}).get("bulk")), "slim")
    covered = any("Body_Calf" in man.get(p, {}).get("verdeckt_koerper", HIDES.get(slot_of(p), [])) for p in part_ids)
    for pid in part_ids:
        for k, names in man.get(pid, {}).get("top_variant", {}).items():
            if k != bulk:
                for n in names:
                    if n in bpy.data.objects:
                        bpy.data.objects[n].hide_render = True
        for n in man.get(pid, {}).get("legs_variant", {}).get("bare" if covered else "covered", []):
            if n in bpy.data.objects:
                bpy.data.objects[n].hide_render = True
    for lib in list(bpy.data.libraries):
        bpy.data.libraries.remove(lib)
    for name in hides:
        o = bpy.data.objects.get(name)
        if o:
            o.hide_render = True
    # Haar: unter einem Hut die Hut-Variante / hair: hat variant under a hat
    hair = [o for o in added if o.name.startswith("Hair_")]
    if any(slot_of(p) == "Hat" for p in part_ids):
        variants = [o for o in hair if o.name.endswith("Hat")]
        if variants:
            for o in hair:
                if o not in variants:
                    o.hide_render = True
    else:
        for o in hair:
            if o.name.endswith("Hat"):
                o.hide_render = True
    for o in bpy.data.objects:
        if o.type == 'EMPTY':
            o.hide_render = True
    for m in bpy.data.materials:   # Workbench zeigt diffuse_color: Farbe aus dem Principled BSDF übernehmen
        node = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.use_nodes and m.node_tree else None
        if node:
            c = node.inputs["Base Color"].default_value
            m.diffuse_color = (c[0], c[1], c[2], 1.0)
    return player


def set_pose(player, part_ids, pose):
    auto = pose is None
    if pose is None:
        for pid in part_ids:
            for key, act in POSES.items():
                if pid.startswith(key):
                    pose = act
                    break
            if pose:
                break
    if pose:
        act = bpy.data.actions.get(pose)
        if act is None:
            # Aktionen liegen in figur/animationen.blend (seit dem schlanken Skelett) / actions live in figur/animationen.blend
            with bpy.data.libraries.load(ANIMATIONEN, link=False) as (src, dst):
                if pose in src.actions:
                    dst.actions = [pose]
            act = bpy.data.actions.get(pose)
        if act is None and auto:
            print("HINWEIS/NOTE: Aktion „%s“ nicht in animationen.blend, Ruhelage / action not found, rest pose" % pose)
            pose = None
        elif act is None:
            raise SystemExit("Aktion „%s“ gibt es nicht in animationen.blend / no such action" % pose)
        else:
            ad = player.animation_data or player.animation_data_create()
            ad.action = act
            if hasattr(ad, "action_slot") and act.slots:
                ad.action_slot = act.slots[0]
            bpy.context.scene.frame_set(1)
    bpy.context.view_layer.update()
    return pose


def setup_render(size):
    s = bpy.context.scene
    s.render.engine = 'BLENDER_WORKBENCH'
    s.render.resolution_x = int(size * 0.8)
    s.render.resolution_y = size
    s.render.film_transparent = False
    s.render.image_settings.file_format = 'PNG'
    s.world.color = BG
    sh = s.display.shading
    sh.light = 'STUDIO'
    sh.color_type = 'MATERIAL'
    sh.show_cavity = False
    sh.show_object_outline = True
    sh.object_outline_color = (0.16, 0.10, 0.07)
    sh.show_shadows = False
    s.display.render_aa = '8'
    s.view_settings.view_transform = 'Standard'
    cam = bpy.data.objects["Vorschau_Kamera"]
    s.camera = cam
    cam.data.lens = 60
    return cam


def aim(cam, deg, closeup=False):
    target = Vector((0.0, 0.0, 0.80 if closeup else 0.56))
    dist = 1.7 if closeup else 2.45
    a = math.radians(deg)
    cam.location = target + Vector((math.sin(a) * dist, -math.cos(a) * dist, 0.0))
    cam.rotation_euler = (math.radians(90), 0.0, a)


def render_views(views, out, size):
    cam = setup_render(size)
    tmp = []
    for v in views:
        aim(cam, VIEWS[v], closeup=v.startswith("head"))
        p = out + ".%s.tmp.png" % v
        bpy.context.scene.render.filepath = p
        bpy.ops.render.render(write_still=True)
        tmp.append(p)
    imgs = [bpy.data.images.load(p) for p in tmp]
    w, h = imgs[0].size
    rows = [np.array(i.pixels[:], dtype=np.float32).reshape(h, w, 4) for i in imgs]
    sheet = np.concatenate(rows, axis=1)
    res = bpy.data.images.new("sheet", w * len(rows), h, alpha=True)
    res.pixels.foreach_set(sheet.reshape(-1))
    res.filepath_raw = out
    res.file_format = 'PNG'
    res.save()
    for p in tmp:
        os.remove(p)
    print("BILD", out, "(%d x %d)" % (w * len(rows), h))


def look_for(parts):
    """Standard-Look, die gegebenen Teile ersetzen den Platz / default look, given parts replace their slot."""
    given = {slot_of(p) for p in parts}
    if "Top" in given:
        given.add("Under")
    base = [p for p in DEFAULT_LOOK if slot_of(p) not in given]
    return base + list(parts)


def render_look(parts, out, views, pose, hide, size):
    ids = look_for(parts)
    player = assemble(ids, hide)
    used = set_pose(player, parts, pose)
    print("LOOK", ids, "Pose:", used or "Ruhelage / rest")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    render_views(views, out, size)


def main():
    opt = args()
    if opt["showcase"]:
        d = opt["showcase"]
        arms = ["Body_UpperArm", "Body_LowerArm"]
        render_look(["Hat_hardhat", "Top_hoodie", "Acc_backpack", "Held_hammer"], os.path.join(d, "look_hardhat.png"),
                    ["front", "side", "back"], None, arms, opt["size"])
        render_look(["Hat_beanie", "Held_coffee"], os.path.join(d, "look_beanie.png"),
                    ["front", "side", "back"], None, [], opt["size"])
        render_look(["Hat_hardhat"], os.path.join(d, "look_head.png"), ["head", "head2"], None, [], opt["size"])
        return
    parts = []
    for p in opt["part"]:
        pid = os.path.splitext(os.path.basename(p))[0]
        dst = part_file(pid)
        if os.path.abspath(p) != os.path.abspath(dst):
            raise SystemExit("Teil muss in figur/teile/ liegen / part must be in figur/teile/: " + p)
        parts.append(pid)
    views = [v for v in opt["views"].split(",") if v]
    render_look(parts, opt["out"], views, opt["pose"], [h for h in opt["hide"].split(",") if h], opt["size"])


main()
