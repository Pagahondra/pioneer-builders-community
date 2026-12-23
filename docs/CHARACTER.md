# Character structure / Aufbau der Figur

[English](#english) | [Deutsch](#deutsch)

## English

### Base and parts
The character is a **base** (`figur/basis.blend`) plus **small part files** (`figur/teile/<Slot>_<id>.blend`). The base holds the body, face, the skeleton `Player` (24 bones) and the preview camera/light; **all animations** (actions, each with an NLA track) live in `figur/animationen.blend`. A part file contains only its own objects; the skeleton and the body are **linked** from the base (relative path `../basis.blend`) – you see them, but you do not change them there.

### Slots (the start of the name)
| Slot | Meaning | Weighted to |
|---|---|---|
| `Hat` | hats, caps, hoods | `Head` |
| `Top` | jackets, hoodies, coats (some need a shirt: `braucht` in `teile.json`) | trunk, arms |
| `Under` | the shirt under other tops; also the T-shirt itself | trunk, arms |
| `Bottom` | trousers, skirts | trunk, legs |
| `Shoes` | shoes, boots | feet, calves |
| `Acc` | glasses, scarf, backpack, belt … | `Head`, `neck_01`, spine |
| `Held` / `HeldL` | item in the right / left hand | `hand_r` / `hand_l` |
| `Hair` | hair styles (with a hat variant `…Hat`) | `Head` |
| `Prop` | props for work animations | hand |

### Things that depend on each other
- **Hats and hair styles:** every hair style brings a variant without the top of the head (`Hair_ShortHat`); it must fit under **every** hat. Hat inner space ≥ 1.03 × head radius (0.215 m).
- **Tops and shirt:** some tops sit on the shirt `Under_short`; the T-shirt **is** the shirt.
- **Held items and actions:** items are modelled in their carry pose (`CarryR_…`, `CarryL_…`).
- **Hidden body parts:** the game hides body parts that are covered by clothes (see `verdeckt_koerper` in `figur/teile.json`).

### Skeleton (24 bones)
Godot humanoid names; `Root` does not deform, the other 23 bones do.
```
Root
└─ Hips
   ├─ Spine ─ Chest
   │    ├─ Neck ─ Head ─ LeftEye, RightEye
   │    ├─ LeftShoulder ─ LeftUpperArm ─ LeftLowerArm ─ LeftHand ─ LeftThumbMetacarpal
   │    └─ RightShoulder ─ RightUpperArm ─ RightLowerArm ─ RightHand ─ RightThumbMetacarpal
   ├─ LeftUpperLeg ─ LeftLowerLeg ─ LeftFoot
   └─ RightUpperLeg ─ RightLowerLeg ─ RightFoot
```
Weight clothes only to these bones (max. 4 influences per vertex). Names must not be changed. Never name a mesh like a bone.

### Actions in `figur/animationen.blend`
`Blink`, `CarryL_Clipboard_Loop`, `CarryL_Roll_Loop`, `CarryR_Cup_Loop`, `CarryR_Phone_Loop`, `CarryR_Tool_Loop`, `Crouch_Fwd_Loop`, `Crouch_Idle_Loop`, `Dance_Loop`, `Editor_TugSleeve_L`, `Editor_TugSleeve_R`, `Editor_Wave_L`, `Editor_Wave_R`, `Fixing_Kneeling`, `Idle_LookAround`, `Idle_Loop`, `Idle_Sip`, `Idle_Talking_Loop`, `Idle_Yawn_L`, `Idle_Yawn_R`, `Interact`, `Jog_Fwd_Loop`, `Jump_Land`, `Jump_Loop`, `Jump_Start`, `PickUp_Table`, `Push_Loop`, `React_Cheer`, `React_Scare`, `React_Scratch_L`, `React_Scratch_R`, `Sitting_Enter`, `Sitting_Exit`, `Sitting_Idle_Loop`, `Sprint_Loop`, `Walk_Loop`, `Work_Hammer`, `Work_Measure`, `Work_Plan`, `Work_Write`

`…_Loop` = repeating. `CarryR_/CarryL_` = how the arm holds an item. `Work_*` = work animations, `React_*`/`Editor_*`/`Idle_*` = small reactions and gestures.

## Deutsch

### Basis und Teile
Die Figur besteht aus einer **Basis** (`figur/basis.blend`) und **kleinen Teil-Dateien** (`figur/teile/<Platz>_<id>.blend`). Die Basis enthält Körper, Gesicht, das Skelett `Player` (24 Knochen) und Vorschau-Kamera/-Licht; **alle Animationen** (Aktionen mit je einer NLA-Spur) liegen in `figur/animationen.blend`. Eine Teil-Datei enthält nur ihre eigenen Objekte; Skelett und Körper sind aus der Basis **verlinkt** (relativer Pfad `../basis.blend`) – du siehst sie, änderst sie dort aber nicht.

### Plätze (Anfang des Namens)
| Platz | Bedeutung | Gewichtet an |
|---|---|---|
| `Hat` | Hüte, Mützen, Kapuzen | `Head` |
| `Top` | Jacken, Hoodies, Mäntel (manche brauchen ein Hemd: `braucht` in `teile.json`) | Rumpf, Arme |
| `Under` | das Hemd unter anderen Oberteilen; auch das T-Shirt selbst | Rumpf, Arme |
| `Bottom` | Hosen, Röcke | Rumpf, Beine |
| `Shoes` | Schuhe, Stiefel | Füße, Waden |
| `Acc` | Brille, Schal, Rucksack, Gürtel … | `Head`, `neck_01`, Wirbelsäule |
| `Held` / `HeldL` | Gegenstand in der rechten / linken Hand | `hand_r` / `hand_l` |
| `Hair` | Frisuren (mit Hut-Variante `…Hat`) | `Head` |
| `Prop` | Requisiten für Arbeits-Animationen | Hand |

### Was voneinander abhängt
- **Hüte und Frisuren:** jede Frisur bringt eine Variante ohne Oberkopf mit (`Hair_ShortHat`); sie muss unter **jeden** Hut passen. Hut-Innenraum ≥ 1,03 × Kopfradius (0,215 m).
- **Oberteile und Hemd:** manche Oberteile sitzen auf dem Hemd `Under_short`; das T-Shirt **ist** das Hemd.
- **Gegenstände und Aktionen:** Gegenstände werden in ihrer Trage-Haltung modelliert (`CarryR_…`, `CarryL_…`).
- **Verdeckte Körperteile:** das Spiel blendet vom Stoff verdeckte Körperteile aus (siehe `verdeckt_koerper` in `figur/teile.json`).

### Skelett (24 Knochen)
Siehe Baum oben (Godot-Humanoid-Namen). Namen dürfen nicht geändert werden. Ein Mesh nie wie einen Knochen nennen.

### Aktionen in `figur/animationen.blend`
Liste siehe oben. `…_Loop` = Wiederholung. `CarryR_/CarryL_` = wie der Arm einen Gegenstand hält. `Work_*` = Arbeits-Animationen, `React_*`/`Editor_*`/`Idle_*` = kleine Reaktionen und Gesten.
