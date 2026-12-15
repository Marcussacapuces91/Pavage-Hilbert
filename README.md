# Pavage-Hilbert

Créer un pavage de Hilbert.

## Installation et lancement

```sh
uv sync
uv run main.py
```

## Options

```sh
uv run main.py --palette sunset --rec 8 --width 1200 --line-width 3
uv run main.py --headless --palette ocean --filename export.png
```

Palettes disponibles : `neon`, `sunset`, `ocean`, `mono`.

Sans `--headless`, une interface permet de modifier l’ordre, la palette et l’épaisseur du trait avant l’export PNG.

Tkinter est fourni avec Python, mais peut nécessiter une installation séparée selon le système d'exploitation (par exemple `python3-tk` sur Debian/Ubuntu).

## Résultats

### Hilbert #5
![hilbert05.png](hilbert05.png)

### Hilbert #6
![hilbert06.png](hilbert06.png)

### Hilbert #7
![hilbert07.png](hilbert07.png)

### Hilbert #8
![hilbert08.png](hilbert08.png)

### Hilbert #9
![hilbert09.png](hilbert09.png)

### Hilbert #10
![hilbert10.png](hilbert10.png)

