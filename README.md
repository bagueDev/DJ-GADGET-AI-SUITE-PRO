<div align="center">

<img src="docs/icon.png" alt="DJ Gadget AI-Suite Pro app icon" width="128">

# 🎧 DJ Gadget AI-Suite Pro

### Your player is a sampler. Hear it. Loop it. Split it. Ask about it.

**A free, open-source AI workstation for DJs, producers and music creators – running on your own machine.**
Library, sampler, stem separation, transcription, melody & MIDI generator and a music-tuned local LLM chat in one app.

![Platform](https://img.shields.io/badge/macOS-12%2B-000000?style=for-the-badge&logo=apple)
![Apple Silicon](https://img.shields.io/badge/Apple%20Silicon-MLX%20%2B%20Metal-blue?style=for-the-badge)
![Intel](https://img.shields.io/badge/Intel-CPU%20%2B%20Torch-lightgrey?style=for-the-badge)
![Version](https://img.shields.io/badge/version-3.3.1-orange?style=for-the-badge)
![License](https://img.shields.io/badge/license-GPLv3-blue?style=for-the-badge)
![Local](https://img.shields.io/badge/runs-100%25%20local-success?style=for-the-badge&logo=shield)

[Deutsche Version](README.de.md)

<a href="https://youtube.com/shorts/aAOCQz_gQw0"><img src="https://img.youtube.com/vi/aAOCQz_gQw0/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – promo video on YouTube" width="400"></a>
<a href="https://youtube.com/shorts/QWyDC2p3mSE"><img src="https://img.youtube.com/vi/QWyDC2p3mSE/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – sampler vs. DAW video on YouTube" width="400"></a><br>
<a href="https://youtube.com/shorts/avqqVecD8SA"><img src="https://img.youtube.com/vi/avqqVecD8SA/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – feature overview video on YouTube" width="400"></a>
<a href="https://youtube.com/shorts/-uYlANiRsT8"><img src="https://img.youtube.com/vi/-uYlANiRsT8/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – transcription video on YouTube" width="400"></a><br>
<a href="https://youtube.com/shorts/yqXjujhf3uw"><img src="https://img.youtube.com/vi/yqXjujhf3uw/maxresdefault.jpg" alt="DJ Gadget AI-Suite Pro – vocal removal video on YouTube" width="400"></a>

▶️ **Watch on YouTube:** [Promo – BPM · Key · MIDI](https://youtube.com/shorts/aAOCQz_gQw0) · [2 ways, same sample – sampler vs. DAW](https://youtube.com/shorts/QWyDC2p3mSE) · [Free DJ & producer app – stems, lyrics, MIDI, AI chat](https://youtube.com/shorts/avqqVecD8SA) · [Stop typing your script – video audio to text](https://youtube.com/shorts/-uYlANiRsT8) · [Remove vocals from any song – free and local](https://youtube.com/shorts/yqXjujhf3uw)

</div>

![DJ Gadget AI-Suite Pro – Player & Sampler](docs/screenshots/player-sampler.png)

<!-- TODO: add a short GIF: set a loop while a playlist plays → Save Loop → WAV appears -->

---

## ✨ The workflow

You are listening to your playlist and suddenly *that* moment hits. What now?

1. **Hear it → cut it.** Set a loop while the track keeps playing, click once, and a clean, grid-aligned WAV is saved. No detour through your DAW.
2. **Split it.** Right-click a track and send it straight to Stems AI: vocals, drums, bass, instrumentals – batch processing included.
3. **Ask about it.** Stuck? Ask the built-in music-tuned LLM chat.
4. **Go further.** Need real web access? Connect an MCP server to the llama.cpp chat (optional).
5. **Make it MIDI.** Generate melodies, chords and drums in the Melody Lab, or turn a sample into MIDI. Transcribe lyrics from a song or video.

Everything stays in one app. Tracks move between tabs with a right-click.

## 🎛️ The Sampler (built into the player)

Before: load the track into your DAW, cut it, find the downbeat, snap it to the grid, add fades, bounce.
Now: set the loop, click *Save Loop*, done.

- **IN / OUT** points while the track keeps playing (keys `I` / `O`)
- **🧲 Snap to Beat** – a magnetic beat grid, loops land on the bar
- **✂️ Auto-Trim** – looped a bit off? Your loop points are nudged onto the grid
- **Smart Loops** – set a loop of up to 32 bars from the current position
- **🔁 Preview** and **➡️ Exit loop** (phase-accurate, no jump)
- **💾 Save Loop as WAV** with **✨ Polish**: normalization + micro-fades (no clicks)

## 🧰 Tabs

### 🔍 Playlist & BPM Analyzer
Scan folders or single files and get **BPM, key (Camelot) and duration**. Sort and filter by BPM range, key or name. Set a BPM range (e.g. 160–190 for DnB) to avoid half-time errors. Wrong anyway? Right-click → **BPM (2x)** or **BPM (/2)**.

> ⚠️ **Tick *Auto-Tag* before scanning** if you want BPM and key written into your files. It only touches those two fields; artist, title, album and cover stay untouched.

![Right-click menu](docs/screenshots/context-menu.png)

The right-click menu also offers **Details, Show in Finder, Rescan, Meta Editor, Stems AI and Transcribe**, so tracks flow between tabs without reloading.

### ✏️ Metadata Editor
Edit artist, title, album, track number, BPM, key and Camelot. Swap cover art (also for WAV/AIFF), see raw data (bitrate, ISRC, encoder) via *Meta Details*, then **Save**. Tags are written as ID3v2.3.

![Metadata editor](docs/screenshots/metadata.png)

### ✂️ Stems AI
Demucs 4.1.0 with an MLX backend on Apple Silicon. Four stems (vocals, drums, bass, other) or **six stems with piano and guitar** (`htdemucs_6s`). **Instrumental mode**, batch queue and per-stem selection included.

![Stems AI](docs/screenshots/stems.png)

### 🎹 Melody Lab
Generates **melodies, drums and chords** as MIDI.

- 13 genres, 19 scales, key, BPM, bars, time signature, octave, density, swing, **Humanize**, complexity
- ~40 chord-progression presets (e.g. *Liquid DnB: 6-4-1-5*) and arrangement presets (e.g. *DnB Journey*)
- **Full Loop** renders all tracks at once; **MIDI** export for any DAW
- **Audio → MIDI** converter: drop in a sample, get melody or drum MIDI

Generation is pattern- and theory-based (not a cloud model), so it is instant and offline.

![Melody Lab](docs/screenshots/melody-lab.png)

### 📝 Transcriber
Faster-Whisper, offline. Outputs `.txt` and **`.lrc`** with timestamps. Batch queue. Tip: isolate the vocals with Stems AI first.

![Transcriber](docs/screenshots/transcriber.png)

### 🤖 AI Chat
Run any GGUF model through llama.cpp (Metal on Apple Silicon, CPU on Intel) with a system prompt for music, history, HTML export and the **native llama.cpp web UI** in your browser.

**Optional web access via MCP:** tick **🔌 MCP proxy (Web UI)** in the chat tab before you press 🚀 Start (off by default). Then enter the URL of your own MCP server, or use **V.I.N.C.E.N.T.** (our open-source MCP server, [github.com/bagueDev](https://github.com/bagueDev)). Only connect servers you trust, because they give the model tools.

**OpenAI-compatible API:** When the chat engine is running, DJ Gadget exposes a local OpenAI-compatible endpoint at `http://127.0.0.1:8080/v1`. Any OpenAI-compatible tool (Aider, Continue, Cursor, Windsurf, custom scripts) can use it as a backend — just set the base URL. No separate server needed.

![AI Chat](docs/screenshots/ai-chat.png)

### 📝 Log
Progress and errors of every worker. First place to look when something goes wrong.

### Export
Playlists as **Rekordbox XML**, **M3U** (Traktor / Serato / VLC) or **JSON**.

## 🔒 Privacy

- No account, no subscription, no telemetry, no uploads of your audio.
- **Local by default:** Demucs (stems), Faster-Whisper (lyrics) and llama.cpp (chat) all run on your machine.
- Models are downloaded once with the *Offline Load* buttons. Afterwards everything works with the Wi-Fi off (club mode).
- Web access exists only if **you** connect an MCP server to the chat.

## 💻 Requirements

- **macOS 12 (Monterey)** or newer
- **Apple Silicon (M1–M4):** MLX backend for stems, Metal for chat
- **Intel Macs:** own Intel DMG (macOS 11 or newer, CPU with AVX2). Stems run on Torch and chat on the CPU, so both take longer than on Apple Silicon. Small chat models (3B–8B) work best. With an eGPU you can pick your own llama-server build with Vulkan in the chat tab (🔧 Server-Binary), see the user manual.
- **RAM:** 8 GB minimum, 16 GB+ recommended
- **Disk:** ~750 MB app (about 320 MB download) on Apple Silicon, ~1.2 GB app (about 490 MB download) on Intel, plus the AI models you download
- Windows & Linux: planned, not available yet

## 🚀 Install

1. Download the latest build from **[Releases](../../releases)**: the **ARM** DMG for Apple Silicon Macs (M1 or newer), the **Intel** DMG for Intel Macs. Each one only starts on its own Mac type.
2. Keep the app next to its model folders (missing folders are created automatically):
   ```
   DJ Gadget AI-Suite Pro.app
   AI_Models/        ← your .gguf chat models
   Offline_Models/   ← Demucs models
   Whisper_Models/   ← transcription models
   Chat_History/     ← saved chats
   ```
3. First launch: macOS blocks the app because it is not notarized by Apple. Try to open it once, then go to **System Settings → Privacy & Security** and click **Open Anyway** (only needed once). On older macOS versions **right-click → Open** also works. Startup can take 10–20 s while the engines are checked.

No AI models are included. The app is portable and also runs from a USB stick.

## 🛠️ Build from source

You can build the app yourself from this repository. Each Mac type has its own script, and the setup steps are at the top of each script:

- **Apple Silicon:** [`app_build_arm_single.sh`](app_build_arm_single.sh)
- **Intel:** [`app_build_intel_single.sh`](app_build_intel_single.sh)

In short: create a Python 3.11 venv and install the packages, build `llama-server` from llama.cpp (tag `b12032`) into `llama_server_bin/`, then run the script. The app and the DMG end up in `dist/`. You need the Xcode Command Line Tools and CMake.

## 📖 Documentation

- User manual (German): [`BENUTZERHANDBUCH.md`](BENUTZERHANDBUCH.md) (Word version in [`docs/`](docs/))
- Keyboard shortcuts: press **F1** or the **?** button in the app, or see [`SHORTCUTS.md`](SHORTCUTS.md)
- Changelog: [`CHANGELOG.md`](CHANGELOG.md)

## ⚖️ Responsible sampling

Sampling is a creative tool. Use it for your own music, licensed material, or material you have the rights to. You are responsible for what you do with the exported samples.

## 🤝 Contributing & support

Issues and pull requests are welcome. Found a bug? Open an issue and attach the output of the **Log** tab.

## 📜 License

Released under the **GNU General Public License v3.0**, see [`LICENSE`](LICENSE). You may use, study, modify and redistribute it, but derivative works must stay open under the same license.
Third-party components (Demucs, Faster-Whisper, llama.cpp, MLX and others) keep their own licenses, see [`THIRD_PARTY_LICENSES.md`](THIRD_PARTY_LICENSES.md). Models you download are subject to their own terms.

---

<div align="center">

Built by **[@bagueDev](https://github.com/bagueDev)**: DJ, producer, developer. Made for creators.

</div>
