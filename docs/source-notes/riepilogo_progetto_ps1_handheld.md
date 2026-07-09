# Riepilogo progetto: PS1 Handheld con Raspberry Pi Zero 2W

**Data conversazione:** 09 Luglio 2026

---

## Obiettivo del progetto

Costruire una console portatile (handheld, tipo Game Boy/PSP) basata su Raspberry Pi Zero 2W, dedicata all'emulazione di PlayStation 1 (e sistemi retro più leggeri come NES/SNES/GB/GBA/Genesis), alimentata via cavo (USB da PC o alimentatore da muro, NON a batteria), con case e componenti custom realizzati con stampante 3D e laser engraver.

L'utente ha accesso a: stampante 3D, laser engraver, utensili vari, saldatore a stagno.

---

## Decisioni prese durante la conversazione

1. **Forma della console:** Portatile (handheld tipo Game Boy/PSP) — scelta tra le opzioni: portatile / cabinet arcade / console fissa / non deciso.
2. **Display scelto:** TFT 2.0" ST7789V SPI, risoluzione 240x320 — scelto tra le opzioni: 2.0" ST7789V / 2.25" ST7789 / 1.8" ST7735S / OLED 0.96".
3. **Alimentazione:** Decisa alimentazione via cavo (USB da PC o alimentatore 5V/2A da muro), NON a batteria. Di conseguenza sono stati **esclusi dal progetto**: porta batteria 2x18650, modulo TP4056, boost converter 3.7V→5V (questi componenti restano disponibili per un'eventuale versione futura a batteria, senza modificare il resto del circuito).
4. **Target di emulazione:** PS1 come sistema principale, più NES/SNES/GB/GBC/GBA/Genesis/PC Engine. **Nintendo DS escluso** (vedi sezione "Problemi e alternative valutate").
5. **Sistema operativo:** Batocera (scelto rispetto a RetroPie / Raspberry Pi OS Lite + installazione manuale).

---

## Problemi discussi e alternative valutate

### Emulazione Nintendo DS — SCARTATA
- **Motivo CPU:** Il DS richiede emulazione di due CPU in parallelo (ARM9 67MHz + ARM7 33MHz) più un chip 3D dedicato. Il Pi Zero 2W (quad-core Cortex-A53 @1GHz) non regge, frame rate atteso sotto i 20fps anche su giochi 2D semplici.
- **Motivo schermo:** Il DS nativo richiede due schermi impilati (256x192 ciascuno, totale 256x384). Il progetto ha un solo schermo (ST7789V 240x320), quindi servirebbe ridurre drasticamente la risoluzione o mostrare un solo schermo alla volta (scomodo).
- **Alternativa proposta:** Se in futuro si vuole il DS, servirebbe passare a un Raspberry Pi 4 o 5 (progetto diverso, più corrente, più spazio, case diverso).

### Emulazione PS1 — CONFERMATA, più leggera del DS
- Motivo: CPU singola MIPS R3000 @33MHz (contro le due CPU del DS), core `pcsx_rearmed` con dynarec ottimizzato per ARM, nessun problema di doppio schermo.
- Limite atteso: cali di frame sui titoli 3D più pesanti (Final Fantasy VII/VIII, Gran Turismo, Metal Gear Solid); la maggior parte della libreria 2D/3D leggera gira a piena velocità o quasi.

### Alimentazione da USB del PC
- Nota: molte porte USB dei PC danno solo 500mA-900mA, potenzialmente insufficiente con display + amplificatore audio attivi (il Pi Zero 2W con periferiche vuole ~5V/1.2-2A). Se compare l'icona di sotto-tensione o si notano instabilità, passare a un alimentatore da muro 5V/2A-2.5A.
- L'utente ha già un adattatore OTG USB Type-C ↔ Micro USB disponibile tra i componenti ordinati.

---

## Componenti utilizzati (dalla lista ordini dell'utente, file CSV caricato)

| Categoria | Componente | Note |
|---|---|---|
| Cervello | Raspberry Pi Zero 2 W (con pin header) | quad-core Cortex-A53 @1GHz |
| Display | TFT 2.0" ST7789V SPI 240x320 | schermo principale scelto |
| Audio | MAX98357A I2S amp | ne ha 2, ne serve 1 |
| Audio | Speaker 40mm 4Ω 3W | ne ha 2, ne serve 1 (mono) |
| Input | Micro switch tattili 6x6mm | ne ha 20, ne servono 12 per i pulsanti PS1 |
| Alimentazione | Cavo micro USB + alimentatore 5V/2A | dalla porta PWR dedicata del Pi |
| Prototipazione | Breadboard 830 punti, jumper, perfboard, pin header | per test su breadboard prima della saldatura definitiva |
| Utensili (dell'utente, non ordinati) | Saldatore a stagno, laser engraver, stampante 3D | per assemblaggio e case custom |

**Componenti NON usati in questo progetto** (esclusi per la scelta "alimentazione via cavo"): porta batteria 2x18650, modulo di ricarica TP4056, boost converter 3.7V→5V.

**Componenti disponibili ma non ancora assegnati a questo progetto:** secondo MAX98357A, secondo speaker 40mm, TFT 2.25" ST7789, TFT 1.8" ST7735S, OLED 0.96", joystick arcade clone Sanwa, pulsanti arcade 24mm, PS4 thumbstick (ordini precedenti, non pertinenti a questa build handheld).

---

## Schema di collegamento (wiring)

### Display ST7789V → Pi Zero 2W (bus SPI0)
```
Display Pin    →   Pi Zero 2W (BCM / pin fisico)
VCC            →   3.3V           (pin 1)
GND            →   GND            (pin 6)
SCL/SCK        →   GPIO11 SCLK    (pin 23)
SDA/MOSI       →   GPIO10 MOSI    (pin 19)
RES/RST        →   GPIO25         (pin 22)
DC             →   GPIO24         (pin 18)
CS             →   GPIO8  CE0     (pin 24)
BLK (retro.)   →   3.3V           (pin 17) — sempre acceso
```

### Audio MAX98357A → Pi Zero 2W (bus I2S)
```
Amp Pin        →   Pi Zero 2W (BCM / pin fisico)
VIN            →   5V             (pin 2 o 4)
GND            →   GND            (pin 9)
BCLK           →   GPIO18         (pin 12)
LRC            →   GPIO19         (pin 35)
DIN            →   GPIO21         (pin 40)
SD (shutdown)  →   3.3V (sempre attivo) o lasciare flottante
```
Lo speaker 40mm si collega direttamente ai terminali +/- dell'uscita del MAX98357A.

### Pulsanti PS1 → GPIO liberi (mappa finale confermata)

**D-Pad**
- Su → GPIO4
- Giù → GPIO17
- Sinistra → GPIO27
- Destra → GPIO22

**Tasti azione**
- Triangolo (△) → GPIO5
- Cerchio (○) → GPIO6
- Croce (✕) → GPIO13
- Quadrato (□) → GPIO16

**Dorsali e Start/Select**
- L1 → GPIO12
- R1 → GPIO20
- Start → GPIO26
- Select → GPIO23

Ogni pulsante: un piedino a GND, l'altro al GPIO indicato (pull-up interne via software, nessuna resistenza necessaria).

**GPIO liberi rimasti:** GPIO2, 3, 7, 14, 15 (disponibili per L2/R2 o tasto power in futuro).

**Nota importante:** GPIO 18/19/21 sono occupati dall'I2S audio, GPIO 8/10/11/24/25 dallo SPI display — la mappa pulsanti è stata costruita apposta per evitarli, non vanno toccati.

---

## Roadmap software / comandi e configurazioni

### Fase 1 — Installazione OS
1. Scaricare Raspberry Pi Imager (raspberrypi.com/software) o balenaEtcher.
2. Scaricare l'immagine **Batocera per Raspberry Pi Zero 2W** da batocera.org (variante rpi3, compatibile per via dello stesso SoC).
3. Flashare l'immagine `.img.gz` su microSD (16GB+, classe A1/A2).
4. Prima del boot, modificare `batocera-boot.conf` sulla partizione BOOT:
```
WIFI_ENABLED=1
WIFI_SSID=nome_tua_rete
WIFI_KEY=password_tua_rete
```

### Fase 2 — Primo boot e accesso SSH
- Trovare IP del Pi (router o `ping batocera.local`)
- `ssh root@batocera.local` (password default `linux`, da cambiare subito)

### Fase 3 — Abilitare il display SPI
In `/boot/boot.txt`:
```
dtoverlay=st7789v,rotate=90,fps=30,speed=40000000
```
Parametri da tarare a tentativi: `rotate=` (0/90/180/270), eventuali `invx,invy` se colori/orientamento errati.

### Fase 4 — Abilitare l'audio I2S
In `/boot/boot.txt`:
```
dtoverlay=max98357a
```
Test: `speaker-test -t wav -c 2`
Volume: `amixer set Master 80%`

### Fase 5 — Configurare i pulsanti GPIO
Approccio con overlay `gpio-key`, uno per pulsante, esempio per Start (GPIO26):
```
dtoverlay=gpio-key,gpio=26,label="start",keycode=28
```
Ripetere per tutti i 12 pulsanti con keycode appropriati, poi in Batocera: Menu → Controllers → Configure Input, premendo ogni pulsante fisico per l'associazione automatica.

### Fase 6 — Emulazione PS1
- **BIOS obbligatorio**: PS1 richiede i file BIOS originali (es. `scph5501.bin`), da estrarre da una console PS1 fisica posseduta dall'utente. Vanno copiati in `/userdata/bios/`.
- Core: `pcsx_rearmed` (default per PS1 su Batocera).
- Opzioni core consigliate: `Renderer: hardware` (usa il chip 3D via OpenGL ES), `Frameskip` disattivato inizialmente.

### Fase 7 — Test con ROM
- Le ROM devono provenire da dump personali di giochi posseduti fisicamente.
- Copia via rete: condivisione SMB automatica di Batocera, es. `\\batocera\share\roms\psx`.
- Partire da un titolo 2D leggero per validare il flusso completo (video/audio/input) prima di titoli 3D pesanti.

---

## Stampa 3D e laser — cosa produrre

**Stampa 3D:**
- Guscio anteriore: finestra per schermo 2.0" (ritaglio ~31x41mm area attiva), sedi per i 12 pulsanti, foro per speaker.
- Guscio posteriore: vano per Pi Zero 2W (65x30mm), vano per perfboard con MAX98357A, foro USB per alimentazione, feritoie di ventilazione.
- Tasti fisici: cappucci per i micro switch 6x6mm (D-pad a croce, 4 tasti azione rotondi, 2 dorsali, 2 piccoli Start/Select).
- Griglia speaker (alternativa: farla al laser).

**Laser:**
- Finestra protettiva trasparente (acrilico/PETG sottile) da incollare sopra il TFT.
- Faceplate/pannello frontale con incisione logo/texture.
- Eventuale grata speaker con pattern a fori.

---

## Fonti per modelli 3D prefabbricati (da modificare)

Progetti individuati come base di partenza, tutti sotto licenza permissiva (verificare singolarmente):

- **PiGRRL Zero (Adafruit)** — progetto più vicino al caso d'uso: Pi Zero + display SPI piccolo + 14 pulsanti stampati, formato landscape tipo Game Boy. File: `dpad.stl`, `buttons.stl`, `shoulder-button.stl`, `case-top.stl`, `case-bot.stl`. Licenza CC BY-SA. Disponibile su Thingiverse, Cults3D, Pinshape. Guida di stampa dettagliata su learn.adafruit.com/pigrrl-zero (include tabella materiali consigliati, es. TPE flessibile per i pulsanti per un miglior feedback tattile).
- **Pirakeet / Pirakeet V2** (Thingiverse) — pensato apposta per Pi Zero, dimensioni compatte (80x104mm, adatto a stampanti piccole).
- **Pocket PiGRRL (Adafruit)** — guida di stampa dettagliata su materiali/impostazioni slicer, utile come riferimento tecnico.

**Siti generali da usare per cercare/scaricare:** printables.com, thingiverse.com, cults3d.com.

**Nota workflow:** conviene cercare, oltre allo STL, il file sorgente CAD (Fusion 360 / STEP), spesso pubblicato da Adafruit su GitHub, per poter modificare più facilmente rispetto a una mesh STL pura. Le modifiche principali da fare: ridimensionare la finestra schermo per il TFT 2.0" (31x41mm attivi), riposizionare i fori pulsanti secondo la mappa GPIO definita sopra, adattare lo spessore pareti alla propria stampante.

---

## Stato attuale / prossimi passi non ancora completati

- Non è ancora stato scritto codice (script) né creata una repository GitHub per il progetto.
- Non sono ancora state definite le misure precise di ritaglio (finestra schermo, spaziatura pulsanti) per l'importazione in Fusion360 — proposto ma non ancora eseguito.
- Non è ancora stato scritto il file `boot.txt` completo con tutte le righe overlay pronte da copiare.
