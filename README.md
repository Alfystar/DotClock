# DotClock (Revived & Updated)

This repository hosts the updated source code for **DotClock**, a project originally sold as a kit by **Futura Elettronica** around 2010.

**Original Kit Link:** [Green DotKlok - Orologio grafico open source in kit](https://futuranet.it/prodotto/green-dotklok-orologio-grafico-open-source-in-kit/?srsltid=AfmBOoqs3nGMRwuUKGwalFc5PS1Uy_rpsKbot0OiX9l41AWXvPMcMLwY)

## Project History

I am a maker who bought this kit years ago. Recently, I had to replace the ATmega microcontroller. Since I couldn't find the original code online anymore, I contacted the company, and they were kind enough to send it to me. They also gave me permission to publish the code here to update it for modern standards.

This is version **1.5.1**, updated from the original version 1.5.

## Compatibility

The code has been modernized to work with **Arduino IDE V2**.

**Tested Configuration:**
*   Version: 2.3.7
*   Date: 2025-12-17T16:01:58.874Z
*   CLI Version: 1.3.1

### Changes Made
*   **Libraries:** Updated `Wire` library usage to match modern methods.
*   **Headers:** Replaced `WProgram.h` with `Arduino.h`.
*   **Compiler Compliance:** Added `const` to variables intended for ROM (PROGMEM) to satisfy modern compiler requirements.
*   **General:** Various fixes to ensure successful compilation and execution on the current platform.

## Installation

To use this code, you must manually install the included libraries:

1.  Download this repository.
2.  Locate the `libraries` folder inside.
3.  Copy the contents of this `libraries` folder.
4.  Paste them into your Arduino sketchbook's `libraries` directory (e.g., `~/Documents/Arduino/libraries` or similar depending on your OS).
5.  Restart the Arduino IDE.
6.  Open `DotClock.ino` and upload it to your board.

## Documentation

For more details on the original project design and functionality, please refer to the file **`Rivista Futura Grop DotClock.pdf`** included in this repository.

## Contributing

Anyone who wants to improve this project is welcome to contribute! Please submit a **Pull Request** with your changes.

## Credits

*   **Original Project:** Futura Elettronica
*   **Original Code:** Andrew O'Malley
*   **Updates:** Alfy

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
