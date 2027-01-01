<div align="center">

<img src="docs/icon.png" alt="DJ Gadget AI-Suite Pro app icon" width="128">

# 🎧 DJ Gadget AI-Suite Pro

### Dein Player ist ein Sampler. Hören. Loopen. Zerlegen. Nachfragen.

**Die kostenlose, quelloffene KI-Workstation für DJs, Producer und Musik-Creator, die auf deinem eigenen Rechner läuft.**
Bibliothek, Sampler, Stem-Trennung, Transkription, Melodie- & MIDI-Generator und ein auf Musik getunter lokaler LLM-Chat in einer App.

![Platform](https://img.shields.io/badge/macOS-12%2B-000000?style=for-the-badge&logo=apple)
![Apple Silicon](https://img.shields.io/badge/Apple%20Silicon-MLX%20%2B%20Metal-blue?style=for-the-badge)
![Intel](https://img.shields.io/badge/Intel-CPU%20%2B%20Torch-lightgrey?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-3.3.1-orange?style=for-the-badge)
![License](https://img.shields.io/badge/Lizenz-GPLv3-blue?style=for-the-badge)
![Local](https://img.shields.io/badge/läuft-100%25%20lokal-success?style=for-the-badge&logo=shield)

[English version](README.md)

<a href="https://youtube.com/shorts/aAOCQz_gQw0"><img src="https://img.youtube.com/vi/aAOCQz_gQw0/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – Promo-Video auf YouTube" width="400"></a>
<a href="https://youtube.com/shorts/QWyDC2p3mSE"><img src="https://img.youtube.com/vi/QWyDC2p3mSE/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – Video Sampler vs. DAW auf YouTube" width="400"></a><br>
<a href="https://youtube.com/shorts/avqqVecD8SA"><img src="https://img.youtube.com/vi/avqqVecD8SA/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – Video Funktionsüberblick auf YouTube" width="400"></a>
<a href="https://youtube.com/shorts/-uYlANiRsT8"><img src="https://img.youtube.com/vi/-uYlANiRsT8/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – Video Transkription auf YouTube" width="400"></a><br>
<a href="https://youtube.com/shorts/yqXjujhf3uw"><img src="https://img.youtube.com/vi/yqXjujhf3uw/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – Video Vocals entfernen auf YouTube" width="400"></a>

▶️ **Auf YouTube ansehen:** [Promo – BPM · Key · MIDI](https://youtube.com/shorts/aAOCQz_gQw0) · [2 Wege, ein Sample – Sampler vs. DAW](https://youtube.com/shorts/QWyDC2p3mSE) · [Kostenlose DJ- & Producer-App – Stems, Lyrics, MIDI, KI-Chat](https://youtube.com/shorts/avqqVecD8SA) · [Nie mehr abtippen – Video-Ton zu Text](https://youtube.com/shorts/-uYlANiRsT8) · [Vocals aus jedem Song entfernen – kostenlos und lokal](https://youtube.com/shorts/yqXjujhf3uw)

</div>

![DJ Gadget AI-Suite Pro – Player & Sampler](docs/screenshots/player-sampler.png)

<!-- TODO: kurzes GIF einfügen: Loop setzen, während die Playlist läuft → Save Loop → WAV liegt im Ordner -->

---

## ✨ Der Workflow

Du hörst deine Playlist und plötzlich passiert *dieser* Moment. Was jetzt?

1. **Hören → schneiden.** Loop setzen, während der Track weiterläuft, einmal klicken, und ein sauberes, am Grid ausgerichtetes WAV ist gespeichert. Kein Umweg über die DAW.
2. **Zerlegen.** Rechtsklick auf den Track und direkt an Stems AI senden: Vocals, Drums, Bass, Instrumentals, auch als Batch.
3. **Nachfragen.** Du hängst fest? Frag den eingebauten, auf Musik getunten LLM-Chat.
4. **Weitergehen.** Echter Webzugriff nötig? Verbinde einen MCP-Server mit dem llama.cpp-Chat (optional).
5. **Zu MIDI machen.** Erzeuge Melodien, Akkorde und Drums im Melody Lab oder wandle ein Sample in MIDI um. Transkribiere Songtexte aus einem Song oder Video.

Alles bleibt in einer App. Tracks wandern per Rechtsklick zwischen den Tabs.

## 🎛️ Der Sampler (im Player eingebaut)

Früher: Track in die DAW laden, schneiden, Downbeat suchen, aufs Grid ziehen, Fades setzen, bouncen.
Jetzt: Loop setzen, *Save Loop* klicken, fertig.

- **IN / OUT**-Punkte, während der Track weiterläuft (Tasten `I` / `O`)
- **🧲 Snap to Beat**: magnetisches Taktgitter, Loops landen auf dem Takt
- **✂️ Auto-Trim**: etwas schief geloopt? Die Loop-Punkte werden aufs Grid angepasst
- **Smart Loops**: Loops bis 32 Takte ab der aktuellen Position
- **🔁 Preview** und **➡️ Exit Loop** (phasenrein, ohne Sprung)
- **💾 Save Loop als WAV** mit **✨ Polish**: Normalisierung + Micro-Fades (keine Klicks)

## 🧰 Die Tabs

### 🔍 Playlist & BPM Analyzer
Ordner oder einzelne Dateien scannen und **BPM, Tonart (Camelot) und Länge** erhalten. Nach BPM-Bereich, Key oder Name sortieren und filtern. Mit einem BPM-Bereich (z. B. 160–190 für DnB) vermeidest du Halftime-Fehler. Trotzdem falsch? Rechtsklick → **BPM (2x)** oder **BPM (/2)**.

> ⚠️ **Aktiviere *Auto-Tag* vor dem Scan**, wenn BPM und Key in deine Dateien geschrieben werden sollen. Es werden nur diese beiden Felder angefasst, Artist, Titel, Album und Cover bleiben erhalten.

![Rechtsklick-Menü](docs/screenshots/context-menu.png)

Das Rechtsklick-Menü bietet außerdem **Details, Show in Finder, Rescan, Meta Editor, Stems AI und Transcribe**, damit Tracks ohne Neuladen zwischen den Tabs wandern.

### ✏️ Metadata Editor
Artist, Titel, Album, Tracknummer, BPM, Key und Camelot bearbeiten. Cover tauschen (auch bei WAV/AIFF), Rohdaten (Bitrate, ISRC, Encoder) über *Meta Details* ansehen, dann **Save**. Tags werden als ID3v2.3 geschrieben.

![Metadata Editor](docs/screenshots/metadata.png)

### ✂️ Stems AI
Demucs 4.1.0 mit MLX-Backend auf Apple Silicon. Vier Stems (Vocals, Drums, Bass, Other) oder **sechs Stems mit Piano und Gitarre** (`htdemucs_6s`). Mit **Instrumental-Modus**, Batch-Queue und Stem-Auswahl.

![Stems AI](docs/screenshots/stems.png)

### 🎹 Melody Lab
Erzeugt **Melodien, Drums und Akkorde** als MIDI.

- 13 Genres, 19 Skalen, Key, BPM, Takte, Taktart, Oktavlage, Density, Swing, **Humanize**, Complexity
- ~40 Akkordfolgen-Presets (z. B. *Liquid DnB: 6-4-1-5*) und Arrangement-Presets (z. B. *DnB Journey*)
- **Full Loop** rendert alle Spuren auf einmal, **MIDI**-Export für jede DAW
- **Audio → MIDI**-Converter: Sample laden, Melodie oder Drums als MIDI erhalten

Die Generierung basiert auf Mustern und Musiktheorie (kein Cloud-Modell), läuft also sofort und offline.

![Melody Lab](docs/screenshots/melody-lab.png)

### 📝 Transcriber
Faster-Whisper, offline. Ausgabe als `.txt` und **`.lrc`** mit Zeitstempeln. Batch-Queue. Tipp: vorher die Vocals mit Stems AI isolieren.

![Transcriber](docs/screenshots/transcriber.png)

### 🤖 AI Chat
Beliebige GGUF-Modelle über llama.cpp (Metal auf Apple Silicon, CPU auf Intel) mit einem Systemprompt für Musik, Verlauf, HTML-Export und der **nativen llama.cpp-Weboberfläche** im Browser.

**Optionaler Webzugriff per MCP:** Setze im Chat-Tab den Haken bei **🔌 MCP proxy (Web UI)**, bevor du 🚀 Start drückst (standardmäßig aus). Trage dann die URL deines eigenen MCP-Servers ein oder nutze **V.I.N.C.E.N.T.** (unser Open-Source-MCP-Server, [github.com/bagueDev](https://github.com/bagueDev)). Verbinde nur Server, denen du vertraust, denn sie geben dem Modell Werkzeuge in die Hand.

**OpenAI-kompatible API:** Wenn die Chat-Engine läuft, bietet DJ Gadget einen lokalen OpenAI-kompatiblen Endpunkt unter `http://127.0.0.1:8080/v1`. Jedes OpenAI-kompatible Tool (Aider, Continue, Cursor, Windsurf, eigene Skripte) kann ihn als Backend nutzen — einfach die Base-URL setzen. Kein separater Server nötig.

![AI Chat](docs/screenshots/ai-chat.png)

### 📝 Log
Fortschritt und Fehlermeldungen aller Worker. Der erste Blick bei Problemen.

### Export
Playlists als **Rekordbox XML**, **M3U** (Traktor / Serato / VLC) oder **JSON**.

## 🔒 Privatsphäre

- Kein Account, kein Abo, keine Telemetrie, kein Upload deiner Audiodaten.
- **Standardmäßig lokal:** Demucs (Stems), Faster-Whisper (Lyrics) und llama.cpp (Chat) laufen auf deinem Rechner.
- Modelle lädst du einmalig mit den *Offline Load*-Buttons. Danach läuft alles auch ohne WLAN (Club-Modus).
- Webzugriff gibt es nur, wenn **du** einen MCP-Server mit dem Chat verbindest.

## 💻 Voraussetzungen

- **macOS 12 (Monterey)** oder neuer
- **Apple Silicon (M1–M4):** MLX-Backend für Stems, Metal für den Chat
- **Intel-Macs:** eigene Intel-DMG (macOS 11 oder neuer, CPU mit AVX2). Stems laufen über Torch und der Chat auf der CPU, beides dauert länger als auf Apple Silicon. Kleine Chat-Modelle (3B–8B) laufen am besten. Mit einer eGPU kannst du im Chat-Tab einen eigenen llama-server mit Vulkan wählen (🔧 Server-Binary), siehe Benutzerhandbuch.
- **RAM:** mindestens 8 GB, empfohlen 16 GB+
- **Speicher:** ca. 750 MB App (rund 320 MB Download) auf Apple Silicon, ca. 1,2 GB App (rund 490 MB Download) auf Intel, dazu die KI-Modelle, die du lädst
- Windows & Linux: geplant, noch nicht verfügbar

## 🚀 Installation

1. Neuesten Build unter **[Releases](../../releases)** herunterladen: die **ARM**-DMG für Macs mit Apple Silicon (M1 oder neuer), die **Intel**-DMG für Intel-Macs. Jede startet nur auf ihrem Mac-Typ.
2. App neben den Modell-Ordnern ablegen (fehlende Ordner werden automatisch erstellt):
   ```
   DJ Gadget AI-Suite Pro.app
   AI_Models/        ← deine .gguf Chat-Modelle
   Offline_Models/   ← Demucs-Modelle
   Whisper_Models/   ← Transkriptions-Modelle
   Chat_History/     ← gespeicherte Chats
   ```
3. Erster Start: macOS blockiert die App, weil sie nicht von Apple beglaubigt ist. Einmal versuchen zu öffnen, dann unter **Systemeinstellungen → Datenschutz & Sicherheit** auf **Dennoch öffnen** klicken (nur einmal nötig). Auf älteren macOS-Versionen geht auch **Rechtsklick → Öffnen**. Der Start kann 10–20 s dauern, weil die Engines geprüft werden.

Es sind keine KI-Modelle enthalten. Die App ist portabel und läuft auch vom USB-Stick.

## 🛠️ Selbst bauen

Du kannst die App aus diesem Repository selbst bauen. Für jeden Mac-Typ gibt es ein eigenes Skript; die Vorbereitung steht jeweils oben im Skript:

- **Apple Silicon:** [`app_build_arm_single.sh`](app_build_arm_single.sh)
- **Intel:** [`app_build_intel_single.sh`](app_build_intel_single.sh)

Kurz: eine Python-3.11-venv anlegen und die Pakete installieren, `llama-server` aus llama.cpp (Tag `b12032`) nach `llama_server_bin/` bauen, dann das Skript starten. App und DMG liegen danach in `dist/`. Gebraucht werden die Xcode Command Line Tools und CMake.

## 📖 Dokumentation

- Benutzerhandbuch: [`BENUTZERHANDBUCH.md`](BENUTZERHANDBUCH.md) (als Word-Datei in [`docs/`](docs/))
- Tastenkürzel: **F1** oder der **?**-Button in der App, oder [`SHORTCUTS.md`](SHORTCUTS.md)
- Changelog: [`CHANGELOG.md`](CHANGELOG.md)

## ⚖️ Verantwortungsvoll samplen

Sampling ist ein kreatives Werkzeug. Nutze es für eigene Musik, lizenziertes Material oder Material, an dem du die Rechte hast. Für den Umgang mit exportierten Samples bist du selbst verantwortlich.

## 🤝 Mitmachen & Support

Issues und Pull Requests sind willkommen. Bug gefunden? Eröffne ein Issue und hänge die Ausgabe des **Log**-Tabs an.

## 📜 Lizenz

Veröffentlicht unter der **GNU General Public License v3.0**, siehe [`LICENSE`](LICENSE). Du darfst den Code nutzen, untersuchen, ändern und weitergeben, abgeleitete Werke müssen aber unter derselben Lizenz offen bleiben.
Drittkomponenten (Demucs, Faster-Whisper, llama.cpp, MLX u. a.) behalten ihre eigenen Lizenzen, siehe [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md). Heruntergeladene Modelle unterliegen ihren eigenen Bedingungen.

---

<div align="center">

Entwickelt von **[@bagueDev](https://github.com/bagueDev)**: DJ, Producer, Entwickler. Gemacht für Creator.

</div>
