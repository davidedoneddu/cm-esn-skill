"""Riempie il template di uno stile con i dati dell'evento e del kit."""
import shutil
from dataclasses import dataclass, field
from pathlib import Path

import jinja2
import markupsafe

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


def _unito(testo: str) -> markupsafe.Markup:
    """Parole con trattino tenute unite (niente «Clean- / up»); il resto è escapato."""
    parti = [markupsafe.Markup('<span style="white-space:nowrap">{}</span>').format(p) if "-" in p or "–" in p
             else markupsafe.escape(p) for p in str(testo).split(" ")]
    return markupsafe.Markup(" ").join(parti)


def _copia(src: Path, out_dir: Path, nome: str) -> str:
    """Copia con un nome sicuro (niente collisioni né caratteri che rompono il CSS)."""
    dst = out_dir / f"{nome}{src.suffix.lower()}"
    if src.resolve() != dst.resolve():
        shutil.copyfile(src, dst)
    return dst.name


def fill(stile: str, evento: Evento, kit: Kit, out_dir: Path, styles_dir: Path | None = None) -> Path:
    """Scrive out_dir/<stile>.html con font, foto e logo copiati accanto. Campi mancanti → errore."""
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    dirs = [str(p) for p in ([styles_dir] if styles_dir else []) + [STYLES]]
    env = jinja2.Environment(loader=jinja2.FileSystemLoader(dirs), undefined=jinja2.StrictUndefined,
                             autoescape=jinja2.select_autoescape(["html"]))
    env.filters["unito"] = _unito
    shutil.copytree(FONTS, out_dir / "fonts", dirs_exist_ok=True)
    foto = [_copia(Path(f), out_dir, f"foto{i}") for i, f in enumerate(evento.foto)]
    sorgenti = dict(kit.logo)
    if evento.logo:
        sorgenti["colore"] = evento.logo
    loghi = {v: _copia(Path(p), out_dir, f"logo-{v}") for v, p in sorgenti.items() if Path(p).exists()}
    html = env.get_template(f"{stile}/template.html").render(e=evento, kit=kit, foto=foto, loghi=loghi, c=kit.colori)
    out = out_dir / f"{stile}.html"
    out.write_text(html)
    return out
