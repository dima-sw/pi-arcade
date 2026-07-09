# Arcade console DIY — Progettazione case laser-cut + supporto monitor

**Data conversazione: 9 luglio 2026**
**Scopo del documento:** handoff completo di questa singola chat verso un'altra sessione (per generare script e pagina GitHub del progetto). Contiene SOLO quanto discusso in questa chat.

---

## Obiettivo

Progettare un case semplice per una arcade console fai-da-te, tagliato al laser (incisore/cutter con piano 400 × 400 mm), con:
- fori quotati con precisione per pulsanti e joystick
- un supporto frontale per il monitor, con appoggio a terra per evitare il ribaltamento dovuto al peso dello schermo
- spazio interno per Raspberry Pi Zero 2W + breadboard

**Nota:** in questa chat NON è stato scritto codice né eseguito alcun comando. È stata una sessione di sola progettazione meccanica/dimensionale.

---

## Hardware di riferimento

| Componente | Dettagli |
|---|---|
| 6 pulsanti arcade | Ø 24 mm (standard tipo Sanwa OBSF-24 / cloni) |
| 4 pulsanti stampati in 3D | Design per tattile 6×6×6 mm: top mobile 12 mm, **foro pannello 18 mm**, corona 22 mm. Montaggio: tattile nel "well", plunger sopra, corona a incastro, goccia di superglue dal basso. Attenzione: le spalle del plunger devono restare sotto il bordo del well a riposo, altrimenti il tattile resta in tensione e non scatta in modo affidabile. Eventualmente carteggiare i fori della corona. |
| Joystick | Clone Sanwa JLF "8YT", 5 pin |
| Monitor | **Huion Kamvas GT-191 V2** — 19,5", 1920×1080 IPS, 475 × 298 × 35 mm senza stand, ~3,3 kg con stand. Ha stand proprio regolabile 20°–80° e attacco **VESA** sul retro. |
| Elettronica interna | Raspberry Pi Zero 2W + breadboard (full-size 165 × 55 × ~10 mm) |
| Macchina | Laser con area di lavoro 400 × 400 mm |
| Materiale | Compensato/MDF, **assunto spessore 3 mm** (mai confermato esplicitamente dall'utente — da verificare) |

---

## Quote dei fori (decise)

### Pulsanti arcade 24 mm
- Foro **Ø 24,0 mm** esatto
- Interasse tra centri: minimo 30 mm, **consigliato 32–33 mm** (scelto 33)
- Snap-in: pannello 2–5 mm; con ghiera a vite anche più spesso

### Pulsanti stampati in 3D (tattili)
- Foro **Ø 18,0 mm**
- Corona Ø 22 appoggia sopra: interasse minimo 26 mm, consigliato 28–30
- Verificare che il "well" del design 3D sia parametrizzato per lo spessore del pannello usato

### Joystick clone JLF
- Foro asta: **Ø 24,0 mm** (la rondella parapolvere Ø ~40 mm copre tutto, c'è margine)
- 4 fori fissaggio: **Ø 5,0 mm** per viti M4 (0,5 mm di tolleranza)
- Interasse nominale piastra JLF: **85 × 40 mm**, MA i cloni variano di 1–2 mm → **misurare la piastra reale col calibro** prima di disegnare, oppure fare asole 5 × 7 mm
- Piastra montata SOTTO il pannello. Con 3–4 mm di spessore l'altezza leva è corretta; sopra 6 mm serve ribassare la zona piastra

### Kerf del laser
- I fori escono 0,1–0,3 mm più larghi del disegnato (gioco a favore)
- Disegnare quote nominali (18,0 / 24,0 / 5,0) e tagliare una **striscia di prova** con un foro per diametro prima del pezzo definitivo
- Incastri a pettine: asole disegnate esattamente pari allo spessore nominale del materiale (il kerf dà l'interferenza giusta per il press-fit)

---

## Layout pannello comandi

- Centro leva → prima colonna pulsanti: minimo 60 mm, **usato 65 mm**
- 6 pulsanti Ø24 in 2 file × 3 colonne, interasse 33 mm in entrambe le direzioni
- Leva e croce centrate a ~85 mm dal bordo frontale (in linea con la zona tra le due file)
- Fila bassa pulsanti a ~70 mm dal bordo frontale (appoggio palmo)

### Croce PlayStation con i 4 pulsanti stampati (△ ✕ □ ○)
Layout: △ sopra, ○ a destra, ✕ sotto, □ a sinistra.
- 4 fori Ø 18,0 con centri a **21 mm dal centro della croce** (uno per direzione)
- Pulsanti opposti: 42 mm tra i centri
- Pulsanti adiacenti: ~29,7 mm tra i centri → 7,7 mm d'aria tra le corone Ø22
- Compattabile fino a 20 mm dal centro (opposti 40, adiacenti 28,3); sotto no
- Distanza dal gruppo dei 6 pulsanti: 50–60 mm dal bordo del gruppo (usato: ultima colonna → centro croce = 60 mm)

---

## Dimensioni console (decise)

**Pianta: 350 × 200 mm. Top inclinato di 10°. Fronte 70 mm, retro 105 mm (esterni).**

### Calcolo larghezza 350 (da sinistra)
bordo → centro leva 85 → prima colonna +65 → tre colonne +66 (2×33) → centro croce +60 → bordo destro +70. Totale 346 ≈ 350.

### Inclinazione top: 10° (range consigliato 8–12°, max 15°)
- Dislivello fronte-retro: 200 × tan(10°) ≈ 35 mm
- Top: NON 200 mm ma **203 mm** di profondità (200 / cos 10°)
- Verifica leva: a 85 mm dal fronte l'altezza interna è ~79 mm → corpo leva (~35 mm) ci sta
- Pulsanti e leva montati perpendicolari al top inclinato (avviene da sé)

### Altezza — motivazioni
- Interno minimo 80 mm: leva ~35 mm sotto il pannello + breadboard con dupont verticali ~35–40 mm dal fondo
- Ergonomia: fronte 70 mm su tavolo da 75 cm → palmo a ~82 cm, polso neutro (i fight stick commerciali stanno tra 55 e 80 mm)
- Riducibile a fronte 60 / retro 95 spostando l'elettronica nella metà posteriore; sotto 60 i faston dei microswitch della fila bassa danno fastidio. Oltre ~120 mm di fronte: polso piegato, scomodo

### Distinta pannelli (compensato 3 mm)
| Pezzo | Dimensioni | Note |
|---|---|---|
| Top (pannello comandi) | 350 × 203 | tutti i fori di comandi |
| Fondo | 350 × 200 | fori Pi + griglia aerazione |
| Fronte | 350 × 70 | pieno |
| Retro | 350 × 105 | aerazione + passacavi |
| Fianchi ×2 | trapezio: base 200, lato frontale 70, lato posteriore 105, bordo superiore inclinato 203 | |

- Incastri a pettine (finger joint) su tutti i bordi
- I denti sul bordo inclinato dei fianchi vanno disegnati **perpendicolari al bordo stesso** (inclinati di 10° rispetto alla base)
- ⚠️ Boxes.py / MakerCase gestiscono male i box con top inclinato: generare la scatola dritta e modificare i fianchi a mano nel CAD/Inkscape
- Tutti i pezzi entrano nel piano 400 × 400; il più grande è 350 × 203, possibili 2 pezzi per passata

### Alternative considerate e scartate/opzionali
1. **Console larga 475 mm** (a filo col monitor, effetto cabinato): non entra nel piano 400×400 in pezzo unico. Fattibile dividendo top e fondo in 2 pezzi con giunzione a coda di rondine 10–12 mm incollata, cucitura nella zona morta tra i 6 pulsanti e la croce. **Scelta finale: 350 × 200 monolitica** (meno incollaggi, meno punti deboli).
2. Larghezza max in pezzo unico: ~390 mm (tenere 5 mm di sicurezza dai bordi del piano, i laser perdono precisione a fine corsa).

---

## Supporto monitor GT-191 V2

Il peso (~3,3 kg) ha fatto scartare la prima idea (mensola frontale con scanalatura in compensato 3 mm: flette e ribalta).

**Opzione A (più semplice):** il GT-191 V2 ha già uno stand regolabile 20°–80° → monitor indipendente dietro la console. Zero peso sulla console, zero ribaltamento.

**Opzione B (integrata, discussa in dettaglio):** sfruttare il **VESA sul retro**:
- Pannello verticale ~200 × 200 mm con 4 fori Ø 5 mm su interasse VESA (misurare col calibro: sarà 75×75 o 100×100, viti M4)
- Fissato a 2 gambe laterali a "L" che scendono a terra
- Base gambe profonda **≥ 200 mm**; le gambe devono sporgere **oltre il retro del case di almeno 100 mm** (il rischio è il ribaltamento all'indietro). Sviluppo gambe: 200 (case) + 100 (prolunga posteriore) ≈ 300 mm → entra nel piano laser
- Montanti verticali: doppio strato incollato (2 × 3 mm = 6 mm) o nervature perpendicolari a incastro — 3,3 kg a sbalzo su 3 mm singolo oscillano
- Tilt indietro del pannello VESA: 10–15° max (più indietro = baricentro più arretrato = più stabile)
- Altezza: centro schermo a ~35–45 cm sopra il tavolo, bordo basso schermo appena sopra il retro console (105 mm) → fori VESA a circa **25–30 cm dal tavolo**

---

## Interno: Pi Zero 2W + breadboard

- Altezza interna minima 80 mm (vedi sopra)
- **Pi Zero 2W**: 4 fori sul fondo Ø 3,0 mm, interasse **58 × 23 mm** (pattern standard), distanziali M2.5
- **Breadboard** full-size 165 × 55: piazzata di traverso sul fondo, fuori dall'ingombro verticale dei pulsanti (i 24 mm scendono ~33 mm col microswitch) e della leva; fissaggio col biadesivo proprio o cornicetta di ritaglio incollata
- **Passacavi sul retro**: asola **25 × 12 mm** (passano micro-USB alimentazione e mini-HDMI coi connettori montati), oppure 2 fori Ø 10 mm facendo passare il cavo dal lato connettore piccolo

---

## Ventilazione

Pi Zero 2W dissipa 1–2 W → basta convezione naturale (ingresso basso, uscita alta):
- **Uscita — retro, in alto**: 2 file sfalsate di fori Ø 6 mm, interasse 10 mm, lunghe ~100 mm, centrate sopra la zona del Pi, fila più alta a ~12 mm dal bordo superiore (per non indebolire i denti)
- **Ingresso — fondo, sotto il Pi**: griglia ~4 file × 8 fori Ø 5–6 mm, interasse 10, in corrispondenza di Pi e breadboard
- **Piedini in gomma ≥ 8–10 mm obbligatori** (altrimenti i fori del fondo non respirano; bonus antiscivolo)
- Alternativa equivalente: fila di fori sui fianchi a 15 mm dal fondo
- NON forare top (polvere, mani) né fronte (estetica, coperto dal palmo)
- Tenere ≥ 10 mm tra fori e denti degli incastri (il 3 mm si crepa)
- I fori del retro possono essere un pattern decorativo (esagoni, scritta stencil) a parità di area aperta
- Regola: area uscita ≥ area ingresso; ~15–20 cm² per lato bastano

---

## Problemi / attenzioni emerse

1. Piastre dei joystick clone: interasse fori NON affidabile sui datasheet → misurare sempre la piastra reale (o asole 5×7)
2. Kerf: fare sempre la striscia di test coi tre diametri prima del taglio definitivo
3. Compensato 3 mm flette con carichi a sbalzo → laminare/nervare i montanti VESA
4. Boxes.py/MakerCase non gestiscono bene i denti su bordi inclinati → editing manuale dei fianchi
5. Design pulsanti 3D: tensione del plunger se il well non è dimensionato per lo spessore giusto; carteggiare i fori corona se i pulsanti si incastrano
6. Laser: perdita di precisione a fine corsa → 5 mm di margine dai bordi del piano 400×400

## Punti aperti (da chiudere nell'altra chat)

- Confermare spessore/materiale del compensato (assunto 3 mm in tutti i calcoli)
- Misurare col calibro: interasse piastra joystick, interasse VESA del GT-191 V2 (75 o 100)
- Generare i file di taglio (SVG/DXF) con incastri a pettine: distinta pezzi sopra, denti da definire in base allo spessore confermato
- Scelta definitiva Opzione A (stand proprio) vs Opzione B (VESA integrato)
