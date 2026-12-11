"""Foglio di confronto tra varianti, per guardarle affiancate."""
import argparse
from pathlib import Path

from PIL import Image


def sheet(pngs: list[Path], out: Path, colonne: int = 3) -> Path:
    ims = [Image.open(p).convert("RGB") for p in pngs]
    w = 360
    h = round(w * ims[0].size[1] / ims[0].size[0])
    righe = -(-len(ims) // colonne)
    s = Image.new("RGB", (colonne * (w + 10) + 10, righe * (h + 10) + 10), "white")
    for i, im in enumerate(ims):
        s.paste(im.resize((w, h), Image.LANCZOS), (10 + (i % colonne) * (w + 10), 10 + (i // colonne) * (h + 10)))
    s.save(out)
    return Path(out)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("pngs", nargs="+"); a.add_argument("--out", required=True)
    a.add_argument("--colonne", type=int, default=3)
    x = a.parse_args(); print(sheet([Path(p) for p in x.pngs], Path(x.out), x.colonne))
