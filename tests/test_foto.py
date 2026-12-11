import numpy as np
from PIL import Image, ImageDraw
from foto import crop_focus, bianco_nero, riso, scontorna, controlla


def fixture_with_head_at(fx, fy, size=(2000, 1200)):
    img = Image.new("RGB", size, (220, 220, 210))
    d = ImageDraw.Draw(img)
    cx, cy = int(fx * size[0]), int(fy * size[1])
    d.ellipse((cx - 60, cy - 60, cx + 60, cy + 60), fill=(20, 20, 20))
    return img


def dark_blob_inside(img):
    return (np.asarray(img.convert("L")) < 60).sum() > 5000


def test_crop_keeps_focus():
    img = fixture_with_head_at(0.85, 0.2)
    out = crop_focus(img, 1080, 1350, focus=(0.85, 0.2))
    assert out.size == (1080, 1350)
    assert dark_blob_inside(out)


def test_crop_default_center_loses_corner_head():
    # controllo che il test sopra sia significativo: col fuoco al centro la testa resta fuori
    img = fixture_with_head_at(0.95, 0.2)
    assert not dark_blob_inside(crop_focus(img, 1080, 1350))


def gradient(w, h):
    a = np.tile(np.linspace(0, 255, w, dtype=np.uint8), (h, 1))
    return Image.fromarray(np.stack([a] * 3, -1))


def test_riso_uses_only_two_inks_and_paper():
    out = riso(gradient(400, 500))
    px = np.asarray(out).reshape(-1, 3).astype(int)
    carta = np.array([0xF0, 0xEA, 0xDE])
    assert (np.abs(px - carta).sum(1) < 30).mean() > 0.05
    assert np.asarray(out)[..., 1].mean() < carta[1]


def test_bianco_nero_is_gray():
    out = bianco_nero(gradient(300, 200).convert("RGB"))
    a = np.asarray(out.convert("RGB")).astype(int)
    assert np.abs(a[..., 0] - a[..., 1]).max() == 0


def figure_on_flat_bg():
    img = Image.new("RGB", (600, 800), (150, 137, 173))
    d = ImageDraw.Draw(img)
    d.ellipse((220, 120, 380, 280), fill=(60, 40, 30))
    d.rectangle((170, 280, 430, 800), fill=(200, 20, 40))
    return img


def test_scontorna_alpha_on_plain_background():
    out = scontorna(figure_on_flat_bg())
    assert out.mode == "RGBA"
    assert out.getpixel((5, 5))[3] < 30
    assert out.getpixel((300, 500))[3] > 220


def test_controlla_low_res():
    small = Image.new("RGB", (900, 1600))
    assert any("risoluzione" in m for m in controlla(small, "a3"))
    assert controlla(small, "post") == []


def test_controlla_too_small_for_social():
    assert any("risoluzione" in m for m in controlla(Image.new("RGB", (600, 800)), "post"))


def test_estendi_sopra_adds_rows_of_top_colour():
    from foto import estendi_sopra
    img = Image.new("RGB", (300, 400), (150, 137, 173))
    out = estendi_sopra(img, 120)
    assert out.size == (300, 520)
    assert np.abs(np.asarray(out)[10, 150].astype(int) - [150, 137, 173]).sum() < 6
