"""Launch PALETTE with python main.py."""

import sys
from pathlib import Path
from tkinter import TclError, TkVersion, colorchooser, filedialog, messagebox, simpledialog

import customtkinter as ctk

from palette import Library, contrasting_text, export_png, generate_palette

BG = "#111111"
PANEL = "#191919"
LINE = "#383838"
WHITE = "#FFFFFF"
MUTED = "#B5B5B5"
ACID = "#E8FF00"


class PaletteApp(ctk.CTk):
    def __init__(self):
        super().__init__(fg_color=BG)
        self.title("PALETTE — Color Studio")
        self.geometry("1040x760")
        self.minsize(760, 660)
        self.colors = generate_palette()
        self.library = Library()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=3, minsize=205)
        self.rowconfigure(4, weight=2, minsize=108)
        self.tiles = []
        self.build()
        self.refresh_colors()
        self.refresh_library()
        self.status(self.library.warning or "Ready. Pick a color or generate a new palette.")

    @staticmethod
    def label(parent, text, size=13, color=WHITE, bold=False, **kwargs):
        return ctk.CTkLabel(parent, text=text, text_color=color,
                            font=ctk.CTkFont(size=size, weight="bold" if bold else "normal"), **kwargs)

    @staticmethod
    def button(parent, text, command, primary=False, **kwargs):
        return ctk.CTkButton(parent, text=text, command=command, corner_radius=0,
                             fg_color=ACID if primary else PANEL,
                             hover_color="#C8DC00" if primary else LINE,
                             text_color=BG if primary else WHITE,
                             border_width=2, border_color=ACID if primary else LINE,
                             font=ctk.CTkFont(size=13, weight="bold"), **kwargs)

    def build(self):
        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.grid(row=0, column=0, sticky="ew", padx=24, pady=(16, 9))
        frame.columnconfigure(0, weight=1)
        self.label(frame, "DESKTOP COLOR STUDIO", 12, ACID, True).grid(row=0, column=0, sticky="w")
        self.label(frame, "PALETTE", 57, bold=True).grid(row=1, column=0, sticky="w")
        self.label(frame, "01 / COLOR WORKSPACE", 12, MUTED, True).grid(row=1, column=1, sticky="se", pady=10)

        toolbar = ctk.CTkFrame(self, fg_color="transparent")
        toolbar.grid(row=1, column=0, sticky="ew", padx=24, pady=(0, 12))
        for text, action, primary, width in (
            ("GENERATE", self.generate, True, 145), ("SAVE PALETTE", self.save, False, 130),
            ("EXPORT PNG", self.export, False, 125),
        ):
            self.button(toolbar, text, action, primary, width=width, height=38).pack(side="left", padx=(0, 8))

        board = ctk.CTkFrame(self, fg_color="transparent")
        board.grid(row=2, column=0, sticky="nsew", padx=24)
        board.rowconfigure(0, weight=1)
        for i in range(5):
            board.columnconfigure(i, weight=1, uniform="swatch")
            tile = ctk.CTkFrame(board, fg_color=PANEL, corner_radius=0, border_width=2, border_color=LINE)
            tile.grid(row=0, column=i, padx=(0, 8 if i < 4 else 0), sticky="nsew")
            tile.rowconfigure(0, weight=1)
            tile.columnconfigure((0, 1), weight=1, uniform="action")
            swatch = ctk.CTkFrame(tile, corner_radius=0)
            swatch.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=2, pady=(2, 0))
            number = self.label(swatch, f"{i + 1:02d}", 12, bold=True)
            number.pack(anchor="nw", padx=10, pady=7)
            value = self.label(swatch, "", 20, bold=True)
            value.pack(side="bottom", pady=10)
            self.button(tile, "EDIT", lambda n=i: self.edit(n), width=1, height=33).grid(row=1, column=0, sticky="ew")
            self.button(tile, "COPY", lambda n=i: self.copy(n), width=1, height=33).grid(row=1, column=1, sticky="ew")
            self.tiles.append((swatch, number, value))

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=3, column=0, sticky="ew", padx=24, pady=(13, 5))
        self.label(header, "SAVED PALETTES", 19, bold=True).pack(side="left")
        self.count = self.label(header, "", 12, ACID, True)
        self.count.pack(side="right")
        self.saved = ctk.CTkScrollableFrame(self, fg_color=PANEL, corner_radius=0, border_width=2, border_color=LINE)
        self.saved.grid(row=4, column=0, sticky="nsew", padx=24)
        self.saved.columnconfigure(0, weight=1)
        self.footer = self.label(self, "", 12, MUTED, anchor="w", justify="left", wraplength=700)
        self.footer.grid(row=5, column=0, sticky="ew", padx=24, pady=(5, 8))

    def status(self, text):
        self.footer.configure(text=text)

    def refresh_colors(self):
        for color, (swatch, number, value) in zip(self.colors, self.tiles):
            swatch.configure(fg_color=color)
            ink = contrasting_text(color)
            number.configure(text_color=ink)
            value.configure(text=color, text_color=ink)

    def refresh_library(self):
        for child in self.saved.winfo_children():
            child.destroy()
        records = self.library.records
        self.count.configure(text=f"{len(records):02d} SAVED")
        if not records:
            self.label(self.saved, "No saved palettes yet.", color=MUTED).grid(sticky="w", padx=10, pady=8)
        for i, record in enumerate(records):
            row = ctk.CTkFrame(self.saved, fg_color=BG, corner_radius=0)
            row.grid(row=i, column=0, sticky="ew", padx=5, pady=3)
            for color in record["colors"]:
                ctk.CTkFrame(row, width=19, height=25, fg_color=color, corner_radius=0).pack(side="left", padx=(4, 0), pady=6)
            self.button(row, "DELETE", lambda n=i: self.delete(n), width=72, height=30).pack(side="right", padx=5)
            self.button(row, "LOAD", lambda n=i: self.load(n), width=64, height=30).pack(side="right")
            name = record["name"]
            self.label(row, name if len(name) <= 42 else name[:41] + "…", bold=True, anchor="w").pack(side="left", fill="x", expand=True, padx=10)

    def generate(self):
        self.colors = generate_palette()
        self.refresh_colors()
        self.status("New palette generated.")

    def edit(self, index):
        _, selected = colorchooser.askcolor(color=self.colors[index], parent=self, title=f"Edit color {index + 1:02d}")
        if selected:
            self.colors[index] = selected.upper()
            self.refresh_colors()
            self.status(f"Color {index + 1:02d} updated to {self.colors[index]}.")

    def copy(self, index):
        try:
            self.clipboard_clear()
            self.clipboard_append(self.colors[index])
        except TclError as exc:
            messagebox.showerror("Clipboard unavailable", str(exc), parent=self)
        else:
            self.status(f"Copied {self.colors[index]} to the clipboard.")

    def save(self):
        name = simpledialog.askstring("Save palette", "Palette name:", initialvalue=f"Palette {len(self.library.records) + 1:02d}", parent=self)
        if name is None:
            return
        if not name.strip():
            self.status("Enter a name to save this palette.")
            return
        if len(name.strip()) > 60:
            self.status("Palette names must be 60 characters or fewer.")
            return
        try:
            self.library.add(name, self.colors)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Could not save palette", str(exc), parent=self)
            return
        self.refresh_library()
        self.status(f"Saved {name.strip()}.")

    def load(self, index):
        record = self.library.records[index]
        self.colors = record["colors"].copy()
        self.refresh_colors()
        self.status(f"Loaded {record['name']}.")

    def delete(self, index):
        name = self.library.records[index]["name"]
        if not messagebox.askyesno("Delete palette", f"Delete “{name}” from your library?", parent=self):
            return
        try:
            self.library.delete(index)
        except OSError as exc:
            messagebox.showerror("Could not delete palette", str(exc), parent=self)
            return
        self.refresh_library()
        self.status(f"Deleted {name}.")

    def export(self):
        path = filedialog.asksaveasfilename(parent=self, title="Export palette", initialfile="palette.png",
                                           defaultextension=".png", filetypes=[("PNG image", "*.png")])
        if not path:
            return
        try:
            export_png(self.colors, path)
        except (OSError, ValueError) as exc:
            messagebox.showerror("Could not export PNG", str(exc), parent=self)
            return
        self.status(f"Exported {Path(path).name}.")


def main():
    if sys.platform == "darwin" and TkVersion < 8.6:
        raise SystemExit(
            f"PALETTE cannot launch with Tk {TkVersion:g} ({sys.executable}). "
            "On macOS, use Python 3.12+ with Tk 8.6 or newer. "
            "See the macOS setup steps in README.md."
        )
    ctk.set_appearance_mode("dark")
    app = PaletteApp()
    app.mainloop()


if __name__ == "__main__":
    main()
