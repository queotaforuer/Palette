"""Color generation, local storage and image export for PALETTE."""

import colorsys
import json
import os
import random
import re
import sys
import tempfile
from pathlib import Path
from uuid import uuid4

HEX = re.compile(r"#[0-9A-Fa-f]{6}")


def data_path():
    if sys.platform == "win32":
        root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local")
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        xdg = Path(os.environ.get("XDG_DATA_HOME") or "")
        root = xdg if xdg.is_absolute() else Path.home() / ".local" / "share"
    return root / "PALETTE" / "palettes.json"


def generate_palette():
    base = random.random()
    offsets = random.choice([
        (-34, -17, 0, 17, 34), (-16, 0, 16, 158, 198),
        (0, 12, 120, 240, 252), (-12, -6, 0, 6, 12),
    ])
    lightness = (.20, .34, .50, .66, .84)
    return [
        "#{:02X}{:02X}{:02X}".format(*(round(c * 255) for c in colorsys.hls_to_rgb(
            (base + offset / 360) % 1, light + random.uniform(-.035, .035),
            random.uniform(.45, .85),
        )))
        for offset, light in zip(offsets, lightness)
    ]


def contrasting_text(color):
    channels = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    linear = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in channels]
    luminance = sum(x * weight for x, weight in zip(linear, (.2126, .7152, .0722)))
    return "#111111" if (luminance + .05) / .05561 >= 1.05 / (luminance + .05) else "#FFFFFF"


def _valid(record):
    return (isinstance(record, dict) and isinstance(record.get("name"), str)
            and bool(record["name"].strip()) and isinstance(record.get("colors"), list)
            and len(record["colors"]) == 5
            and all(isinstance(c, str) and HEX.fullmatch(c) for c in record["colors"]))


class Library:
    def __init__(self, path=None):
        self.path = Path(path) if path is not None else data_path()
        self.records = []
        self.warning = ""
        self.unreadable = False
        self.recovery = None
        try:
            raw = self.path.read_bytes()
        except FileNotFoundError:
            return
        except OSError as exc:
            self.warning = f"Could not read saved palettes: {exc}"
            self.unreadable = True
            return
        try:
            records = json.loads(raw)
            if not isinstance(records, list):
                raise ValueError("Expected a list of palettes")
        except (ValueError, UnicodeError, RecursionError):
            self.recovery = raw
            self.warning = "Saved palettes could not be read. The original will be backed up before saving."
            return
        self.records = [{"name": r["name"], "colors": [c.upper() for c in r["colors"]]}
                        for r in records if _valid(r)]
        if len(self.records) != len(records):
            self.recovery = raw
            self.warning = "Some saved palettes were invalid. The original will be backed up before changes."

    def write(self, records):
        if self.unreadable:
            raise OSError("The saved palette file was unreadable at launch. Check permissions and restart PALETTE.")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if self.recovery is not None:
            backup = self.path.with_name(f"palettes-recovery-{uuid4().hex}.json")
            backup.write_bytes(self.recovery)
            self.recovery = None
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", suffix=".tmp",
                                             dir=self.path.parent, delete=False) as file:
                temporary = Path(file.name)
                json.dump(records, file, indent=2)
                file.write("\n")
            temporary.replace(self.path)
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
        self.records = records
        self.warning = ""

    def add(self, name, colors):
        record = {"name": name.strip(), "colors": list(colors)}
        if not _valid(record):
            raise ValueError("A palette needs a name and five HEX colors.")
        self.write([record, *self.records])

    def delete(self, index):
        self.write(self.records[:index] + self.records[index + 1:])


def export_png(colors, path):
    from PIL import Image, ImageDraw, ImageFont

    image = Image.new("RGB", (1500, 660), "#111111")
    draw = ImageDraw.Draw(image)
    draw.text((40, 42), "PALETTE / COLOR STUDY", fill="#E8FF00", font=ImageFont.load_default(size=30))
    font = ImageFont.load_default(size=36)
    for index, color in enumerate(colors):
        x = 40 + index * 286
        draw.rectangle((x, 108, x + 275, 607), fill=color)
        draw.text((x + 138, 565), color, anchor="mm", font=font, fill=contrasting_text(color))
    image.save(path, format="PNG")
