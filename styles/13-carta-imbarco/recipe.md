# 13 · Carta d'imbarco

## Quando usarlo
**Gite e viaggi** (da città a città), oppure eventi a tema scambio (language café: «yours» → «theirs»). Molto a tema Erasmus, ma stanca se usato spesso: al massimo una volta per semestre.

## Struttura
Biglietto bianco con angoli arrotondati su fondo colorato; foto in alto; FROM e TO in grande (`extra.da`, `extra.a`) separati da «to»; nome dell'evento; griglia DATE / BOARDING / FARE; perforazione; codice a barre decorativo; logo.

## Foto
`foto[0]`: qualunque foto orizzontale dell'evento o della destinazione (`crop_focus(img, 940, 560, ...)`).

## Font e colori
Anton, Inter, Lora corsivo per «to»; fondo = quarto colore del kit (verde ESN), nome = quinto (blu ESN).

## Da evitare
Frecce (lista nera anti-slop); FROM/TO lasciati ai default («HERE» e il luogo): imposta sempre `extra.da` ed `extra.a`.

## Limiti
FROM e TO fino a ~10 caratteri ciascuno; nome dell'evento su una riga (si riduce da solo).
