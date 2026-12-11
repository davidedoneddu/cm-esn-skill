# Trovare e preparare le foto

**Di base la locandina mostra persone.** Le foto della sezione battono sempre le foto stock: sono vere e riconoscibili.

## Ordine di ricerca

Ogni sezione organizza le foto a modo suo: cartelle per anno o per semestre, per evento, una cartella unica di foto, file sparsi, più Drive diversi. **Non dare per scontata nessuna struttura**: cerca le immagini ovunque si trovino sotto le cartelle giuste.

1. **Drive della sezione, stesso evento.** Con il connettore Google Drive:
   - **Se il kit ha `cartelle_foto`**, per ognuna cerca le cartelle dell'evento a qualunque profondità: `'<id>' in ancestors and mimeType = 'application/vnd.google-apps.folder' and title contains '<parola>'`. Prova più parole: nome dell'evento, sinonimi, italiano e inglese (es. «bowling», «karaoke», «aperitivo» / «aperitif», «gita» / «trip»). I nomi possono contenere date o prefissi, come `23_09_2025_foto_Welcome_Aperitivo`.
   - Cerca anche **immagini sciolte** con il nome dell'evento nel titolo: `'<id>' in ancestors and mimeType contains 'image/' and title contains '<parola>'`.
   - Trovata una cartella, elenca **tutte** le immagini sotto di lei, a qualunque profondità: `'<id cartella>' in ancestors and mimeType contains 'image/'`, con `_save_result_to_file` se sono tante. Non cercare una sottocartella con un nome preciso: le foto possono stare in `FOTO_VIDEO`, `Foto`, `PICTURES_VIDEO`, `Camera 2` o direttamente nella cartella.
   - Se esiste una sottocartella `OK_SOCIAL`, parti da lì: sono le foto con consenso già verificato.
   - **Se il kit non ha `cartelle_foto`**, cerca in tutto il Drive dell'utente, Drive condivisi compresi: prima cartelle con il nome dell'evento, poi cartelle con `foto`, `photo`, `eventi` o `events` nel nome. Mostra all'utente le 2–4 cartelle più probabili e chiedi una volta sola quali usare. Poi proponi di aggiungerle a `cartelle_foto` nel kit, così la volta dopo non serve chiedere.
2. **Drive della sezione, eventi simili.** Se l'evento è nuovo, elenca le cartelle degli eventi sotto `cartelle_foto` e scegli quelle con lo stesso spirito (es. Language Café → serate di conversazione, aperitivi, cene; Ski trip → gite, montagna). Il nome del file non dice niente: **guarda le immagini**.
3. **Pexels** (tutte gratuite, uso commerciale ok, nessuna attribuzione obbligatoria). Cerca nel browser `https://www.pexels.com/search/<parole>/` e scarica dall'URL diretto:
   `https://images.pexels.com/photos/<id>/pexels-photo-<id>.jpeg?auto=compress&cs=tinysrgb&fit=crop&w=<w>&h=<h>`.
   Se la shell non raggiunge il sito, apri l'URL nel browser e salva lo screenshot della pagina (contiene solo l'immagine), poi ritaglia il bordo scuro. Su Unsplash scarta le foto **Unsplash+** (simbolo «+», sono a pagamento). Scegli persone che sembrino studenti veri, non modelli in posa.
4. **Città o luogo dell'evento** (stessa fonte: Drive, poi Pexels).
5. Solo in ultima istanza uno stile che regge senza foto (`05-tipografico`, `11-data-gigante` con un riquadro di colore) e dillo all'utente.

## Quante guardarne

Cartelle grandi: guarda prima le immagini più piccole (anteprime WhatsApp, caricano in fretta) e al massimo 6–8 per evento. Scegli guardandole, non dal nome del file.

## Scarti obbligatori

| Problema | Cosa fare |
|---|---|
| Volti riconoscibili fuori da `OK_SOCIAL` | si può proporre, ma chiedi all'utente di confermare il consenso prima di pubblicare |
| Nomi, punteggi, schermi con dati, documenti leggibili | ritaglia fuori o scarta |
| Insegna di un altro locale o marchio in evidenza | ritaglia fuori o scarta |
| Alcol in primo piano, persone ubriache | scarta |
| Foto storta, mossa, troppo scura | scarta (la rotazione EXIF si corregge, il mosso no) |
| Selfie stretto, foto di gruppo in posa con striscione | buone per il recap, poco per raccontare l'evento |
| Lato corto sotto 864 px (social) o 2480 px (A4/A3) | `foto.py controlla` avvisa: dillo all'utente |

## Preparazione

Con `scripts/foto.py`: `crop_focus` (ritaglio col punto di interesse dentro), `bianco_nero`, `riso`, `scontorna` (solo sfondo uniforme), `estendi_sopra`, `controlla`. Ogni ricetta in `styles/` dice quali servono.

## Da dire all'utente alla consegna

Da dove viene ogni foto (cartella del Drive o link Pexels), se servono conferme di consenso, gli avvisi di risoluzione.
