# DaVinci Resolve Discord Rich Presence

A lightweight background watcher for Windows that updates your Discord Rich Presence with the active DaVinci Resolve page (`Media`, `Photo`, `Cut`, `Edit`, `Fusion`, `Color`, `Fairlight`, `Deliver`) and matching icon.

- **Privacy-first:** Only queries the active page. Project names, timelines, bins, and media paths are never read or sent.
- **Page detection requires DaVinci Resolve Studio:** External scripting is a Studio feature. With the free version the script cannot read the active page and only shows a generic status.
- **Bilingual scripts:** Includes `resolve_rpc_en.py` (English) and `resolve_rpc_de.py` (German).

## Dependencies & How It Works

1. **Python 3.10+ (Windows):** Runs the watcher script.
2. **Discord Desktop Client:** Required locally for IPC Rich Presence updates (browser Discord does not expose local RPC pipes).
3. **DaVinci Resolve Scripting Module (`DaVinciResolveScript`):** Shipped locally with Resolve under `C:\ProgramData\Blackmagic Design\DaVinci Resolve\Support\Developer\Scripting\Modules`. No `pip` package is needed for this module.
4. **`pypresence`:** Third-party Python wrapper for Discord's local IPC Rich Presence protocol.
5. **`psutil`:** Third-party Python library used to detect whether `Resolve.exe` is currently running.

## Step-by-Step Setup

### 1. Install Python (if not already installed)
1. Download Python 3.10 or newer from [python.org](https://www.python.org/downloads/).
2. Run the installer and check **Add python.exe to PATH**.
3. Verify in Command Prompt / PowerShell:
   ```bash
   python --version
   ```

### 2. Clone or download this repository
```bash
git clone https://github.com/Rosch-Em/DaVinci-Resolve-Discord-RPC.git
cd DaVinci-Resolve-Discord-RPC
```

### 3. Install Python dependencies
```bash
pip install -r requirements.txt
```

### 4. Enable external scripting in DaVinci Resolve Studio

1. Open DaVinci Resolve.
2. Go to **Preferences -> System -> General**.
3. Set **External scripting using** to **Local**.
4. Save and restart DaVinci Resolve if prompted.

### 5. Disable Discord's auto-detected entry (recommended)

In Discord, go to **User Settings -> Registered Games** (or Activity Privacy settings) and hide/disable any automatic `Resolve.exe` entry so you do not get duplicate activity cards.

### 6. Run the script

* English:
  ```bash
  python resolve_rpc_en.py
  ```

* German:
  ```bash
  python resolve_rpc_de.py
  ```

### 7. Optional: Run silently on Windows startup

1. Rename `resolve_rpc_en.py` (or `resolve_rpc_de.py`) to `.pyw` so no console window stays open.
2. Press `Win + R`, type `shell:startup`, and place a shortcut to the `.pyw` file there.
3. To stop it later, end `pythonw.exe` / `python.exe` in Task Manager.

## Custom Discord Application & Assets (Optional)

By default, the scripts use a shared `CLIENT_ID` for convenience. Newly uploaded Discord assets can take a few minutes to propagate across Discord's CDN.

If you want to host your own application ID and assets:

1. Create an application in the [Discord Developer Portal](https://discord.com/developers/applications) and copy its **Application ID**.
2. Upload your own square artwork under **Rich Presence -> Art Assets** using these keys:
   * Large image: `davinci_logo`
   * Small badges: `media`, `photo`, `cut`, `edit`, `fusion`, `color`, `fairlight`, `deliver`
3. Replace `CLIENT_ID` in your script with your own ID.

## Disclaimer, Affiliation & License

* **No affiliation:** This project is an independent community script and is **not** affiliated with, endorsed by, or sponsored by Blackmagic Design Pty. Ltd. or Discord Inc.
* **Trademarks & assets:** *DaVinci Resolve* and *Discord* are trademarks of their respective owners. Do not redistribute copyrighted or trademarked brand assets without permission; provide your own artwork when creating a custom Discord application.
* **No warranty / liability:** Provided "AS IS", without warranty of any kind, express or implied. The author is not liable for any damages, data loss, account/API issues, or disruptions arising from the use of this software.
* **License:** MIT License (see `LICENSE`).
