"""Controllo automatico dell'impaginazione: testo fuori pagina, overflow, sovrapposizioni, corpo piccolo."""
import argparse
import asyncio
import re
from dataclasses import dataclass
from pathlib import Path

from playwright.async_api import async_playwright

from render import CHROME, FORMATI

MIN_CORPO = 20          # px, su post
SCALA_MIN, PASSO = 0.6, 0.05

JS = """
(min) => {
  const W = document.documentElement.clientWidth, H = window.innerHeight, out = [];
  const els = [...document.querySelectorAll('[data-testo]')];
  const sel = el => el.className ? '.' + String(el.className).trim().split(/\\s+/).join('.') : el.tagName.toLowerCase();
  const box = el => { const r = document.createRange(); r.selectNodeContents(el); return r.getBoundingClientRect(); };
  for (const el of els) {
    const b = box(el);
    if (b.width === 0) continue;
    if (b.left < -1 || b.top < -1 || b.right > W + 1 || b.bottom > H + 1)
      out.push(['fuori-pagina', sel(el), `${Math.round(b.left)},${Math.round(b.top)},${Math.round(b.right)},${Math.round(b.bottom)}`]);
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      if (getComputedStyle(p).overflow === 'visible') continue;
      const r = p.getBoundingClientRect();
      if (b.left < r.left - 6 || b.right > r.right + 6 || b.top < r.top - 6 || b.bottom > r.bottom + 6) {
        out.push(['overflow', sel(el), 'tagliato da ' + sel(p)]); break;
      }
    }
    if (getComputedStyle(el).overflow !== 'visible' && (el.scrollWidth > el.clientWidth + 6 || el.scrollHeight > el.clientHeight + 6))
      out.push(['overflow', sel(el), `${el.scrollWidth}x${el.scrollHeight} in ${el.clientWidth}x${el.clientHeight}`]);
    let fs = Infinity;
    const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode())
      if (n.textContent.trim()) fs = Math.min(fs, parseFloat(getComputedStyle(n.parentElement).fontSize));
    if (fs < min) out.push(['testo-piccolo', sel(el), `${fs}px`]);
  }
  const libere = els.filter(e => !e.hasAttribute('data-sovrapponibile'));
  for (let i = 0; i < libere.length; i++) for (let j = i + 1; j < libere.length; j++) {
    const a = libere[i], c = libere[j];
    if (a.contains(c) || c.contains(a)) continue;
    const p = box(a), q = box(c);
    if (p.width && q.width && p.left < q.right - 2 && q.left < p.right - 2 && p.top < q.bottom - 2 && q.top < p.bottom - 2)
      out.push(['sovrapposto', sel(a) + ' + ' + sel(c), '']);
  }
  return out;
}
"""


@dataclass(frozen=True)
class Difetto:
    tipo: str       # "fuori-pagina" | "overflow" | "sovrapposto" | "testo-piccolo"
    selettore: str
    dettaglio: str


async def _pagina(p, html: Path, formato: str):
    b = await p.chromium.launch(executable_path=CHROME, args=["--disable-background-networking", "--no-first-run"])
    w, h = FORMATI[formato]
    pg = await b.new_page(viewport={"width": w, "height": h})
    await pg.goto(Path(html).resolve().as_uri())
    await pg.evaluate("document.fonts.ready")
    return b, pg


async def _lint(pg) -> list[Difetto]:
    return [Difetto(*r) for r in await pg.evaluate(JS, MIN_CORPO)]


def lint(html: Path, formato: str = "post") -> list[Difetto]:
    async def run():
        async with async_playwright() as p:
            b, pg = await _pagina(p, html, formato)
            r = await _lint(pg); await b.close(); return r
    return asyncio.run(run())


def adatta(html: Path) -> list[Difetto]:
    """Riduce --scala-titolo finché titolo fuori pagina/overflow spariscono (min 0.6). Salva la scala nel file."""
    async def run():
        async with async_playwright() as p:
            b, pg = await _pagina(p, html, "post")
            scala = 1.0
            difetti = await _lint(pg)
            while any(d.tipo in {"fuori-pagina", "overflow"} for d in difetti) and scala - PASSO >= SCALA_MIN - 1e-9:
                scala = round(scala - PASSO, 2)
                await pg.evaluate(f"document.documentElement.style.setProperty('--scala-titolo', '{scala}')")
                await pg.wait_for_timeout(30)
                difetti = await _lint(pg)
            await b.close()
            return scala, difetti
    scala, difetti = asyncio.run(run())
    if scala != 1.0:
        t = Path(html).read_text()
        Path(html).write_text(re.sub(r"--scala-titolo:\s*[\d.]+", f"--scala-titolo:{scala}", t, count=1))
    return difetti


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("html"); a.add_argument("--adatta", action="store_true")
    x = a.parse_args()
    ds = adatta(Path(x.html)) if x.adatta else lint(Path(x.html))
    print("\n".join(f"{d.tipo}\t{d.selettore}\t{d.dettaglio}" for d in ds) or "ok")
