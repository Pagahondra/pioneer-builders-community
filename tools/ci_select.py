#!/usr/bin/env python3
"""CI-Hilfe: welche Dateien wurden geändert, was muss geprüft werden? / CI helper: which files changed, what must be checked?

    python3 tools/ci_select.py <base-sha> <head-sha> <ausgabe-ordner>

Schreibt in den Ausgabe-Ordner: parts.txt (zu prüfende .blend-Dateien, eine je Zeile), templates.txt (Vorlagen), render.txt (Teile für die
Vorschau, höchstens 6), mode.txt (`changed` | `all` | `none`), problems.txt (Regelverstöße wie .blend am falschen Ort, zu große Dateien).
Regeln / rules: Änderung an figur/basis.blend, tools/check_part.py oder den Vorlagen → alle Teile prüfen (`all`); sonst nur geänderte/neue Teile.
"""
import os
import subprocess
import sys

ZERO = "0" * 40
MAX_MB = 20          # einzelne Datei (basis.blend ist ≈ 9 MB) / single file limit (the base is about 9 MB)
MAX_RENDER = 6


def git(*a):
    return subprocess.run(["git", *a], check=True, capture_output=True, text=True).stdout


def changed(base, head):
    if base and base != ZERO:
        try:
            return git("diff", "--name-only", "--diff-filter=ACMR", base, head).split("\n")
        except subprocess.CalledProcessError:
            pass   # Basis-Commit unbekannt (z. B. Force-Push): alles prüfen / unknown base commit: check everything
    return git("ls-files").split("\n")


def main():
    base, head, out = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    files = [f for f in changed(base, head) if f]
    all_parts = sorted(f for f in git("ls-files").split("\n") if f.startswith("figur/teile/") and f.endswith(".blend"))
    templates = sorted(f for f in git("ls-files").split("\n") if f.startswith("figur/vorlage_") and f.endswith(".blend"))
    problems = []
    for f in files:
        if not os.path.isfile(f):
            continue
        if f.endswith(".blend") and not (f in ("figur/basis.blend", "figur/animationen.blend") or (f.startswith("figur/vorlage_") and f.count("/") == 1)
                                         or (f.startswith("figur/teile/") and f.count("/") == 2)):
            problems.append("%s: .blend-Dateien gehören nach figur/teile/ (Teile) / .blend files belong in figur/teile/" % f)
        if f.startswith("figur/teile/") and f.endswith(".blend1"):
            problems.append("%s: Blender-Sicherungsdatei nicht committen / do not commit Blender backup files" % f)
        if os.path.getsize(f) > MAX_MB * 1024 * 1024:
            problems.append("%s: Datei größer als %d MB / file larger than %d MB" % (f, MAX_MB, MAX_MB))
    everything = any(f in ("figur/basis.blend", "tools/check_part.py") or f.startswith("figur/vorlage_") for f in files)
    parts = [f for f in files if f.startswith("figur/teile/") and f.endswith(".blend") and f.count("/") == 2]
    if everything:
        mode, parts, tmpl = "all", all_parts, templates
    elif parts:
        mode, tmpl = "changed", []
    else:
        mode, tmpl = "none", []
    render = parts if mode == "changed" else []
    write = lambda name, items: open(os.path.join(out, name), "w", encoding="utf-8").write("\n".join(items) + ("\n" if items else ""))
    write("parts.txt", parts)
    write("templates.txt", tmpl)
    write("render.txt", render[:MAX_RENDER])
    write("mode.txt", [mode])
    write("problems.txt", problems)
    print("mode=%s parts=%d templates=%d problems=%d" % (mode, len(parts), len(tmpl), len(problems)))


main()
