# GymTracker – Trainingstagebuch

Eine Web-App für Krafttraining, Gewichtheben und Bodybuilding. Sie führt dich Schritt für Schritt durchs Training: erst Aufwärmen, dann Satz für Satz mit automatischem Pausen-Countdown. Alles läuft im Browser, ohne Anmeldung und ohne Server, und lässt sich auf dem Handy wie eine App installieren. Sie funktioniert auch offline im Studio.

**Sprachen:** Deutsch · English · Türkçe · Español · العربية

| Start | Geführtes Training | Pause | Pläne | Statistik |
|---|---|---|---|---|
| ![Start](docs/start.png) | ![Training](docs/training.png) | ![Pause](docs/pause.png) | ![Pläne](docs/plaene.png) | ![Statistik](docs/statistik.png) |

<sub>Screenshots mit Beispieldaten.</sub>

## Funktionen

- **Geführtes Training:** Aufwärm-Countdown (Standard: 15 Minuten Laufband), danach jeder Satz mit großen ± Feldern für Gewicht und Wiederholungen. „Satz erledigt“ startet sofort die Pause, mit Countdown-Ring, Ton und Vibration. Zwischen den Übungen gibt es eine eigene, längere Pause, und das nächste Gerät wird angezeigt. Wer lieber eine Tabelle hat, schaltet auf die Listenansicht. Übungen auf Zeit und Cardio haben eine eingebaute Stoppuhr, und ein versehentlich bestätigter Satz lässt sich mit Sicherheitsabfrage zurücknehmen. Cardio-Übungen stehen immer an erster Stelle.
- **Standardprogramme nach Kategorie (Anfänger · Normal · Profi):** 2-Tage Oberkörper-Fokus (Bauch in jedem Training, Beine mit zwei Geräten), Ganzkörper A/B, 3er-Split (Brust & Bizeps · Rücken, Schultern & Trizeps · Beine & Bauch), 4er-Split, Ober-/Unterkörper sowie Push/Pull/Beine. Sätze, Wiederholungen und Pausen richten sich nach Ziel und Kategorie; jeder Plan zeigt seine Kategorie als Abzeichen. Die Reihenfolge der Pläne lässt sich verschieben.
- **Ziele:** Muskelaufbau, Maximalkraft, Fitness & Gesundheit, Fettabbau, Kraftausdauer. Dazu Richtwerte für Kalorien und Protein und eine Steigerungsempfehlung bei jedem Satz.
- **Training wird zum Plan:** Wer im Training Übungen ergänzt, umstellt oder ohne Plan trainiert, kann das Ergebnis danach als neuen Plan speichern oder den bestehenden Plan aktualisieren.
- **Dauer je Programm:** geschätzt aus Aufwärmen, Sätzen, Pausen, Gerätewechsel und einem einstellbaren Zeitpuffer; während des Trainings als „noch ca. …“.
- **Geräte:** 52 Übungen mit gezeichneten Geräteabbildungen. Eigenes Foto vom Gerät (Kamera oder Galerie), Geräteeinstellung (z. B. „Sitz 4“) und Notizen sind möglich. Freihanteln lassen sich ausblenden („nur Maschinen & Seilzug“); die App ersetzt sie dann automatisch.
- **Fortschritt:** Verlauf, geschätztes Maximalgewicht (1RM), Volumen pro Woche, Sätze pro Muskelgruppe, Körpergewicht, Bestwerte, 1RM- und Scheibenrechner.
- **Daten:** gespeichert im Browser (localStorage). Backup als JSON-Datei inklusive Gerätefotos (auf dem Handy direkt in Dropbox, Drive oder Dateien sichern), Wiederherstellung auch aus Cloud-Speichern, CSV-Export der Sätze.

## Benutzen

Nach dem Veröffentlichen (siehe unten) ist die App unter `https://<dein-name>.github.io/gymtracker/` erreichbar.

**Auf dem Handy installieren**
- Android (Chrome): Menü ⋮ → „App installieren“ bzw. „Zum Startbildschirm hinzufügen“.
- iPhone (Safari): Teilen-Symbol → „Zum Home-Bildschirm“.

> **Wichtig:** Die Daten liegen nur in dem Browser, in dem du trainierst. Mach ab und zu unter **Daten** (Icon oben rechts) **→ Backup herunterladen** eine Sicherung. Mit „Backup laden“ ziehst du die Daten auf ein anderes Gerät um.

## Android- und iOS-App

Im Ordner `mobile/` liegt dieselbe App als Android- und Xcode-Projekt ([Capacitor](https://capacitorjs.com)). Nötig sind Node 24, für Android das Android SDK und Java 21, für iOS ein Mac mit Xcode 27.

```bash
cd mobile
npm ci
npm run sync                     # baut www/ und überträgt es in beide Projekte
npx cap open android             # oder: npx cap open ios
```

- **Version:** nur in `mobile/package.json` ändern; `npm run sync` übernimmt sie. Jede Einreichung braucht eine höhere Version.
- **Automatisch bauen:** Der Workflow `.github/workflows/apps.yml` baut beide Apps und prüft sie auf Emulator und Simulator. Von Hand gestartet lädt er die iOS-App zu TestFlight hoch.
- **Secrets dafür (Settings → Secrets and variables → Actions):** Android `ANDROID_KEYSTORE_BASE64`, `ANDROID_KEYSTORE_PASSWORD`; iOS `ASC_KEY_ID`, `ASC_ISSUER_ID`, `ASC_KEY_P8`, `APPLE_TEAM_ID`.
- **Store-Texte und Bilder:** `mobile/store/texte.py` und `mobile/store/bilder.py`.
- **Besonderheiten der App** (Mitteilungen, Datei-Sicherung, Teilen): `mobile/src/native.js`.

## Auf GitHub veröffentlichen

1. Neues Repository anlegen, z. B. `gymtracker`, und diesen Ordner hochladen (oder per `git push`).
2. Im Repository: **Settings → Pages → Build and deployment → Source: „GitHub Actions“**.
3. Fertig. Bei jedem Push auf `main` baut der Workflow `.github/workflows/pages.yml` die App und veröffentlicht sie. Den Fortschritt siehst du unter **Actions**.

## Entwicklung

Die App ist eine einzige HTML-Datei ohne Abhängigkeiten. Bearbeitet werden die Quellen in `src/`:

| Datei | Inhalt |
|---|---|
| `src/app.html` | Oberfläche, Logik, Styles |
| `src/i18n.js` | alle Texte in 5 Sprachen (`[de, en, tr, es, ar]`) und Übungsnamen |
| `build.py` | setzt beides zu `index.html` zusammen |
| `datenschutz.html` | Datenschutzerklärung und Kontakt, auch für die Stores |
| `sw.js`, `manifest.webmanifest`, `icons/` | Installierbarkeit und Offline-Modus |

```bash
python3 build.py                 # baut index.html
python3 -m http.server 8000      # dann http://localhost:8000 öffnen
python3 build.py --artifact      # Variante ohne PWA-Teile (dist/)
```

Nach Änderungen, die Nutzer sofort bekommen sollen, in `sw.js` die Konstante `VERSION` erhöhen.

**Neue Sprache:** in `src/i18n.js` jedem Eintrag eine Spalte anhängen und in `src/app.html` die Tabellen `LI`/`LOC` sowie die Sprachauswahl ergänzen.

## Hinweise

Kalorien-, Protein- und Trainingsempfehlungen sind grobe Richtwerte und ersetzen keine ärztliche oder trainerische Beratung. Die Geräteabbildungen sind vereinfachte Symbole.

## Lizenz

[MIT](LICENSE)
