# Skill «locandine-eventi-esn» – Piano di realizzazione

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Obiettivo:** una skill Claude che, dato un evento e il kit della sezione, trova una foto adatta (prima nel Drive della sezione) e produce una locandina di livello professionale, conforme al VIM, in uno di 13 stili oppure nel template Canva della sezione.

**Architettura:** la skill è una cartella con `SKILL.md` (il flusso), `references/` (regole VIM, anti-slop, foto, kit, Canva), `styles/` (13 ricette, ognuna con `recipe.md` + `template.html` Jinja2) e `scripts/` Python. Gli script fanno il lavoro meccanico: caricano il kit, trattano le foto, riempiono il template, renderizzano in PNG/PDF con Chrome e controllano i difetti (testo fuori pagina, sovrapposizioni). Le scelte di gusto (quale foto, quale stile, i testi) restano a Claude, guidate dalle ricette.

**Tecnologie:** Python 3, Jinja2 3.1, Playwright con `/usr/bin/google-chrome`, OpenCV + Pillow + NumPy, PyYAML, pytest 9. Nessun pacchetto da installare: sono già presenti.

**Spec:** Claude Doc «Skill locandine eventi ESN – documento di design», https://claude.ai/artifact/6oYchKrUfQJvZsprxq7UnB. Prove di riferimento in `/home/claude/spike/` (`vA.html`…`vK.html`, `party2.html`, `clean2.html`, `bowl.html`, `lang.html`, `render.py`).

## Vincoli globali

- Formati di uscita: Instagram post `1080×1350`, story `1080×1920`, `A4` e `A3` in PDF.
- Lingua dei testi in locandina: British English di default (`colour`, `organise`), modificabile dal kit (`lingua`).
- VIM, regole fisse: logo della sezione mai alterato, con area di rispetto; **un solo logo o una sola stella ESN per grafica**; la stella non è decorazione; le grafiche ricorrenti non contengono stella né scritta «ESN»; niente nudità, ubriachezza, vandalismo, discriminazione; l'alcol non può essere il soggetto principale.
- VIM, elementi flessibili: colori e font. Colori ESN disponibili `#f47b20 #00aeef #ec008c #7ac143 #2e3192`; font del kit se presenti, altrimenti quelli inclusi.
- Anti-slop, vietato: occhielli (il titoletto maiuscolo spaziato sopra il titolo), frecce decorative, sfumature casuali, effetto vetro, ombre morbide decorative, emoji, più di due famiglie di font per stile, testi inventati presentati come veri.
- Foto, ordine di ricerca: Drive della sezione stesso evento → Drive eventi simili → Pexels (su Unsplash scartare Unsplash+) → città o luogo → stile senza foto con avviso.
- Foto, scarti obbligatori: volti riconoscibili senza consenso (salvo cartella `OK_SOCIAL`), nomi o dati personali visibili, insegne di altri locali in evidenza, alcol in primo piano, foto storte o sfocate. Avviso se il lato corto è sotto 1080 px per i formati social, o sotto 2480 px per A4/A3.
- Font inclusi: solo con licenza OFL, copiati da `/usr/share/fonts`: Anton, Archivo Black, Inter e Inter Display, Crimson Text, Lora. Oswald e Lato (alternative VIM) non sono installati: li aggiunge il kit o un passo successivo con la rete attiva.
- Nessun logo ESN incluso nella skill: il logo arriva sempre dal kit della sezione.

## Punti da presidiare

1. **Titoli lunghi** (es. «International Welcome Week Opening Party»): ogni stile deve restare dentro la pagina. Si riduce il corpo fino a un minimo per stile, oltre il quale lo stile viene scartato. Il test è in Task 4 (`test_long_title_fits_or_rejected`).
2. **Foto verticale in uno stile orizzontale e viceversa**: il ritaglio non deve tagliare le teste. `crop_focus` accetta un punto di interesse e lo tiene dentro. Test in Task 2.
3. **Kit incompleto o assente** (nessun logo, nessun colore): la skill funziona lo stesso con i default e dice cosa manca, non si ferma. Test in Task 3.
4. **Caratteri non latini e accenti** (`Café`, `Cześć`, `Ł`, `Ş`): i font inclusi li devono coprire, altrimenti compaiono quadratini. Test in Task 1 (`test_glyph_coverage`).
5. **Lo stesso evento rifatto due volte**: con il kit su «ogni evento diverso», la skill non deve riproporre lo stesso stile di prima. Lo registra in `storico.json` nella cartella output. Test in Task 3.

---

## Struttura dei file

```
locandine-eventi-esn/
  SKILL.md                      flusso completo, per Claude
  references/
    vim.md                      regole VIM fisse e flessibili
    anti-slop.md                lista nera e checklist visiva
    foto.md                     ordine di ricerca, Drive, Pexels, scarti, consenso
    kit.md                      formato del kit di sezione
    canva.md                    percorso B con il connettore Canva
  styles/NN-nome/
    recipe.md                   struttura, foto richieste, font, errori da evitare
    template.html               Jinja2, 1080×1350 di base
  fonts/                        OFL, con OFL.txt
  scripts/
    kit.py                      carica e valida il kit
    foto.py                     ritaglio, B/N, riso, scontorno, controlli
    fill.py                     riempie un template con i dati
    render.py                   HTML → PNG/PDF nei formati richiesti
    lint.py                     difetti di impaginazione
    sheet.py                    foglio di confronto tra varianti
  tests/
  examples/kit-esempio.yaml
```

### Task 1: Struttura, font e render

**File:**
- Crea: `scripts/render.py`, `fonts/` (copiati), `fonts/fonts.css`, `tests/test_render.py`, `tests/fixtures/semplice.html`

**Interfacce:**
- Produce: `render(html_path: Path, out: Path, formato: str) -> Path`. `formato` è uno tra `"post"`, `"story"`, `"a4"`, `"a3"`. Restituisce il file scritto, PNG per post/story e PDF per a4/a3. Produce anche `FORMATI: dict[str, tuple[int,int]]`, con `post=(1080,1350)` e `story=(1080,1920)`. Uso da riga di comando: `python scripts/render.py file.html --formato post --out x.png`.
- Produce: `fonts/fonts.css` con `@font-face` per le famiglie `Anton`, `Archivo Black`, `Inter`, `Inter Display`, `Crimson Text`, `Lora`, a percorsi relativi. Ogni template lo include.

- [ ] **Step 1: test che falliscono**

```python
def test_post_size(tmp_path):
    p = render(FIX/"semplice.html", tmp_path/"a.png", "post")
    assert Image.open(p).size == (1080, 1350)

def test_story_size(tmp_path):
    assert Image.open(render(FIX/"semplice.html", tmp_path/"b.png", "story")).size == (1080, 1920)

def test_a4_is_pdf(tmp_path):
    p = render(FIX/"semplice.html", tmp_path/"c.pdf", "a4")
    assert p.read_bytes()[:4] == b"%PDF"

def test_glyph_coverage(tmp_path):
    # la fixture scrive "Café Cześć Łódź Şişli Ğ" in Anton e Inter: nessun carattere di ripiego
    fams = used_fonts(FIX/"semplice.html")   # da document.fonts / CDP
    assert fams <= {"Anton", "Inter"}
```

- [ ] **Step 2:** `pytest tests/test_render.py -v` → FAIL (modulo mancante)
- [ ] **Step 3:** copia i font da `/usr/share/fonts` (percorsi trovati con `fc-list`) in `fonts/` insieme a `OFL.txt`. Scrivi `fonts.css`. Implementa `render` partendo da `/home/claude/spike/render.py`: viewport uguale al formato, attesa di `document.fonts.ready`, PDF con `page.pdf(format="A4"/"A3", print_background=True)`. Implementa anche `used_fonts(html) -> set[str]` per il test. Se `test_glyph_coverage` fallisce per Anton, scrivi nel `recipe.md` degli stili che usano Anton di non usarlo per testi con quei caratteri.
- [ ] **Step 4:** `pytest tests/test_render.py -v` → PASS
- [ ] **Step 5:** `git init` (primo task), commit `feat: render HTML in post/story/A4/A3 con font inclusi`

### Task 2: Trattamento foto

**File:**
- Crea: `scripts/foto.py`, `tests/test_foto.py`, `tests/fixtures/volto.jpg` (generata nel test: rettangolo chiaro con un cerchio scuro come «testa»)

**Interfacce:**
- Produce:
  - `crop_focus(img: Image, w: int, h: int, focus: tuple[float,float]=(0.5,0.4)) -> Image`. `focus` è il punto di interesse in coordinate 0–1 e resta dentro il ritaglio.
  - `bianco_nero(img) -> Image`: CLAHE con clip 2.5, contrasto 1.25 e luminosità −20, come nella prova.
  - `riso(img, ink1="#ff54a0", ink2="#0d4dbf", carta="#f0eade") -> Image`: retinatura in due colori. Retino 8 px a 15° e 10 px a 75°, gamma 0.5, secondo colore spostato di (3,5) px. Algoritmo: per ogni retino, distanza di ogni pixel dal centro della cella ruotata; copertura = `clip((r - d)·cella·1.2 + 0.5)` con `r = sqrt(1 - v)·0.6`. Il primo inchiostro usa la luminosità `v`, il secondo `clip((v - 0.05)·2.2)` (solo ombre). Si moltiplicano i colori sulla carta.
  - `scontorna(img) -> Image`: RGBA con GrabCut a metà risoluzione, 6 iterazioni, bordo sfumato di 5 px.
  - `controlla(img, formato: str) -> list[str]`: avvisi in italiano, per ora sulla risoluzione.

- [ ] **Step 1: test che falliscono**

```python
def test_crop_keeps_focus():
    img = fixture_with_head_at(0.85, 0.2)          # testa in alto a destra
    out = crop_focus(img, 1080, 1350, focus=(0.85, 0.2))
    assert out.size == (1080, 1350)
    assert dark_blob_inside(out)                    # la testa è nel ritaglio

def test_riso_uses_only_two_inks_and_paper():
    out = riso(gradient(400, 500))
    px = np.asarray(out).reshape(-1, 3)
    carta = np.array([0xf0, 0xea, 0xde])
    assert (np.abs(px - carta).sum(1) < 30).mean() > 0.05          # c'è carta
    assert np.asarray(out)[..., 1].mean() < carta[1]                 # gli inchiostri scuriscono

def test_scontorna_alpha_on_plain_background():
    out = scontorna(figure_on_flat_bg())
    assert out.mode == "RGBA" and out.getpixel((5,5))[3] < 30 and out.getpixel(center)[3] > 220

def test_controlla_low_res():
    assert any("risoluzione" in m for m in controlla(Image.new("RGB",(900,1600)), "a3"))
    assert controlla(Image.new("RGB",(900,1600)), "post") == []
```

- [ ] **Step 2:** `pytest tests/test_foto.py -v` → FAIL
- [ ] **Step 3:** implementa le cinque funzioni in `scripts/foto.py`, solo OpenCV e Pillow su `uint8`, niente float su immagini intere tranne in `riso`. Riga di comando: `python scripts/foto.py crop|bn|riso|scontorna|controlla IN OUT [opzioni]`.
- [ ] **Step 4:** `pytest tests/test_foto.py -v` → PASS
- [ ] **Step 5:** commit `feat: trattamenti foto (ritaglio, B/N, riso, scontorno, controlli)`

### Task 3: Kit di sezione e storico

**File:**
- Crea: `scripts/kit.py`, `examples/kit-esempio.yaml`, `references/kit.md`, `tests/test_kit.py`

**Interfacce:**
- Produce: `load_kit(path: Path | None) -> Kit`. `Kit` è una dataclass con questi campi:
  - `sezione: str`, `logo: dict[str,Path]` (chiavi `colore`, `bianco`, `nero`)
  - `colori: list[str]` (default i 5 ESN), `font: dict[str,str]` (`titoli`, `testo`)
  - `stili: list[str] | None` (None = tutti), `varieta: str` (`"serie"` | `"ogni-evento"`, default `"ogni-evento"`)
  - `drive_eventi: str | None` (id cartella), `testi_fissi: dict[str,str]`, `canva: dict[str,str]` (tipo evento → id template)
  - `lingua: str = "en-GB"`
  - `mancanti: list[str]`: cosa non c'è, da comunicare all'utente
- Produce: `scegli_stile(kit: Kit, adatti: list[str], storico: Path) -> list[str]`. Restituisce gli stili ammessi in ordine, togliendo dalla cima quelli già usati di recente se `varieta == "ogni-evento"`, o mettendo per primo l'ultimo usato se `"serie"`. Produce anche `registra(storico: Path, evento: str, stile: str)`.

- [ ] **Step 1: test che falliscono**

```python
def test_no_kit_uses_defaults():
    k = load_kit(None)
    assert k.colori == ["#f47b20","#00aeef","#ec008c","#7ac143","#2e3192"]
    assert "logo" in k.mancanti and k.lingua == "en-GB"

def test_example_kit_loads():
    k = load_kit(ROOT/"examples/kit-esempio.yaml")
    assert k.sezione == "ESN Milano-Bicocca" and k.drive_eventi

def test_bad_colour_rejected(tmp_path):
    with pytest.raises(KitError, match="colore"): load_kit(write(tmp_path, colori=["rosso"]))

def test_ogni_evento_avoids_last_style(tmp_path):
    s = tmp_path/"storico.json"; registra(s, "Language Café", "rivista")
    assert scegli_stile(load_kit(None), ["rivista","svizzero"], s)[0] == "svizzero"

def test_serie_keeps_last_style(tmp_path):
    ...  # varieta="serie" → "rivista" per primo
```

- [ ] **Step 2:** `pytest tests/test_kit.py -v` → FAIL
- [ ] **Step 3:** implementa. In `kit-esempio.yaml` metti Bicocca, con `drive_eventi: ID_CARTELLA_EVENTI_DRIVE` e senza logo reale (percorso di esempio). In `references/kit.md` scrivi lo schema con un esempio commentato, dove tenerlo (cartella Drive della sezione, es. `KIT_LOCANDINE/kit.yaml` con il logo accanto) e la convenzione `OK_SOCIAL`.
- [ ] **Step 4:** `pytest tests/test_kit.py -v` → PASS
- [ ] **Step 5:** commit `feat: kit di sezione e scelta dello stile`

### Task 4: Riempimento template e controllo impaginazione

**File:**
- Crea: `scripts/fill.py`, `scripts/lint.py`, `scripts/sheet.py`, `styles/_base.html`, `tests/test_fill_lint.py`

**Interfacce:**
- Produce: `Evento` (dataclass) con campi:
  - `titolo: str`, `data: str`, `ora: str`, `luogo: str`, `prezzo: str | None`, `descrizione: str | None`, `extra: dict[str,str]`
  - `foto: list[Path]` (già trattate), `logo: Path | None`
- Produce: `fill(stile: str, evento: Evento, kit: Kit, out_dir: Path) -> Path`. Scrive `out_dir/<stile>.html` con i font e le foto copiati accanto. Jinja2 è in `StrictUndefined`: un campo mancante dà errore.
- Produce: `lint(html: Path, formato="post") -> list[Difetto]`. `Difetto` ha `tipo` (`"fuori-pagina"` | `"overflow"` | `"sovrapposto"` | `"testo-piccolo"`), `selettore` e `dettaglio`. Le regole:
  - testo con box fuori dal canvas;
  - `scrollWidth > clientWidth`;
  - due elementi `[data-testo]` che si intersecano;
  - corpo sotto 20 px su post.

  Lo script gira con Playwright e un JS iniettato. Gli elementi di testo nei template hanno l'attributo `data-testo`; quelli con `data-sovrapponibile` sono esclusi dal controllo «sovrapposto».
- Produce: `adatta(html: Path) -> list[Difetto]`. Riduce `--scala-titolo` (variabile CSS, da 1 al minimo di 0.6, a passi di 0.05) finché non spariscono i difetti `fuori-pagina` e `overflow` sul titolo. Se a 0.6 restano, restituisce i difetti.
- Produce: `sheet(pngs: list[Path], out: Path, colonne=3) -> Path`.

- [ ] **Step 1: test che falliscono.** Le fixture sono template minimi in `tests/fixtures/`.

```python
def test_missing_field_errors(tmp_path):
    with pytest.raises(jinja2.UndefinedError): fill("_test", Evento(titolo="X", ...senza data), KIT, tmp_path)

def test_lint_finds_overflow(): assert {d.tipo for d in lint(FIX/"overflow.html")} == {"fuori-pagina"}
def test_lint_finds_overlap():  assert "sovrapposto" in {d.tipo for d in lint(FIX/"overlap.html")}
def test_lint_clean():          assert lint(FIX/"pulito.html") == []

def test_long_title_fits_or_rejected(tmp_path):
    h = fill("_test", evento(titolo="International Welcome Week Opening Party"), KIT, tmp_path)
    assert adatta(h) == [] or all(d.tipo in {"fuori-pagina","overflow"} for d in adatta(h))
```

- [ ] **Step 2:** `pytest tests/test_fill_lint.py -v` → FAIL
- [ ] **Step 3:** implementa. `styles/_base.html` è il blocco Jinja che tutti gli stili estendono: include `fonts.css`, il canvas `1080×1350`, la grana SVG della prova (opacità come variabile) e lo slot del logo dal kit in alto o in basso secondo lo stile. Il segnaposto «Logo sezione» della prova compare solo se il kit non ha logo.
- [ ] **Step 4:** `pytest tests/test_fill_lint.py -v` → PASS
- [ ] **Step 5:** commit `feat: riempimento template, lint impaginazione, foglio di confronto`

### Task 5: Stili 1–5 (fotografici e rivista)

**File:**
- Crea `styles/NN-nome/{recipe.md,template.html}` per:
  - `01-foto-piena` (da `bowl.html`)
  - `02-scritta-dietro` (da `party2.html`, usa `scontorna`)
  - `03-fascia-dettagli` (da `clean2.html`)
  - `04-rivista` (da `vA.html`)
  - `05-tipografico` (da `vB.html`)
- Crea: `tests/test_stili.py`

**Interfacce:**
- Consuma: `fill`, `lint`, `adatta`, `render`, `Evento`, `load_kit(None)`.
- Produce: ogni `recipe.md` con queste sezioni fisse:
  - `## Quando usarlo` (foto richieste: numero, orientamento, soggetto)
  - `## Struttura` (dove stanno titolo, foto e dettagli)
  - `## Foto` (trattamento e funzione di `foto.py` da usare)
  - `## Font e colori`
  - `## Da evitare`
  - `## Limiti` (es. titolo massimo in caratteri)

  Ogni `template.html` usa solo i campi di `Evento` e del kit.

- [ ] **Step 1: test parametrico che fallisce**

```python
STILI = ["01-foto-piena","02-scritta-dietro","03-fascia-dettagli","04-rivista","05-tipografico"]
@pytest.mark.parametrize("stile", STILI)
def test_style_renders_clean(stile, tmp_path):
    h = fill(stile, EVENTO_LANGUAGE_CAFE, load_kit(None), tmp_path)
    assert adatta(h) == []
    assert Image.open(render(h, tmp_path/"x.png", "post")).size == (1080,1350)

@pytest.mark.parametrize("stile", STILI)
def test_recipe_has_sections(stile):
    t = (ROOT/"styles"/stile/"recipe.md").read_text()
    for s in ["## Quando usarlo","## Struttura","## Foto","## Font e colori","## Da evitare","## Limiti"]: assert s in t

def test_no_banned_patterns():   # su tutti i template: niente occhielli né frecce
    for t in (ROOT/"styles").glob("*/template.html"):
        s = t.read_text(); assert "→" not in s and "eyebrow" not in s and "box-shadow" not in s
```

`EVENTO_LANGUAGE_CAFE` e la foto di prova stanno in `tests/fixtures/`. Usa una foto Pexels di persone (licenza Pexels), non quelle del Drive della sezione: niente volti della sezione dentro un repo pubblico.

- [ ] **Step 2:** `pytest tests/test_stili.py -v` → FAIL
- [ ] **Step 3:** porta i cinque stili dalle prove. Trasforma i valori fissi in variabili del kit (colori, logo) e i testi in campi di `Evento`, e marca i testi con `data-testo`. Ogni ricetta riporta le correzioni già trovate nelle prove:
  - `02`: lo scontorno funziona solo su sfondo uniforme; la parola va spostata in alto, estendendo lo sfondo, se le teste sono vicine al bordo;
  - `04`: il titolo va in una zona senza volti;
  - `05`: niente didascalie con date inventate.
- [ ] **Step 4:** `pytest tests/test_stili.py -v` → PASS. Poi `python scripts/sheet.py` sui 5 PNG e guarda il foglio: confronto visivo con le prove.
- [ ] **Step 5:** commit `feat: stili 01-05`

### Task 6: Stili 6–13

**File:**
- Crea `styles/NN-nome/{recipe.md,template.html}` per:
  - `06-foto-nelle-lettere` (da `vD.html`)
  - `07-collage-strappato` (da `vE.html`)
  - `08-riso` (da `vF.html`, usa `riso`)
  - `09-giornale` (da `vG.html`)
  - `10-arco` (da `vH.html`)
  - `11-data-gigante` (da `vI.html`)
  - `12-fototessera` (da `vJ.html`)
  - `13-carta-imbarco` (da `vK.html`)
- Modifica: `tests/test_stili.py` (aggiungi gli 8 nomi a `STILI`)

**Interfacce:** come il Task 5.

- [ ] **Step 1:** aggiungi gli 8 stili a `STILI` → i test falliscono.
- [ ] **Step 2:** `pytest tests/test_stili.py -v` → FAIL sui nuovi.
- [ ] **Step 3:** porta gli stili. Note già emerse dalle prove:
  - `06`: solo foto di folla o d'ambiente, `## Limiti` «non con 2–3 volti»;
  - `07`: niente nastro adesivo, polaroid od ombre, la macchia di colore non copre i volti;
  - `08` e `12`: «Lan-guage» come esempio di sillabazione corretta per le parole spezzate;
  - `09`: titolo al massimo 3 righe;
  - `11`: il cerchio non copre il titolo;
  - `13`: nessuna freccia, da usare con parsimonia.
- [ ] **Step 4:** `pytest tests/ -v` → PASS. Foglio di confronto dei 13 stili.
- [ ] **Step 5:** commit `feat: stili 06-13`

### Task 7: Regole di riferimento e SKILL.md

**File:**
- Crea:
  - `references/vim.md`, `references/anti-slop.md`, `references/foto.md`, `references/canva.md`
  - `SKILL.md`
  - `tests/test_skill_md.py`

**Interfacce:**
- Consuma: tutti gli script e gli stili dei task precedenti, con i nomi esatti dei loro Interfaces.
- Produce: `SKILL.md` con frontmatter `name: locandine-eventi-esn`. La `description` va sotto 1024 caratteri e cita locandine, poster, grafiche Instagram, eventi ESN e Canva. Il corpo segue questo flusso:
  1. Raccogli i dati dell'evento (chiedi solo quelli mancanti; mai inventare data, luogo o prezzo).
  2. Carica il kit (`kit.py`); se mancano dei pezzi, dillo in una riga.
  3. Percorso: template Canva se il kit ne ha uno per quel tipo di evento (`references/canva.md`), altrimenti gli stili.
  4. Foto secondo `references/foto.md`: Drive stesso evento, poi eventi simili guardando le immagini, poi Pexels, poi la città. Controlli e consenso.
  5. Stile con `scegli_stile`, sulla base delle foto trovate e delle ricette. Scrivi la variante principale più 2 alternative.
  6. `fill` → `adatta` → `render` → guarda il PNG con la checklist di `anti-slop.md` e correggi.
  7. Consegna i PNG (e il PDF se va stampato), dicendo quale foto è stata usata e da dove, più gli avvisi sul consenso.
  8. `registra` lo stile nello storico.
- Contenuto dei riferimenti:
  - `vim.md`: le regole dei Vincoli globali.
  - `anti-slop.md`: la lista nera dei Vincoli globali più la checklist visiva in 8 punti del documento di design.
  - `foto.md`: l'ordine di ricerca, come usare il connettore Google Drive (`search_files` con `'<id>' in ancestors and mimeType contains 'image/'`, poi `download_file_content`), come scaricare da Pexels col browser (URL `images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&fit=crop&w=..&h=..`) e la tabella degli scarti.
  - `canva.md`: il percorso con il connettore Canva (cerca il template, riempilo con autofill, esporta), avvertendo che senza connettore questo percorso non è disponibile.

- [ ] **Step 1: test che falliscono**

```python
def test_frontmatter():
    fm = parse_frontmatter(ROOT/"SKILL.md")
    assert fm["name"] == "locandine-eventi-esn" and len(fm["description"]) < 1024

def test_skill_md_references_exist():
    for p in re.findall(r"`((?:references|scripts|styles)/[^`]+)`", (ROOT/"SKILL.md").read_text()):
        assert (ROOT/p.split()[0]).exists(), p

def test_all_styles_listed():
    t = (ROOT/"SKILL.md").read_text()
    for d in (ROOT/"styles").glob("[0-9][0-9]-*"): assert d.name in t
```

- [ ] **Step 2:** `pytest tests/test_skill_md.py -v` → FAIL
- [ ] **Step 3:** scrivi i quattro riferimenti e `SKILL.md`. Tieni `SKILL.md` sotto 500 righe e rimanda ai riferimenti per i dettagli.
- [ ] **Step 4:** `pytest tests/ -v` → PASS
- [ ] **Step 5:** commit `feat: SKILL.md e regole di riferimento`

### Task 8: Prova completa su tre eventi e consegna

**File:**
- Crea: `evals/scenari.md`, `evals/risultati/` (PNG, non versionati se contengono volti della sezione)

**Interfacce:**
- Consuma: la skill completa.

- [ ] **Step 1:** scrivi `evals/scenari.md` con tre richieste realistiche e, per ciascuna, cosa conta come riuscita:
  1. «Bowling Night 20 gennaio, PlayCity, 10 € con ESNcard»: deve trovare la foto nella cartella Bowling Night e scartare quella con il tabellone dei nomi.
  2. «Language Café 26 gennaio», evento nuovo: deve arrivare alle cartelle di eventi simili.
  3. «Park clean-up» senza foto adatte nel Drive: deve passare a Pexels e dirlo.
- [ ] **Step 2:** esegui ogni scenario seguendo solo `SKILL.md`, in una sessione nuova o con un agente che non ha visto le prove. Salva i PNG e le scelte fatte.
- [ ] **Step 3:** controlla ogni risultato con la checklist di `anti-slop.md` e i criteri di `scenari.md`. Correggi `SKILL.md`, le ricette o gli script dove la skill ha sbagliato, poi ripeti lo scenario.
- [ ] **Step 4:** `pytest tests/ -v` → PASS. Impacchetta la cartella (senza `evals/risultati/` e `docs/`) come `locandine-eventi-esn.skill` e invialo all'utente.
- [ ] **Step 5:** commit `chore: scenari di prova e pacchetto`. La pubblicazione su GitHub avviene solo quando Davide la chiede, come per `esn-verbali`.
