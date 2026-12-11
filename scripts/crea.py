"""Dal file evento (JSON) alla locandina: riempie lo stile, adatta il titolo, controlla, esporta.

Uso: python scripts/crea.py evento.json --stile 04-rivista [--kit kit.yaml] [--formati post,a4] --out cartella
Il JSON ha i campi di Evento: titolo, data, ora, luogo, prezzo, descrizione, extra{}, foto[] (già trattate), logo.
"""
import argparse
import json
import sys
from pathlib import Path

from fill import Evento, fill
from kit import load_kit, registra
from lint import adatta
from render import render


def main(argv=None) -> int:
    a = argparse.ArgumentParser()
    a.add_argument("evento"); a.add_argument("--stile", required=True)
    a.add_argument("--kit"); a.add_argument("--formati", default="post"); a.add_argument("--out", required=True)
    x = a.parse_args(argv)
    d = json.loads(Path(x.evento).read_text())
    d["foto"] = [Path(f) for f in d.get("foto", [])]
    if d.get("logo"):
        d["logo"] = Path(d["logo"])
    kit = load_kit(Path(x.kit) if x.kit else None)
    out = Path(x.out)
    html = fill(x.stile, Evento(**d), kit, out)
    difetti = adatta(html)
    for m in kit.mancanti:
        print(f"kit: manca {m}")
    for f in x.formati.split(","):
        ext = "pdf" if f in ("a4", "a3") else "png"
        nome = x.stile if f == "post" else f"{x.stile}-{f}"
        print(render(html, out / f"{nome}.{ext}", f))
    for dd in difetti:
        print(f"DIFETTO {dd.tipo} {dd.selettore} {dd.dettaglio}")
    registra(out / "storico.json", d["titolo"], x.stile)
    return 1 if difetti else 0


if __name__ == "__main__":
    sys.exit(main())
