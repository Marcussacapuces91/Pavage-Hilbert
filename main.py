import argparse
import tkinter as tk
from itertools import pairwise
from math import trunc
from tkinter import filedialog, ttk
from typing import Generator

from PIL import Image, ImageDraw, ImageTk


def centre_carre(a: complex, b: complex) -> complex:
    """
    Centre du carré construit sur le segment orienté AB,
    du côté anti-horaire (direct).
    """
    if a == b:
        raise ValueError("a should be != to b!")
    return (a + b + 1j * (b - a)) / 2

def hilbert(a: complex, b: complex, rec: int, sens: bool) -> Generator[complex]:
    """
    Découpage du carré de base ab en 4 sous carrés passant tous par le centre c du carré initial.
    Ensuite la fonction rend les 4 points de passage, centre des 4 petits carrés parcourus soit dans le send "direct"
    (True) de a vers b, soit dans le sens "inverse" (False) de b vers a.
    """

    if a == b:
        raise ValueError("a should be != to b!")

    if rec == 1:
        yield centre_carre(a, b)
        return

    c = centre_carre(a, b)
    v = c - (a+b) / 2
    d = a + v
    e = b + v

    steps = (
        hilbert(d, a, rec - 1, not sens),
        hilbert(d, c, rec - 1, sens),
        hilbert(c, e, rec - 1, sens),
        hilbert(b, e, rec - 1, not sens)
    )

    for sub in steps if sens else reversed(steps):
        yield from sub

PALETTES = {
    "neon": ((38, 234, 255), (150, 92, 255), (255, 64, 129)),
    "sunset": ((255, 107, 107), (255, 177, 66), (255, 235, 129)),
    "ocean": ((15, 82, 186), (0, 180, 216), (72, 202, 228)),
    "mono": ((255, 255, 255), (255, 255, 255), (255, 255, 255)),
}


def interpolate(start: tuple[int, int, int], end: tuple[int, int, int], amount: float) -> tuple[int, int, int]:
    return tuple(round(a + (b - a) * amount) for a, b in zip(start, end))


def palette_color(palette: str, progress: float) -> tuple[int, int, int]:
    colors = PALETTES[palette]
    if progress <= 0.5:
        return interpolate(colors[0], colors[1], progress * 2)
    return interpolate(colors[1], colors[2], (progress - 0.5) * 2)


def generate_curve(width: int, rec: int) -> list[tuple[float, float]]:
    margin = width * 0.08
    start = width - margin + (width - margin) * 1j
    end = margin + (width - margin) * 1j
    points = [pt for pt in hilbert(start, end, rec, False)]
    return [(pt.real, pt.imag) for pt in points]


def render_hilbert(
    width: int = 1024,
    rec: int = 10,
    palette: str = "neon",
    line_width: int = 2,
    background: str = "#0B1020",
) -> Image.Image:
    if width < 128 or width > 4096:
        raise ValueError("width must be between 128 and 4096")
    if rec < 1 or rec > 12:
        raise ValueError("rec must be between 1 and 12")
    if line_width < 1 or line_width > 16:
        raise ValueError("line_width must be between 1 and 16")
    if palette not in PALETTES:
        raise ValueError(f"palette must be one of: {', '.join(PALETTES)}")

    size = trunc(width * 1.1)
    image = Image.new("RGB", (size, size), background)
    draw = ImageDraw.Draw(image)
    points = generate_curve(width, rec)

    count = max(1, len(points) - 1)
    for i, (pt1, pt2) in enumerate(pairwise(points)):
        progress = i / count
        color = palette_color(palette, progress)
        draw.line(
            [(round(pt1[0]), round(pt1[1]),), (round(pt2[0]), round(pt2[1]),)],
            fill=color,
            width=line_width,
            joint="curve",
        )
    return image


def save_image(image: Image.Image, filename: str) -> None:
    image.save(filename, format="PNG")


class HilbertApp:
    def __init__(self, window: tk.Tk, width: int, rec: int, filename: str) -> None:
        self.window = window
        window.title("Pavage de Hilbert")
        window.geometry("1120x760")
        window.configure(bg="#090D18")

        main = ttk.Frame(window, padding=16)
        main.pack(fill="both", expand=True)

        controls = ttk.Frame(main)
        controls.pack(fill="x", pady=(0, 12))

        ttk.Label(controls, text="Ordre").pack(side="left")
        self.rec_var = tk.IntVar(value=rec)
        rec_scale = tk.Scale(
            controls,
            from_=1,
            to=10,
            orient="horizontal",
            variable=self.rec_var,
            length=180,
            command=lambda _: window.after_idle(self.render),
            bg="#090D18",
            fg="#F7F8FF",
            highlightthickness=0,
            troughcolor="#202640",
        )
        rec_scale.pack(side="left", padx=(8, 18))

        ttk.Label(controls, text="Palette").pack(side="left")
        self.palette_var = tk.StringVar(value="neon")
        palette = ttk.Combobox(
            controls,
            textvariable=self.palette_var,
            values=list(PALETTES),
            state="readonly",
            width=12,
        )
        palette.pack(side="left", padx=(8, 18))
        palette.bind("<<ComboboxSelected>>", lambda _: self.render())

        ttk.Label(controls, text="Trait").pack(side="left")
        self.line_var = tk.IntVar(value=2)
        line_scale = tk.Scale(
            controls,
            from_=1,
            to=8,
            orient="horizontal",
            variable=self.line_var,
            length=120,
            command=lambda _: window.after_idle(self.render),
            bg="#090D18",
            fg="#F7F8FF",
            highlightthickness=0,
            troughcolor="#202640",
        )
        line_scale.pack(side="left", padx=(8, 18))

        export = ttk.Button(controls, text="Exporter PNG", command=self.export)
        export.pack(side="right")

        self.canvas = tk.Label(main, bg="#090D18")
        self.canvas.pack(fill="both", expand=True)
        self.filename = filename
        self.preview_width = width
        self.preview_image = None
        self.photo = None
        self.render()

    def render(self) -> None:
        preview = render_hilbert(
            width=min(self.preview_width, 900),
            rec=self.rec_var.get(),
            palette=self.palette_var.get(),
            line_width=self.line_var.get(),
        )
        preview.thumbnail((1060, 660), Image.Resampling.LANCZOS)
        self.preview_image = preview
        self.photo = ImageTk.PhotoImage(preview)
        self.canvas.configure(image=self.photo)

    def export(self) -> None:
        filename = filedialog.asksaveasfilename(
            title="Exporter le pavage",
            initialfile=self.filename,
            defaultextension=".png",
            filetypes=[("Image PNG", "*.png")],
        )
        if filename:
            save_image(
                render_hilbert(
                    width=1024,
                    rec=self.rec_var.get(),
                    palette=self.palette_var.get(),
                    line_width=self.line_var.get(),
                ),
                filename,
            )


def main(
    width: int = 1024,
    rec: int = 5,
    filename: str = "hilbert.png",
    display: bool = True,
    palette: str = "neon",
    line_width: int = 2,
) -> None:
    image = render_hilbert(width, rec, palette, line_width)
    save_image(image, filename)

    if display:
        root = tk.Tk()
        HilbertApp(root, width, rec, filename)
        root.mainloop()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--width", type=int, default=1024)
    parser.add_argument("--rec", type=int, default=5)
    parser.add_argument("--filename", type=str, default="hilbert.png")
    parser.add_argument("--palette", choices=list(PALETTES), default="neon")
    parser.add_argument("--line-width", type=int, default=2)

    args = parser.parse_args()
    main(
        args.width,
        args.rec,
        args.filename,
        display=not args.headless,
        palette=args.palette,
        line_width=args.line_width,
    )
