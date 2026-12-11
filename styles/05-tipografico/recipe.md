# 05 · Tipografico svizzero

## Quando usarlo
Quando le parole raccontano l'evento meglio della foto, o le foto sono deboli: language café (saluti in più lingue), quiz, karaoke (titoli di canzoni no: copyright), workshop. Molto «da grafico».

## Struttura
Fino a 5 parole enormi impilate a sinistra (piena, contorno, piena, accento, contorno); foto in un riquadro a destra; titolo dell'evento piccolo in basso a sinistra; riga; dettagli in colonne; logo in basso a destra.

## Foto
`foto[0]`: qualunque, il riquadro la ritaglia (`background-position` 60% 40%). Va bene anche una foto mediocre.

## Font e colori
Inter Display Black per le parole, Inter per il resto; fondo carta `#efece6`, nero, un accento (`extra.accento`, default rosso `#e4402b`).

## Da evitare
Parole messe a caso: devono avere senso per l'evento (`extra.parole`, separate da `|`); più di un colore d'accento.

## Limiti
Parole di massimo ~6 lettere (si riducono tutte insieme); se `extra.parole` manca, usa le parole del titolo.
