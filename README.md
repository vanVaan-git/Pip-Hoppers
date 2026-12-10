# Pip Hopper

Ein Sprungspiel für Handy und Browser: Pip, ein Vogel mit Fliegerbrille, hüpft von Plattform zu Plattform immer höher, weicht Gegnern aus oder schießt sie ab, sammelt Münzen und schaltet damit neue Charaktere frei.

**Spielen:** `https://<dein-github-name>.github.io/pip-hopper/` (nach dem Einrichten von GitHub Pages, siehe unten)

## Steuerung

| | Handy mit Sensor | ohne Sensor / Desktop |
|---|---|---|
| Lenken | Handy neigen | links/rechts gedrückt halten, oder Pfeiltasten |
| Schießen | irgendwo tippen | Feuerknopf (zielt automatisch), oder Leertaste |
| Pause | Pause-Knopf oben rechts / Zurück | Esc |

Unter *Einstellungen → Steuerung → Lenken* lässt sich zwischen **Auto**, **Neigen** und **Touch** wählen.
Auf dem **iPhone** fragt Safari beim ersten Tippen auf „Spielen“, ob das Spiel die Bewegung nutzen darf – mit *Erlauben* funktioniert Neigen.

## Als App installieren (ohne App Store)

- **iPhone (Safari):** Seite öffnen → Teilen → *Zum Home-Bildschirm*
- **Android (Chrome):** Seite öffnen → Menü ⋮ → *App installieren* bzw. *Zum Startbildschirm hinzufügen*

Danach startet das Spiel im Vollbild und funktioniert auch offline.

## Inhalt

- 12 spielbare Charaktere mit eigenen Projektilen (Samen, Eicheln, Laser-Knochen, Sporen-Kugeln, Zuckerperlen)
- 5 Gegner: Stachi, Panzerkäfer, Hornisse, Gewitterwolke (wirft Blitze), Wirbel (zieht dich an, nicht besiegbar)
- Münzen alle 500 m, 10 Münzen schalten einen Charakter frei
- Testmodus bis 2000 m für gesperrte Charaktere (keine Münzen, kein Rekord)
- Federn, Raketen, Schilde; bewegliche, zerbrechliche und verschwindende Plattformen
- Selbst komponierte Chiptune-Musik und Soundeffekte (per Web Audio erzeugt), Lautstärke und Vibration einzeln einstellbar

Alle Grafiken sind eigene SVG-Dateien in `src/gfx/`, Musik und Sounds werden im Code erzeugt.

## GitHub Pages einrichten

1. Neues Repository `pip-hopper` auf GitHub anlegen (öffentlich).
2. Alle Dateien dieses Ordners hochladen (*Add file → Upload files*, Ordner per Drag & Drop).
3. *Settings → Pages → Build and deployment*: Source **Deploy from a branch**, Branch **main**, Ordner **/ (root)** → *Save*.
4. Nach ca. 1 Minute ist das Spiel unter `https://<dein-github-name>.github.io/pip-hopper/` erreichbar.

## Projektaufbau

```
index.html             fertige Web-Version (wird gebaut, nicht von Hand bearbeiten)
manifest.webmanifest   App-Infos für „Zum Home-Bildschirm“
sw.js                  Service Worker (offline spielbar)
icons/                 App-Icons
gfx/                   Kopie der Grafiken (Referenz)
src/
  index.template.html  HTML/CSS aller Bildschirme
  js/                  Spielcode, in dieser Reihenfolge zusammengefügt:
    00_core.js         Canvas, Skalierung, Sprites
    10_data.js         Register: CHARACTERS, PROJECTILES, ENEMIES, Grafikgrößen
    20_save.js         Speichersystem (Münzen, Freischaltungen, Rekord, Einstellungen)
    30_audio.js        Musik, Soundeffekte, Vibration
    40_input.js        Neigen, Touch-Lenkung, Feuerknopf, Tastatur
    50_game.js         Spiel-Logik (Plattformen, Münzen, Gegner, Projektile, Testmodus)
    60_render.js       Zeichnen
    70_ui.js           Menüs, Dialoge, Zurück-Taste
    90_main.js         Hauptschleife
  gfx/                 alle SVG-Grafiken
tools/
  build_web.py         baut index.html + PWA-Dateien aus src/
  gen_gfx.py           erzeugt die SVG-Grafiken
  android/             baut die Android-APK ohne Android-SDK (nur Python 3 + `cryptography`)
```

### Neue Inhalte hinzufügen

- **Charakter:** SVG nach `src/gfx/` legen, Größe in `GFX` und einen Eintrag in `CHARACTERS` (`src/js/10_data.js`) ergänzen.
- **Gegner:** Eintrag in `ENEMIES` mit `hp`, `r`, `pts`, `stomp`, `shootable`, `minHeight`, `init()` und `update()`.
- Danach `python3 tools/build_web.py` ausführen und `index.html` hochladen.

### Android-APK bauen

```
python3 tools/android/build_apk.py build/PipHopper.apk --vcode 5
```

Beim ersten Mal wird ein neuer Signaturschlüssel `tools/android/signing_key.pem` erzeugt. **Diesen nie hochladen** (steht in `.gitignore`). Eine mit einem neuen Schlüssel signierte APK lässt sich nicht als Update über eine Version mit anderem Schlüssel installieren.
