# v2 boot diagnostics

> Since v2.5 all of this (the B3+B4 screen and the serial output) is built only with `#define DEBUG_BUILD 1`
> in `dotklok_v2.ino`. The normal build (`0`) has no diagnostics and no serial output.
> To make room, the debug build has no holiday and birthday animations. It must still fit in the flash: if it does
> not, hide something else from it (`#if !DEBUG_BUILD`).

DOTKLOK v1.5 restarts by itself about once an hour: the display goes dark and the version number appears again.
A restart like that can come from four places:

- the power supply (power lost, or a brown-out);
- the RESET pin (the DTR/RTS line of a serial adapter, or noise);
- a firmware crash, such as a corrupted stack making the program jump back to address 0;
- the watchdog (not used by this firmware).

v2 records what happened at the last boot and never gets in the way of the clock:

- **After a normal power-on** it shows the "2.0" version for 1 second, then the clock starts.
- **After any other restart** (power was still on) the clock starts again **immediately**, without the version.
  This also happens after uploading new firmware, or when a PC opens the serial port. Both reset the board through DTR/RTS.
- **To see the diagnostics, hold the two right buttons (B3 + B4) together for 1 second.** The screen stays until you
  release them and press any of B1–B4. B3 and B4 now change animation when **released**, so the combination does not
  change animation.
- The same data is printed on the serial port at every boot.

A restart with power on is therefore easy to miss: check the counter RRR from time to time. If it went up, something reset the clock.

## Reading the screen

The screen has three rows of digits. The middle row depends on the boot type.

**After a restart with power on (T = 2)**: here `2 001` / `465 01` / `00 0`, the first restart after an upload.

<p align="center">
  <img src="img/diagnostics_photo.jpg" alt="DOTKLOK showing the diagnostics screen after a warm boot" width="380">
  <img src="img/diagnostics_annotated.jpg" alt="Warm-boot diagnostics with the fields highlighted" width="440">
</p>

**After a power-on (T = 1)**: here `1 000` / `00 000` / `00 0`, a clean power-on.

<p align="center">
  <img src="img/diagnostics_cold.jpg" alt="Cold-boot diagnostics with the fields highlighted" width="480">
</p>

| field | row | shown when |
|---|---|---|
| 🟥 T, 🟨 RRR | top | always |
| 🟦 SSS, 🟪 AA | middle | T = 2 |
| 🩵 TT, 🔮 DDD | middle | T = 1 or 3 |
| ⬜ MM, 🟧 J | bottom | always |

### 🟥 T — boot type (red)

| value | meaning |
|---|---|
| 1 | **Cold boot**: power was off. This is normal when you plug the clock in. If it appears by itself, the 5 V dropped (supply, regulator, contacts). |
| 2 | **Warm boot**: the micro restarted while powered. Look at J to see whether it was a crash or a hardware reset. |
| 3 | Warm boot, but the diagnostics data in RAM had been overwritten while most of the free RAM was still intact. It takes a firmware bug: a **stack overflow** deep enough to reach the diagnostics variables (they sit right after the globals), or an out-of-bounds write. **Exception: right after uploading a firmware whose global variables changed size**, T = 3 with RRR = 001 is expected. The diagnostics data moved in RAM, so the new firmware cannot find it. |

### 🟨 RRR — restart counter (yellow)

| value | meaning |
|---|---|
| 000 | first boot since power-on |
| 001–999 | restarts with power on since the last power-on (uploads and serial port openings count too) |

### 🟦 SSS — minimum free stack in the previous run (blue), only when T = 2

| value | meaning |
|---|---|
| > 100 | plenty of margin: the restart was **not** caused by running out of RAM |
| 1–100 | dangerously close to the limit |
| 0 | the stack reached the global variables: **stack overflow** |

On the real clock, `big_time` keeps about 440–465 bytes free.

### 🟪 AA — animation running at restart (magenta), only when T = 2

| value | animation | value | animation |
|---|---|---|---|
| 01 | big_time | 04 | pong_time |
| 02 | basic_date_time | 05 | analog_dot_time |
| 03 | game_time | | |

Up to v2.0 there were 12 animations: 05 float_time, 06 seconds_time, 07 percent_time, 08 column_time, 09 random_dot_time,
10 analog_dot_time, 11 binary_year_time, 12 scroll_time. A holiday or birthday animation counts as the animation that was running before it.

00 means no animation had started yet: the restart happened during boot.

### 🩵 TT — TCCR0B at boot (cyan), only when T = 1 or 3

The timer-0 control register as found when the sketch started, in decimal.

| value | meaning |
|---|---|
| 0 | normal: a real reset clears it |
| 3 (or other ≠ 0) | Arduino's start-up code had already set it: the program restarted **without** a real reset (J = 1) |

### 🔮 DDD — DDRB at boot (violet), only when T = 1 or 3

The port B direction register (display pins 9–11 are bits 1–3) as found when the sketch started, in decimal.

| value | meaning |
|---|---|
| 000 | normal: a real reset clears it |
| ≠ 0 (typically 014 = pins 9–11 as outputs) | the display had already been set up: the program restarted **without** a real reset (J = 1) |

TT and DDD are the raw evidence behind J. With T = 1 they tell a clean power-on (both 0) from a dirty one,
where the chip started, ran for a moment and restarted while the supply was still settling.

### ⬜ MM — MCUSR reset flags (white)

These are the ATmega's own reset-cause flags, added together:

| value | flag |
|---|---|
| 1 | power-on reset |
| 2 | external reset (RESET pin / DTR) |
| 4 | brown-out (supply below the BOD level) |
| 8 | watchdog |

With the kit's Optiboot bootloader this is **usually 00**: the bootloader clears the flags before the sketch can read them.
That is why J exists.

### 🟧 J — crash or real reset (orange)

| value | meaning |
|---|---|
| 0 | **Real hardware reset**: the chip's registers were reset (power, RESET pin, brown-out). |
| 1 | **Firmware crash**: the registers still held the values the sketch had set. The program jumped back to address 0 without the chip being reset. |

### Putting it together

| T | J | SSS | most likely cause |
|---|---|---|---|
| 1 | 0 | – | power lost or 5 V dropped: supply, 7805 overheating, connector. A clean power-on also shows this. |
| 1 | 1 | – | **dirty power-on**: the chip started, ran the Arduino start-up code and restarted without a real reset, before the diagnostics were set up. Typical of a supply that rises slowly or bounces (contacts) while BOD is only 2.7 V. |
| 2 | 0 | – | RESET pin: serial adapter DTR/RTS (a PC opening the port), noise on the reset line, or brown-out |
| 2 | 1 | high | firmware crash not caused by the stack (bad pointer, array out of bounds) — note AA |
| 2 | 1 | ≈ 0 | stack overflow in animation AA |
| 3 | – | – | stack overflow that also overwrote the diagnostics data |

## Serial output

At 57600 baud, every boot prints the same data in more detail:

```
DOTKLOK 2.0
boot type=2 WARM (power on)  warm resets=3  MCUSR=0x0  r2=0x11  TCCR0B=0x0  DDRB=0x0  -> hardware reset
fuses: low=0xFF high=0xDE ext=0xFD  BOD 2.7V
previous run: min free stack=465 bytes, animation=1
```

While running it prints one heartbeat per minute (uptime, RTC time, animation, minimum free stack so far):

```
hb up=3840s rtc=14:47:16 anim=1 stack_min=444
```

To log it on Linux (opening the port resets the clock):

```bash
stty -F /dev/ttyUSB0 57600 raw -echo -hupcl
while IFS= read -r l; do echo "$(date +%T) $l"; done < /dev/ttyUSB0 | tee clock.log
```

## Memory

ATmega328P: 32 KB flash (30720 B usable next to the 2 KB Optiboot bootloader), 2048 B RAM.

| version | flash used | flash free | RAM used by globals | RAM free for the stack |
|---|---|---|---|---|
| v1.5.1 | 25880 B (84 %) | 4840 B | 1497 B (73 %) | 551 B |
| v2.0 | 29074 B (94 %) | 1646 B | 1122 B (54 %) | 926 B |
| v2.5 | 27302 B (88 %) | 3418 B | 843 B (41 %) | 1205 B |
| v2.5 `DEBUG_BUILD 1` (no holidays) | 23846 B (77 %) | 6874 B | 1026 B (50 %) | 1022 B |

In v1.5.1, `game_time` alone used about 400 bytes of stack. On the real clock, v2's minimum free stack in `big_time` was 444 bytes after an hour.

## Fuses and power supply

Fuses read from the kit's chip: `low=0xFF high=0xDE ext=0xFD`. These are the standard Arduino Uno/Nano Optiboot fuses
(external crystal, 512 B bootloader, **brown-out detection at 2.7 V**).

A 16 MHz ATmega328P is only specified above about 4.5 V. If the 5 V sags slowly, the chip can misbehave or lock up without ever
resetting, which a hot 7805 does when its thermal protection kicks in. The same happens if the supply doesn't drop all the way
to 0 V before power comes back: the power-on reset then doesn't trigger.

- The kit's wall adapter is **not regulated**. It feeds a 7805 (VR1) with no heatsink, while the LED matrix draws up to ~200 mA.
- A stable 5 V supply avoids the problem. USB works well, through the serial adapter's VCC pin or a 5 V supply with JP1 closed and the 7805 removed.
- Raising BOD to 4.3 V (`ext=0xFC`) needs an ISP programmer, because the bootloader cannot change fuses.
