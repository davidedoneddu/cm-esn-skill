"""Riempie il template di uno stile con i dati dell'evento e del kit."""
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import jinja2

from kit import Kit

ROOT = Path(__file__).resolve().parents[1]
STYLES = ROOT / "styles"
FONTS = ROOT / "fonts"


@dataclass
class Evento:
    titolo: str
    data: str
    ora: str
    luogo: str
    prezzo: str | None = None
    descrizione: str | None = None
    extra: dict[str, str] = field(default_factory=dict)
    foto: list[Path] = field(default_factory=list)   # già trattate con foto.py
    logo: Path | None = None                          # se None, si usa kit.logo


def _copia(src: Path, out_dir: Path) -> str:
    dst = out_dir / src.name
    if src.resolve() != dst.resolve():
        shutil.copyfile(src, dst)
    return src.name


def fill(stile: str, evento: Evento, kit: Kit, out_dir: Path, styles_dir: Path | None = None) -> Path:
    """Scrive out_dir/<stile>.html con font, foto e logo copiati accanto. Campi mancanti → errore."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    dirs = [str(p) for p in ([styles_dir] if styles_dir else []) + [STYLES]]
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(dirs), undefined=jinja2.StrictUndefined,
                             autoescape=jinja2.select_autoescape(["html"]))
    shutil.copytree(FONTS, out_dir / "fonts", dirs_exist_ok=True)
    foto = [_copia(Path(f), out_dir) for f in evento.foto]
    logo_src = evento.logo or kit.logo.get("colore")
    logo = _copia(Path(logo_src), out_dir) if logo_src and Path(logo_src).exists() else None
    html = env.get_template(f"{stile}/template.html").render(e=evento, kit=kit, foto=foto, logo=logo, c=kit.colori)
    out = out_dir / f"{stile}.html"
    out.write_text(html)
    return out
