# locandine-eventi-esn

Skill per Claude che crea le locandine degli eventi delle sezioni ESN: post Instagram (1080×1350), story e PDF A4/A3. Le locandine seguono il Visual Identity Manual ESN e le linee grafiche della sezione, e devono sembrare fatte da un grafico.

## Cosa fa

1. Raccoglie i dati dell'evento (titolo, data, ora, luogo, prezzo).
2. Legge il **kit della sezione** (`kit.yaml` nel Drive): logo, colori, font, stili ammessi, quanto variare tra un evento e l'altro.
3. Cerca la **foto**: prima nelle cartelle del Drive indicate nel kit, con qualunque struttura (stesso evento, poi eventi simili), poi su Pexels, poi la città. Scarta le foto con nomi visibili, insegne di altri locali o alcol in primo piano, e chiede conferma del consenso per i volti riconoscibili.
4. Sceglie uno dei **13 stili**, ognuno con un'impaginazione diversa: foto piena, scritta dietro le persone, fascia dettagli, rivista, tipografico, foto nelle lettere, collage strappato, stampa riso, giornale, arco, data gigante, fototessera, carta d'imbarco. In alternativa usa il **template Canva** della sezione.
5. Crea la locandina, controlla in automatico che nessun testo esca dalla pagina o si sovrapponga, poi la riguarda con una checklist «anti-slop».

## Installazione

Scarica il pacchetto `.skill` dalle release, oppure crea uno zip della cartella senza `tests/`, `docs/` ed `evals/`. Poi aggiungilo come skill in Claude. Il kit della propria sezione parte da `examples/kit-esempio.yaml`; tutti i campi sono spiegati in `references/kit.md`.

Requisiti dove gira la skill: Python 3 con Jinja2, Pillow, OpenCV, NumPy, PyYAML, Playwright e Google Chrome.

## Struttura

- `SKILL.md`: il flusso che Claude segue.
- `references/`: VIM, regole anti-slop, foto, kit, Canva.
- `styles/NN-nome/`: `recipe.md` (quando usarlo, struttura, foto, errori da evitare) e `template.html`.
- `scripts/`: kit, trattamento foto, riempimento, controllo impaginazione, export, `crea.py`.
- `tests/`: `python -m pytest tests`.

## Contribuire

Nuovi stili sono benvenuti. Per aggiungerne uno:
- crea una cartella `styles/NN-nome` con `recipe.md` (le sei sezioni fisse) e `template.html`, che estende `_base.html`;
- aggiungi il nome a `STILI` in `tests/test_stili.py`;
- verifica che i test passino anche con titoli e dettagli lunghi.

Nato in ESN Milano-Bicocca. Licenza MIT (font: OFL).
