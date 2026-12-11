# 02 · Scritta dietro le persone

## Quando usarlo
Foto di 1–4 persone su **sfondo uniforme** (muro, cielo pulito, studio), con le teste nella parte alta. Lo stile alla Adarsh: la prima parola del titolo enorme dietro le teste, le persone davanti.

## Struttura
Prima parola del titolo enorme in alto, centrata, dietro le persone; persone scontornate sopra la parola; sfumatura scura dal basso; resto del titolo in basso a sinistra; adesivo rotondo col prezzo; data e luogo in fondo; logo in basso a destra.

## Foto
`foto[0]`: la foto allargata con `estendi_sopra(img, 230)` per fare spazio alla parola; `foto[1]`: `scontorna(img)` incollato 230 px più in basso su PNG trasparente della stessa misura. Lo scontorno funziona solo su sfondo uniforme: guarda il risultato prima di usarlo, se i bordi sono sporchi scegli un altro stile.

## Font e colori
Anton per parola e titolo; Inter per i dettagli. `extra.accento` (colore della parola, default magenta ESN), `extra.fondo` (colore della sfumatura, default `#3a0710`): sceglili in tono con la foto (es. rosso per maglioni natalizi).

## Da evitare
Sfondi affollati (lo scontorno sbaglia); la parola che non si legge perché le teste la coprono tutta (controlla il PNG: almeno metà di ogni lettera visibile); due parole lunghe dietro.

## Limiti
Prima parola fino a ~13 lettere; titolo di almeno 2 parole per avere qualcosa davanti.
