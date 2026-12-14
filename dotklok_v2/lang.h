/*** LANGUAGES (v2.5) ***
 * Every text the clock shows, one block per language. LANGUAGE is set in
 * my_data.h (or my_data_example.h); without it the clock speaks Italian.
 * To add a language: add a LANG_xx number, copy the LANG_EN block, translate
 * it and set LANGUAGE to LANG_xx in my_data.h.
 * The 5x7 font has capitals A-Z, digits, space and ! " # $ % & ' ( ) * + , - . / : ; < = > ?
 * Fixed lengths: weekdays 3 letters each (Sunday first), the settings labels
 * 3 letters, ON/OFF at most 3 letters (pad with spaces to the same length).
 */
#define LANG_IT 0
#define LANG_EN 1

#ifndef LANGUAGE
#define LANGUAGE LANG_IT
#endif

#if LANGUAGE == LANG_EN
#define STR_WEEKDAYS    "SUNMONTUEWEDTHUFRISAT"
#define STR_SET_12_24   "HRS"                  // settings: 12 or 24 hours
#define STR_SET_DST     "DST"                  // settings: summer time
#define STR_YES         "ON "
#define STR_NO          "OFF"
#define STR_NEW_YEAR    "HAPPY "               // + year + "!"
#define STR_BIRTHDAY    "HAPPY BIRTHDAY "      // + name [+ years] + "!"
#define STR_WEDDING     "HAPPY ANNIVERSARY "
#define STR_NAMEDAY     "HAPPY NAME DAY "
#define STR_YEAR        " YEAR"                // 1 year
#define STR_YEARS       " YEARS"               // n years
#define STR_KISS_SINCE  " SINCE OUR FIRST KISS" // <n> years since our first kiss!
#define STR_KISS        "OUR FIRST KISS"       // year unknown
#define STR_SPRING      "WELCOME SPRING!"      // change of season
#define STR_SUMMER      "WELCOME SUMMER!"
#define STR_AUTUMN      "WELCOME AUTUMN!"
#define STR_WINTER      "WELCOME WINTER!"
#else  // LANG_IT
#define STR_WEEKDAYS    "DOMLUNMARMERGIOVENSAB"
#define STR_SET_12_24   "ORA"
#define STR_SET_DST     "LEG"                  // ora legale
#define STR_YES         "SI"
#define STR_NO          "NO"
#define STR_NEW_YEAR    "BUON "
#define STR_BIRTHDAY    "AUGURI "
#define STR_WEDDING     "BUON ANNIVERSARIO "
#define STR_NAMEDAY     "BUON ONOMASTICO "
#define STR_YEAR        " ANNO"
#define STR_YEARS       " ANNI"
#define STR_KISS_SINCE  " DAL PRIMO BACIO"
#define STR_KISS        "PRIMO BACIO"
#define STR_SPRING      "BENVENUTA PRIMAVERA!"
#define STR_SUMMER      "BENVENUTA ESTATE!"
#define STR_AUTUMN      "BENVENUTO AUTUNNO!"
#define STR_WINTER      "BENVENUTO INVERNO!"
#endif
