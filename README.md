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

- **v1.5.1** — the original 1.5 code with only the changes needed to build on Arduino IDE 2:
  - `Wire.send/receive` → `write/read`;
  - `WProgram.h` → `Arduino.h`;
  - `const` on PROGMEM data;
  - `prog_uint16_t` → `uint16_t`.
- **v2** (in development) — tracks down the clock restarting by itself about once an hour and fixes the firmware bugs found along the way.

## Repository layout

| path | what |
|---|---|
| `dotklok_v1_5_1/` + `libraries/` | v1.5.1 sketch, with the three libraries it needs (Button, RTClib, ht1632) |
| `dotklok_v2/` | v2 sketch; its libraries are bundled in `dotklok_v2/src/`, nothing to install |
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
| B1 | D6 | hold + B3/B4: set hours (big_time), brightness (seconds_time) |
| B2 | D5 | hold + B3/B4: set minutes; B1+B2 held 1 s: 12/24 h |
| B3 | D8 | previous animation |
| B4 | D7 | next animation; held at power-up: DEBUG mode |
| B5 (slide switch) | D4 | random animation change at midnight |

## v2: reset diagnostics

v1.5 restarts by itself roughly once an hour: the clock goes dark and shows its version number again.
v2 investigates this. After the "2.0" splash it shows a diagnostics screen. After a normal power-on the screen stays for 3 s,
then the clock starts. After any other reset (the anomaly we are looking for) it stays **until B1–B4 is pressed**, so it can be read:

```
T RRR     T   = boot type: 1 power was lost, 2 reset with power on, 3 like 2 but diag data overwritten (stack overflow?)
          RRR = resets since power-on
SSS AA    SSS = minimum free stack in the previous run, AA = animation running at reset   (T=2 only)
MM  J     MM  = MCUSR reset flags (usually 0: the bootloader clears them)
          J   = 1 firmware crash (jump to 0), 0 real hardware reset
```

The same data is printed on the serial port at boot, followed by a heartbeat line every minute
(`hb up=… rtc=… anim=… stack_min=…`).

Memory fixes in v2:
- `game_time` used 384 bytes of stack on a chip with ~550 bytes free; it now uses a bitmap.
- `scroll_time` had a buffer overflow at 00:25, now fixed.
- I²C now has a timeout.
- RTC reads are validated before use.

## Memory and fuses

ATmega328P: 32 KB flash (30720 B usable with the 2 KB Optiboot bootloader), 2048 B RAM.

| version | flash used | flash free | RAM used by globals | RAM free for the stack |
|---|---|---|---|---|
| v1.5.1 | 25880 B (84 %) | 4840 B | 1497 B (73 %) | 551 B |
| v2 | 26658 B (86 %) | 4062 B | 1349 B (65 %) | 699 B |

Running on the real clock, v2's minimum free stack in `big_time` was 444 bytes after an hour.
In v1.5.1, `game_time` alone used about 400 bytes of stack.

Fuses read from the kit's chip by v2 at boot: `low=0xFF high=0xDE ext=0xFD`. These are the standard Arduino Uno/Nano Optiboot fuses
(external crystal, 512 B bootloader, **brown-out detection at 2.7 V**).
A 16 MHz ATmega328P is only specified above about 4.5 V, so between 2.7 V and 4.5 V it can misbehave without resetting.
That is what a slowly sagging 7805 supply does. A stable 5 V supply (USB works well) avoids it.
Raising BOD to 4.3 V (`ext=0xFC`) needs an ISP programmer, because the bootloader cannot change fuses.

## Documentation

The kit manual with schematic and assembly drawing is in [`docs/RivistaFuturaGropDotClock.pdf`](docs/RivistaFuturaGropDotClock.pdf).

## Contributing

Anyone who wants to improve this project is welcome to contribute! Please submit a **Pull Request** with your changes.

## Credits

- **Original project and kit:** Futura Elettronica
- **Original code:** Andrew O'Malley — www.aomalley.org/dotklok (CC BY-SA 3.0)
- **Display interface:** Bill Westfield ("WestfW"), demo16x24.c
- **Libraries:** RTClib (JeeLabs / Adafruit), Button (Alexander Brevig)
- **Updates:** Alfy

---

# Original README.txt Content

> The following is the content of the original `readme.txt` file included with the source code (Rev 1.5), formatted for readability.

## DOTKLOK rev 1.5
**Andrew O'Malley, 15 Dec. 2011**
* aomalley_AT_gmail_DOT_com
* www.aomalley.org/dotklok

### Animations Included
*(described in dotklok_rev_1_4.pde, \*=new or updated in this revision)*

*   big_time
*   basic_date_time
*   game_time
*   pong_time
*   float_time
*   seconds_time
*   percent_time
*   column_time
*   random_dot_time
*   analog_dot_time
*   binary_year_time
*   scroll_time*

### Changes
*   Removed `relative_column_time`, `morse_time`, and `accumulator_time` to make room for `scroll_time` (and `fonts.h`)

### To Improve
*   Make generic function for characters/fonts (`putchar_3x5`, `putchar_4x7`, etc.)
*   Make brightness adjustment work with just B1 and B2 (currently only seems to work correctly with B1 combined with B3/B4)

### Known Issues
*   Minor, occasional button bounces
*   DEBUG mode now crashes in `game_time` (not really an issue for the casual user but could affect developers), probably a memory error due to invoking the serial library

### Installation and Uploading Notes (Original)
*Tested in Arduino IDE 0022, available from www.arduino.cc*

1.  Place the "dotklok_rev_1_5" folder in the Arduino sketches folder (in Windows 7 this is "Libraries/Documents/Arduino", in MAC OS X Lion this is "Documents/Arduino").
2.  Place the folders in the "libraries" folder ("Button", "ht1632", and "RTClib") into the Arduino user libraries folder (in Windows 7 this is "Libraries/Documents/Arduino/libraries", in MAC OS X Lion this is "Documents/Arduino/libraries").
3.  Open the Arduino IDE.
4.  Open "dotklok_rev_1_5.pde"
5.  Make sure the "SURE_NEW" variable is set to 0 if your DOTKLOK has an old screen (chips and switch on front / LED side), or set to 1 if you have a new screen (chips and switch on back).
6.  Make sure the "screen_color" variable in the ht1632 tab is set to color of your DOTKLOK (RED or GREEN) if you have an old screen (chips and switch on front / LED side); the color setting doesn't matter for new screens (chips and switch on back).
7.  Connect DOTKLOK to your computer according to the DOTKLOK usage instructions at www.aomalley.org/dotklok
8.  Select Tools -> Board -> Arduino Duemilanove or Nano w/ ATmega328
9.  Select Tools -> Serial Port -> [ applicable port ]
10. Select File -> Upload to I/O Board

### Previous Revisions

#### DOTKLOK rev 1.4
*Andrew O'Malley, 15 Dec. 2011*

**Animations Included:**
*   big_time*
*   basic_date_time
*   game_time
*   pong_time
*   float_time
*   seconds_time
*   percent_time
*   column_time
*   random_dot_time
*   relative_column_time
*   morse_time
*   analog_dot_time
*   accumulator_time
*   binary_year_time

**Changes:**
*   Updated `big_time` to have scrolling digits when time updates
*   Added roll-over to animation selection (finally)

**To Improve:**
*   Make generic function for characters/fonts (`putchar_3x5`, `putchar_4x7`, etc.)
*   Make brightness adjustment work with just B1 and B2

**Known Issues:**
*   Minor, occasional button bounces

#### DOTKLOK rev 1.3
*Andrew O'Malley, 26 April 2011*

**Changes:**
*   Replaced `basic_time` with `big_time` (same functionality, just a bigger font to make it more distinct from `game_time`)
*   Added brightness control (accessed in `seconds_time`, hold B1 and use B3/B4 to adjust)

#### DOTKLOK rev 1.2
*Andrew O'Malley, 16 March 2011*

**Changes:**
*   Updated `ht1632_setup` and plot functions to work w/ new Sure displays w/ HT1632C drivers
*   Changed `game_time` so that an enemy only appears 50% of time, w/ fading update other 50%
*   Cleaned up digit calculation in `seconds_time`
*   Fixed handling of `midnight_random` in `morse_time` for proper behaviour

#### DOTKLOK rev 1.1
*Andrew O'Malley, 13 February 2011*

**Changes:**
*   Added `game_time`, `morse_time`, and `analog_dot_time` animations
*   Updated `midnight_random` to eliminate false triggers w/ `pong_time`
*   Changed where `pong_time` checks `midnight_random` for smoother transition at midnight
*   Added software version display to screen on power up (for 1 sec)
*   Reorganised tabs (in Arduino IDE)

#### DOTKLOK rev 1.0
*Andrew O'Malley, 1 January 2011*

**Animations Included:**
*   basic_time
*   basic_date_time
*   pong_time
*   float_time
*   seconds_time
*   percent_time
*   column_time
*   random_dot_time
*   relative_column_time

**Known Issues:**
*   Minor, occassional button bounces
*   When `midnight_random` triggers `pong_time`, `pong_time` immediately retriggers `midnight_random` and picks a new animation
