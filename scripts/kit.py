"""Kit di sezione (kit.yaml) e scelta dello stile con storico."""
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

ESN = ["#f47b20", "#00aeef", "#ec008c", "#7ac143", "#2e3192"]
VARIETA = {"serie", "ogni-evento"}
STYLES = Path(__file__).resolve().parents[1] / "styles"
RECENTI = 3  # quanti stili recenti evitare con varieta "ogni-evento"


class KitError(ValueError):
    pass


@dataclass
class Kit:
    sezione: str = "ESN"
    logo: dict[str, Path] = field(default_factory=dict)
    colori: list[str] = field(default_factory=lambda: list(ESN))
    font: dict[str, str] = field(default_factory=dict)
    stili: list[str] | None = None
    varieta: str = "ogni-evento"
    cartelle_foto: list[dict[str, str]] = field(default_factory=list)   # [{id, nota}] cartelle Drive con foto
    testi_fissi: dict[str, str] = field(default_factory=dict)
    canva: dict[str, str] = field(default_factory=dict)
    lingua: str = "en-GB"
    mancanti: list[str] = field(default_factory=list)


def load_kit(path: Path | None) -> Kit:
    """Carica il kit; se manca o è incompleto usa i default e registra cosa manca in `mancanti`."""
    d = {}
    base = Path(".")
    if path is not None:
        path = Path(path)
        base = path.parent
        d = yaml.safe_load(path.read_text()) or {}
    k = Kit()
    k.sezione = d.get("sezione", k.sezione)
    colori = d.get("colori") or ESN
    for c in colori:
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(c)):
            raise KitError(f"colore non valido nel kit: {c!r} (usa il formato #rrggbb)")
    k.colori = [c.lower() for c in colori]
    k.varieta = d.get("varieta", k.varieta)
    if k.varieta not in VARIETA:
        raise KitError(f"varieta deve essere 'serie' o 'ogni-evento', non {k.varieta!r}")
    k.logo = {n: (base / p) for n, p in (d.get("logo") or {}).items() if (base / p).exists()}
    k.font = d.get("font") or {}
    k.stili = d.get("stili")
    if k.stili:
        esistenti = {p.name for p in STYLES.glob("[0-9][0-9]-*")}
        ignoti = [s for s in k.stili if s not in esistenti]
        if ignoti:
            raise KitError(f"stile sconosciuto nel kit: {', '.join(ignoti)} (disponibili: {', '.join(sorted(esistenti))})")
    cartelle = d.get("cartelle_foto") or ([d["drive_eventi"]] if d.get("drive_eventi") else [])
    k.cartelle_foto = []
    for c in cartelle:
        c = {"id": c} if isinstance(c, str) else dict(c)
        if not c.get("id"):
            raise KitError(f"cartelle_foto: ogni cartella deve avere un id del Drive ({c!r})")
        k.cartelle_foto.append({"id": str(c["id"]), "nota": str(c.get("nota", ""))})
    k.testi_fissi = d.get("testi_fissi") or {}
    k.canva = d.get("canva") or {}
    k.lingua = d.get("lingua", k.lingua)
    if path is None:
        k.mancanti.append("kit")
    if not k.logo:
        k.mancanti.append("logo")
    if not k.cartelle_foto:
        k.mancanti.append("cartelle_foto")
    if not d.get("colori"):
        k.mancanti.append("colori")
    return k


def _leggi(storico: Path) -> list[dict]:
    return json.loads(storico.read_text()) if Path(storico).exists() else []


def registra(storico: Path, evento: str, stile: str) -> None:
    voci = _leggi(storico) + [{"evento": evento, "stile": stile}]
    Path(storico).write_text(json.dumps(voci, ensure_ascii=False, indent=1))


def scegli_stile(kit: Kit, adatti: list[str], storico: Path) -> list[str]:
    """Stili in ordine di preferenza: filtro del kit, poi varietà secondo lo storico."""
    ammessi = [s for s in adatti if kit.stili is None or s in kit.stili]
    if not ammessi:
        ammessi = list(kit.stili or adatti)   # la scelta della sezione prevale sulle foto
    usati = [v["stile"] for v in _leggi(storico)]
    if kit.varieta == "serie" and usati and usati[-1] in ammessi:
        return [usati[-1]] + [s for s in ammessi if s != usati[-1]]
    recenti = usati[-RECENTI:]
    return [s for s in ammessi if s not in recenti] + [s for s in ammessi if s in recenti]
