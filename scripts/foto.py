"""Trattamenti delle foto per le locandine: ritaglio, B/N, riso, scontorno, controlli."""
import argparse
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

# lato corto minimo: social accetta un ingrandimento fino a 1,25× (1080/1.25); stampa ~300 dpi su A4
MIN_LATO = {"post": 864, "story": 864, "a4": 2480, "a3": 2480}


def crop_focus(img: Image.Image, w: int, h: int, focus: tuple[float, float] = (0.5, 0.4)) -> Image.Image:
    """Ritaglia al rapporto w:h tenendo `focus` (coordinate 0–1) il più possibile al centro, poi ridimensiona."""
    W, H = img.size
    r = w / h
    cw, ch = (W, round(W / r)) if W / H < r else (round(H * r), H)
    x = min(max(round(focus[0] * W - cw / 2), 0), W - cw)
    y = min(max(round(focus[1] * H - ch / 2), 0), H - ch)
    return img.crop((x, y, x + cw, y + ch)).resize((w, h), Image.LANCZOS)


def bianco_nero(img: Image.Image) -> Image.Image:
    g = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2GRAY)
    g = cv2.createCLAHE(2.5, (8, 8)).apply(g)
    g = cv2.convertScaleAbs(g, alpha=1.25, beta=-20)
    return Image.fromarray(g).convert("RGB")


def _hex(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def _retino(v, cell, ang, xx, yy):
    a = np.deg2rad(ang)
    u = xx * np.cos(a) + yy * np.sin(a)
    w = -xx * np.sin(a) + yy * np.cos(a)
    du = (u % cell) / cell - 0.5
    dw = (w % cell) / cell - 0.5
    d = np.sqrt(du * du + dw * dw)
    r = np.sqrt(np.clip(1 - v, 0, 1)) * 0.6
    return np.clip((r - d) * cell * 1.2 + 0.5, 0, 1)


def riso(img: Image.Image, ink1: str = "#ff54a0", ink2: str = "#0d4dbf", carta: str = "#f0eade") -> Image.Image:
    """Retinatura in due colori fuori registro, come una stampa risograph."""
    g = cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2GRAY)
    g = cv2.createCLAHE(3, (8, 8)).apply(g).astype(np.float32) / 255
    g = np.clip(g ** 0.5 * 1.08, 0, 1)
    H, W = g.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    i1 = _retino(g, 8, 15, xx, yy)
    i2 = np.roll(_retino(np.clip((g - 0.05) * 2.2, 0, 1), 10, 75, xx, yy), (3, 5), (0, 1))
    out = np.ones((H, W, 3), np.float32) * _hex(carta)
    out *= 1 - i1[..., None] * (1 - _hex(ink1))
    out *= 1 - i2[..., None] * (1 - _hex(ink2))
    return Image.fromarray((out * 255).astype(np.uint8))


def scontorna(img: Image.Image) -> Image.Image:
    """Scontorno con GrabCut. Affidabile solo con sfondo semplice e uniforme."""
    rgb = np.asarray(img.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]
    sm = cv2.resize(bgr, (w // 2, h // 2))
    mask = np.zeros(sm.shape[:2], np.uint8)
    rect = (5, 5, sm.shape[1] - 10, sm.shape[0] - 6)
    bg = np.zeros((1, 65), np.float64); fg = np.zeros((1, 65), np.float64)
    cv2.grabCut(sm, mask, rect, bg, fg, 6, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    m = cv2.GaussianBlur(cv2.resize(m, (w, h)), (5, 5), 0)
    return Image.fromarray(np.dstack([rgb, m]), "RGBA")


def estendi_sopra(img: Image.Image, px: int, fondo: int = 60) -> Image.Image:
    """Aggiunge `px` righe sopra la foto col colore medio delle prime righe, con sfumatura di `fondo` righe."""
    a = np.asarray(img.convert("RGB"))
    top = a[:40].reshape(-1, 3).mean(0)
    ext = np.empty((px, a.shape[1], 3), np.uint8); ext[:] = top.astype(np.uint8)
    b = a.copy()
    for i in range(min(fondo, a.shape[0])):
        t = i / fondo
        b[i] = (a[i] * t + top * (1 - t)).astype(np.uint8)
    return Image.fromarray(np.vstack([ext, b]))


def controlla(img: Image.Image, formato: str) -> list[str]:
    """Avvisi in italiano sulla foto per il formato richiesto."""
    avvisi = []
    lato = min(img.size)
    if lato < MIN_LATO[formato]:
        avvisi.append(f"risoluzione bassa per {formato}: lato corto {lato} px, servono almeno {MIN_LATO[formato]} px")
    return avvisi


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("azione", choices=["crop", "bn", "riso", "scontorna", "controlla"])
    a.add_argument("inp"); a.add_argument("out", nargs="?")
    a.add_argument("--w", type=int, default=1080); a.add_argument("--h", type=int, default=1350)
    a.add_argument("--focus", default="0.5,0.4"); a.add_argument("--formato", default="post")
    x = a.parse_args()
    im = Image.open(x.inp)
    if x.azione == "controlla":
        print("\n".join(controlla(im, x.formato)) or "ok")
    else:
        f = {"crop": lambda i: crop_focus(i, x.w, x.h, tuple(map(float, x.focus.split(",")))),
             "bn": bianco_nero, "riso": riso, "scontorna": scontorna}[x.azione]
        f(im).save(x.out)
