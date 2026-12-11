# 08 · Stampa riso

## Quando usarlo
Eventi creativi, culturali, mercatini, workshop, serate alternative. Funziona anche con foto mediocri: la retinatura le rende grafiche.

## Struttura
Foto a tutta pagina retinata in due colori fuori registro; parole iniziali del titolo in alto, ultima parola in basso a destra, entrambe in sovrastampa (multiply); riquadro carta in basso a sinistra con data, luogo, prezzo e descrizione; logo su riquadro carta in basso a destra.

## Foto
`foto[0]`: `riso(crop_focus(img, 1080, 1350, focus))`. Default inchiostri rosa `#ff54a0` e blu `#0d4dbf`; per altri colori passa `ink1`/`ink2` a `riso` e `extra.inchiostro2` al template.

## Font e colori
Archivo Black per il titolo, Inter per il riquadro. Titolo nel colore blu (`extra.inchiostro2`); `extra.colore_titolo2` per la parola in basso.

## Da evitare
Titolo nello stesso colore dell'inchiostro chiaro della foto (sparisce: successo nelle prove); spezzare le parole con trattini sbagliati («Lang-uage» no, «Lan-guage» sì, ma meglio non spezzarle).

## Limiti
Titolo fino a ~30 caratteri; descrizione una frase.
