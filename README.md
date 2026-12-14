# DotClock (Revived & Updated)

Firmware for **DOTKLOK** (Andrew O'Malley, 2011), an animated clock sold as a kit by **Futura Elettronica**
around 2010 ("Green DotKlok", FT1048-GK / FT1048-RK). It has a 24×16 LED matrix (Sure Electronics, HT1632C driver),
a DS1307 RTC with CR1220 backup battery, and an ATmega328P at 16 MHz with the Arduino bootloader. There are 4 front buttons and a slide switch.

**Original kit:** [Green DotKlok - Orologio grafico open source in kit](https://futuranet.it/prodotto/green-dotklok-orologio-grafico-open-source-in-kit/)

<p align="center">
  <img src="docs/img/dotklok_front.jpg" alt="DOTKLOK front, showing 11:32" width="420">
  <img src="docs/img/dotklok_inside.jpg" alt="DOTKLOK opened: controller board, ribbon cable and LED matrix" width="360">
</p>

## Project history

I am a maker who bought this kit years ago. Recently I had to replace the ATmega microcontroller. I couldn't find the
original code online anymore, so I contacted the company, and they kindly sent it to me. They also gave me permission
to publish it here and update it for modern tools.

- **v1.5.1** — the original code, updated only so it builds on Arduino IDE 2.
- **v2.5** — five animations, all with date and time, plus holiday and birthday animations ([docs/ANIMATIONS.md](docs/ANIMATIONS.md)).
- **v2.0** (tag `v2.0`) — tracks down the clock restarting by itself about once an hour, and fixes firmware bugs found along the way.
  It records why it last restarted: hold B3 + B4 for 1 s to see the [diagnostics screen](docs/DIAGNOSTICS.md).

Version history: [CHANGELOG.md](CHANGELOG.md).

## Repository layout

| path | what |
|---|---|
| `dotklok_v1_5_1/` + `libraries/` | v1.5.1 sketch, with the three libraries it needs (Button, RTClib, ht1632) |
| `dotklok_v2/` | v2 sketch; its libraries are bundled in `dotklok_v2/src/`, nothing to install |
| `CHANGELOG.md` | changes from the original 1.0 to v2 |
| `docs/DIAGNOSTICS.md` | how to read v2's boot diagnostics, memory usage, fuses, power notes |
| `docs/` | Futura Elettronica kit manual with schematic (PDF), photos, pinout drawings (`pinout_svg.py` regenerates them) |
| `build.sh` | build / upload helper based on `arduino-cli` |
| `readme.txt` | the author's original readme |

## Building and uploading

Arduino IDE 2 (tested with 2.3.7) or `arduino-cli`, core `arduino:avr`. Select the board **Arduino Nano**, processor **ATmega328P**.
The kit's chip has Optiboot; if the upload doesn't sync, try "ATmega328P (Old Bootloader)".

- **v2:** open `dotklok_v2/dotklok_v2.ino` and upload.
- **v1.5.1:** first copy the folders in `libraries/` into your sketchbook `libraries` folder
  (e.g. `~/Arduino/libraries`), then open `dotklok_v1_5_1/dotklok_v1_5_1.ino`.

From a terminal (Linux, using the `arduino-cli` bundled with the IDE):

```bash
./build.sh v2                        # compile v2
./build.sh 1.5                       # compile v1.5.1
./build.sh v2 upload /dev/ttyUSB0    # compile and upload
```

### Your data: dates and language

The clock celebrates birthdays, wedding anniversaries, a first kiss and name days, and it speaks Italian or English.
The repository has only example data (`dotklok_v2/my_data_example.h`): Italian, and example dates. To put yours:
copy that file to `dotklok_v2/my_data.h`, set `LANGUAGE` (`LANG_IT` or `LANG_EN`), edit the list of dates and
compile. When `my_data.h` exists the compiler uses it instead of the example; it is in `.gitignore`, so it is never
committed. See [docs/ANIMATIONS.md](docs/ANIMATIONS.md#your-own-dates).

All the texts shown on the display are in `dotklok_v2/lang.h`, one block per language. To add a language, add a
`LANG_xx` number there, copy the English block, translate it and set `LANGUAGE LANG_xx` in your `my_data.h`
(the 5x7 font has capitals A-Z, digits, space and the punctuation `! " # $ % & ' ( ) * + , - . / : ; < = > ?`).

### Debug build

`#define DEBUG_BUILD 0` at the top of `dotklok_v2.ino` is the normal build. With `1` it also builds the debug mode
(B4 held at power-up), the reset diagnostics (B3+B4 screen, see [docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md)) and the
serial log at 57600 baud. To make room for them, the debug build has **no holiday and birthday animations**
(the holiday sprites still cross game_time). The debug build must fit in the flash (30720 B): if a new feature
makes it too big, hide something else from it (`#if !DEBUG_BUILD`). The normal build always has everything.

| | normal (`DEBUG_BUILD 0`) | debug (`DEBUG_BUILD 1`) |
|---|---|---|
| 5 clock animations, settings menu | yes | yes |
| holiday sprites crossing game_time | yes | yes |
| holiday, birthday, anniversary, name day animations | yes | **no** |
| version at power-up | yes | yes |
| reset diagnostics (B3+B4 held 1 s) | no | yes |
| serial log at boot and heartbeat every minute | no | yes |
| DEBUG mode (B4 held at power-up: debug prints, screen test) | no | yes |

| build | flash | free |
|---|---|---|
| normal (`DEBUG_BUILD 0`) | 30514 B (99 %) | 206 B |
| debug (`DEBUG_BUILD 1`) | 24196 B (78 %) | 6524 B |

## Serial / programming connector (HDR1)

The board has no USB. It is programmed through **HDR1**, a 6-pin right-angle header with the standard "FTDI" pinout,
using a **5 V** USB-serial adapter.

<p align="center"><img src="docs/img/hdr1_pinout.svg" alt="HDR1 pinout and standard FTDI adapter" width="760"></p>

| HDR1 pin | signal | on the board | wire colour (in these drawings) |
|---|---|---|---|
| 1 | DTR / reset | C3 100 nF → ATmega RESET (pin 1, 10 kΩ pull-up R3) | orange |
| 2 | TXD | ATmega TXD (pin 3, D1) via R1 1 kΩ | green |
| 3 | RXD | ATmega RXD (pin 2, D0) via R2 1 kΩ | blue |
| 4 | VCC | +5 V of the board | red |
| 5 | — | not connected (CTS) | — |
| 6 | GND | ground | black |

TX and RX are crossed: the adapter's **TXD** goes to the board's **RXD**, and vice versa. With a standard FTDI-order adapter (like the
kit's FTDI5V module) the header plugs in straight, because the crossing is already built into the pinout. The kit schematic labels pins 2/3
RXI/TXI, from the adapter's point of view. The reset line resets the micro every time a PC opens the serial port.

### Using a common FT232RL module

Many cheap FT232RL modules have the pins in a different order: **VCC, GND, TXD, RXD, RTS, CTS**. One example, with a transparent case,
is the [DSD TECH SH-U09C2 on Amazon.it](https://www.amazon.it/DSD-TECH-SH-U09C2-Adattatore-Programmazione/dp/B07TXVRQ7V).
Any 5 V USB-TTL adapter that exposes DTR or RTS works. Connect it with single dupont wires:

<p align="center">
  <img src="docs/img/ft232rl_programmer.jpg" alt="FT232RL module: VCC red, GND black, TXD blue, RXD green, RTS orange, CTS white" width="560">
</p>
<p align="center"><img src="docs/img/programmer_pinout.svg" alt="FT232RL module to HDR1 wiring" width="760"></p>

| module | wire | HDR1 |
|---|---|---|
| VCC | red | pin 4 (+5V) |
| GND | black | pin 6 (GND) |
| TXD | blue | pin 3 (RXD) |
| RXD | green | pin 2 (TXD) |
| RTS | orange | pin 1 (DTR / reset) |
| CTS | white | not connected |

> **Set the module to 5 V** (TTL LEVEL jumper on 5V). It powers the clock through pin 4, and the ATmega328P runs at 5 V.
> RTS works as auto-reset because the Arduino IDE toggles both DTR and RTS.

Serial speed: **57600 baud**.

## Buttons

| button | pin | use |
|---|---|---|
| B1 | D6 | hold + B3/B4: set hours (big_time); B1+B2 held 1 s: settings menu |
| B2 | D5 | hold + B3/B4: set minutes |
| B3 | D8 | previous animation (on release); B3+B4 held 1 s: diagnostics screen (only if built with `DEBUG_BUILD 1`) |
| B4 | D7 | next animation (on release); held at power-up: DEBUG mode (only if built with `DEBUG_BUILD 1`) |
| B5 (slide switch, back) | D4 | **midnight random**: when on, at midnight the clock switches to a random animation |

Animations (v2.5), selected in order with B3/B4: 1 big_time, 2 basic_date_time, 3 game_time, 4 pong_time, 5 analog_dot_time.
After a power-on the clock always starts from big_time. Every animation also shows the date: big_time, game_time and pong_time
show the calendar (weekday and day/month, e.g. `DOM` / `13/12`) for 3 s once a minute at second 30 (any button brings the
time back); basic_date_time and analog_dot_time show it all the time.
During holidays (Christmas, New Year, Befana, Easter, Halloween) and on birthdays, special animations appear by themselves
every 5 minutes. All the animations, with previews: [docs/ANIMATIONS.md](docs/ANIMATIONS.md).

### Settings menu

Hold **B1 + B2 for 1 s**. Seven pages, shown by the dots on the bottom row; the value being changed blinks:

| page | shows | values |
|---|---|---|
| 1 year · 2 month · 3 day | `13/12` and `2026` below | the edited field blinks |
| 4 hours · 5 minutes | `14:05` | |
| 6 `ORA` (English: `HRS`) | `24` or `12` | 12/24 h format |
| 7 `LEG` (English: `DST`) | `SI` or `NO` (English: `ON` or `OFF`) | summer time (EU rule) |

**B1** next page, **B2** previous page, **B3 / B4** −/+, **B1 + B2 together**: save and exit (held 1 s it exits
at once, without waiting for the release).
The menu opens as soon as the 1 s is over, while B1 + B2 are still held. Buttons are debounced (5 ms).
Holding B3 / B4 repeats every 150 ms after 0.4 s and speeds up: ±1 the first 4 steps, then ±2, ±3, ±4 (4 steps each), then ±5
(only ±1 on the short pages: 12/24 h, summer time).

The DS1307 always keeps standard time; with `LEG = SI` (`DST = ON`) the clock adds one hour from the last Sunday of March
to the last Sunday of October by itself. The 12/24 h and summer-time settings are kept in the DS1307 battery-backed RAM,
so they survive power loss and a replaced microcontroller.

## Documentation

The kit manual with schematic and assembly drawing is in [`docs/RivistaFuturaGropDotClock.pdf`](docs/RivistaFuturaGropDotClock.pdf).

- [CHANGELOG.md](CHANGELOG.md): what changed in each version, including the author's original revision notes (1.0 → 1.5).
- [docs/ANIMATIONS.md](docs/ANIMATIONS.md): every animation with an animated preview, holidays and birthdays.
- [docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md): how to read v2's boot diagnostics screen, plus memory usage, fuses and power supply notes.

## Contributing

Anyone who wants to improve this project is welcome to contribute! Please submit a **Pull Request** with your changes.

## Credits

- **Original project and kit:** Futura Elettronica
- **Original code:** Andrew O'Malley — www.aomalley.org/dotklok (CC BY-SA 3.0)
- **Display interface:** Bill Westfield ("WestfW"), demo16x24.c
- **Libraries:** RTClib (JeeLabs / Adafruit), Button (Alexander Brevig)
- **Updates:** Alfy
