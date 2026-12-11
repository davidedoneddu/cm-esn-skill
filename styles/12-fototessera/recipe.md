# 12 · Striscia fototessera

## Quando usarlo
Tre scatti della stessa serata o di eventi simili (persone che ridono, gesti). Racconta la serata in sequenza, molto adatto a party e serate sociali.

## Struttura
Striscia verticale bianca inclinata a sinistra con 3 foto B/N e la data in fondo; a destra titolo in Anton (ultima parola in accento), descrizione, data e ora grandi, luogo e prezzo, logo.

## Foto
`foto[0..2]`: `bianco_nero(crop_focus(img, 700, 520, focus))` con un volto o un gesto al centro di ognuna.

## Font e colori
Anton, Inter, Archivo Black per la data sulla striscia; fondo = quinto colore del kit (blu ESN), accento = secondo (azzurro).

## Da evitare
Tre foto quasi uguali; foto troppo scure (in B/N diventano macchie).

## Limiti
Titolo fino a ~35 caratteri; esattamente 3 foto.
