import jinja2, pytest
from PIL import Image
from conftest import FIX
from fill import Evento, fill
from kit import load_kit
from lint import lint, adatta
from sheet import sheet

STY = FIX / "styles"
KIT = load_kit(None)

def evento(**kw):
    base = dict(titolo="Bowling Night", data="Wed 20 Jan", ora="20:30", luogo="PlayCity, Milano")
    base.update(kw)
    return Evento(**base)

def test_fill_writes_html_with_fonts(tmp_path):
    h = fill("_test", evento(), KIT, tmp_path, styles_dir=STY)
    assert h.exists() and "Bowling Night" in h.read_text()
    assert (tmp_path / "fonts" / "fonts.css").exists()

def test_missing_field_errors(tmp_path):
    (STY / "_campo").mkdir(exist_ok=True)
    (STY / "_campo" / "template.html").write_text('{% extends "_base.html" %}{% block body %}{{ e.inesistente }}{% endblock %}')
    with pytest.raises(jinja2.UndefinedError):
        fill("_campo", evento(), KIT, tmp_path, styles_dir=STY)

def test_placeholder_logo_when_kit_has_none(tmp_path):
    assert "Logo sezione" in fill("_test", evento(), KIT, tmp_path, styles_dir=STY).read_text()

def test_lint_finds_overflow():
    assert {d.tipo for d in lint(FIX / "overflow.html")} == {"fuori-pagina"}

def test_lint_finds_overlap():
    assert "sovrapposto" in {d.tipo for d in lint(FIX / "overlap.html")}

def test_lint_clean():
    assert lint(FIX / "pulito.html") == []

def test_long_title_fits_or_rejected(tmp_path):
    h = fill("_test", evento(titolo="International Welcome Week Opening Party"), KIT, tmp_path, styles_dir=STY)
    resto = adatta(h)
    assert lint(h) == resto
    assert resto == [] or all(d.tipo in {"fuori-pagina", "overflow"} for d in resto)

def test_adatta_shrinks_title(tmp_path):
    h = fill("_test", evento(titolo="Photomarathon"), KIT, tmp_path, styles_dir=STY)
    assert lint(h) != []          # a scala 1 il titolo esce
    assert adatta(h) == []
    assert "--scala-titolo:1;" not in h.read_text().replace(" ", "")

def test_sheet(tmp_path):
    ps = []
    for i in range(4):
        p = tmp_path / f"{i}.png"; Image.new("RGB", (1080, 1350), (i * 60, 0, 0)).save(p); ps.append(p)
    out = sheet(ps, tmp_path / "s.png", colonne=2)
    assert Image.open(out).size[0] > Image.open(out).size[1] * 0.7

def test_small_text_measured_on_text_not_container():
    ds = lint(FIX / "contenitore.html")
    assert [d.tipo for d in ds] == ["testo-piccolo"] and ds[0].dettaglio == "12px"

def test_hyphenated_words_do_not_break(tmp_path):
    from fill import _unito
    assert str(_unito("Park Clean-up")) == 'Park <span style="white-space:nowrap">Clean-up</span>'
    assert str(_unito("<b>x</b>")) == "&lt;b&gt;x&lt;/b&gt;"

def test_lint_finds_text_clipped_by_container():
    assert "overflow" in {d.tipo for d in lint(FIX / "tagliato.html")}

def test_en_dash_ranges_do_not_break():
    from fill import _unito
    assert "nowrap\">10:00–13:00</span>" in str(_unito("Sat 16 Jan · 10:00–13:00"))

def test_same_named_photos_do_not_collide(tmp_path):
    a = tmp_path / "a"; b = tmp_path / "b"; a.mkdir(); b.mkdir()
    Image.new("RGB", (10, 10), (255, 0, 0)).save(a / "IMG 1 & Co's.jpg")
    Image.new("RGB", (10, 10), (0, 0, 255)).save(b / "IMG 1 & Co's.jpg")
    h = fill("_test", evento(foto=[a / "IMG 1 & Co's.jpg", b / "IMG 1 & Co's.jpg"]), KIT, tmp_path / "out", styles_dir=STY)
    files = sorted(p.name for p in (tmp_path / "out").glob("foto*.jpg"))
    assert files == ["foto0.jpg", "foto1.jpg"]
    assert Image.open(tmp_path / "out" / "foto1.jpg").getpixel((5, 5))[2] > 200
