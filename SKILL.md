---
name: locandine-eventi-esn
description: Crea locandine e poster per gli eventi delle sezioni ESN (post Instagram 4:5, story, A4/A3) di livello professionale, conformi al Visual Identity Manual ESN e alle linee grafiche della sezione. Cerca la foto prima nel Drive della sezione (stesso evento, poi eventi simili), poi su Pexels; sceglie tra 13 stili con impaginazioni diverse oppure riempie il template Canva della sezione. Usala per «fammi la locandina / la grafica / il post Instagram / il poster dell'evento», anche se l'utente non nomina ESN.
---

# Locandine eventi ESN

Obiettivo: una locandina che sembri fatta da un grafico, con persone vere della sezione, conforme al VIM, pronta da pubblicare o da ritoccare. Leggi `references/vim.md` e `references/anti-slop.md` prima della prima locandina della sessione.

## 1. Dati dell'evento

Servono: **titolo, data, ora, luogo**; facoltativi prezzo, descrizione breve, link di iscrizione. Chiedi solo quelli che mancano, in un'unica domanda. **Mai inventare** data, luogo, prezzo o citazioni. Testi in British English salvo diversa indicazione del kit.

## 2. Kit della sezione

Cerca il kit (vedi `references/kit.md`; esempio in `examples/kit-esempio.yaml`) e caricalo:

```bash
python -c "import sys; sys.path.insert(0,'scripts'); from kit import load_kit; k=load_kit('KIT/kit.yaml'); print(k)"
```

Se `mancanti` non è vuoto, dillo in una riga (es. «manca il logo: metto un segnaposto») e vai avanti.

## 3. Percorso

- Il kit ha un template Canva per questo tipo di evento → `references/canva.md`.
- Altrimenti → stili di base (passi 4–7).

## 4. Foto

Segui `references/foto.md`: Drive stesso evento → Drive eventi simili (guardando le immagini) → Pexels → città. Scarta quelle con nomi visibili, insegne, alcol in primo piano, foto mosse; per i volti riconoscibili fuori da `OK_SOCIAL` chiedi conferma del consenso. Controlla la risoluzione con `python scripts/foto.py controlla FOTO --formato post`.

## 5. Stile

Scegli in base alle foto trovate (dettagli nella `recipe.md` di ogni cartella di `styles/`, sezione «Quando usarlo»):

| Situazione | Stili adatti |
|---|---|
| Una foto forte e dinamica | `01-foto-piena`, `04-rivista` |
| Persone su sfondo uniforme | `02-scritta-dietro` |
| Foto con cielo o muro chiaro in alto, tanti dettagli pratici | `03-fascia-dettagli` |
| Foto deboli, le parole raccontano l'evento | `05-tipografico`, `11-data-gigante` |
| Folla, ambiente, colori | `06-foto-nelle-lettere`, `08-riso` |
| 2–3 foto buone della stessa serata | `07-collage-strappato`, `12-fototessera` |
| Tono scherzoso | `09-giornale` |
| Cene, aperitivi, cultura | `10-arco`, `04-rivista` |
| Gite e viaggi | `13-carta-imbarco` |

Poi applica le scelte della sezione:

```bash
python -c "import sys; sys.path.insert(0,'scripts'); from kit import load_kit, scegli_stile; print(scegli_stile(load_kit('KIT/kit.yaml'), ['04-rivista','01-foto-piena','05-tipografico'], 'OUT/storico.json'))"
```

Prendi il primo come principale e i due successivi come alternative. Leggi la ricetta di ciascuno prima di preparare le foto.

## 6. Preparazione e creazione

1. Prepara le foto come dice la ricetta (sezione «Foto») con `scripts/foto.py` (`crop`, `bn`, `riso`, `scontorna`) e le funzioni `crop_focus`, `estendi_sopra`.
2. Scrivi `evento.json` con i campi di `Evento` (`scripts/fill.py`): `titolo`, `data`, `ora`, `luogo`, `prezzo`, `descrizione`, `extra` (le chiavi che la ricetta prevede, es. `parole`, `citazione`, `da`/`a`), `foto` (percorsi delle foto preparate).
3. Crea:

```bash
python scripts/crea.py evento.json --stile 04-rivista --kit KIT/kit.yaml --formati post,story --out OUT
```

`crea.py` riempie il template (`scripts/fill.py`), riduce il titolo se non ci sta (`scripts/lint.py`), esporta (`scripts/render.py`) e registra lo stile nello storico. Se stampa righe `DIFETTO`, lo stile non regge quel testo: accorcia il titolo, passa a un'alternativa o correggi l'HTML generato in `OUT/` e riesporta con `python scripts/render.py OUT/<stile>.html --formato post --out OUT/<stile>.png`.

## 7. Guarda e correggi

Apri ogni PNG e passa la checklist di `references/anti-slop.md` (8 punti). Il controllo automatico non vede i volti: sei tu a verificare che nessun testo cada su un viso. Correggi e riesporta finché la checklist è tutta ok. Per confrontare le varianti: `python scripts/sheet.py OUT/*.png --out OUT/confronto.png`.

## 8. Consegna

Manda la locandina principale e le 2 alternative (PNG; PDF A4/A3 se va stampata). In poche righe:
- da dove vengono le foto (cartella del Drive o link Pexels);
- eventuali conferme di consenso da chiedere e avvisi di risoluzione;
- che può ritoccarla chiedendo a te («titolo più grande», «usa la seconda foto») o, sul percorso Canva, direttamente in Canva.
