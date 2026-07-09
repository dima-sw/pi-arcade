# Progetto: Console PS1 portatile su Raspberry Pi Zero 2 W + Batocera

> **Documento di riepilogo completo** — generato il **4 luglio 2026**
> Contiene tutto il percorso di questa conversazione: obiettivo, hardware, problemi
> incontrati e risolti, comandi usati, configurazioni, e il punto aperto (L2/R2).
> Scopo: passare il contesto a un'altra chat per generare lo script Python del gamepad
> e la pagina/README GitHub del progetto.

---

## 1. Obiettivo del progetto

Costruire da zero una **console/handheld PlayStation 1** basata su:
- **Raspberry Pi Zero 2 W** come cuore di calcolo
- **Batocera** come sistema operativo di emulazione
- **Schermo TFT SPI** (in valutazione) come display
- **14 pulsanti fisici** cablati su GPIO per replicare un controller PS1 completo
  (D-pad, croce/cerchio/quadrato/triangolo, Start, Select, L1, L2, R1, R2)

Requisito esplicito: deve avere **tutti i 14 tasti**, **L2 e R2 inclusi**, perché è
una console dedicata alla PS1 e quei tasti servono nei giochi.

---

## 2. Hardware coinvolto

### Computer
- **Raspberry Pi Zero 2 W** (chip Broadcom BCM2837, quad-core, stesso SoC del Pi 3)
  - Header 40 pin **saldato** (confermato funzionante durante i test)
  - MAC WiFi con prefisso FN-LINK (modulo wireless)
  - Alimentazione via micro-USB porta **PWR**
  - Uscita video **mini-HDMI** (NON micro-HDMI, NON USB-C)
- **microSD** con Batocera flashato

### Display disponibili (3 TFT SPI, tutti in possesso)
1. **Rosso** — `2.4" TFT SPI 240x320 V1.3` — chip probabile **ILI9341** — ha touch (XPT2046) + slot microSD
   - Pin lato SPI: `T_IRQ, T_DO, T_DIN, T_CS, T_CLK` (touch), `SDO(MISO), LED, SCK, SDI(MOSI), DC, RESET, CS, GND, VCC` (display)
2. **Verde** — `2.0" TFT SPI` — sigla `GMT020-02-7P VER 1.3` — chip probabile **ST7789V**
   - Pin: `CS, DC, RST, SDA, SCL, VCC, GND`
3. **Blu** — `1.8" TFT 128xRGBx160 VER 1.0` — chip probabile **ST7735**
   - Pin: `BL, CS, DC, RES, SDA, SCK, VCC, GND`

> Nota: display SPI su Batocera NON sono supportati ufficialmente. Richiedono
> framebuffer-copy (fbcp / fbcp-ili9341) installato a mano, sono lenti via SPI, e
> possono confliggere col driver KMS attuale (`vc4-kms-v3d`). **La parte schermo è
> rimandata**: prima si completano i pulsanti. Lo schermo definitivo potrebbe anche
> essere un mini-HDMI o un DSI per prestazioni migliori.

### Controlli
- **14 pulsanti tattili (tact switch)** a 4 gambe, 6x6mm, con cappuccio/stelo
  - Importante: le 4 gambe sono in realtà **2 contatti** (le gambe sullo stesso lato
    sono già in corto tra loro). Vanno usate **2 gambe diagonalmente opposte**.
- Testati su **breadboard** (nessuna saldatura sui pulsanti in fase di test)
- Disponibili anche pulsanti extra di scorta

### Altro hardware citato (per il futuro, non ancora integrato)
- Speaker/altoparlante (visto in foto)
- Amplificatore audio I2S MAX98357A (dal contesto progetto)

### Ambiente PC di lavoro
- Portatile **ASUS Vivobook**, Windows, utente `dimit`
- Rete: modem **TIM** (Telecom Italia) + extender **Linksys RE500X**
  - Il portatile e il Pi sono connessi all'**extender**, non al router principale
  - SSID 2.4 GHz dell'extender: `TIM-45529254_EXT_2GHz`

---

## 3. Setup software di Batocera — cronologia e problemi risolti

### 3.1 Scelta dell'immagine e flashing
- **Immagine corretta**: `Raspberry Pi Zero 2` dal sito batocera.org/download
  (nome interno `rpizero2`). **NON** "Raspberry Pi 0 W/WH" (che è il Pi Zero gen 1).
- Nota di chiarimento: il Pi Zero 2 W usa lo stesso SoC del Pi 3 (BCM2837), ma
  **si scarica comunque l'immagine dedicata "Zero 2"**, non quella del Pi 3.
- File immagine: `.img.gz`
- Flash con **Raspberry Pi Imager**:
  - In "Choose Device" si può selezionare Pi Zero 2 W (ininfluente con immagine custom)
  - In "Choose OS" → scorrere in fondo → **"Use custom"** → selezionare il `.img.gz`
  - **NON applicare** le "OS customization settings" (sono per Raspberry Pi OS, danno
    problemi con Batocera)
  - Imager ha anche opzione **"Erase"** per azzerare una SD

### 3.2 Problema: microSD "non si apre" / non leggibile su Windows
- **Causa**: dopo il flash, la SD ha partizioni **Linux (ext4)** che Windows non legge.
  È **normale** e indica che il flash è riuscito.
- Windows può mostrare popup "Formattare il disco?" → **premere ANNULLA**, mai formattare.
- La partizione **BATOCERA** (piccola, FAT, leggibile) va vista da Windows; la partizione
  **SHARE / userdata** (ext4) NO.

### 3.3 Problema: lettore USB-microSD guasto (Codice 43)
- Sintomo: in Gestione Dispositivi la SD compariva con **triangolo giallo**, errore
  **"Code 43 — A request for the USB device descriptor failed"**, con QUALSIASI microSD.
- **Diagnosi**: l'adattatore USB era difettoso (non le SD).
- **Soluzione**: usato lo **slot SD del portatile** (con adattatore SD grande) invece
  dell'USB. Flash completato con successo da lì.

### 3.4 Problema: partizione BATOCERA non appare in "Questo PC"
- La partizione era visibile in **Gestione Disco** (`Win+X` → Gestione disco) come
  `BATOCERA 6 GB`, ma senza lettera di unità → non appariva tra i dischi apribili.
- **Soluzione**: Gestione Disco → clic destro sulla partizione BATOCERA →
  **"Cambia lettera e percorso di unità"** → **Aggiungi** → assegnare una lettera (es. E:).

### 3.5 Configurazione WiFi via file (setup headless iniziale)
Poiché inizialmente non c'era HDMI, il WiFi è stato pre-configurato scrivendo nel file
**`batocera-boot.conf`** (sulla partizione BATOCERA, leggibile da Windows) queste righe:

```
wifi.enable=1
wifi.ssid=TIM-45529254_EXT_2GHz
wifi.key=<password_del_wifi>
```

- Ogni riga separata, senza virgolette, senza spazi attorno a `=`.
- Il Pi Zero 2 W vede **solo WiFi 2.4 GHz** (non 5 GHz).
- Attenzione a non salvare il file come `.conf.txt` (attivare "Estensioni nomi file"
  in Esplora File per verificare).

Recupero credenziali WiFi da Windows (`cmd`):
```
netsh wlan show interfaces
netsh wlan show profiles
netsh wlan show profile name="NOME_RETE" key=clear
```
(la password è alla voce "Contenuto chiave" / "Key Content").

### 3.6 Grande depistaggio: l'IP sbagliato (telecamera vs Pi)
- Dopo il boot headless, sembrava che il Pi fosse a `192.168.1.38` (rispondeva a `ping`,
  TTL=64, MAC prefix `A4:E8:8D` = FN-LINK).
- **In realtà** `192.168.1.38` era **un altro dispositivo** (telecamera **TP-Link Tapo
  C200**, anch'essa con modulo FN-LINK). Confermato perché rispondeva anche con il Pi
  **completamente spento**.
- Conseguenza: tutti i tentativi `ssh root@192.168.1.38` e `\\192.168.1.38` fallivano
  ("Connection refused") perché puntavano alla telecamera, non al Pi.
- **Lezione**: verificare il dispositivo giusto tramite MAC E tramite spegnimento fisico,
  non solo tramite ping/hostname. Il nome `batocera` via `ping` si risolveva erroneamente
  in `127.0.0.1` (loopback), altro depistaggio.
- Strumenti usati per la diagnosi: `ping`, `arp -a`, lista client dell'extender.

### 3.7 Svolta: l'adattatore mini-HDMI
- Il vero sblocco è stato procurarsi un **adattatore mini-HDMI → HDMI**.
- **Errori da evitare al momento dell'acquisto**:
  - NON "Type-C to HDMI" (è USB-C, il Pi Zero non ha USB-C)
  - NON HDMI normale (troppo grande per la porta mini-HDMI)
  - La Nintendo Switch usa HDMI normale → NON fornisce il mini-HDMI
  - Serve esattamente **mini-HDMI (maschio) → HDMI (femmina/cavo)**
- Con lo schermo collegato, il Pi si è avviato correttamente fino a EmulationStation:
  **il boot funzionava da sempre**, mancava solo la visibilità.

### 3.8 Primo avvio riuscito — dettagli osservati
- All'avvio Batocera mostra di default solo i sistemi con almeno un gioco. Compariva
  **Commodore 64** con "games: 1" → è un **gioco demo homebrew di esempio** incluso in
  Batocera, NON un errore. Serve solo a mostrare che l'interfaccia funziona.
- Info di sistema (da SSH, `Model`): 
  - `Model: Raspberry_Pi_Zero_2_W_Rev_1_0`
  - `System: Linux 6.12.62-v8`, `Architecture: aarch64`, `Board: bcm2837`
  - `CPU Cores: 4`, `CPU Max Frequency: 1000 MHz`
  - `Display Server: wayland`, `Compositor: labwc`, `Output: HDMI-A-1`, `1920x1080@60`
  - `Data Partition Format: ext4`, spazio disponibile ~103G
  - **`OS version: 43.1 2026/05/30`** (Batocera 43.1)

---

## 4. Caricamento BIOS e giochi PS1

### 4.1 Accesso alla condivisione di rete (una volta connesso il WiFi)
- Da **Esplora File** di Windows (NON dal browser!), barra indirizzi:
  ```
  \\<IP_DEL_PI>
  ```
  es. `\\192.168.1.45`
- Se chiede credenziali: utente `root`, password `linux`.
- Compaiono le cartelle condivise, tra cui **`share`**.

### 4.2 BIOS PlayStation
- I BIOS vanno **direttamente** in `share/bios/` (radice), **NON** in una sottocartella.
  ```
  share/bios/scph5501.bin   (US)
  share/bios/scph5502.bin   (EU)
  share/bios/scph1001.bin
  ```
- Nomi **esatti**, minuscoli, senza estensione doppia.
- Verifica riconoscimento: sul Pi → **Menu → System Settings → BIOS Check** (verde = OK).
- Nota legale: i BIOS PS1 sono proprietari Sony; vanno estratti da console posseduta.

### 4.3 Giochi PS1
- Vanno in `share/roms/psx/` (cartella si chiama **`psx`**, non "ps1").
- Formati: **`.chd`** (consigliato, compresso, gestisce multi-disco), oppure `.cue`+`.bin`
  (entrambi i file), oppure `.pbp`. Multi-disco: `.chd` o `.m3u`.
- Consiglio conversione in `.chd` con `chdman` (o tool grafici tipo NamDHC) per risparmiare
  spazio sulla SD.

### 4.4 Aggiornare la lista
- Sul Pi → **Menu → Game Settings → Update Gamelists** (o riavvio EmulationStation).
- Compare il sistema **Sony PlayStation** accanto al Commodore 64.

### 4.5 Emulatore
- Core consigliato per Pi Zero 2 W: **PCSX ReARMed** (leggero, ottimizzato ARM).
  Evitare Beetle PSX HW (troppo pesante).
- **Stato attuale: un gioco PS1 si avvia e funziona correttamente.** ✅

---

## 5. Pulsanti su GPIO — parte completata (12/14 tasti)

### 5.1 Metodo usato: driver nativo Batocera `mk_arcade_joystick_rpi`
Attivato via `batocera.conf` (comandi eseguiti da SSH):
```
batocera-settings-set controllers.gpio.enabled 1
batocera-settings-set controllers.gpio.args map=1
reboot
```
Verifica impostazioni:
```
batocera-settings-get controllers.gpio.enabled     # -> 1
batocera-settings-get controllers.gpio.args        # -> map=1
lsmod | grep mk_arcade                             # -> mk_arcade_joystick_rpi caricato
ls /dev/input/                                      # -> deve esserci js0
```

> **NOTA IMPORTANTE sulla compatibilità**: la doc ufficiale Batocera dice che i
> controller GPIO sono supportati su **Pi 2/3/4**; lo Zero 2 W **non è elencato**.
> In pratica **FUNZIONA** (stesso SoC del Pi 3) — confermato sul campo in questa sessione.

### 5.2 Cablaggio GPIO — SCHEMA CHE FUNZIONA (mk_arcade map=1)
Ogni pulsante: una gamba → pin GPIO indicato; l'altra gamba → **GND comune**.
Nessuna resistenza esterna (pull-up interne del Pi attivate dal driver).

| Pulsante             | GPIO (BCM) | PIN FISICO |
|----------------------|:----------:|:----------:|
| D-pad SU             | GPIO 4     | pin 7      |
| D-pad GIÙ            | GPIO 17    | pin 11     |
| D-pad SX             | GPIO 27    | pin 13     |
| D-pad DX             | GPIO 22    | pin 15     |
| B (X / azione sud)   | GPIO 24    | pin 18     |
| A (Cerchio / est)    | GPIO 25    | pin 22     |
| Y (Triangolo / nord) | GPIO 18    | pin 12     |
| X (Quadrato / ovest) | GPIO 23    | pin 16     |
| Select               | GPIO 9     | pin 21     |
| Start                | GPIO 10    | pin 19     |
| L1                   | GPIO 15    | pin 10     |
| R1                   | GPIO 14    | pin 8      |

**GND comune**: uno tra i pin fisici **6, 9, 14, 20, 25, 30, 34, 39**.
La seconda gamba di ogni pulsante va alla riga "−" della breadboard, collegata a quel GND.

Pulsanti visti dal driver (da `jstest /dev/input/js0`):
`GPIO Controller 1` — 2 axes (X, Y per il D-pad) + 9 buttons:
`BtnA, BtnB, BtnX, BtnY, BtnTL, BtnTR, BtnSelect, BtnStart, BtnMode`.

### 5.3 Problemi di cablaggio incontrati e risolti
1. **Confusione pin fisico vs GPIO (BCM)**: la tabella usa numeri **GPIO**, ma sulla
   scheda si contano i **pin fisici**. Il pin 1 ha il **quadratino** (gli altri tondi);
   la numerazione è a zig-zag (dispari su una fila 1,3,5...; pari sull'altra 2,4,6...).
2. **File sopra/sotto invertite**: l'utente contava le due file al contrario → tutti i
   pin risultavano sbagliati. Risolto invertendo l'orientamento.
3. **GND collegato al pin sbagliato**: la massa era finita sul **pin 21 (GPIO 9)** invece
   che su un vero GND. Sintomo diagnostico: gli eventi scattavano solo premendo
   "pin 21 + un altro tasto" insieme, mai i tasti singoli. Risolto spostando il filo di
   massa su un pin GND reale.

### 5.4 Comandi di diagnostica GPIO usati (utilissimi)
Monitor eventi in tempo reale su più GPIO (libgpiod v1, sintassi con `gpiochip0` attaccato):
```
gpiomon gpiochip0 4 17 27 22 25 24 23 18 10 9 15 14
```
- Premendo un pulsante ben cablato → compare `event: FALLING EDGE offset: <GPIO>`.
- Attenzione: all'avvio del comando stampa un RISING EDGE iniziale per ogni linea (stato
  di partenza), da ignorare.

Lettura statica di un singolo GPIO:
```
gpioget gpiochip0 4
```

Test del joystick a livello driver:
```
jstest /dev/input/js0
```

### 5.5 Mapping finale in Batocera
- **Controller & Bluetooth Settings → Configure a Controller** → premere fisicamente
  ogni tasto quando richiesto; tasti non presenti si saltano tenendo premuto un tasto.
- Assegnare il controller al Player 1.
- **Stato attuale: 12 tasti cablati, mappati e FUNZIONANTI in gioco.** ✅

---

## 6. PUNTO APERTO: aggiungere L2 e R2 (obiettivo 14 tasti)

### 6.1 Il problema
- Il driver `mk_arcade_joystick_rpi` (map=1) ha un set di tasti **fisso e chiuso** che
  **NON include L2/R2** (solo TL/TR = L1/R1). Nessuna modalità custom documentata/affidabile
  per aggiungerli su Batocera 43.
- **GPIOnext** (github.com/mholgatem/GPIOnext) supporterebbe pin/tasti arbitrari, **ma**
  il suo `install.sh` è pensato per **Raspbian/RetroPie**: Batocera ha filesystem di
  sistema **read-only/immutabile** e niente `apt`, quindi l'installazione standard
  **non funziona / non persiste**. Scartato.

### 6.2 Soluzione scelta (DA REALIZZARE): script Python "virtual gamepad"
Scrivere uno **script Python** che:
- legge i **14 pin GPIO** (via `gpiod` / libgpiod, con pull-up),
- crea un **gamepad virtuale** via **uinput** (es. libreria python `evdev` → `UInput`),
  con 14 tasti mappati come un pad PS1: D-pad (hat o 4 bottoni), Croce, Cerchio, Quadrato,
  Triangolo, L1, L2, R1, R2, Start, Select,
- gira in loop e aggiorna gli stati,
- viene lanciato **all'avvio** in modo persistente tramite **`/userdata/system/custom.sh`**
  (questo percorso su Batocera sopravvive ai riavvii), es. `python3 /userdata/system/pad.py &`.
- Va **disattivato** il driver mk_arcade per evitare conflitti:
  `batocera-settings-set controllers.gpio.enabled 0`.

È di fatto un "mini-GPIOnext" su misura, adatto al filesystem di Batocera.

### 6.3 Verifica ambiente RICHIESTA prima di scrivere lo script
Eseguire su SSH e riportare gli output (determinano la fattibilità/tecnica):
```
python3 -c "import evdev; print('evdev OK', evdev.__version__)"
python3 -c "import gpiod; print('gpiod OK')"
ls -l /dev/uinput
```
- Se `evdev`, `gpiod` presenti e `/dev/uinput` esiste → script fattibile così.
- Se manca qualcosa → serve tecnica alternativa (uinput via ioctl raw, o binding diversi).
- Nota: la CLI `gpiomon`/`gpioget` è presente (libgpiod), quindi libgpiod c'è; da
  verificare i **binding Python** `gpiod` e la libreria `evdev`.

### 6.4 Cablaggio previsto per i 2 tasti extra (proposta, da confermare nello script)
I 12 pin attuali restano; L2/R2 andranno su **2 GPIO liberi** a scelta. Pin GPIO liberi
comodi sul Pi Zero 2 W (evitando quelli già usati e i pin speciali I2C/SPI se serviranno
per lo schermo): es. **GPIO 5 (pin 29)**, **GPIO 6 (pin 31)**, **GPIO 12 (pin 32)**,
**GPIO 13 (pin 33)**, **GPIO 16 (pin 36)**, **GPIO 19 (pin 35)**, **GPIO 26 (pin 37)**.
> Da finalizzare in base ai pin che resteranno liberi una volta deciso lo schermo SPI
> (lo schermo userà SCLK/MOSI/MISO/CE + DC/RST/BL → GPIO 7,8,9,10,11 + alcuni GPIO liberi).
> **Coordinare l'assegnazione pin tra pulsanti e schermo** per non sovrapporli.

---

## 7. Riepilogo comandi chiave (cheat-sheet)

```bash
# --- SSH nel Pi ---
ssh root@<IP_DEL_PI>            # password: linux

# --- Attivare GPIO nativo (metodo attuale, 12 tasti) ---
batocera-settings-set controllers.gpio.enabled 1
batocera-settings-set controllers.gpio.args map=1
reboot

# --- Verifiche GPIO ---
batocera-settings-get controllers.gpio.enabled
batocera-settings-get controllers.gpio.args
lsmod | grep mk_arcade
ls /dev/input/                 # cerca js0
jstest /dev/input/js0

# --- Diagnostica pin (libgpiod v1) ---
gpiomon gpiochip0 4 17 27 22 25 24 23 18 10 9 15 14
gpioget gpiochip0 4

# --- Verifica ambiente per lo script custom (L2/R2) ---
python3 -c "import evdev; print('evdev OK', evdev.__version__)"
python3 -c "import gpiod; print('gpiod OK')"
ls -l /dev/uinput

# --- Disattivare mk_arcade prima di usare lo script custom ---
batocera-settings-set controllers.gpio.enabled 0

# --- Avvio persistente script (Batocera) ---
# inserire in /userdata/system/custom.sh:
#   python3 /userdata/system/pad.py &
```

Windows / rete:
```
\\<IP_DEL_PI>                  # in Esplora File (NON nel browser)
ping <IP>
arp -a                         # trovare dispositivi + MAC
netsh wlan show interfaces
netsh wlan show profile name="NOME_RETE" key=clear
```

---

## 8. Specifiche per la chat che genererà lo script + README GitHub

**Cosa serve produrre:**
1. **Script Python `pad.py`** (virtual gamepad via evdev/uinput + lettura GPIO via gpiod)
   per **14 tasti PS1** su Pi Zero 2 W / Batocera 43.1, con:
   - mappatura: D-pad (SU/GIÙ/SX/DX), Croce, Cerchio, Quadrato, Triangolo, L1, L2, R1, R2,
     Start, Select;
   - pull-up interne, debounce software;
   - avvio persistente via `/userdata/system/custom.sh`;
   - gestione pulita di uscita/segnali.
2. **README / pagina GitHub** del progetto "Console PS1 su Pi Zero 2 W + Batocera":
   descrizione, BOM (Bill of Materials), schema cablaggio (tabella GPIO), istruzioni di
   installazione Batocera, caricamento BIOS/ROM, configurazione pulsanti, note sullo schermo.

**Vincoli tecnici da rispettare:**
- Batocera **43.1** (aarch64, kernel 6.12), filesystem di sistema **read-only**: usare
  **`/userdata`** per file persistenti e `/userdata/system/custom.sh` per l'avvio.
- Il driver nativo `mk_arcade_joystick_rpi` va **disabilitato** quando si usa lo script.
- Confermare prima la disponibilità di `evdev`, `gpiod` (Python) e `/dev/uinput`
  (vedi §6.3); prevedere fallback se assenti.
- **Coordinare i pin** dei 2 tasti extra (L2/R2) con i pin che serviranno allo schermo SPI.

**Hardware di riferimento** (vedi §2 per dettagli):
Pi Zero 2 W (header 40pin saldato), 14 tact switch 6x6mm 4-gambe, breadboard per test,
display SPI candidati (ILI9341 2.4" / ST7789V 2.0" / ST7735 1.8"), alimentazione micro-USB PWR.

**Stato attuale del progetto:**
- ✅ Batocera installato e funzionante (v43.1)
- ✅ WiFi configurato, accesso SSH/rete OK
- ✅ BIOS + gioco PS1 caricati, emulazione PS1 funzionante (core PCSX ReARMed)
- ✅ 12 pulsanti cablati su GPIO, mappati e funzionanti in gioco (via mk_arcade map=1)
- ⏳ DA FARE: aggiungere L2/R2 → script Python virtual gamepad a 14 tasti
- ⏳ DA FARE (fase successiva): integrare lo schermo TFT SPI (o valutare mini-HDMI/DSI)
- ⏳ DA FARE (fase successiva): audio (speaker + eventuale MAX98357A I2S), enclosure fisico

---

*Fine documento — generato il 4 luglio 2026. Tutte le informazioni provengono
esclusivamente da questa conversazione.*
