/*** EXAMPLE DATES: used when my_data.h does not exist.
 * To use your own: copy this file to my_data.h and edit the list below.
 *
 * BIRTHDAYS, ANNIVERSARIES, NAME DAYS (v2.5) ***
 * On these days, every 5 minutes: a gift opens, something comes out of it,
 * the wishes scroll by and a cake appears:
 *   BIRTHDAY:  a beating heart,   "AUGURI <NAME> <N> ANNI!"
 *   WEDDING:   a sparkling ring,  "BUON ANNIVERSARIO <NAME> <N> ANNI!" (name can be "")
 *   KISS:      a tulip,           "<NAME> <N> ANNI DAL PRIMO BACIO!"   (name can be "")
 *   NAMEDAY:   two balloons,      "BUON ONOMASTICO <NAME>!"           (year not used)
 * { day, month, year, kind, "NAME" }
 * Name in capitals (A-Z, space, & - ' . also work), at most 11 characters.
 * Year = birth, wedding or first kiss year; 0 = unknown, the years are not shown.
 * Two or more dates on the same day (e.g. twins): each time one of them is
 * picked at random. Or write a single entry with both names, e.g. "ANNA & LUCA".
 * A birthday on the day the season changes: one or the other, at random.
 */
// the language of the texts on the display: LANG_IT or LANG_EN (see lang.h)
#define LANGUAGE LANG_IT

const Birthday birthdays[] PROGMEM = {
  { 10,  1, 1990, BIRTHDAY, "MARIO" },
  { 20,  5, 1990, BIRTHDAY, "MARIA" },
  { 10,  6, 2020, WEDDING,  "ROSSI" },
  {  1,  3, 2010, KISS,     "ROSSI" },
  { 19,  3,    0, NAMEDAY,  "MARIO" },
};
