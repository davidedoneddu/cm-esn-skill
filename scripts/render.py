"""Render di una locandina HTML in PNG (post, story) o PDF (a4, a3) con Chrome."""
import argparse
import asyncio
from pathlib import Path

from playwright.async_api import async_playwright

CHROME = "/usr/bin/google-chrome"
FORMATI: dict[str, tuple[int, int]] = {"post": (1080, 1350), "story": (1080, 1920)}
PDF = {"a4": "A4", "a3": "A3"}


async def _open(p, html: Path, formato: str):
    b = await p.chromium.launch(executable_path=CHROME, args=["--disable-background-networking", "--disable-sync", "--no-first-run"])
    w, h = FORMATI.get(formato, FORMATI["post"])
    pg = await b.new_page(viewport={"width": w, "height": h})
    await pg.goto(Path(html).resolve().as_uri())
    await pg.evaluate("document.fonts.ready")
    await pg.wait_for_timeout(150)
    return b, pg


async def _render(html: Path, out: Path, formato: str) -> Path:
    async with async_playwright() as p:
        b, pg = await _open(p, html, formato)
        if formato in PDF:
            # Ruling T1: il layout è 1080 px di larghezza; nel PDF lo si scala alla larghezza del foglio
            w = FORMATI["post"][0]
            larghezza_foglio = 794 if formato == "a4" else 1123   # px CSS a 96 dpi
            await pg.pdf(path=str(out), format=PDF[formato], print_background=True,
                         scale=larghezza_foglio / w,
                         margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
        elif formato == "story":
            # il layout è 1080×1350: lo si centra su una sua copia ingrandita e sfocata
            await pg.set_viewport_size({"width": 1080, "height": 1350})
            tmp = Path(out).with_suffix(".post.png")
            await pg.screenshot(path=str(tmp))
            _story(tmp, Path(out)); tmp.unlink()
        else:
            await pg.screenshot(path=str(out))
        await b.close()
    return Path(out)


def _story(post: Path, out: Path) -> None:
    from PIL import Image, ImageFilter
    p = Image.open(post).convert("RGB")
    W, H = FORMATI["story"]
    bg = p.resize((round(p.width * H / p.height), H))
    x = (bg.width - W) // 2
    bg = bg.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(40))
    bg = Image.blend(bg, Image.new("RGB", (W, H), (0, 0, 0)), 0.25)
    bg.paste(p, (0, (H - p.height) // 2))
    bg.save(out)


def render(html_path: Path, out: Path, formato: str) -> Path:
    if formato not in FORMATI and formato not in PDF:
        raise ValueError(f"formato sconosciuto: {formato}")
    return asyncio.run(_render(Path(html_path), Path(out), formato))


async def _used_fonts(html: Path) -> set[str]:
    async with async_playwright() as p:
        b, pg = await _open(p, html, "post")
        cdp = await pg.context.new_cdp_session(pg)
        await cdp.send("DOM.enable"); await cdp.send("CSS.enable")
        root = (await cdp.send("DOM.getDocument", {"depth": -1}))["root"]
        ids = (await cdp.send("DOM.querySelectorAll", {"nodeId": root["nodeId"], "selector": "body *"}))["nodeIds"]
        fams: set[str] = set()
        for i in ids:
            r = await cdp.send("CSS.getPlatformFontsForNode", {"nodeId": i})
            fams |= {f["familyName"] for f in r["fonts"]}
        await b.close()
    return fams


def used_fonts(html_path: Path) -> set[str]:
    """Famiglie di font effettivamente usate per disegnare il testo (incluse quelle di ripiego)."""
    return asyncio.run(_used_fonts(Path(html_path)))


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("html"); a.add_argument("--formato", default="post"); a.add_argument("--out", required=True)
    x = a.parse_args()
    print(render(Path(x.html), Path(x.out), x.formato))
