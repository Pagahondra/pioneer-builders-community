![Pioneer Builders – Brücken bauen mit echter Statik · Build bridges with real engineering](docs/img/banner.jpg)

# Pioneer Builders – Community Character Kit

[English](#english) | [Deutsch](#deutsch)

> [!WARNING]
> **Character rework in progress (December 2026).** The character is being rebuilt from the ground up: body first, then a new,
> leaner skeleton with new animations, then the clothes. The base in this repo changes with every round, and the pictures below
> still show the old character. **Please hold off on new parts until this note says the new base is ready** – otherwise your part
> may no longer fit. Ideas and sketches are welcome any time on [Discord](https://discord.gg/MexpXbz2g4).
>
> **Die Spielfigur wird überarbeitet (Dezember 2026).** Sie wird gerade von Grund auf neu gebaut: zuerst der Körper, danach ein neues,
> schlankeres Skelett mit neuen Animationen, zuletzt die Kleidung. Die Basis hier ändert sich mit jeder Runde, die Bilder unten zeigen
> noch die alte Figur. **Bitte mit neuen Teilen warten, bis hier steht, dass die neue Basis fertig ist** – sonst passt dein Teil
> später nicht mehr. Ideen und Skizzen sind auf [Discord](https://discord.gg/MexpXbz2g4) jederzeit willkommen.

![The little engineer in the game look: hard hat, hoodie, cargo trousers, boots, backpack and hammer – front, three-quarter and back view](docs/img/look_hardhat.png)
![The same engineer in the game look with a beanie, T-shirt and a coffee cup – front, three-quarter and back view](docs/img/look_beanie.png)
![Close-up of the head: short hair without a hat, with the beanie and with the hard hat](docs/img/look_head.png)

*Rendered in the in-game look (toon shader, outlines, storybook light) with the example parts of this kit. / Im Spiel-Look gerendert (Toon-Shader, Umrisse, Bilderbuch-Licht) mit den Beispiel-Teilen dieses Kits.*

---

## English

**Pioneer Builders** is a cosy bridge-building game in which you design bridges and calculate their statics like a real engineer. The player is a little chibi engineer – and you can **design clothes, hats, shoes, backpacks and tools for them in Blender**.

This repository contains everything you need:

- the **base character** (body, skeleton with 67 bones, 40 animations),
- two **templates** for a new part,
- **example parts** to learn from,
- a **checker** (`tools/check_part.py`) and a **preview renderer** (`tools/render_preview.py`),
- the rules: [CONTRIBUTING](CONTRIBUTING.md) (style guide), [LICENSE](LICENSE.md), [CLA](CLA.md).

> **Please note:** this is **not an open-source project**. The files may be used to prepare contributions for Pioneer Builders, not elsewhere – see [LICENSE.md](LICENSE.md). Accepted contributions go **free into the base game** and you are named in the **credits**.

**Questions, ideas, feedback:** Discord <https://discord.gg/MexpXbz2g4> (channel *Modding & Blender*).

### What is inside

| Path | Content |
|---|---|
| `figur/basis.blend` | the base: body, face, skeleton `Player`, all animations, preview camera |
| `figur/vorlage_neues_teil.blend` | empty template for any part (instructions in the text block `ANLEITUNG`) |
| `figur/vorlage_hut.blend` | template with a finished, weighted example hat |
| `figur/teile/*.blend` | the example parts (below) – each file links the body and skeleton from `basis.blend` |
| `figur/teile.json` | list of the example parts (dependencies, which body parts they hide) |
| `tools/check_part.py` | checks a part (names, skeleton, weights, cloth thickness, polygon budget …) |
| `tools/render_preview.py` | renders a preview image of the figure wearing your part |
| `docs/CHARACTER.md` | structure, slots, bones, actions |

Example parts (`figur/teile/`):

| Slot | Parts |
|---|---|
| Hat | `Hat_beanie` (beanie), `Hat_hardhat` (hard hat) |
| Top | `Under_short` (T-shirt), `Top_hoodie` (hoodie) |
| Bottom | `Bottom_cargo` (cargo trousers) |
| Shoes | `Shoes_boots` (boots) |
| Back | `Acc_backpack` (backpack) |
| Hand | `Held_hammer` (hammer), `Held_coffee` (coffee cup with steam socket) |
| Hair | `Hair_short` (short hair, with the variant for hats – so hat makers can test for hair poking through) |

### Quick start

1. **Install Blender 5.2 LTS** (free, <https://www.blender.org/download/>; we use **5.2.4**). Files saved with an older version may not open, and files saved with a newer one may not open for us.
2. **Get the files.** Click **Fork** on GitHub, then `git clone` your fork. (Or download the ZIP – but **keep the folder structure**, the parts link to `../basis.blend` with a relative path.)
3. **Copy a template** to `figur/teile/` and name it `<Slot>_<id>.blend`, for example copy `figur/vorlage_hut.blend` to `figur/teile/Hat_beret.blend`. Naming rules: [CONTRIBUTING](CONTRIBUTING.md#english).
4. **Open it in Blender.** You see the body and skeleton (linked from the base, grey – look, do not change). Read the text block `ANLEITUNG` (open the *Scripting* workspace or a text editor), rename the collection to your part name, and model.
5. **Check it:**
   ```
   blender -b --python-exit-code 1 -P tools/check_part.py -- figur/teile/Hat_beret.blend
   ```
   (On Windows: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b …`.) It must end with `RESULT: OK`. Errors are printed in German and English.
6. **Render a preview** (optional but nice for the pull request):
   ```
   blender -b --python-exit-code 1 -P tools/render_preview.py -- --part figur/teile/Hat_beret.blend --out preview.png
   ```
   Shows front, side and back with the default outfit (T-shirt, cargo trousers, boots, short hair; under a hat the hair's hat variant). Options: `--views head,head2` (close-ups), `--pose CarryR_Tool_Loop`, `--hide Body_UpperArm,Body_LowerArm` (long sleeves).
7. **Pull request:** commit your file, push to your fork, open a pull request to this repository. Fill out the form, tick the **CLA** box, write the **name for the credits**. GitHub checks your part automatically and renders a preview (on the run page, artifact *preview-and-log*).

No Git? You can also use GitHub's web page: *Add file → Upload files* in your fork, folder `figur/teile/`.

### What happens to your contribution

The team reviews it (style, fit, quality). Accepted parts are added to the game **for free**, with your name in the in-game **credits** and in [CREDITS.md](CREDITS.md). Changes to `basis.blend` are welcome but need a reason and are reviewed separately. Details: [CONTRIBUTING.md](CONTRIBUTING.md).

---

## Deutsch

**Pioneer Builders** ist ein gemütliches Brückenbau-Spiel, in dem du Brücken entwirfst und ihre Statik wie ein echter Ingenieur berechnest. Die Spielfigur ist ein kleiner Chibi-Ingenieur – und du kannst **Kleidung, Hüte, Schuhe, Rucksäcke und Werkzeug für ihn in Blender gestalten**.

Dieses Repository enthält alles, was du dafür brauchst:

- die **Basisfigur** (Körper, Skelett mit 67 Knochen, 40 Animationen),
- zwei **Vorlagen** für ein neues Teil,
- **Beispiel-Teile** zum Lernen,
- einen **Prüfer** (`tools/check_part.py`) und einen **Vorschau-Renderer** (`tools/render_preview.py`),
- die Regeln: [CONTRIBUTING](CONTRIBUTING.md) (Stil-Anleitung), [LICENSE](LICENSE.md), [CLA](CLA.md).

> **Bitte beachten:** Das ist **kein Open-Source-Projekt**. Die Dateien dürfen genutzt werden, um Beiträge für Pioneer Builders vorzubereiten, nicht anderswo – siehe [LICENSE.md](LICENSE.md). Angenommene Beiträge kommen **kostenlos ins Grundspiel**, und du wirst in den **Credits** genannt.

**Fragen, Ideen, Rückmeldung:** Discord <https://discord.gg/MexpXbz2g4> (Kanal *Modding & Blender*).

### Was drin ist

| Pfad | Inhalt |
|---|---|
| `figur/basis.blend` | die Basis: Körper, Gesicht, Skelett `Player`, alle Animationen, Vorschau-Kamera |
| `figur/vorlage_neues_teil.blend` | leere Vorlage für jedes Teil (Anleitung im Textblock `ANLEITUNG`) |
| `figur/vorlage_hut.blend` | Vorlage mit fertig gewichtetem Beispiel-Hut |
| `figur/teile/*.blend` | die Beispiel-Teile (unten) – jede Datei verlinkt Körper und Skelett aus `basis.blend` |
| `figur/teile.json` | Liste der Beispiel-Teile (Abhängigkeiten, welche Körperteile sie verdecken) |
| `tools/check_part.py` | prüft ein Teil (Namen, Skelett, Gewichte, Stoffdicke, Polygon-Budget …) |
| `tools/render_preview.py` | rendert ein Vorschaubild der Figur mit deinem Teil |
| `docs/CHARACTER.md` | Aufbau, Plätze, Knochen, Aktionen |

Beispiel-Teile (`figur/teile/`):

| Platz | Teile |
|---|---|
| Hut | `Hat_beanie` (Mütze), `Hat_hardhat` (Bauhelm) |
| Oberteil | `Under_short` (T-Shirt), `Top_hoodie` (Hoodie) |
| Hose | `Bottom_cargo` (Cargohose) |
| Schuhe | `Shoes_boots` (Stiefel) |
| Rücken | `Acc_backpack` (Rucksack) |
| Hand | `Held_hammer` (Hammer), `Held_coffee` (Kaffeebecher mit Dampf-Sockel) |
| Frisur | `Hair_short` (kurze Haare, mit der Variante für Hüte – damit Hut-Bauer prüfen können, ob Haar durchsticht) |

### Schnellstart

1. **Blender 5.2 LTS installieren** (kostenlos, <https://www.blender.org/download/>; wir nutzen **5.2.4**). Mit älteren Versionen gespeicherte Dateien lassen sich evtl. nicht öffnen, mit neueren gespeicherte bei uns evtl. nicht.
2. **Dateien holen.** Auf GitHub **Fork** klicken, dann deinen Fork mit `git clone` holen. (Oder die ZIP laden – aber die **Ordnerstruktur beibehalten**, die Teile verlinken per relativem Pfad `../basis.blend`.)
3. **Vorlage kopieren** nach `figur/teile/` und `<Platz>_<id>.blend` nennen, z. B. `figur/vorlage_hut.blend` nach `figur/teile/Hat_beret.blend`. Namensregeln: [CONTRIBUTING](CONTRIBUTING.md#deutsch).
4. **In Blender öffnen.** Du siehst Körper und Skelett (aus der Basis verlinkt, grau – zum Ansehen, nicht zum Ändern). Lies den Textblock `ANLEITUNG` (Arbeitsbereich *Scripting* oder ein Text-Editor), benenne die Sammlung nach deinem Teil um und modelliere.
5. **Prüfen:**
   ```
   blender -b --python-exit-code 1 -P tools/check_part.py -- figur/teile/Hat_beret.blend
   ```
   (Unter Windows: `"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b …`.) Es muss mit `ERGEBNIS: OK` enden. Fehler stehen auf Deutsch und Englisch da.
6. **Vorschau rendern** (optional, aber schön für den Pull Request):
   ```
   blender -b --python-exit-code 1 -P tools/render_preview.py -- --part figur/teile/Hat_beret.blend --out vorschau.png
   ```
   Zeigt vorn, seitlich und hinten mit dem Standard-Outfit (T-Shirt, Cargohose, Stiefel, kurze Haare; unter einem Hut die Hut-Variante der Frisur). Optionen: `--views head,head2` (Nahaufnahmen), `--pose CarryR_Tool_Loop`, `--hide Body_UpperArm,Body_LowerArm` (lange Ärmel).
7. **Pull Request:** Datei committen, in deinen Fork pushen, Pull Request an dieses Repository öffnen. Formular ausfüllen, **CLA**-Haken setzen, **Namen für die Credits** angeben. GitHub prüft dein Teil automatisch und rendert eine Vorschau (auf der Seite des Laufs, Artifact *preview-and-log*).

Kein Git? Du kannst auch die GitHub-Webseite nehmen: *Add file → Upload files* in deinem Fork, Ordner `figur/teile/`.

### Was mit deinem Beitrag passiert

Das Team prüft ihn (Stil, Passform, Qualität). Angenommene Teile kommen **kostenlos** ins Spiel, mit deinem Namen in den **Credits** des Spiels und in [CREDITS.md](CREDITS.md). Änderungen an `basis.blend` sind willkommen, brauchen aber eine Begründung und werden gesondert geprüft. Einzelheiten: [CONTRIBUTING.md](CONTRIBUTING.md).

---

*© 2026 Simon Lesmeister. See / siehe [LICENSE.md](LICENSE.md).*
