# PALETTE

PALETTE is an offline desktop color studio. Generate a coordinated five-color palette, edit any swatch with the system color picker, and copy its HEX code with **Copy**. Use **Save Palette** to add a named snapshot to your library, then **Load** or **Delete** it from the saved list. **Export PNG** saves a 1500 × 660 image with all five labeled swatches.

## Run from source

Install Python 3.12 or newer with Tcl/Tk support (the python.org installers include it). If needed, check Tk with `python -m tkinter` after activating the virtual environment.

**macOS (Terminal)**

Install Python 3.12 from python.org. Do not use `/usr/bin/python3`: the Apple-supplied Tk 8.5 can open a window without drawing the interface. If `.venv` already exists and was created with Apple's Python, rename it before creating a new one.

```sh
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c 'import sys, tkinter, PIL; print(sys.executable, tkinter.TkVersion, PIL.__version__)'
python main.py
```

For a newer python.org release, substitute its version in the first command. In VS Code, run **Python: Select Interpreter** and choose `.venv/bin/python` so the editor sees the same installed packages as the terminal.

**Windows (PowerShell) — quick start**

Install Git and Python 3.12 first, then paste this entire block into PowerShell. It clones the repository, creates an isolated environment, installs dependencies, runs the tests, and launches the app. It does **not** build an EXE.

```powershell
$ErrorActionPreference = "Stop"

git clone https://github.com/queotaforuer/Palette.git
if ($LASTEXITCODE -ne 0) { throw "Git clone failed." }
Set-Location Palette

py -3.12 -m venv .venv
if ($LASTEXITCODE -ne 0) { throw "Could not create the virtual environment. Check that Python 3.12 is installed." }

.\.venv\Scripts\python.exe -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "Could not upgrade pip." }

.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Could not install requirements." }

.\.venv\Scripts\python.exe -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Tests failed; the app was not launched." }

.\.venv\Scripts\python.exe main.py
```

If using a newer Python version on Windows, replace `-3.12` with the installed version. If the `Palette` folder already exists, open PowerShell in its parent directory and remove or rename the old folder before running the quick-start block again.

## Local storage

- macOS: `~/Library/Application Support/PALETTE/palettes.json`
- Windows: `%LOCALAPPDATA%\PALETTE\palettes.json`
- Linux: `$XDG_DATA_HOME/PALETTE/palettes.json` or `~/.local/share/PALETTE/palettes.json`

A missing file starts an empty library. If the file is malformed, PALETTE retains any valid entries it can read and preserves the original in a `palettes-recovery-*.json` file before the next library change.

## Build the Windows executable

Run these commands **on Windows** after setting up the environment above:

```powershell
.\.venv\Scripts\python.exe -m pip install "pyinstaller>=6,<7"
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm PALETTE.spec
```

Launch `dist\PALETTE\PALETTE.exe`. Distribute the **entire** `dist\PALETTE` directory (for example, as a ZIP), not just the executable. The included spec bundles CustomTkinter's assets and builds a windowed app without a console.

## Test

```sh
python -m unittest discover -s tests -v
```
