

import tkinter as tk
from itertools import pairwise
from math import trunc

from PIL import Image, ImageDraw


def centre_carre(a: complex, b: complex) -> complex:
    """
    Centre du carré construit sur le segment orienté AB,
    du côté anti-horaire (direct).
    """
    if a == b:
        raise ValueError("a should be != to b!")
    return (a + b + 1j * (b - a)) / 2

def hilbert(a: complex, b: complex, rec: int, sens: bool):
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

def main(width: int = 1024, rec: int = 10, filename: str = "hilbert.png", display: bool = True) -> None:
    root = None
    canvas = None
    if display:
        import tkinter as tk

        root = tk.Tk()
        root.title("Courbe de Hilbert — Tkinter")
        canvas = tk.Canvas(root, width=width * 1.1, height=width * 1.1, bg="white", highlightthickness=0)
        canvas.pack(fill="both", expand=True)

    img = Image.new("RGB", (trunc(width * 1.1), trunc(width * 1.1)), "white")
    draw = ImageDraw.Draw(img)

    points = hilbert(width*1.05+width*1.05j, width/20+width*1.05j, rec, False)
    for i, (pt1, pt2) in enumerate(pairwise(points), start=1):

        draw.line([(pt1.real, pt1.imag), (pt2.real, pt2.imag)], fill="black", width=1)

        if canvas is not None and root is not None:
            try:
                canvas.create_line(pt1.real, pt1.imag, pt2.real, pt2.imag, fill="black", width=1)
                if i % trunc((4 ** rec) / 1024) == 0:
                    root.update()
            except tk.TclError:
                return

    img.save(filename, format="PNG")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--width", type=int, default=512)
    parser.add_argument("--rec", type=int, default=5)
    parser.add_argument("--filename", type=str, default="hilbert.png")

    args = parser.parse_args()
    main(args.width, args.rec, args.filename, display=not args.headless)
