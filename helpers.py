# Copyright (C) 2026 Bascharan Guersoy (@bagueDev)
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import os
import sys
import time
import platform
import subprocess
import json
import shutil
import logging

# Warnungen landen über den Handler in main.py im Log-Tab
log = logging.getLogger("djgadget")
import mutagen
import re
import urllib.parse
import tkinter as tk              # Das normale Tkinter (für Menüs)
import customtkinter as ctk       # Das moderne CustomTkinter (für Fenster)
import xml.etree.ElementTree as ET
from xml.dom import minidom
from mutagen.easyid3 import EasyID3
from mutagen.flac import FLAC
from mutagen.mp4 import MP4
from mutagen.wave import WAVE
from mutagen.aiff import AIFF 
from mutagen.id3 import ID3

# --- KONSTANTEN ---
CAMELOT_COLORS = {
    '1A':  "#2E6E32", '1B':  "#3B8F3F",   # Dunkelgrün (Bleibt)
    '2A':  "#49887D", '2B':  '#00695C',   # Dunkles Türkis (Bleibt)
    
    # OPTIMIERT: Blau-Töne etwas lebendiger, damit sie nicht schwarz wirken
    '3A':  '#0288D1', '3B':  '#039BE5',   # Kräftiges Ozeanblau
    '4A':  '#1976D2', '4B':  '#2196F3',   # Strahlendes Königsblau
    
    # OPTIMIERT: Violett/Pink etwas aufgehellt für bessere Sichtbarkeit
    '5A':  "#7551C8", '5B':  "#72589D",   # Sattes Deep Purple
    '6A':  '#C2185B', '6B':  '#D81B60',   # Kräftiges Pink/Beere
    
    '7A':  '#B71C1C', '7B':  '#C62828',   # Dunkelrot (Bleibt)
    '8A':  '#BF360C', '8B':  '#D84315',   # Dunkles Orange‑Rot (Bleibt)
    '9A':  '#E65100', '9B':  '#EF6C00',   # Kräftiges Orange (Bleibt)
    '10A': "#E76705", '10B': "#D7741D",   # Dunkles Gold‑Orange (Bleibt)
    '11A': '#827717', '11B': '#9E9D24',   # Oliv‑Grün (Bleibt)
    '12A': '#33691E', '12B': '#558B2F',   # Dunkles Moosgrün (Bleibt)
}
# Rückwärts-Suche: Camelot -> Musikalische Tonart
# Korrigierte Rückwärts-Suche: Camelot -> Musikalische Tonart
REVERSE_CAMELOT = {
    '1A': 'Ab minor',  '1B': 'B major',
    '2A': 'Eb minor',  '2B': 'F# major',
    '3A': 'Bb minor',  '3B': 'Db major',
    '4A': 'F minor',   '4B': 'Ab major',
    '5A': 'C minor',   '5B': 'Eb major',
    '6A': 'G minor',   '6B': 'Bb major',
    '7A': 'D minor',   '7B': 'F major',
    '8A': 'A minor',   '8B': 'C major',
    '9A': 'E minor',   '9B': 'G major',
    '10A': 'B minor',  '10B': 'D major',
    '11A': 'F# minor', '11B': 'A major',
    '12A': 'Db minor', '12B': 'E major'
}

# --- FUNKTIONEN ---
def get_executable_path(name):
    """Findet den Pfad zum Helfer-Programm (Binary) oder Skript (.py)"""
    if getattr(sys, 'frozen', False):
        # IM APP BUNDLE: Wir suchen die ausführbare Datei (ohne .py)
        base_path = os.path.dirname(sys.executable)
        exe_name = name
        if os.name == 'nt': exe_name += ".exe"
        return sys.executable
    else:
        # IM EDITOR: Wir suchen das .py Skript im Root-Ordner
        # Wir gehen davon aus, dass helpers.py im Root oder in /tabs liegt
        d = os.path.dirname(os.path.abspath(__file__))
        # Falls helpers in /tabs liegt, gehen wir einen Ordner hoch
        if "tabs" in d:
            d = os.path.dirname(d)
        return os.path.join(d, f"{name}.py")

def polish_loop(data, sr, peak_db=-1.0, fade_in_ms=2.0, fade_out_ms=5.0):
    """✨ Polish für gespeicherte Loops: Micro-Fades gegen Knackser, dann Normalisierung.

    Die Länge bleibt auf das Sample genau gleich, der Loop bleibt also im Takt. Der Fade am
    Anfang ist sehr kurz, damit eine Kick auf der Eins ihren Anschlag behält. Stille wird nicht
    verstärkt. Gibt eine Kopie zurück, data bleibt unverändert.
    """
    import numpy as np
    out = np.array(data, dtype=np.float64, copy=True)
    n = len(out)
    if n < 8:
        return out
    shape = (-1,) + (1,) * (out.ndim - 1)          # passt für Mono und Stereo
    n_in = max(2, min(int(sr * fade_in_ms / 1000), n // 4))
    n_out = max(2, min(int(sr * fade_out_ms / 1000), n // 4))
    out[:n_in] *= (0.5 - 0.5 * np.cos(np.pi * np.arange(n_in) / (n_in - 1))).reshape(shape)
    out[-n_out:] *= (0.5 + 0.5 * np.cos(np.pi * np.arange(n_out) / (n_out - 1))).reshape(shape)
    peak = float(np.abs(out).max())
    if peak > 1e-3:                                # unter -60 dBFS: Stille, nicht hochziehen
        out *= 10 ** (peak_db / 20) / peak
    return out


# --- Config-Datei für llama-server Override (chat_server.json) ---
CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".djgadget")
CONFIG_FILE = os.path.join(CONFIG_DIR, "chat_server.json")


def get_config_dir():
    """Verzeichnis für App-Config (cross-platform, immer beschreibbar)."""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
    except Exception as e:
        log.warning("Could not create config folder %s: %s", CONFIG_DIR, e)
    return CONFIG_DIR


def get_llama_server_override():
    """Liest llama_server_path aus chat_server.json. Gibt Pfad oder None zurück."""
    try:
        if not os.path.isfile(CONFIG_FILE):
            return None
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        p = (data or {}).get("llama_server_path", "")
        p = (p or "").strip()
        if p and os.path.isfile(p):
            return p
        return None
    except Exception as e:
        log.warning("Could not read %s, using the bundled llama-server: %s", CONFIG_FILE, e)
        return None


def set_llama_server_override(path):
    """Schreibt/aktualisiert llama_server_path in chat_server.json."""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        data = {}
        if os.path.isfile(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f) or {}
            except Exception:
                data = {}
        data["llama_server_path"] = (path or "").strip()
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        log.warning("Could not write %s: %s", CONFIG_FILE, e)
        return False


def clear_llama_server_override():
    """Entfernt den llama_server_path-Eintrag (Fallback auf bundled)."""
    try:
        if not os.path.isfile(CONFIG_FILE):
            return True
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f) or {}
        data.pop("llama_server_path", None)
        if not data:
            try:
                os.remove(CONFIG_FILE)
            except Exception as e:
                log.warning("Could not delete %s: %s", CONFIG_FILE, e)
        else:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        log.warning("Could not update %s: %s", CONFIG_FILE, e)
        return False


def get_chat_extra_flags():
    """Zusätzliche llama-server-Flags aus chat_server.json ("" wenn keine gesetzt)."""
    try:
        if not os.path.isfile(CONFIG_FILE):
            return ""
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return str((json.load(f) or {}).get("extra_flags", "") or "").strip()
    except Exception as e:
        log.warning("Could not read %s: %s", CONFIG_FILE, e)
        return ""


def set_chat_extra_flags(flags):
    """Speichert die zusätzlichen llama-server-Flags (leer = Eintrag entfernen)."""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        data = {}
        if os.path.isfile(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f) or {}
            except Exception:
                data = {}
        flags = (flags or "").strip()
        if flags == str(data.get("extra_flags", "") or ""):
            return True
        if flags:
            data["extra_flags"] = flags
        else:
            data.pop("extra_flags", None)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        log.warning("Could not write %s: %s", CONFIG_FILE, e)
        return False


def get_chat_mcp_proxy():
    """True, wenn der MCP-Proxy des llama-servers eingeschaltet werden soll (Standard: aus)."""
    try:
        if not os.path.isfile(CONFIG_FILE):
            return False
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return (json.load(f) or {}).get("mcp_proxy") is True
    except Exception as e:
        log.warning("Could not read %s: %s", CONFIG_FILE, e)
        return False


def set_chat_mcp_proxy(enabled):
    """Merkt sich den MCP-Proxy-Schalter (aus = Eintrag entfernen)."""
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        data = {}
        if os.path.isfile(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f) or {}
            except Exception:
                data = {}
        enabled = bool(enabled)
        if enabled == (data.get("mcp_proxy") is True):
            return True
        if enabled:
            data["mcp_proxy"] = True
        else:
            data.pop("mcp_proxy", None)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        return True
    except Exception as e:
        log.warning("Could not write %s: %s", CONFIG_FILE, e)
        return False


def read_tags_quick(path):
    # Standardwerte
    info = {
        "artist": "", "title": "", "album": "", 
        "bpm": "", "key": "", "camelot": "", "tracknumber": ""
    }
    try:
        ext = os.path.splitext(path)[1].lower()
        
        # 1. MP3 (ID3 Tags)
        if ext == '.mp3':
            try:
                from mutagen.id3 import ID3
                tags = ID3(path)
                info['artist'] = str(tags.get('TPE1', [''])[0]) if 'TPE1' in tags else ""
                info['title'] = str(tags.get('TIT2', [''])[0]) if 'TIT2' in tags else ""
                info['album'] = str(tags.get('TALB', [''])[0]) if 'TALB' in tags else ""
                info['bpm'] = str(tags.get('TBPM', [''])[0]) if 'TBPM' in tags else ""
                # TKEY wird oft für Key oder Camelot genutzt
                info['camelot'] = str(tags.get('TKEY', [''])[0]) if 'TKEY' in tags else ""
                info['tracknumber'] = str(tags.get('TRCK', [''])[0]) if 'TRCK' in tags else ""
            except: pass

        # 2. FLAC
        elif ext == '.flac':
            try:
                from mutagen.flac import FLAC
                f = FLAC(path)
                info['artist'] = f.get('artist', [''])[0]
                info['title'] = f.get('title', [''])[0]
                info['album'] = f.get('album', [''])[0]
                info['bpm'] = f.get('bpm', [''])[0]
                info['camelot'] = f.get('initialkey', [''])[0]
                info['tracknumber'] = f.get('tracknumber', [''])[0]
            except: pass

        # 3. M4A / MP4
        elif ext == '.m4a':
            try:
                from mutagen.mp4 import MP4
                m = MP4(path)
                info['artist'] = m.get('\xa9ART', [''])[0]
                info['title'] = m.get('\xa9nam', [''])[0]
                info['album'] = m.get('\xa9alb', [''])[0]
                # BPM ist bei M4A oft ein Integer im Feld 'tmpo'
                tmpo = m.get('tmpo', [0])[0]
                info['bpm'] = str(tmpo) if tmpo else ""
                # Tonart: eigenes Feld; ältere Versionen schrieben den Camelot-Code in den Kommentar
                key_raw = m.get("----:com.apple.iTunes:initialkey", [b""])[0]
                key_txt = bytes(key_raw).decode("utf-8", "replace").strip() if key_raw else ""
                if not key_txt:
                    old = str(m.get('\xa9cmt', [''])[0]).strip()
                    if re.fullmatch(r"(1[0-2]|[1-9])[ABab]", old):
                        key_txt = old
                info['camelot'] = key_txt
                # 'trkn' ist ein Paar (Nummer, Gesamtzahl)
                trkn = m.get('trkn', [(0, 0)])[0]
                info['tracknumber'] = str(trkn[0]) if trkn and trkn[0] else ""
            except: pass

        # 4. WAV / AIFF
        elif ext in ['.wav', '.aiff', '.aif']:
            try:
                from mutagen.wave import WAVE
                from mutagen.aiff import AIFF
                t = WAVE(path) if ext == '.wav' else AIFF(path)
                if t.tags:
                    info['artist'] = str(t.tags.get('TPE1', [''])[0]) if 'TPE1' in t.tags else ""
                    info['title'] = str(t.tags.get('TIT2', [''])[0]) if 'TIT2' in t.tags else ""
                    info['album'] = str(t.tags.get('TALB', [''])[0]) if 'TALB' in t.tags else ""
                    info['bpm'] = str(t.tags.get('TBPM', [''])[0]) if 'TBPM' in t.tags else ""
                    info['camelot'] = str(t.tags.get('TKEY', [''])[0]) if 'TKEY' in t.tags else ""
                    info['tracknumber'] = str(t.tags.get('TRCK', [''])[0]) if 'TRCK' in t.tags else ""
            except: pass
            
    except Exception as e:
        print(f"Read Error: {e}")
        
            # AM ENDE DER FUNKTION (vor dem return info):
    if info['camelot'] and not info['key']:
        # Falls wir Camelot haben, aber keinen Key, suchen wir ihn aus der Liste
        # Wir säubern den String (falls Leerzeichen drin sind)
        clean_camelot = info['camelot'].strip().upper()
        if clean_camelot in REVERSE_CAMELOT:
            info['key'] = REVERSE_CAMELOT[clean_camelot]
        
    return info

def extract_cover_data(path):
    try:
        ext = os.path.splitext(path)[1].lower()
        data = None
        if ext == '.mp3':
            try:
                tags = ID3(path)
                apic = tags.getall("APIC")
                if apic: data = apic[0].data
            except: pass
        elif ext == '.flac':
            try:
                f = FLAC(path)
                if f.pictures: data = f.pictures[0].data
            except: pass
        elif ext == '.m4a':
            try:
                m = MP4(path)
                if 'covr' in m and m['covr']: data = m['covr'][0]
            except: pass
        elif ext in ['.wav', '.aiff', '.aif']:
            try:
                if ext == '.wav': t = WAVE(path)
                else: t = AIFF(path)
                if t.tags:
                    apic = t.tags.getall("APIC")
                    if apic: data = apic[0].data
            except: pass
        return data
    except: return None

def _json_safe(value):
    """Konvertiert numpy-Typen/ndarray in JSON-serialisierbare Python-Typen."""
    import numpy as np
    if isinstance(value, np.ndarray):
        return [_json_safe(v) for v in value.tolist()]
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, (np.bool_,)):
        return bool(value)
    if isinstance(value, dict):
        return {k: _json_safe(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(v) for v in value]
    return value


def safe_playlist_name(playlist_name):
    """Dateisystem-sicherer Playlist-Name (identisch für Export und Update)."""
    safe_name = "".join([c for c in playlist_name if c.isalnum() or c in " _-"]).strip()
    return safe_name or "Playlist"


def _track_name(r):
    return r.get('Dateiname') or os.path.basename(r.get('Pfad', '') or 'track')


def _rekordbox_xml(clean_list, playlist_name):
    root = ET.Element("DJ_PLAYLISTS", Version="1.0.0", Creator="@bagueDev")
    col = ET.SubElement(root, "COLLECTION", Entries=str(len(clean_list)))
    for i, r in enumerate(clean_list):
        _camelot = r.get('Camelot', '-')
        loc = "file://localhost" + urllib.parse.quote(os.path.abspath(r.get('Pfad', '')).replace("\\", "/"))
        t = ET.SubElement(col, "TRACK", TrackID=str(i + 1), Name=str(_track_name(r)), Artist="DJ Import", Kind="Audio File", Size=str(r.get('Größe', 0)), TotalTime="300", Location=loc, AverageBpm=str(r.get('BPM', 0)))
        if str(_camelot) != "-": t.set("Tonality", str(_camelot))
    pl = ET.SubElement(root, "PLAYLISTS")
    node = ET.SubElement(pl, "NODE", Type="FOLDER", Name="Imports", Count="1")
    pl_n = ET.SubElement(node, "NODE", Name=playlist_name, Type="PLAYLIST", Entries=str(len(clean_list)))
    for i in range(len(clean_list)): ET.SubElement(pl_n, "TRACK", Key=str(i + 1))
    return minidom.parseString(ET.tostring(root)).toprettyxml(indent="  ")


def _m3u_text(clean_list):
    lines = ["#EXTM3U"]
    for r in clean_list:
        lines.append(f"#EXTINF:-1,{_track_name(r)}")
        lines.append(str(r.get('Pfad', '')))
    return "\n".join(lines) + "\n"


def _playlist_text(ext, clean_list, playlist_name):
    """Erzeugt den kompletten Dateiinhalt im Speicher (None = unbekanntes Format)."""
    if ext == ".xml": return _rekordbox_xml(clean_list, playlist_name)
    if ext in (".m3u", ".m3u8"): return _m3u_text(clean_list)
    if ext == ".json": return json.dumps({"name": playlist_name, "dev": "@bagueDev", "tracks": clean_list}, indent=4)
    return None


def _write_atomic(path, text):
    """Erst in Temp-Datei schreiben, dann ersetzen – die Zieldatei wird nie halb geschrieben."""
    tmp = path + ".tmp"
    try:
        with open(tmp, "w", encoding="utf-8") as f: f.write(text)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.remove(tmp)


EXPORT_EXTENSIONS = {"Rekordbox": ".xml", "M3U": ".m3u", "JSON": ".json"}


def perform_export(track_list, export_folder, formats, playlist_name):
    created = []
    safe_name = safe_playlist_name(playlist_name)
    clean_list = [_json_safe(t) for t in track_list]
    try:
        for fmt, ext in EXPORT_EXTENSIONS.items():
            if fmt not in formats: continue
            _write_atomic(os.path.join(export_folder, f"{safe_name}{ext}"), _playlist_text(ext, clean_list, playlist_name))
            created.append(f"{safe_name}{ext}")
        return f"✅ Export OK: {', '.join(created)}"
    except Exception as e: return f"❌ Fehler: {e}"


def perform_update(track_list, file_path, backup=True):
    """Überschreibt eine bestehende Playlist-Datei (Format aus Endung).

    Der Inhalt wird komplett im Speicher erzeugt und atomar geschrieben; vorher
    wird die alte Datei als <name>.bak gesichert.
    """
    ext = os.path.splitext(file_path)[1].lower()
    base_name = os.path.splitext(os.path.basename(file_path))[0]
    try:
        text = _playlist_text(ext, [_json_safe(t) for t in track_list], base_name)
        if text is None:
            return f"❌ Unbekanntes Format: {ext}"
        if backup and os.path.exists(file_path):
            shutil.copy2(file_path, file_path + ".bak")
        _write_atomic(file_path, text)
        return f"✅ Updated: {os.path.basename(file_path)}"
    except Exception as e:
        return f"❌ Fehler: {e}"

def export_chat_html(history, target_path):
    try:
        html = """<html><head><style>body { font-family: sans-serif; background: #1a1a1a; color: white; padding: 20px;} .msg { padding: 10px; margin-bottom: 10px; border-radius: 5px; } .user { background: #005580; text-align: right; margin-left: 20%; } .bot { background: #333; text-align: left; margin-right: 20%; } h1 { color: #00AAFF; }</style></head><body><h1>Chat Export - DJ Gadget AI Suite Pro</h1>"""
        for msg in history:
            cls = "user" if msg['role'] == "User" else "bot"
            html += f"<div class='msg {cls}'><strong>{msg['role']}:</strong><br>{msg['content'].replace(chr(10), '<br>')}</div>"
        html += "<br><small>Generated by @bagueDev - DJ Gadget AI Suite Pro</small></body></html>"
        
        # HIER GEÄNDERT: Wir speichern direkt unter dem Wunschnamen
        with open(target_path, "w", encoding="utf-8") as f: 
            f.write(html)
            
        return target_path
    except Exception as e: return str(e)

# --- UI HELPER (RECHTSKLICK FIX) ---
class RightClickMenu:
    def __init__(self, widget):
        # 1. Das innere Widget finden (für CTk)
        self.target = widget
        if hasattr(widget, "_textbox"): self.target = widget._textbox
        elif hasattr(widget, "_entry"): self.target = widget._entry
        
        # 2. Referenz sichern! (Damit Python es nicht löscht)
        # Wir kleben das Menü-Objekt einfach an das Widget dran.
        self.target.rc_menu = self 

        self.menu = tk.Menu(self.target, tearoff=0)
        self.menu.add_command(label=" 📄 Copy", command=lambda: self.target.event_generate("<<Copy>>"))
        self.menu.add_command(label=" 📋 Paste", command=lambda: self.target.event_generate("<<Paste>>"))
        self.menu.add_separator()
        self.menu.add_command(label="✂️ Cut", command=lambda: self.target.event_generate("<<Cut>>"))
        self.menu.add_command(label="🔘 Select All", command=self.select_all)

        # 3. Alle Mac/Windows Bindings
        self.target.bind("<Button-3>", self.show_menu) # Windows / Mac Maus
        self.target.bind("<Button-2>", self.show_menu) # Mac Trackpad (oft)
        self.target.bind("<Control-Button-1>", self.show_menu) # Mac Ctrl+Click

    def show_menu(self, event):
        try:
            self.target.focus_set()
            self.menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.menu.grab_release()
            
    def select_all(self):
        self.target.event_generate("<<SelectAll>>")
        
        
    # --- IMPORT LOGIC ---
def import_playlist_file(playlist_path):
    """Liest M3U, XML oder JSON und gibt eine Liste von Tracks zurück."""
    tracks = []
    if not os.path.exists(playlist_path): return []
    
    ext = os.path.splitext(playlist_path)[1].lower()
    base_dir = os.path.dirname(playlist_path) # Für relative Pfade in M3U
    
    try:
        # 1. JSON (Unser eigenes Format - Volle Daten)
        if ext == '.json':
            with open(playlist_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Prüfen ob es unser Format ist
                if "tracks" in data:
                    for t in data["tracks"]:
                        if os.path.exists(t['Pfad']):
                            tracks.append(t)

        # 2. Rekordbox XML (Volle Daten)
        elif ext == '.xml':
            tree = ET.parse(playlist_path)
            root = tree.getroot()
            # Suche in COLLECTION -> TRACK
            collection = root.find("COLLECTION")
            if collection is not None:
                for tr in collection.findall("TRACK"):
                    # Pfad decodieren (file://localhost/...)
                    raw_loc = tr.get("Location", "")
                    path = urllib.parse.unquote(raw_loc.replace("file://localhost", ""))
                    
                    # Windows Fix (falls nötig)
                    if os.name == 'nt' and path.startswith("/"): path = path[1:]
                    
                    if os.path.exists(path):
                        # Metadaten auslesen
                        bpm = tr.get("AverageBpm", "0")
                        key = tr.get("Tonality", "-")
                        name = tr.get("Name", os.path.basename(path))
                        
                        tracks.append({
                            "Dateiname": name,
                            "Pfad": path,
                            "BPM": float(bpm) if bpm else 0,
                            "Camelot": key,
                            "Key": key, # Rekordbox nutzt oft Camelot als Key
                            "Tags": "Imported",
                            "Time": "--:--" # XML hat TotalTime in Sekunden, könnte man umrechnen
                        })

        # 3. M3U / M3U8 (Nur Pfade)
        elif ext == '.m3u' or ext == '.m3u8':
            with open(playlist_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line = line.strip()
                    if not line or line.startswith("#"): continue
                    
                    # Pfad prüfen (Absolut oder Relativ?)
                    check_path = line
                    if not os.path.isabs(check_path):
                        check_path = os.path.join(base_dir, line)
                    
                    if os.path.exists(check_path):
                        tracks.append({
                            "Dateiname": os.path.basename(check_path),
                            "Pfad": check_path,
                            "BPM": 0,       # Unbekannt
                            "Camelot": "-", # Unbekannt
                            "Key": "-",
                            "Tags": "Pending",
                            "Time": "--:--"
                        })
                        
    except Exception as e:
        print(f"Import Error: {e}")
        
    return tracks    

# --- METADATA INFO POPUP ---
def get_raw_metadata_string(path):
    """Liest ALLE technischen und Tag-Daten aus"""
    if not os.path.exists(path): return "Datei nicht gefunden."
    
    lines = []
    lines.append(f"FILE: {os.path.basename(path)}")
    lines.append(f"PATH: {path}")
    lines.append("-" * 40)
    
    try:
        f = mutagen.File(path)
        if not f: return "Format nicht unterstützt oder Datei defekt."
        
        # 1. Technische Daten
        if f.info:
            lines.append("--- TECH INFO ---")
            lines.append(f"Duration: {int(f.info.length)} sec")
            if hasattr(f.info, 'bitrate'): lines.append(f"Bitrate: {int(f.info.bitrate / 1000)} kbps")
            if hasattr(f.info, 'sample_rate'): lines.append(f"Sample Rate: {f.info.sample_rate} Hz")
            if hasattr(f.info, 'channels'): lines.append(f"Channels: {f.info.channels}")
            lines.append("")

        # 2. Alle Tags
        lines.append("--- TAGS (RAW) ---")
        # Mutagen Tags sind Dictionary-ähnlich
        for key, value in f.tags.items():
            # Werte schön formatieren
            val_str = str(value)
            # Bei Listen (oft bei MP3/M4A) nur den Inhalt zeigen
            if isinstance(value, list):
                val_str = ", ".join([str(v) for v in value])
            
            # Lange Base64 Strings (Cover Art) kürzen
            if len(val_str) > 100: 
                val_str = val_str[:100] + "... [DATA]"
                
            lines.append(f"{key}: {val_str}")
            
    except Exception as e:
        lines.append(f"Error reading tags: {e}")
        
    return "\n".join(lines)

def show_details_popup(parent, file_path):
    """Öffnet ein Fenster mit den Rohdaten"""
    if not file_path: return
    
    info_text = get_raw_metadata_string(file_path)
    
    # Popup Fenster
    top = ctk.CTkToplevel(parent)
    top.title("File Details")
    top.geometry("275x375")
    top.attributes("-topmost", True) # Immer im Vordergrund
    
    # Textbox
    textbox = ctk.CTkTextbox(top, font=("Consolas", 12))
    textbox.pack(fill="both", expand=True, padx=10, pady=10)
    textbox.insert("0.0", info_text)
    
    # Rechtsklick Menü auch hier aktivieren!
    RightClickMenu(textbox) 
    
    textbox.configure(state="disabled") # Read-only
        # --- NEU: WIR GEBEN DIE OBJEKTE ZURÜCK ---
    return top, textbox

def get_open_key(camelot_code):
    """Wandelt Camelot (8A/8B) in Traktor Open Key (8m/8d) um"""
    if not camelot_code or len(camelot_code) < 2:
        return ""
    
    code = camelot_code.strip().upper()
    # Open Key zählt anders als Camelot: C-Dur ist 8B bzw. 1d, G-Dur 9B bzw. 2d.
    # A wird zu m (moll), B wird zu d (dur).
    try:
        number, letter = int(code[:-1]), code[-1]
    except ValueError:
        return ""
    if not 1 <= number <= 12 or letter not in "AB":
        return ""
    return f"{(number - 8) % 12 + 1}{'m' if letter == 'A' else 'd'}"

def reveal_in_finder(path):
    """Öffnet den Finder (Mac) oder Explorer (Win) und markiert die Datei."""
    if not path or not os.path.exists(path): return

    try:
        system_name = platform.system()

        if system_name == "Darwin": # macOS
            # 'open -R' öffnet den Ordner und markiert die Datei (Reveal)
            subprocess.run(["open", "-R", path])

        elif system_name == "Windows": # Windows
            # 'explorer /select' macht das Gleiche unter Windows
            subprocess.run(f'explorer /select,"{path}"')

        else: # Linux (Fallback)
            subprocess.run(["xdg-open", os.path.dirname(path)])

    except Exception as e:
        print(f"Reveal-Fehler: {e}")

class ShortcutOverviewWindow(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Keyboard Shortcuts & Commands")
        self.geometry("550x650")

        # Fenster-Einstellungen
        self.lift()
        self.focus_force()
        self.grab_set()

        # Titel
        ctk.CTkLabel(self, text="⌨️ Shortcut Cheat-Sheet", font=("Arial", 24, "bold")).pack(pady=(20, 10))
        ctk.CTkLabel(self, text="Handle the AI Suite like an instrument.", text_color="gray").pack(pady=(0, 15))

        # Scroll-Container
        scroll = ctk.CTkScrollableFrame(self, width=450, height=450)
        scroll.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        # --- FIX: Cmd+W abfangen ---
        def close_help(event=None):
            self.destroy()
            return "break"

        self.bind("<Command-w>", close_help)
        self.bind("<Control-w>", close_help)
        # --------

        # --- DIE DATEN (Exakt nach deiner Liste) ---
        shortcuts = [
    ("🌍 GLOBAL NAVIGATION", [
        ("Cmd + ⬅️ / ➡️", "Switch Tab (Previous/Next)"),
        ("Cmd + 9 / 0", "Volume 🔉/🔊 (Softer/Louder)"),
        ("F1", "Show Help")
    ]),
    ("🔍 ANALYZER (Playlist & DJ)", [
        ("Space", "Play/Pause ▶️/⏸️"),
        ("S", "Stop ⏹️ (Reset)"),
        ("⬅️ / ➡️", "Rewind ⏪/ Fast Forward ⏩ (10s)"),
        ("I / O", "Set Loop IN/OUT 📥/📤"),
        ("P", "Preview Loop 🔁"),
        ("K", "Exit Loop (Seamless Transition) ➡️"),
        ("L", "Save Cut as WAV 💾"),
        ("M", "Meta Details ℹ️"),
        ("1 - 6", "Smart Loop ⚡ (1, 2, 4, 8, 16, 32 Bars)"),

        ("Enter", "Start Scan 🚀"),
        ("Esc", "Cancel Scan 🛑"),
        ("#", "Choose Folder 📂"),
        ("+", "Add Files 📄"),
        ("R", "Remove Track 🚫"),
        ("Z", "Undo ↩️"),
        ("J / H", "Import Playlist 📥/Export Playlist 📤")
    ]),
    ("✂️ STEMS AI (Remixing)", [
        ("Enter", "Start Separation ✂️"),
        ("Esc", "Cancel Batch 🛑"),
        ("#", "Add Files ➕"),
        ("T", "Sync from Analyzer 📥"),
        ("R / C", "Remove/ Clear List 🚫🗑️"),
        ("Z", "Undo ↩️")
    ]),
    ("🤖 AI CHAT", [
        ("Cmd + Enter", "Send Message 💬"),
        ("Esc", "Stop Answer ⏹️"),
        ("Cmd + #", "Choose Model Folder 📂"),
        ("Cmd + +", "Start Engine 🚀"),
        ("Cmd + S", "Save History 💾"),
        ("Cmd + E", "Export to HTML 🌐"),
        ("Cmd + D", "Clear Context 🗑️")
    ]),
    ("📝 TRANSCRIBER (Lyrics/Subs)", [
        ("Enter", "Start Transcription 📝"),
        ("Esc", "Cancel 🛑"),
        ("#", "Add Vocal/Video ➕"),
        ("T", "Sync from Analyzer 📥"),
        ("R / C", "Remove/Clear ❌🗑️"),
        ("Z", "Undo ↩️")
    ]),
    ("🎹 MELODY LAB (Creative)", [
        ("Enter", "Generate Melody 🎲"),
        ("Space", "Play/Pause ▶️/⏸️"),
        ("Cmd + S", "Save Midi 💾"),
        ("+", "Generate Full Midi Loop 🔁📄"),

    ]),
    ("✏️ META EDITOR (Tagging)", [
        ("Cmd + S", "Save 💾"),
        ("#", "Load File 📄"),
        ("T", "Sync from Analyzer 📥"),
        ("M", "Meta Details ℹ️"),
        ("R / C", "Remove/Clear ❌🗑️"),
        ("Z", "Undo ↩️")
    ])
]

        # --- TABELLE GENERIEREN ---
        for category, items in shortcuts:
            # Kategorie-Header
            header_frame = ctk.CTkFrame(scroll, fg_color="transparent")
            header_frame.pack(fill="x", pady=(20, 5))
            ctk.CTkLabel(header_frame, text=category, font=("Arial", 16, "bold"), text_color="#007aff", anchor="w").pack(side="left")
            ctk.CTkFrame(header_frame, height=2, fg_color="#333").pack(side="bottom", fill="x", pady=2)

            # Einträge
            for key, desc in items:
                row = ctk.CTkFrame(scroll, fg_color="transparent")
                row.pack(fill="x", pady=2)

                # Taste (Links)
                k_lbl = ctk.CTkLabel(row, text=key, font=("Consolas", 13, "bold"), width=140, anchor="e", text_color="#FFA500")
                k_lbl.pack(side="left", padx=(0, 15))

                # Beschreibung (Rechts)
                d_lbl = ctk.CTkLabel(row, text=desc, font=("Arial", 13), anchor="w", text_color=("black", "white"))
                d_lbl.pack(side="left", fill="x", expand=True)