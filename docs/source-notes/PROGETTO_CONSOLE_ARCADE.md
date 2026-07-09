# Progetto Console Arcade Retro — Raspberry Pi Zero 2 W + Batocera

> Documento di riepilogo completo per generazione script + pagina GitHub.
> Data sessione di lavoro principale: **6 luglio 2026** (con verifiche successive fino al **9 luglio 2026**).
> Autore: Dima (canale "dima.adhd", basato in Italia).

---

## 1. OBIETTIVO

Costruire una **console arcade retro fai-da-te** basata su Raspberry Pi Zero 2 W con Batocera, con:
- Joystick arcade + pulsanti fisici collegati ai GPIO (senza driver commerciali, mappatura custom).
- Audio tramite amplificatore I2S.
- Uscita video (inizialmente su piccolo display SPI, poi ripiegato su HDMI/TV per limiti di banda).
- Autonomia dal PC (uscire dai giochi / riavviare con combo di tasti).

Il progetto è nato da una missione del "mission wheel" di dima.adhd: **"build a console"**. Contesto creativo: contenuti POV per TikTok/Instagram, esito binario e visivamente tangibile.

Nota di percorso: si è partiti da "come collego pulsanti senza saldare", si è tentato a lungo un piccolo display SPI, e infine — capito che l'SPI non regge l'emulazione pesante — il progetto è stato ridefinito come **console arcade** (giochi retro leggeri) con output su TV via HDMI. Il display SPI è stato fatto funzionare ma poi accantonato con lucidità.

---

## 2. HARDWARE

| Componente | Dettaglio |
|---|---|
| SBC | Raspberry Pi Zero 2 W Rev 1.0 (BCM2837, 4 core, 512MB RAM, aarch64) |
| OS | Batocera **43.1** (2026/05/30), kernel **6.12.62-v8**, stack **Wayland/labwc (KMS)** |
| Alimentazione | Caricatore telefono 5V + adattatore micro-USB (verificato OK: `throttled=0x0`) |
| Joystick | Arcade digitale con PCB + connettore JST 5 pin (4 direzioni microswitch + GND comune) |
| Pulsanti | 6× pulsanti arcade "Bao Long" 30mm con microswitch a 2 contatti (COM+NO) + 2 pin LED (+/-) ignorati |
| Pulsanti extra | Start, Select (+ previsti L2/R2) |
| Audio | Amplificatore I2S **MAX98357A** (mono) + 1 altoparlante 3W 4Ω |
| Display (ACCANTONATO) | TFT SPI: prima ST7735 1.8" 128x160, poi **ILI9341 2.4" SPI 240x320** (rosso, con touch+SD ignorati) |
| Multimetro | ANENG A830L (per identificare COM/NO e pin joystick) |
| Connessioni | Jumper F-F, morsettiere a vite (terminal block), saldatura opzionale. NIENTE breadboard. |

---

## 3. MAPPA GPIO DEFINITIVA (BCM)

Logica pulsanti: ogni pulsante tra **GPIO e GND**, pull-up interno, premuto = LOW.

### Pulsanti / azioni
| Funzione | GPIO (BCM) | Pin fisico |
|---|---|---|
| Triangolo △ (NORTH) | 5 | 29 |
| Cerchio ○ (EAST) | 6 | 31 |
| Croce ✕ (SOUTH) | 13 | 33 |
| Quadrato □ (WEST) | 16 | 36 |
| L1 (TL) | 12 | 32 |
| R1 (TR) | 20 | 38 |
| L2 (TL2) | 24 | 18 |
| R2 (TR2) | 25 | 22 |
| Start | 26 | 37 |
| Select | 23 | 16 |

### Joystick (D-Pad, assi HAT) — direzioni da confermare con multimetro
| Direzione | GPIO (BCM) | Pin fisico |
|---|---|---|
| Su | 4 | 7 |
| Giù | 17 | 11 |
| Sinistra | 27 | 13 |
| Destra | 22 | 15 |
| Comune (GND) | — | un pin GND (es. 39) |

### Audio MAX98357A (I2S — pin OBBLIGATI dall'hardware I2S del Pi)
| MAX98357A | GPIO (BCM) | Pin fisico |
|---|---|---|
| VIN | — | 5V (pin 2) |
| GND | — | GND (pin 9) |
| BCLK | 18 | 12 |
| LRC | 19 | 35 |
| DIN | 21 | 40 |
| GAIN/SD | — | scollegati (mono default) |

### Massa (GND)
Usare **daisy chain** (catena di massa): un unico filo che collega tutti i COM dei pulsanti + comune joystick + GND cassa, poi 1-2 capi ai pin GND del Pi (pin 6,9,14,20,25,30,34,39).

### NOTA CONFLITTI IMPORTANTE
- "GPIO17" ≠ "pin fisico 17". Il pin fisico 17 è 3.3V; GPIO17 è il pin fisico 11.
- Display SPI (accantonato) usava GPIO 8,10,11,24,25. Ora **24 e 25 sono L2/R2** — riassegnati dopo rimozione TFT.

---

## 4. SOFTWARE — GESTIONE INPUT (la soluzione adottata)

### Perché NON il driver integrato di Batocera
Il driver GPIO integrato di Batocera (`controllers.gpio.enabled=1` con `mk_arcade_joystick_rpi`, mappa `map=1`) ha una **piedinatura FISSA** nel sorgente:
```
up=4, down=17, left=27, right=22, start=10, select=9, a=25, b=24, tr=23, y=18, x=15, tl=14
```
Problemi: (1) collide con pin display (24/25), (2) **niente L2/R2** (solo 12 tasti), (3) bug noti su Batocera v41-43 (legge solo 2-3 tasti). Il D-Pad dell'utente combaciava per caso (4,17,27,22) ma tutto il resto no → sintomo "Select va a destra".

**Soluzione adottata:** script Python custom con `gpiod` (v2) + `evdev`/`uinput` che crea un gamepad virtuale. Disabilitato il driver integrato: in `/userdata/system/batocera.conf` impostato `controllers.gpio.enabled=0` (era `=1`, con `controllers.gpio.args=map=1`).

### Ambiente verificato su Batocera 43.1
- Python 3.12.8
- `evdev` presente (uinput funziona — Batocera usa già py-evdev-uinput per gli hotkeys)
- `gpiod` Python **v2.3.0** (API moderna — importante: diversa da v1.x)
- `gpiodetect` CLI = libgpiod v1.6.5 (ma allo script serve il binding Python v2.3.0)
- `/dev/gpiochip0` [pinctrl-bcm2835], 54 linee

### SCRIPT FINALE: `/userdata/system/scripts/gamepad_gpio.py`
Include le combo di sistema: **Select+L2 = emukill (esci dal gioco)**, **Select+R2 = reboot**. Combo con hold di 0.6s per evitare attivazioni accidentali. Polling a ~100Hz (time.sleep(0.01)) per ridurre CPU.

```python
#!/usr/bin/env python3
# Gamepad GPIO -> controller virtuale per Batocera (arcade dima.adhd)
# libgpiod v2 (python gpiod 2.3.0) + evdev uinput
# Combo di sistema: Select+L2 -> emukill ; Select+R2 -> reboot
import time
import subprocess
import gpiod
from gpiod.line import Direction, Bias, Value
from evdev import UInput, ecodes as e, AbsInfo

CHIP = "/dev/gpiochip0"

BUTTONS = {
    5:  e.BTN_NORTH,   # Triangolo
    6:  e.BTN_EAST,    # Cerchio
    13: e.BTN_SOUTH,   # Croce
    16: e.BTN_WEST,    # Quadrato
    12: e.BTN_TL,      # L1
    20: e.BTN_TR,      # R1
    24: e.BTN_TL2,     # L2
    25: e.BTN_TR2,     # R2
    26: e.BTN_START,   # Start
    23: e.BTN_SELECT,  # Select
}

DPAD = {
    4:  ("Y", -1),   # Su
    17: ("Y",  1),   # Giu
    27: ("X", -1),   # Sinistra
    22: ("X",  1),   # Destra
}

SELECT_PIN = 23
L2_PIN = 24
R2_PIN = 25
COMBO_HOLD = 0.6

ALL = list(BUTTONS.keys()) + list(DPAD.keys())

caps = {
    e.EV_KEY: list(BUTTONS.values()),
    e.EV_ABS: [
        (e.ABS_HAT0X, AbsInfo(0, -1, 1, 0, 0, 0)),
        (e.ABS_HAT0Y, AbsInfo(0, -1, 1, 0, 0, 0)),
    ],
}
ui = UInput(caps, name="dima-adhd-gamepad", vendor=0x1234, product=0x5678)

settings = gpiod.LineSettings(direction=Direction.INPUT, bias=Bias.PULL_UP)
req = gpiod.request_lines(CHIP, consumer="dima-gamepad",
                          config={tuple(ALL): settings})

state = {o: False for o in ALL}
last  = {o: 0.0 for o in ALL}
DEBOUNCE = 0.008
prev_x = prev_y = 0
combo_since = {"exit": None, "reboot": None}
combo_done  = {"exit": False, "reboot": False}

def is_pressed(v):
    return v == Value.INACTIVE

def run(cmd):
    try:
        subprocess.Popen(cmd, shell=True)
    except Exception:
        pass

try:
    while True:
        now = time.monotonic()
        vals = req.get_values(ALL)
        dirty = False
        for o, v in zip(ALL, vals):
            p = is_pressed(v)
            if p != state[o] and (now - last[o]) >= DEBOUNCE:
                state[o] = p
                last[o] = now
                if o in BUTTONS:
                    ui.write(e.EV_KEY, BUTTONS[o], 1 if p else 0)
                    dirty = True
        x = y = 0
        for o, (axis, val) in DPAD.items():
            if state[o]:
                if axis == "X": x = val
                else:           y = val
        if x != prev_x:
            ui.write(e.EV_ABS, e.ABS_HAT0X, x); prev_x = x; dirty = True
        if y != prev_y:
            ui.write(e.EV_ABS, e.ABS_HAT0Y, y); prev_y = y; dirty = True
        if dirty:
            ui.syn()

        sel = state[SELECT_PIN]
        if sel and state[L2_PIN]:
            if combo_since["exit"] is None:
                combo_since["exit"] = now
            elif not combo_done["exit"] and (now - combo_since["exit"]) >= COMBO_HOLD:
                combo_done["exit"] = True
                run("batocera-es-swissknife --emukill")
        else:
            combo_since["exit"] = None
            combo_done["exit"] = False
        if sel and state[R2_PIN]:
            if combo_since["reboot"] is None:
                combo_since["reboot"] = now
            elif not combo_done["reboot"] and (now - combo_since["reboot"]) >= COMBO_HOLD:
                combo_done["reboot"] = True
                run("reboot")
        else:
            combo_since["reboot"] = None
            combo_done["reboot"] = False

        time.sleep(0.01)
except KeyboardInterrupt:
    pass
finally:
    ui.close()
    req.release()
```

### AUTOSTART: `/userdata/system/custom.sh`
Importante il `pkill` prima del lancio: evita doppie copie dello script (che causano `OSError: Device or resource busy` sui GPIO e loop di crash di EmulationStation).

```bash
#!/bin/bash
mkdir -p /userdata/system/logs
pkill -9 -f gamepad_gpio 2>/dev/null
sleep 1
python3 /userdata/system/scripts/gamepad_gpio.py >> /userdata/system/logs/gamepad.log 2>&1 &
```
Reso eseguibile: `chmod +x /userdata/system/custom.sh`

---

## 5. SOFTWARE — AUDIO (MAX98357A via I2S)

### Attivazione in `/boot/config.txt`
```
dtparam=audio=off
dtoverlay=hifiberry-dac
```
(Rimuovere eventuale riga `dtparam=audio=on` in conflitto — lasciare solo `off`.)

Il MAX98357A si pilota con l'overlay standard `hifiberry-dac`. La scheda appare come `card 0: sndrpihifiberry [snd_rpi_hifiberry_dac]`.

### Impostazioni Batocera
```bash
batocera-settings-set audio.device "sndrpihifiberry"
batocera-settings-set audio.bgmusic 1
```

### PROBLEMA AUDIO RISOLTO (importante)
Sintomo: scheda presente in `aplay -l` ma nessun suono. Causa trovata con `wpctl status`: l'unico Sink attivo era **"Dummy Output"** (uscita fittizia) — PipeWire non aveva creato un sink reale per la cassa. Il MAX98357A **non ha controlli volume ALSA** (`amixer scontrols` vuoto) — è normale, il volume è solo software a monte. `aplay` diretto dà `Invalid argument` perché PipeWire/alsamixer occupa la scheda; usare `pw-play`/`paplay` per test. Risolto con riavvio + impostazione device corretta; dopo reboot l'audio è uscito dalla cassa.

Comandi diagnostici audio utili:
```bash
aplay -l                       # lista schede
wpctl status                   # sink/uscite PipeWire (cerca Dummy Output vs hifiberry)
pw-play /usr/share/sounds/Mallet.wav   # test via PipeWire
fuser -v /dev/snd/*            # chi occupa la scheda
```

---

## 6. IL DISPLAY SPI — TENTATIVO COMPLETO (ACCANTONATO ma documentato)

### Perché accantonato
Il display SPI (ILI9341) è stato fatto funzionare completamente come display DRM/KMS su Batocera 43/Wayland, MA la banda SPI non regge l'emulazione: i menu leggeri vanno, la PS1 freeza (schermo 1/4 traslato + blocco totale). Motivo: un frame pieno 320x240x2 = 150KB; SPI a 4MHz ~500KB/s → ~3 fps a schermo pieno vs 30-60 richiesti. Limite fisico, non risolvibile via software. Decisione: usare HDMI/TV per l'output e riproporre il progetto come console arcade retro (giochi leggeri).

### Cronologia tentativi display (per riferimento futuro)
1. **fbcp-ili9341**: FALLITO su OS moderni. Dipende da DispmanX/VideoCore (`bcm_host.h`), deprecato e rimosso su Raspberry Pi OS recenti (kernel 6.18) e Batocera 43 (Wayland/KMS). `libraspberrypi-dev` non più installabile ("no installation candidate").
2. **fbtft (fb_ili9341, staging)**: funziona parzialmente, crea `/dev/fb1`, ma il pannello specifico ha mismatch di geometria (immagine intera ok con scrittura corretta, ma init MADCTL/offset rigidi → 1/4 di schermo sfasato, colori/mirror sbagliati). Deprecato.
3. **mipi-dbi-spi (panel-mipi-dbi, DRM/KMS)**: SOLUZIONE CORRETTA MODERNA. Ha funzionato — crea un vero display DRM (`card1`), Wayland lo usa. Ma poi limite di banda per il gaming.

### Setup mipi-dbi-spi che HA FUNZIONATO (per riferimento)
Firmware di init generata con lo strumento `mipi-dbi-cmd` del repo `github.com/notro/panel-mipi-dbi`. Sequenza ILI9341 landscape 320x240 (MADCTL 0xA0), poi rimossa inversione colori (comando 0x21) perché il pannello la voleva senza.

`/boot/config.txt`:
```
dtparam=spi=on
dtoverlay=mipi-dbi-spi,spi0-0,speed=32000000
dtparam=compatible=ili9341bat\0panel-mipi-dbi-spi
dtparam=write-only,cpha,cpol
dtparam=width=320,height=240
dtparam=reset-gpio=25,dc-gpio=24
```
Firmware in `/lib/firmware/ili9341bat.bin`.

### Problemi display risolti (lezioni)
- **Collisione nome compatible**: usare `compatible=ili9341` faceva agganciare il vecchio `fb_ili9341` (fbtft) prima del driver mipi → fallimento. Risolto rinominando in `ili9341bat` (nome che fbtft non riconosce).
- **`dtparam=spi=on` necessario** perché l'overlay si agganci.
- **Firmware non persistente**: `/lib/firmware` è volatile su Batocera (torna com'era al reboot). Soluzione: tenere il .bin in `/userdata` (persistente) e copiarlo via `custom.sh` al boot, poi `rmmod panel_mipi_dbi; modprobe panel-mipi-dbi` per riprovare il probe con firmware presente.
- **Init file per generare firmware** (per ricreare il .bin):
```
command 0x11
delay 120
command 0x26 0x04
command 0x3A 0x05
delay 20
command 0x36 0xA0
command 0xBA 0x04
command 0x13
delay 10
command 0xB1 0x06 0x01 0x01
command 0x29
delay 20
```
Generazione: `python3 mipi-dbi-cmd ili9341bat.bin init.txt` (dal repo notro/panel-mipi-dbi).

### PULIZIA display (già eseguita — stato finale SENZA display)
```bash
mount -o remount,rw /boot
sed -i '/mipi-dbi-spi/d; /compatible=ili9341/d; /write-only,cpha,cpol/d; /width=320,height=240/d; /reset-gpio=25,dc-gpio=24/d' /boot/config.txt
sed -i '/^dtparam=spi=on/d' /boot/config.txt
rm -f /lib/firmware/ili9341bat.bin /lib/firmware/updates/ili9341bat.bin /userdata/system/ili9341bat.bin
rm -f /etc/modprobe.d/blacklist-fbtft.conf
batocera-save-overlay
```

---

## 7. PROBLEMI PRINCIPALI INCONTRATI E SOLUZIONI

| Problema | Causa | Soluzione |
|---|---|---|
| "Select va a destra", tasti sfasati | Driver GPIO integrato (mk_arcade) con piedinatura fissa | Disabilitato (`controllers.gpio.enabled=0`), usato script custom evdev/uinput |
| fbcp non compila (`bcm_host.h` mancante) | DispmanX deprecato su OS moderni | Abbandonato fbcp, usato mipi-dbi-spi (DRM) |
| Display 1/4 sfasato con fbtft | Init/geometria rigida di fbtft | Passato a mipi-dbi-spi |
| Display: fb_ili9341 ruba il pannello | Collisione nome `compatible=ili9341` | Rinominato `ili9341bat` |
| Firmware sparisce al reboot | `/lib/firmware` volatile su Batocera | Firmware in /userdata + copia via custom.sh |
| PS1 freeza il display SPI | Banda SPI insufficiente per frame pieni | Accantonato display SPI, usato HDMI |
| EmulationStation in loop di crash | Doppia copia script gamepad → GPIO busy | `pkill` in custom.sh prima del lancio |
| Rallentamenti/riavvii dopo uscita PS1 | Emulatore rimasto appeso (uscita "a caso") + ES pesante | emukill pulito, combo di uscita, theme leggera |
| Non si usciva dai giochi | Mappatura sbagliata (L1=Start) + hardware al limite all'uscita | Reset es_input.cfg + rimappatura + combo Select+L2 = emukill |
| Audio assente | PipeWire su "Dummy Output" | Reboot + audio.device = sndrpihifiberry |

### Comandi di recupero/gestione utili
```bash
# uscire da un gioco (pulito, sempre funziona)
batocera-es-swissknife --emukill
# riavviare EmulationStation
batocera-es-swissknife --restart
# controllare se ES è attivo (0 = non attivo)
batocera-es-swissknife --espid
# reboot pulito
reboot
# salvare modifiche persistenti (config.txt, ecc.)
batocera-save-overlay
# stato alimentazione (0x0 = ok, no undervoltage)
vcgencmd get_throttled
# temperatura
vcgencmd measure_temp
# rendere /boot scrivibile
mount -o remount,rw /boot
# log gamepad
cat /userdata/system/logs/gamepad.log
# log crash EmulationStation
tail -30 /userdata/system/logs/es_launch_stderr.log
```

### Accesso
- SSH: `ssh root@batocera` (o IP), password default `linux`.
- Share di rete: `\\batocera`, user `root` / pass `linux`.

---

## 8. PROCEDURA MAPPATURA CONTROLLER (EmulationStation)

Se la mappatura è sbagliata, reset:
```bash
mv /userdata/system/configs/emulationstation/es_input.cfg /userdata/system/configs/emulationstation/es_input.cfg.bak
batocera-es-swissknife --restart
```
Al riavvio compare "CONFIGURE INPUT". Mappatura:
- D-PAD UP/DOWN/LEFT/RIGHT → joystick
- SOUTH → Croce ✕ · EAST → Cerchio ○ · NORTH → Triangolo △ · WEST → Quadrato □
- SELECT → Select · START → Start (attenzione a non premere L1!)
- L1/R1/L2/R2 → rispettivi
- HOTKEY → Select (abilita Select+Start per uscire)
- Stick analogici / L3 / R3 → tenere premuto un tasto per saltarli

---

## 9. IDENTIFICAZIONE HARDWARE (note pratiche)

### Pulsanti Bao Long (microswitch a 2 contatti)
- I due faston GRANDI = contatti pulsante (COM+NO). Uno a GND, uno a GPIO. L'ordine non conta (è un interruttore).
- I due pin dorati piccoli (+/-) = LED, ignorati.
- Verifica con multimetro in continuità/resistenza (200Ω): coppia che dà 0.0 (contatto) solo quando premuto.

### Joystick (trovare GND e direzioni con multimetro ANENG A830L)
- Manopola su 200 (zona Ω). `1` = aperto, `0.0` = contatto chiuso. Test puntali insieme = 0.0.
- GND = pin che dà 0.0 con TUTti gli altri quando si muove lo stick nelle varie direzioni.
- Poi con nero su GND, rosso su ogni pin: identificare Su/Giù/Sx/Dx (0.0 quando si spinge in quella direzione).
- Tenere puntali fermi E muovere stick contemporaneamente, guardare display nell'istante.

---

## 10. STATO FINALE (funzionante e verificato)

- ✅ Gamepad completo: joystick + 6 azioni + L1/R1/L2/R2 + Start/Select, mappato
- ✅ Audio MAX98357A I2S funzionante
- ✅ Combo di sistema: Select+L2 = esci dal gioco, Select+R2 = reboot (autonomia dal PC)
- ✅ Autostart robusto (una sola copia, no conflitti GPIO)
- ✅ Sistema pulito (residui TFT rimossi, salvato con batocera-save-overlay)
- ✅ Verifiche finali: `dmesg | grep ili9341` vuoto, `/dev/dri/` solo card0, gamepad presente
- ⚠️ Emulazione: retro/arcade leggeri fluidi; PS1 al limite dell'hardware (Zero 2 W)

### TODO / prossimi passi (non ancora fatti)
- Case (laser-engraved) per montare joystick + pulsanti + Pi + cassa
- Pulsanti Start/Select stampati in 3D (cercare STL "arcade button microswitch housing" / "tactile button cap")
- Eventuale seconda cassa / audio stereo (2° MAX98357A, non parallelo su 4Ω → scende a 2Ω, rischioso)

---

## 11. NOTE PER CHI GENERA SCRIPT / REPO GITHUB

- I file principali da versionare: `gamepad_gpio.py`, `custom.sh`.
- Dipendenze runtime (già presenti su Batocera 43): python3, python-gpiod v2.x, python-evdev.
- Target: Batocera 43.x su Raspberry Pi Zero 2 W (stack Wayland/KMS).
- Il progetto è "senza saldare" nello spirito (morsettiere/jumper), ma la saldatura è consigliata per il case definitivo.
- Nome del gamepad virtuale: "dima-adhd-gamepad".
- Struttura repo suggerita: /scripts (gamepad_gpio.py, custom.sh), /docs (questo file, mappa GPIO, foto), /firmware (init ILI9341 + istruzioni, per chi volesse riprovare il display SPI), README con montaggio e mappa pin.
