from PIL import Image
from conftest import FIX
from render import render, used_fonts, FORMATI

def test_post_size(tmp_path):
    p = render(FIX / "semplice.html", tmp_path / "a.png", "post")
    assert Image.open(p).size == (1080, 1350)

def test_story_size(tmp_path):
    assert Image.open(render(FIX / "semplice.html", tmp_path / "b.png", "story")).size == (1080, 1920)

def test_a4_is_pdf(tmp_path):
    p = render(FIX / "semplice.html", tmp_path / "c.pdf", "a4")
    assert p.read_bytes()[:4] == b"%PDF"

def test_formati():
    assert FORMATI["post"] == (1080, 1350) and FORMATI["story"] == (1080, 1920)

def test_glyph_coverage():
    assert used_fonts(FIX / "semplice.html") <= {"Anton", "Inter"}

def test_story_centres_post_layout(tmp_path):
    import numpy as np
    a = np.asarray(Image.open(render(FIX / "semplice.html", tmp_path / "s.png", "story")).convert("L")).astype(int)
    # nella fixture il testo bianco sta a 40–160 px dall'alto: nella story deve essere centrato (≥ 285 px)
    assert a[:250].max() < 235
    assert a[285:1635].max() > 240
