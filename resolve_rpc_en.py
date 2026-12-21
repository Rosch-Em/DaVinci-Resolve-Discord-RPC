import os
import sys
import time
import psutil
from pypresence import Presence

# Default Windows path for DaVinci Resolve's scripting API
RESOLVE_API_PATH = (
    r"C:\ProgramData\Blackmagic Design\DaVinci Resolve"
    r"\Support\Developer\Scripting\Modules"
)
if os.path.isdir(RESOLVE_API_PATH) and RESOLVE_API_PATH not in sys.path:
    sys.path.append(RESOLVE_API_PATH)

try:
    import DaVinciResolveScript as dvr_script  # noqa: E402
except ImportError:
    # Show errors even when running as .pyw (no console)
    import ctypes

    ctypes.windll.user32.MessageBoxW(
        None,
        "DaVinci Resolve scripting module not found. Is DaVinci Resolve installed in the default location?",
        "DaVinci Resolve RPC",
        0x10,
    )
    sys.exit(1)

# Public Discord Application ID (replace with your own if using custom assets)
CLIENT_ID = "1584645680268451910"
PROCESS_NAME = "Resolve.exe"
LARGE_IMAGE = "davinci_logo"
POLL_SECONDS = 5

# Mapping: Resolve page key -> (details line, state line, small asset key)
PAGES = {
    "media": ("Media Page", "Managing Media", "media"),
    "photo": ("Photo Page", "Editing Photos", "photo"),
    "cut": ("Cut Page", "Quick Cutting", "cut"),
    "edit": ("Edit Page", "Video Editing", "edit"),
    "fusion": ("Fusion Page", "VFX & Compositing", "fusion"),
    "color": ("Color Page", "Color Grading", "color"),
    "fairlight": ("Fairlight Page", "Audio & Mixing", "fairlight"),
    "deliver": ("Deliver Page", "Rendering / Export", "deliver"),
}


def resolve_running() -> bool:
    for proc in psutil.process_iter(["name"]):
        name = proc.info.get("name")
        if name and name.lower() == PROCESS_NAME.lower():
            return True
    return False


def get_resolve_handle():
    # Returns None if Resolve is still loading or external scripting is unavailable
    try:
        return dvr_script.scriptapp("Resolve")
    except Exception:
        return None


def main() -> None:
    rpc = None
    resolve = None
    start_ts = None
    # Sentinel object to guarantee an initial RPC update after connect
    last_page = object()

    try:
        while True:
            if not resolve_running():
                # Drop the old handle, even if Discord is not connected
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

            # Only query the active page — project names are intentionally never read
            page = None
            if resolve is not None:
                try:
                    page = resolve.GetCurrentPage()
                except Exception:
                    resolve = None

            if page != last_page:
                detail_text, state_text, small_img = PAGES.get(
                    page, ("DaVinci Resolve", "Working on a project", None)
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