# Contributing / Mitmachen

[English](#english) | [Deutsch](#deutsch)

---

## English

Thank you for helping to dress the little engineer of *Pioneer Builders*! Accepted parts go **free into the base game**, and your name goes into the **credits** (category *Community*).

Before you start, please read the [LICENSE](LICENSE.md) (what you may do with the files) and the [CLA](CLA.md) (what you agree to when you contribute). Questions? Ask in our Discord: <https://discord.gg/MexpXbz2g4> (channel *Modding & Blender*).

### 1. How it works

1. **Idea:** open an issue ("New part") or tell us in the Discord, so nobody builds the same thing twice. For small parts you can also just start.
2. **Build:** fork the repository, copy a template, model your part ([step by step in the README](README.md#english)).
3. **Check:** run `tools/check_part.py` locally – it must end with `RESULT: OK`. Render a preview with `tools/render_preview.py`.
4. **Pull request:** one part (or one improvement) per pull request. Fill out the form, **tick the CLA box**, and write the **name you want in the credits**.
5. **Automatic check:** GitHub runs the same check and renders a preview image (download it from the run page: artifact *preview-and-log*). Fix everything marked as error.
6. **Review:** the team looks at style, fit and quality. We may ask for changes – that is normal, not a rejection. We answer as soon as we can.
7. **Accepted:** the team takes your part into the game (free, base game) and adds your name to the credits. The game catalogue, colours, translations and the check that it works with all hats/hairstyles/poses are done by the team.

**Not every contribution can be accepted** (style, quality, scope of the game). We will always tell you why.

### 2. Style guide – the "picture book chibi" look

The figure is a cosy, soft, rounded chibi. Everything should look like a toy or a picture-book illustration.

- **Round and soft.** No sharp edges, no spikes, no realistic or "superhero" proportions. Bevel hard edges, think "plush toy".
- **Proportions.** The figure is about **1.01 m** tall in Blender units, looking towards **-Y**. The head is huge (about 1 : 1.5 head to body, roughly 2.5 heads tall). Head centre at about z = 0.81 m, head radius 0.215 m. Arms are short, hands are mitten-like, feet are small boots. Match these – wear the figure, do not change it.
- **Outlines.** In the game, every figure gets a dark outline around its silhouette (toon shader). So: build **clear, closed silhouettes**; avoid thin floating bits, hair-thin spikes and tiny details (smaller than about 1 cm they disappear or flicker). A good part is recognisable as a black shape, like a game icon.
- **Colours and materials.** Use only a **Principled BSDF** (colour, roughness, metallic). Soft, friendly, slightly warm colours; avoid pure black and pure white; cloth is matte, metal/plastic may be glossy. Material name = `M_<object name>`. The object ending with `Main` (e.g. `Hat_beret_Main`) is the **part the player recolours** in the game; everything else (buttons, bands, lenses) keeps its material colour – choose those colours with care.
- **No images or textures** unless they are **your own work** and tiny (max 512 px, packed in the file). Procedural materials are preferred. Third-party images, photos, brushes or textures are not accepted. The check refuses unknown images.
- **Cloth thickness.** Clothes must not look "painted on". Give every shell with open edges a **Solidify** modifier (thickness about **6–11 mm**, *Even Thickness* **off**), placed **before** the Armature modifier. Cuffs and hems a bit thicker and standing off the surface.
- **Fit.** Clothes sit a few millimetres above the body. The game hides the body parts that are covered (that is set by the team, see `verdeckt_koerper` in `figur/teile.json` for the examples). Hats: the inner space must be **at least 1.03 × the head radius**, the lower edge at most ~0.3 × radius above the head centre. Check your hat with the included hairstyle `Hair_short` (the preview does this): **no hair poking through**.
- **Rigging (skeleton).** Each mesh is **parented to `Player`** with an **Armature modifier** (the **last** modifier). Weights: vertex groups named like the bones, **at most 4 influences per vertex, sum = 1, no vertex without weight**. Rigid parts (hats, glasses): weight 1.0 on `Head`. Held items: 1.0 on `hand_r` / `hand_l`. Clothes: transfer the weights from the body with *Data Transfer* (only trunk and leg bones; no arm weights for skirts and tails). The template `vorlage_hut.blend` contains a fully weighted example.
- **Held items** are modelled **in their carry pose**: pick the action `CarryR_Cup_Loop` (cup), `CarryR_Tool_Loop` (tool), `CarryR_Phone_Loop` (phone), `CarryL_Clipboard_Loop` or `CarryL_Roll_Loop` in the base file's armature to see the hand. Steam over a cup: an Empty `Steam_<id>` parented to the hand bone (see `Held_coffee`).
- **Polygon budget** (triangles *after* Solidify, checked by `check_part.py`): Acc 7000 · Bottom 17200 · Hair 72600 · Hat 7400 · Held 250 · HeldL 250 · Prop 550 · Shoes 10300 · Top 32800 · Under 20400. These are upper limits, not goals. Most good parts stay far below (hat ≈ 3000, backpack 2400, cup 194).
- **Applied transforms:** location 0, rotation 0, scale 1 (Apply → All Transforms). No other modifiers than Solidify and Armature unless there is a reason.
- **Naming** (very important, the game finds parts by name):
  - file `figur/teile/<Slot>_<id>.blend`, e.g. `Hat_beret.blend`. Slot = `Hat`, `Top`, `Bottom`, `Shoes`, `Acc` (glasses, scarf, backpack, belt …), `Held` (right hand), `HeldL` (left hand), `Hair`, `Under` (shirt under other tops), `Prop`. `<id>` = lower case letters and digits, **no underscore** and not the beginning of another id.
  - the collection in the file has **the same name** as the file (`Hat_beret`);
  - objects `<Slot>_<id>_<Part>`, e.g. `Hat_beret_Main`, `Hat_beret_Band` (the part name starts with a capital letter);
  - **no `.001` suffixes** (rename duplicates).
- **Hair styles** also need a variant without the top of the head for hats (`…Hat`, see `Hair_short`). Hats are checked against that variant.
- **Only your own files.** Do not copy parts of other contributions or of the example parts without saying so in the pull request.

### 3. Changes to the base (`figur/basis.blend`)

The base contains the body, the skeleton and **all animations**. Improvements there are welcome (a better shoulder weight map, a smoother animation, a fixed seam), but a change affects **every part** and every animation of the game. Therefore:

- open an **issue first** ("Improvement base") and describe **what, why, and what it changes**;
- one change per pull request, no unrelated edits, **never** rename bones, objects or actions;
- the check then runs on **all** parts, and the team reviews base changes **separately** and more strictly. They may be declined or reworked by the team.

### 4. Rules of conduct

Be kind. Assume good intent. No harassment, no discrimination, no offensive or adult content – the game is for all ages. Decisions about the style and about what goes into the game are made by the maintainer.

### 5. Legal in one paragraph

You keep the copyright of your work. You give the project a non-exclusive, perpetual right to use it in the game (see [CLA](CLA.md)); accepted parts are free in the base game; you get a credit. The base character, templates and example parts stay under the [LICENSE](LICENSE.md) – you may not use them elsewhere.

---

## Deutsch

Danke, dass du dem kleinen Ingenieur aus *Pioneer Builders* neue Kleidung baust! Angenommene Teile kommen **kostenlos ins Grundspiel**, und dein Name steht in den **Credits** (Kategorie *Community*).

Bitte lies vorher die [LICENSE](LICENSE.md) (was du mit den Dateien tun darfst) und die [CLA](CLA.md) (wozu du mit einem Beitrag zustimmst). Fragen? Im Discord: <https://discord.gg/MexpXbz2g4> (Kanal *Modding & Blender*).

### 1. So läuft es

1. **Idee:** Eröffne ein Issue („Neues Teil“) oder sag im Discord Bescheid, damit niemand dasselbe doppelt baut. Bei kleinen Teilen kannst du auch einfach loslegen.
2. **Bauen:** Repository forken, eine Vorlage kopieren, Teil modellieren ([Schritt für Schritt in der README](README.md#deutsch)).
3. **Prüfen:** `tools/check_part.py` lokal laufen lassen – es muss mit `ERGEBNIS: OK` enden. Vorschaubild mit `tools/render_preview.py`.
4. **Pull Request:** ein Teil (oder eine Verbesserung) je Pull Request. Formular ausfüllen, **CLA-Haken setzen** und den **Namen für die Credits** angeben.
5. **Automatische Prüfung:** GitHub führt dieselbe Prüfung aus und rendert ein Vorschaubild (auf der Seite des Laufs herunterladen: Artifact *preview-and-log*). Alles, was als Fehler markiert ist, bitte beheben.
6. **Durchsicht:** Das Team schaut auf Stil, Passform und Qualität. Änderungswünsche sind normal und keine Ablehnung. Wir antworten, sobald wir können.
7. **Angenommen:** Das Team übernimmt dein Teil ins Spiel (kostenlos, Grundspiel) und trägt deinen Namen in die Credits ein. Katalog, Farben, Übersetzungen und die Prüfung mit allen Hüten/Frisuren/Posen übernimmt das Team.

**Nicht jeder Beitrag kann angenommen werden** (Stil, Qualität, Umfang des Spiels). Wir sagen dir immer, warum.

### 2. Stil-Anleitung – der „Bilderbuch-Chibi“-Look

Die Figur ist ein gemütlicher, weicher, runder Chibi. Alles soll wie Spielzeug oder eine Bilderbuch-Illustration wirken.

- **Rund und weich.** Keine scharfen Kanten, keine Spitzen, keine realistischen oder „Superhelden“-Proportionen. Harte Kanten abrunden (Bevel), denk an ein Plüschtier.
- **Proportionen.** Die Figur ist in Blender-Einheiten etwa **1,01 m** hoch und blickt nach **−Y**. Der Kopf ist riesig (Kopf zu Körper etwa 1 : 1,5, rund 2,5 Köpfe hoch). Kopfmitte etwa z = 0,81 m, Kopfradius 0,215 m. Arme kurz, Hände wie Fäustlinge, Füße kleine Stiefel. Bau dein Teil auf die Figur – verändere die Figur nicht.
- **Umrisse.** Im Spiel bekommt jede Figur einen dunklen Umriss an der Silhouette (Toon-Shader). Darum: **klare, geschlossene Silhouetten**; keine dünnen schwebenden Teile, haarfeinen Spitzen und winzigen Details (unter etwa 1 cm verschwinden oder flackern sie). Ein gutes Teil erkennt man als schwarze Fläche, wie ein Spiel-Symbol.
- **Farben und Materialien.** Nur ein **Principled BSDF** (Farbe, Rauheit, Metallisch). Weiche, freundliche, leicht warme Farben; kein reines Schwarz oder Weiß; Stoff matt, Metall/Kunststoff darf glänzen. Materialname = `M_<Objektname>`. Das Objekt mit der Endung `Main` (z. B. `Hat_beret_Main`) ist der **Teil, den die Spielerin im Spiel umfärbt**; alles andere (Knöpfe, Bänder, Gläser) behält die Materialfarbe – wähle diese Farben mit Bedacht.
- **Keine Bilder oder Texturen**, außer sie sind **dein eigenes Werk** und winzig (höchstens 512 px, in die Datei gepackt). Prozedurale Materialien sind besser. Fremde Bilder, Fotos, Pinsel oder Texturen werden nicht angenommen. Die Prüfung lehnt unbekannte Bilder ab.
- **Stoffdicke.** Kleidung darf nicht „aufgemalt“ wirken. Jede Hülle mit offenen Rändern bekommt einen **Solidify**-Modifikator (Dicke etwa **6–11 mm**, *Gleichmäßige Dicke* **aus**), **vor** dem Armature-Modifikator. Bündchen und Säume etwas dicker und abstehend.
- **Passform.** Kleidung sitzt einige Millimeter über dem Körper. Das Spiel blendet verdeckte Körperteile aus (legt das Team fest; bei den Beispielen siehe `verdeckt_koerper` in `figur/teile.json`). Hüte: Innenraum **mindestens 1,03 × Kopfradius**, Unterkante höchstens etwa 0,3 × Radius über der Kopfmitte. Prüfe deinen Hut mit der mitgelieferten Frisur `Hair_short` (die Vorschau tut das): **kein Haar sticht durch**.
- **Skelett-Anbindung (Rigging).** Jedes Mesh hat **Parent `Player`** und einen **Armature-Modifikator** (als **letzter** Modifikator). Gewichte: Vertex-Gruppen mit den Knochennamen, **höchstens 4 Einflüsse je Punkt, Summe 1, kein Punkt ohne Gewicht**. Starre Teile (Hüte, Brillen): Gewicht 1,0 an `Head`. Gegenstände in der Hand: 1,0 an `hand_r` / `hand_l`. Kleidung: Gewichte per *Data Transfer* vom Körper übertragen (nur Rumpf- und Beinknochen; keine Armgewichte bei Röcken und Schößen). Die Vorlage `vorlage_hut.blend` enthält ein fertig gewichtetes Beispiel.
- **Gegenstände in der Hand** werden **in ihrer Trage-Haltung** modelliert: wähle am Skelett der Basis die Aktion `CarryR_Cup_Loop` (Becher), `CarryR_Tool_Loop` (Werkzeug), `CarryR_Phone_Loop` (Handy), `CarryL_Clipboard_Loop` oder `CarryL_Roll_Loop`, um die Hand zu sehen. Dampf über einem Becher: ein Empty `Steam_<id>` mit Parent am Handknochen (siehe `Held_coffee`).
- **Polygon-Budget** (Dreiecke *nach* Solidify, geprüft von `check_part.py`): Acc 7000 · Bottom 17200 · Hair 72600 · Hat 7400 · Held 250 · HeldL 250 · Prop 550 · Shoes 10300 · Top 32800 · Under 20400. Das sind Obergrenzen, keine Ziele. Gute Teile bleiben meist weit darunter (Hut ≈ 3000, Rucksack 2400, Becher 194).
- **Angewendete Transformationen:** Position 0, Drehung 0, Skalierung 1 (Anwenden → Alle Transformationen). Keine anderen Modifikatoren als Solidify und Armature, außer es gibt einen Grund.
- **Namen** (sehr wichtig, das Spiel findet Teile am Namen):
  - Datei `figur/teile/<Platz>_<id>.blend`, z. B. `Hat_beret.blend`. Platz = `Hat`, `Top`, `Bottom`, `Shoes`, `Acc` (Brille, Schal, Rucksack, Gürtel …), `Held` (rechte Hand), `HeldL` (linke Hand), `Hair`, `Under` (Hemd unter anderen Oberteilen), `Prop`. `<id>` = Kleinbuchstaben und Ziffern, **kein Unterstrich** und nicht der Anfang einer anderen ID.
  - Die Sammlung (Collection) in der Datei heißt **genauso wie die Datei** (`Hat_beret`);
  - Objekte `<Platz>_<id>_<Teil>`, z. B. `Hat_beret_Main`, `Hat_beret_Band` (Teilname beginnt mit Großbuchstaben);
  - **keine `.001`-Endungen** (Duplikate umbenennen).
- **Frisuren** brauchen zusätzlich eine Variante ohne Oberkopf für Hüte (`…Hat`, siehe `Hair_short`). Hüte werden gegen diese Variante geprüft.
- **Nur eigene Dateien.** Kopiere keine Teile anderer Beiträge oder der Beispiel-Teile, ohne es im Pull Request zu sagen.

### 3. Änderungen an der Basis (`figur/basis.blend`)

Die Basis enthält Körper, Skelett und **alle Animationen**. Verbesserungen daran sind willkommen (bessere Schultergewichte, weichere Animation, eine behobene Naht), aber jede Änderung wirkt auf **jedes Teil** und jede Animation des Spiels. Deshalb:

- zuerst ein **Issue** („Verbesserung Basis“): **was, warum und was sich dadurch ändert**;
- eine Änderung je Pull Request, nichts Unzusammenhängendes, Knochen, Objekte und Aktionen **nie** umbenennen;
- die Prüfung läuft dann über **alle** Teile, und das Team prüft Änderungen an der Basis **gesondert** und strenger. Sie können abgelehnt oder vom Team überarbeitet werden.

### 4. Umgangsregeln

Sei freundlich und geh von guten Absichten aus. Keine Belästigung, keine Diskriminierung, keine anstößigen oder nicht jugendfreien Inhalte – das Spiel ist für alle Altersgruppen. Entscheidungen über Stil und darüber, was ins Spiel kommt, trifft der Maintainer.

### 5. Rechtliches in einem Absatz

Das Urheberrecht an deinem Werk behältst du. Du gibst dem Projekt ein nicht-exklusives, unbefristetes Nutzungsrecht im Spiel (siehe [CLA](CLA.md)); angenommene Teile sind im Grundspiel kostenlos; du bekommst eine Namensnennung. Basisfigur, Vorlagen und Beispiel-Teile bleiben unter der [LICENSE](LICENSE.md) – du darfst sie nicht anderswo verwenden.
