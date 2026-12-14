# Changelog

## v2.5

Animations reorganised: five clock animations, all showing date and time, plus holiday and birthday animations.
All of them, with animated previews, in [docs/ANIMATIONS.md](docs/ANIMATIONS.md).

- **Removed** float_time, seconds_time, percent_time, column_time, random_dot_time, binary_year_time and scroll_time
  (with the Italian word tables and `scroll_text`), and the dead code (basic_time, morse_time, relative_column_time,
  accumulator_time). They are in the `v2.0` tag. Animations are now 1 big_time, 2 basic_date_time, 3 game_time,
  4 pong_time, 5 analog_dot_time.
- **big_time**: the seconds as a line going around the digits: the first 30 s it grows left to right on the top row,
  the last 30 s it goes on right to left on the bottom row (the whole width in 24 h; x 1–22 in 12 h, where the bottom corners are the AM/PM dots).
- **basic_date_time** redrawn: `dd|mm` (a 3-pixel vertical bar between them) above the time in 4x7 digits; every 10 s the year
  replaces it for 2 s. The seconds run around the edge of the screen (76 dots in a minute, clockwise). The month/day setting
  with B1/B2 + B3/B4 is gone: the date is set in the settings menu.
- **game_time** and **pong_time**: the calendar (weekday, day/month) for 3 s once a minute, at second 30.
- **game_time**: during a holiday the time is eaten by a themed sprite (Santa's sleigh, the same as the Christmas animation, rocket, Befana, bunny, ghost or bat, cake).
- **pong_time**: dashed net in the middle; no more floating point (`ball_delay*3/4`).
- **analog_dot_time** redrawn: real hands (to the minute) inside 12 hour dots, a seconds dot just inside them,
  day and month on the right.
  The second-30 big calendar is gone (the date is always on screen).
- **Holiday animations** (`specials.ino`), every 5 minutes for about 10 s, over any animation;
  any button stops them:
  - Christmas (1–30 December): Santa's sleigh in the falling snow, in a starry sky or in front of the moon, tree with twinkling lights
    and the time, nativity under a lean-to with the comet crossing the sky;
  - New Year (31 December, 1 January): fireworks and "BUON <year>!" ("HAPPY <year>!"); on the 31st at 23:59:50 a countdown;
  - Befana (2–6 January);
  - Easter, Catholic and Orthodox (both computed), from two weeks before Easter to Easter Monday: bunny, egg with the time;
  - Halloween (25 October – 1 November): pumpkin and bat, ghost.
- **Birthdays**: table `birthdays[]` in `dotklok_v2.ino` (day, month, year, name). On the day, every 5 minutes: a gift
  whose lid is lifted, a beating heart with firecrackers on the sides, "AUGURI <NAME> <AGE> ANNI!" ("HAPPY BIRTHDAY <NAME> <AGE> YEARS!"), a cake.
- **Wedding anniversaries** in the same table (`WEDDING`): a ring comes out of the gift, "BUON ANNIVERSARIO <N> ANNI!" ("HAPPY ANNIVERSARY ...").
  **First kiss** (`KISS`): a tulip opens, "<NAME> <N> ANNI DAL PRIMO BACIO!" ("<NAME> <N> YEARS SINCE OUR FIRST KISS!"). **Name days** (`NAMEDAY`): two balloons,
  "BUON ONOMASTICO <NAME>!" ("HAPPY NAME DAY <NAME>!").
- The dates and the language are in `my_data.h` (not in git); without it the anonymous `my_data_example.h` is used
  (`__has_include`).
- **Languages**: every text on the display is in `lang.h`, Italian (`LANG_IT`, default) and English (`LANG_EN`);
  `#define LANGUAGE` in `my_data.h` chooses. "1 ANNO" / "1 YEAR" in the singular.
- The debug build (`DEBUG_BUILD 1`) leaves out the holiday and birthday animations to make room for the debug code.
- Christmas: a **snowman** waving under the snow, in the middle of the screen, with snow on the ground.
- The 5x7 font: `&` was drawn as a 4; the punctuation `! " # $ % & ' ( ) * + , - . / : ; < = > ?` can now be used in names.
- **game_time**: the seconds run around the edge of the screen, as in basic_date_time.
- The calendar (big_time, game_time, pong_time) shows the year in place of the weekday after 2 s (4 s in all).
- The reset diagnostics (B3+B4 screen, serial log, heartbeat, stack canary) are built only with `DEBUG_BUILD 1`.
  The normal build keeps only "power-on or restart?" (the version is shown only after a power-on) and has no serial
  output: about 3.4 KB less flash and 200 B less RAM than the debug build.
- `DEBUG_BUILD` (default 0): the debug mode (B4 at power-up, debug prints, screen test) is built only when it is 1;
  otherwise `DEBUG` is a constant false and the compiler leaves that code out (~400 B of flash).
- Flash freed by factoring: big_time's four digit-scrolling copies are one loop (`big_slots()`), its hour/minute
  setting is one block; pong's two scoring blocks are one, its four paddle blocks are `pong_paddle()` (~1.2 KB).
- **Change of season** (`HOL_SEASON`): on the day of an equinox or solstice, every 5 minutes, an animation and
  "BENVENUTA PRIMAVERA!" / "BENVENUTA ESTATE!" / "BENVENUTO AUTUNNO!" / "BENVENUTO INVERNO!" ("WELCOME SPRING!"...):
  tulips growing and a butterfly; sun, sea and a sailboat; a tree losing its leaves; snow, the sun and two snowmen being built.
  The day comes from an integer fit of Meeus' equinoxes and solstices (Italian time, 2000–2099: one year off by a day).
- **Precedence**: birthdays and the change of season win over every holiday; a birthday on a season day, or more
  birthdays on the same day, are picked at random each time.
- **Easter**: Good Friday the Golgotha (three crosses, the sun going down behind the hill); Easter Sunday and Monday the
  tomb (the stone rolls away, the risen Jesus comes out from inside the tomb, on the left, and waves in the doorway). Bunny and egg on the other days.
- **Christmas**: two snowmen throwing snowballs at each other.
- **pong_time**: when a player scores, a mascot comes in from that player's side and hops across the field: the
  holiday's game_time sprite, or by season a tulip, a beach umbrella, a mushroom, a snowman. `game_cross()` and the
  mascot share `sprite_cross()`. Not in the debug build.
- Sprites can be drawn mirrored (`put_bmpf()`, `FLIP_H` / `FLIP_V`): the mascots, Santa's sleigh and the rocket look
  where they go; game_time's bunny is the Easter bunny mirrored, no longer a second copy.
- Easter bunny: it hops on the meadow past two tulip buds (`fb_ground()` and the tulip sprite, reused).
- **Settings menu**: it opens as soon as B1 + B2 have been held 1 s (no need to release them first), and in the same
  way B1 + B2 held 1 s save and exit at once; buttons debounced
  (5 ms); B3 / B4 held repeat every 150 ms after 0.4 s, ±1 for 4 steps, then ±2, ±3, ±4 for 4 steps each, then ±5; past the maximum it wraps to the minimum and back.
- Sprites symmetric left-right (36 of 55) keep only their left half in `sprites.h` (`SYM_HALF`); `put_bmpf()` mirrors the rest.
- Flash: the frame buffer helpers take 8-bit coordinates, the static backgrounds (tomb, crosses, tree) are sprites,
  invader, tetris and pac-man draw and erase with one function each: the normal build is at 99 % (30514 B).
- `sprites.h` is generated by `docs/animations.py --header` from the same drawings as the documentation GIFs.
- Version shown at boot: "2.5". The diagnostics animation numbers (AA) changed: see docs/DIAGNOSTICS.md.

## v2.0 (tag `v2.0`)

Goal: find and fix why v1.5 restarts by itself about once an hour (see [docs/DIAGNOSTICS.md](docs/DIAGNOSTICS.md)).

- **Settings menu** (B1 + B2 held 1 s): year, month, day, hours, minutes, 12/24 h, summer time. B1/B2 move between pages,
  B3/B4 change the value, B1 + B2 together save and exit. Replaces the old B1+B2 combinations (12/24 h in big_time, year in basic_date_time).
- **Summer time** (EU rule): the DS1307 keeps standard time and the firmware adds one hour when needed (`LocalRTC` wraps the RTC).
- Settings saved in the DS1307 battery-backed RAM (`readnvram()`/`writenvram()` added to RTClib), not in the EEPROM.
- **analog_dot_time**: once a minute (second 30) a big calendar for 3 s: day in 5x12, month and year on the side.
  Also fixed the out-of-bounds read `mins[X][-1]` at minute 4.
- big_time: setting the minutes with B2 + B3/B4 now resets the seconds to 0 (as setting the hours already did).
- **big_time**: once a minute (second 30) the calendar (weekday, day/month) for 3 s.
- **scroll_time in Italian**, with a third sentence for the date ("oggi e' domenica 13 dicembre 2026."). Its words moved
  from RAM to flash: 266 B of RAM freed.
- **Animations no longer block the buttons**: every `delay()` in the animations (big_time digit scrolling, pong,
  game_time and its invader/tetris/pacman sprites, scroll_text) is now `anim_wait()`, which polls `change_animation()`
  until the time is up and makes the animation return as soon as a change is requested.
- At boot, a stopped DS1307 (lost power with no or a flat backup battery) is always reported on the serial port.
- Sketch moved to `dotklok_v2/`. Its libraries (Button, RTClib, ht1632) are bundled in `src/` and can be changed freely.
- **Boot diagnostics.** The clock now records why it last restarted:
  - power lost, or reset with power on;
  - firmware crash (jump to 0) or hardware reset;
  - minimum free stack in the previous run, and the animation running at the time;
  - fuses / BOD level.

  This is shown on the display by holding B3 + B4 for 1 s and printed on the serial port (57600 baud) at boot.
  A heartbeat line is printed every minute.
- Boot: the version is shown for 1 s only after a power-on. After a restart with power on the clock starts again immediately.
- B3/B4 change animation on release, so that holding both for 1 s opens the diagnostics screen without changing animation.
- `game_time`: its `byte[24][16]` work buffer is now a 48-byte bitmap. It used 384 of the ~550 bytes left for the stack.
- `scroll_time`: text buffer 30 → 40 bytes. "it's twenty five past midnight." overflowed it at 00:25. Removed an unused `String`.
- Serial strings moved to flash with `F()`.
- I²C: `Wire.setWireTimeout()`, so a bus glitch can no longer hang the clock.
- RTClib:
  - `now()` returns the last valid reading if the I²C read fails or gives out-of-range values;
  - `isrunning()` no longer resets the time to the compile date when there is a bus error.
- After a power-on, the diagnostics screen shows TCCR0B/DDRB as found at boot, to spot a dirty power-up.
- Version shown at boot: "2.0".

## v1.5.1 — 2026-01

The original 1.5 code, updated only so it builds on Arduino IDE 2 (tested with 2.3.7):

- `WProgram.h` → `Arduino.h`
- `Wire.send()/receive()` → `Wire.write()/read()`
- `const` on PROGMEM data, `prog_uint8_t/prog_uint16_t` → `uint8_t/uint16_t`

---

## Original revisions (Andrew O'Malley)

> The following is the content of the original `readme.txt` file included with the source code (Rev 1.5), formatted for readability.

### DOTKLOK rev 1.5
**Andrew O'Malley, 15 Dec. 2011**
* aomalley_AT_gmail_DOT_com
* www.aomalley.org/dotklok

#### Animations Included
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

#### Changes
*   Removed `relative_column_time`, `morse_time`, and `accumulator_time` to make room for `scroll_time` (and `fonts.h`)

#### To Improve
*   Make generic function for characters/fonts (`putchar_3x5`, `putchar_4x7`, etc.)
*   Make brightness adjustment work with just B1 and B2 (currently only seems to work correctly with B1 combined with B3/B4)

#### Known Issues
*   Minor, occasional button bounces
*   DEBUG mode now crashes in `game_time` (not really an issue for the casual user but could affect developers), probably a memory error due to invoking the serial library

#### Installation and Uploading Notes (Original)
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

#### Previous Revisions

##### DOTKLOK rev 1.4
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

##### DOTKLOK rev 1.3
*Andrew O'Malley, 26 April 2011*

**Changes:**
*   Replaced `basic_time` with `big_time` (same functionality, just a bigger font to make it more distinct from `game_time`)
*   Added brightness control (accessed in `seconds_time`, hold B1 and use B3/B4 to adjust)

##### DOTKLOK rev 1.2
*Andrew O'Malley, 16 March 2011*

**Changes:**
*   Updated `ht1632_setup` and plot functions to work w/ new Sure displays w/ HT1632C drivers
*   Changed `game_time` so that an enemy only appears 50% of time, w/ fading update other 50%
*   Cleaned up digit calculation in `seconds_time`
*   Fixed handling of `midnight_random` in `morse_time` for proper behaviour

##### DOTKLOK rev 1.1
*Andrew O'Malley, 13 February 2011*

**Changes:**
*   Added `game_time`, `morse_time`, and `analog_dot_time` animations
*   Updated `midnight_random` to eliminate false triggers w/ `pong_time`
*   Changed where `pong_time` checks `midnight_random` for smoother transition at midnight
*   Added software version display to screen on power up (for 1 sec)
*   Reorganised tabs (in Arduino IDE)

##### DOTKLOK rev 1.0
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
