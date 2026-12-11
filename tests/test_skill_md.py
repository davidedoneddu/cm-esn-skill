import json, re, subprocess, sys, yaml
from PIL import Image
from conftest import ROOT, FIX

def frontmatter():
    t = (ROOT / "SKILL.md").read_text()
    return yaml.safe_load(t.split("---")[1]), t

def test_frontmatter():
    fm, _ = frontmatter()
    assert fm["name"] == "locandine-eventi-esn" and len(fm["description"]) < 1024
    for w in ["locandin", "poster", "Instagram", "ESN", "Canva"]:
        assert w.lower() in fm["description"].lower(), w

def test_skill_md_references_exist():
    _, t = frontmatter()
    for p in re.findall(r"`((?:references|scripts|styles|examples)/[^`\s]+)`", t):
        assert (ROOT / p).exists(), p

def test_all_styles_listed():
    _, t = frontmatter()
    for d in (ROOT / "styles").glob("[0-9][0-9]-*"):
        assert d.name in t, d.name

def test_skill_md_short():
    _, t = frontmatter()
    assert len(t.splitlines()) < 500

def test_references_present():
    for n in ["vim", "anti-slop", "foto", "kit", "canva"]:
        assert (ROOT / "references" / f"{n}.md").stat().st_size > 400, n

def test_crea_cli(tmp_path):
    ev = {"titolo": "Bowling Night", "data": "Wed 20 Jan", "ora": "20:30", "luogo": "PlayCity, Milano",
          "prezzo": "€10 with ESNcard", "foto": [str(FIX / "foto" / "pexels-7656992-cleanup.jpg")]}
    (tmp_path / "e.json").write_text(json.dumps(ev))
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "crea.py"), str(tmp_path / "e.json"),
                        "--stile", "01-foto-piena", "--out", str(tmp_path / "out")], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert Image.open(tmp_path / "out" / "01-foto-piena.png").size == (1080, 1350)
    assert "Logo sezione" in r.stdout or "logo" in r.stdout
