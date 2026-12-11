import pytest
from PIL import Image
from conftest import ROOT, FIX
from fill import Evento, fill
from foto import crop_focus, scontorna, estendi_sopra, bianco_nero, riso
from kit import load_kit
from lint import adatta
from render import render

PARTY = FIX / "foto" / "pexels-6706014-party.jpg"
CLEAN = FIX / "foto" / "pexels-7656992-cleanup.jpg"

STILI = ["01-foto-piena", "02-scritta-dietro", "03-fascia-dettagli", "04-rivista", "05-tipografico",
         "06-foto-nelle-lettere", "07-collage-strappato", "08-riso", "09-giornale", "10-arco",
         "11-data-gigante", "12-fototessera", "13-carta-imbarco"]


@pytest.fixture(scope="session")
def foto_dir(tmp_path_factory):
    d = tmp_path_factory.mktemp("foto")
    p, c = Image.open(PARTY), Image.open(CLEAN)
    estendi_sopra(p, 230).save(d / "party_ext.jpg")
    cut = scontorna(p)
    ext = Image.new("RGBA", (cut.width, cut.height + 230), (0, 0, 0, 0)); ext.paste(cut, (0, 230))
    ext.save(d / "party_cut_ext.png")
    crop_focus(c, 1080, 1350, (0.5, 0.45)).save(d / "clean.jpg")
    crop_focus(p, 1080, 1350, (0.5, 0.3)).save(d / "party.jpg")
    for n, img, f in [("bn1", p, (0.3, 0.3)), ("bn2", c, (0.3, 0.4)), ("bn3", p, (0.8, 0.3))]:
        bianco_nero(crop_focus(img, 700, 700, f)).save(d / f"{n}.jpg")
    riso(crop_focus(p, 1080, 1350, (0.5, 0.35))).save(d / "riso.png")
    return d


def foto_per(stile, d):
    return {
        "02-scritta-dietro": [d / "party_ext.jpg", d / "party_cut_ext.png"],
        "03-fascia-dettagli": [d / "clean.jpg"],
        "07-collage-strappato": [d / "bn1.jpg", d / "bn2.jpg", d / "bn3.jpg"],
        "08-riso": [d / "riso.png"],
        "12-fototessera": [d / "bn1.jpg", d / "bn2.jpg", d / "bn3.jpg"],
    }.get(stile, [d / "party.jpg"])


def evento(d, stile):
    return Evento(titolo="Language Café", data="Tue 26 Jan", ora="19:00", luogo="venue TBC", prezzo="Free",
                  descrizione="Swap languages over a drink. One table per language.",
                  extra={"parole": "Ciao|Hola|Hej|Salut|Olá"}, foto=foto_per(stile, d))


@pytest.mark.parametrize("stile", STILI)
def test_style_renders_clean(stile, foto_dir, tmp_path):
    h = fill(stile, evento(foto_dir, stile), load_kit(None), tmp_path)
    assert adatta(h) == []
    assert Image.open(render(h, tmp_path / "x.png", "post")).size == (1080, 1350)


@pytest.mark.parametrize("stile", STILI)
def test_style_long_title(stile, foto_dir, tmp_path):
    e = evento(foto_dir, stile); e.titolo = "International Welcome Week Party"
    resto = adatta(fill(stile, e, load_kit(None), tmp_path))
    # o ci sta, o resta solo il titolo troppo lungo (lo stile va scartato): mai sovrapposizioni o testo minuscolo
    assert all(d.tipo in {"fuori-pagina", "overflow"} for d in resto), resto


@pytest.mark.parametrize("stile", STILI)
def test_recipe_has_sections(stile):
    t = (ROOT / "styles" / stile / "recipe.md").read_text()
    for s in ["## Quando usarlo", "## Struttura", "## Foto", "## Font e colori", "## Da evitare", "## Limiti"]:
        assert s in t, s


def test_no_banned_patterns():
    for t in (ROOT / "styles").glob("*/template.html"):
        s = t.read_text()
        assert "→" not in s and "eyebrow" not in s and "box-shadow" not in s, t


@pytest.mark.parametrize("stile", STILI)
def test_style_long_details_and_section_name(stile, foto_dir, tmp_path):
    from kit import Kit
    e = evento(foto_dir, stile)
    e.luogo = "PlayCity Milano, Via Cristina Belgioioso"; e.prezzo = "€10 with ESNcard"
    resto = adatta(fill(stile, e, Kit(sezione="ESN Milano-Bicocca"), tmp_path))
    assert resto == [], resto
