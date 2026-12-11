# Il kit di sezione

Il kit dice alla skill come è fatta la sezione: logo, colori, font, quali stili usare e dove sono le foto. Senza kit la skill funziona lo stesso, con i colori ESN e i font inclusi, ma la locandina non avrà il logo e bisognerà dire dove cercare le foto.

## Dove sta

Nel Drive della sezione, in una cartella come `KIT_LOCANDINE/`:

```
KIT_LOCANDINE/
  kit.yaml
  logo-colore.png      il logo ufficiale della sezione, non modificato
  logo-bianco.png      versione per sfondi scuri
  (font della sezione, se ce ne sono: .ttf o .otf)
```

Scarica la cartella nella cartella di lavoro e passa il percorso di `kit.yaml` a `scripts/kit.py`. Se l'utente non sa dove sia, cerca nel Drive `title contains 'kit' and title contains 'locandine'`.

## Campi

Vedi `examples/kit-esempio.yaml`, commentato riga per riga.

| Campo | Obbligatorio | Se manca |
|---|---|---|
| `sezione` | sì | «ESN» |
| `logo` (`colore`, `bianco`, `nero`) | consigliato | segnaposto «Logo sezione» e avviso |
| `colori` | no | i 5 colori ESN `#f47b20 #00aeef #ec008c #7ac143 #2e3192` |
| `font` (`titoli`, `testo`) | no | quelli della ricetta dello stile |
| `stili` | no | tutti e 13; oppure una lista con i nomi delle cartelle in `styles/` |
| `varieta` | no | `ogni-evento`; con `serie` si ripete l'ultimo stile usato |
| `cartelle_foto` | consigliato | una o più cartelle del Drive con le foto degli eventi (`id` + `nota` facoltativa), con qualunque struttura interna; senza, la skill cerca nel Drive e propone di aggiungerle |
| `testi_fissi` | no | handle Instagram, link iscrizioni, firme |
| `canva` | no | tipo di evento → id del template Canva (percorso B, vedi `references/canva.md`) |
| `lingua` | no | `en-GB` (British English) |

`load_kit` restituisce in `mancanti` l'elenco di cosa non c'è. Dillo all'utente in una riga, poi vai avanti.

## Foto approvate: `OK_SOCIAL`

Dentro `FOTO_VIDEO` di ogni evento, una sottocartella `OK_SOCIAL` contiene le foto in cui le persone riconoscibili hanno dato il consenso a finire su grafiche pubbliche. Le foto lì dentro si usano senza chiedere. Le altre con volti riconoscibili si possono proporre, ma va chiesto all'utente di confermare il consenso prima di pubblicare.

## Storico

La skill scrive `storico.json` nella cartella di output (evento e stile). Con `varieta: ogni-evento` evita gli ultimi 3 stili usati. Tienilo accanto al kit se vuoi che valga tra sessioni diverse.
