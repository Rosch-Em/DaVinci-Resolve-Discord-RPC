import os
import sys
import time
import psutil
from pypresence import Presence

# Standard-Windows-Pfad für die Scripting-API von DaVinci Resolve
RESOLVE_API_PATH = (
    r"C:\ProgramData\Blackmagic Design\DaVinci Resolve"
    r"\Support\Developer\Scripting\Modules"
)
if os.path.isdir(RESOLVE_API_PATH) and RESOLVE_API_PATH not in sys.path:
    sys.path.append(RESOLVE_API_PATH)

try:
    import DaVinciResolveScript as dvr_script  # noqa: E402
except ImportError:
    # Fehler auch als .pyw (ohne Konsole) anzeigen
    import ctypes

    ctypes.windll.user32.MessageBoxW(
        None,
        "Das Scripting-Modul von DaVinci Resolve wurde nicht gefunden. Ist DaVinci Resolve im Standardpfad installiert?",
        "DaVinci Resolve RPC",
        0x10,
    )
    sys.exit(1)

# Öffentliche Discord-Application-ID (für eigene Icons einfach austauschen)
CLIENT_ID = "1584645680268451910"
PROCESS_NAME = "Resolve.exe"
LARGE_IMAGE = "davinci_logo"
POLL_SECONDS = 5

# Zuordnung: Resolve-Page -> (Details-Zeile, Status-Zeile, kleines Asset)
PAGES = {
    "media": ("Media Page", "Medien verwalten", "media"),
    "photo": ("Photo Page", "Fotos bearbeiten", "photo"),
    "cut": ("Cut Page", "Schnellschnitt", "cut"),
    "edit": ("Edit Page", "Videoschnitt", "edit"),
    "fusion": ("Fusion Page", "VFX & Compositing", "fusion"),
    "color": ("Color Page", "Color Grading", "color"),
    "fairlight": ("Fairlight Page", "Audio & Mixing", "fairlight"),
    "deliver": ("Deliver Page", "Export / Render", "deliver"),
}


def resolve_running() -> bool:
    for proc in psutil.process_iter(["name"]):
        name = proc.info.get("name")
        if name and name.lower() == PROCESS_NAME.lower():
            return True
    return False


def get_resolve_handle():
    # Gibt None zurück, falls Resolve noch lädt oder externes Scripting gesperrt ist
    try:
        return dvr_script.scriptapp("Resolve")
    except Exception:
        return None


def main() -> None:
    rpc = None
    resolve = None
    start_ts = None
    # Sentinel-Objekt, damit nach dem Verbinden sicher ein Update rausgeht
    last_page = object()

    try:
        while True:
            if not resolve_running():
                # Alte Verbindung verwerfen, auch wenn Discord nicht verbunden ist
                resolve = None
                if rpc is not None:
                    try:
                        rpc.clear()
                        rpc.close()
                    except Exception:
                        pass
                    rpc = None
                    start_ts = None
                    last_page = object()
                time.sleep(POLL_SECONDS)
                continue

            if rpc is None:
                try:
                    rpc = Presence(CLIENT_ID)
                    rpc.connect()
                    start_ts = int(time.time())
                    last_page = object()
                except Exception:
                    rpc = None
                    time.sleep(POLL_SECONDS)
                    continue

            if resolve is None:
                resolve = get_resolve_handle()

            # Es wird bewusst nur die aktive Page abgefragt (kein Projektname)
            page = None
            if resolve is not None:
                try:
                    page = resolve.GetCurrentPage()
                except Exception:
                    resolve = None

            if page != last_page:
                detail_text, state_text, small_img = PAGES.get(
                    page, ("DaVinci Resolve", "In Bearbeitung", None)
                )
                payload = {
                    "details": detail_text,
                    "state": state_text,
                    "large_image": LARGE_IMAGE,
                    "large_text": "DaVinci Resolve",
                    "start": start_ts,
                }
                if small_img:
                    payload["small_image"] = small_img
                    payload["small_text"] = detail_text

                try:
                    rpc.update(**payload)
                    last_page = page
                except Exception:
                    rpc = None

            time.sleep(POLL_SECONDS)
    except KeyboardInterrupt:
        if rpc is not None:
            try:
                rpc.clear()
                rpc.close()
            except Exception:
                pass


if __name__ == "__main__":
    main()