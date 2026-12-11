import pytest, yaml
from conftest import ROOT
from kit import load_kit, KitError, scegli_stile, registra

ESN = ["#f47b20", "#00aeef", "#ec008c", "#7ac143", "#2e3192"]

def write(tmp_path, **campi):
    p = tmp_path / "kit.yaml"
    p.write_text(yaml.safe_dump({"sezione": "Test", **campi}))
    return p

def test_no_kit_uses_defaults():
    k = load_kit(None)
    assert k.colori == ESN and "logo" in k.mancanti and k.lingua == "en-GB" and k.varieta == "ogni-evento"

def test_example_kit_loads():
    k = load_kit(ROOT / "examples/kit-esempio.yaml")
    assert k.sezione == "ESN Milano-Bicocca" and k.cartelle_foto

def test_bad_colour_rejected(tmp_path):
    with pytest.raises(KitError, match="colore"):
        load_kit(write(tmp_path, colori=["rosso"]))

def test_bad_varieta_rejected(tmp_path):
    with pytest.raises(KitError, match="varieta"):
        load_kit(write(tmp_path, varieta="a caso"))

def test_partial_kit_lists_missing(tmp_path):
    k = load_kit(write(tmp_path))
    assert k.sezione == "Test" and {"logo", "cartelle_foto"} <= set(k.mancanti) and k.colori == ESN

def test_logo_paths_relative_to_kit(tmp_path):
    (tmp_path / "logo.png").write_bytes(b"x")
    k = load_kit(write(tmp_path, logo={"colore": "logo.png"}))
    assert k.logo["colore"] == tmp_path / "logo.png" and "logo" not in k.mancanti

def test_ogni_evento_avoids_last_style(tmp_path):
    s = tmp_path / "storico.json"
    registra(s, "Language Café", "rivista")
    assert scegli_stile(load_kit(None), ["rivista", "svizzero"], s)[0] == "svizzero"

def test_serie_keeps_last_style(tmp_path):
    s = tmp_path / "storico.json"
    registra(s, "Language Café", "svizzero")
    k = load_kit(write(tmp_path, varieta="serie"))
    assert scegli_stile(k, ["rivista", "svizzero"], s)[0] == "svizzero"

def test_kit_style_whitelist(tmp_path):
    k = load_kit(write(tmp_path, stili=["05-tipografico"]))
    assert scegli_stile(k, ["04-rivista", "05-tipografico"], tmp_path / "s.json") == ["05-tipografico"]

def test_whitelist_excludes_all_falls_back(tmp_path):
    k = load_kit(write(tmp_path, stili=["10-arco"]))
    assert scegli_stile(k, ["04-rivista"], tmp_path / "s.json") == ["10-arco"]

def test_missing_logo_file_is_reported(tmp_path):
    k = load_kit(write(tmp_path, logo={"colore": "non-esiste.png"}))
    assert "logo" in k.mancanti and k.logo == {}

def test_unknown_style_in_kit_rejected(tmp_path):
    with pytest.raises(KitError, match="stile"):
        load_kit(write(tmp_path, stili=["04-rivsta"]))

def test_cartelle_foto_list(tmp_path):
    k = load_kit(write(tmp_path, cartelle_foto=[{"id": "AAA", "nota": "eventi 2025"}, {"id": "BBB"}]))
    assert [c["id"] for c in k.cartelle_foto] == ["AAA", "BBB"] and "cartelle_foto" not in k.mancanti

def test_drive_eventi_still_accepted(tmp_path):
    k = load_kit(write(tmp_path, drive_eventi="OLD"))
    assert k.cartelle_foto == [{"id": "OLD", "nota": ""}]

def test_no_folders_reported(tmp_path):
    assert "cartelle_foto" in load_kit(write(tmp_path)).mancanti

def test_folder_without_id_rejected(tmp_path):
    with pytest.raises(KitError, match="cartelle_foto"):
        load_kit(write(tmp_path, cartelle_foto=[{"nota": "senza id"}]))
