 /*********************************************************************************
 * 
 * DOTKLOK rev. 2.5 (based on rev. 1.5 by Andrew O'Malley, 15 December 2011)
 * Andrew O'Malley, 15 December 2011
 * aomalley_AT_gmail_DOT_com
 *
 * AVAILABLE AS A FULL KIT FROM WWW.AOMALLEY.ORG/DOTKLOK
 * Check www.aomalley.org/dotklok for latest code updates
 * 
 * Animated clock with SURE 24x16 display, based on Electric Window 3
 * 
 * Clock animations by Andrew O'Malley    
 *
 * Display interface from demo16x24.c by Bill Westfield ("WestfW")
 * further modified by Andrew O'Malley
 *
 * Uses RTClib from Adafruit.com
 * Uses Button.h from arduino.cc (by Alexander Brevig)
 * Uses Wire.h from arduino.cc (included w/ Arduino IDE)
 *
 * This code comes with no implied warranty
 * Released under Creative Commons Attribution-ShareAlike (CC BY-SA 3.0) license
 * see http://creativecommons.org/licenses/by-sa/3.0/
 *
/********************************************************************************/


/*** DEFINES AND GLOBAL VARIABLES ***/

// v2.5: DEBUG_BUILD 1 builds the debug mode (B4 held at power-up: debug prints on
// the serial port, screen test). With 0, DEBUG is a constant false and the
// compiler leaves out every "if(DEBUG)" block: more flash for the animations.
#define DEBUG_BUILD 0
#if DEBUG_BUILD
boolean DEBUG=false;           // forced true by pressing B4 during setup
#else
const boolean DEBUG=false;
#endif
const boolean PAUSE=false; // if true, use B5 to pause the clock for taking photographs

int animation=1;
#define ani_max 5

char REV[]="2.5";

#include <avr/pgmspace.h>
#include <avr/wdt.h>
#include <avr/boot.h>
#include <Wire.h>
#include "src/RTClib/RTClib.h"
#include "src/Button/Button.h"
#include "src/ht1632/ht1632.h"
#include "fonts.h"
#include "src/ht1632/font.h"
#include "sprites.h"

/*** BIRTHDAYS, ANNIVERSARIES, NAME DAYS (v2.5) ***
 * The personal data (dates and the language) are in my_data.h, which is NOT
 * in git (.gitignore). Without it my_data_example.h is used. To put your own:
 * copy my_data_example.h to my_data.h (same folder), edit it, compile.
 */
#define BIRTHDAY 0
#define WEDDING  1
#define KISS     2
#define NAMEDAY  3
struct Birthday { uint8_t day, month; uint16_t year; uint8_t kind; char name[12]; };
#if __has_include("my_data.h")
#include "my_data.h"
#else
#include "my_data_example.h"
#endif
#include "lang.h"            // the texts, in the LANGUAGE chosen above
#define N_BIRTHDAYS (sizeof(birthdays) / sizeof(birthdays[0]))
byte special_pending = 0;   // holiday animation to show (specials.ino), run by loop()
byte hol_bday = 0;          // birthdays[] index of today's birthday

/*** RESET DIAGNOSTICS (v2) ***
 * Goal: find out WHY the clock reboots by itself (~ once an hour on v1.5).
 *
 * - diag_capture() runs in .init0, before the C runtime, and saves:
 *     MCUSR  (reset cause; often already cleared by the Arduino bootloader)
 *     r2     (Optiboot >= 5 passes MCUSR there; garbage otherwise)
 *     TCCR0B and DDRB: the sketch sets them (timer0 prescaler, display pins
 *     9-11 as outputs) and ONLY a real hardware reset clears them. If they are
 *     still set at boot, the CPU did not reset: the program jumped to 0x0000,
 *     i.e. it crashed (corrupted stack / return address).
 * - Variables in .noinit survive a reset as long as power stays on: a valid
 *   magic means "warm" boot, an invalid one means power was lost ("cold")...
 * - ...unless a stack overflow overwrote them (they sit right below the free
 *   RAM). So the free RAM is filled with a canary byte: if the magic is broken
 *   but lots of canary bytes are still there, power was NOT lost and the
 *   variables were trashed -> boot type 3.
 * - At a warm boot, the canary bytes never touched = minimum free stack the
 *   previous run ever had (0 = stack overflow).
 */
#define DIAG_MAGIC    0xD07C2000UL
#define DIAG_HOLD_MS  1000  // hold B3+B4 this long to open the diagnostics screen
#define SET_HOLD_MS   1000  // hold B1+B2 this long to open the settings menu
boolean set_lock = false;   // left with B1+B2 held: do not open again until released
#define BOOT_COLD     1  // power was lost (or first power-on)
#define BOOT_WARM     2  // MCU restarted with power on

#if DEBUG_BUILD
#define STACK_CANARY  0xC5
#define DIAG_MIN_CANARIES 64  // random power-on RAM has ~3 of them in 700 bytes

#define BOOT_CORRUPT  3  // MCU restarted with power on, diag variables overwritten (stack overflow?)

extern uint8_t __heap_start;  // end of .bss/.noinit: start of free RAM (no malloc used)

uint32_t diag_magic        __attribute__((section(".noinit")));
uint16_t diag_warm_resets  __attribute__((section(".noinit"))); // resets since last power-on
uint8_t  diag_anim         __attribute__((section(".noinit"))); // animation running at reset
uint8_t  diag_mcusr        __attribute__((section(".noinit"))); // written at every boot by diag_capture()
uint8_t  diag_r2           __attribute__((section(".noinit")));
uint8_t  diag_tccr0b       __attribute__((section(".noinit")));
uint8_t  diag_ddrb         __attribute__((section(".noinit")));

byte     diag_boot_type = BOOT_COLD;
boolean  diag_sw_jump = false;        // true = crash (jump to 0), false = real hardware reset
uint16_t diag_prev_stack_free = 0;

void diag_capture(void) __attribute__((naked, used, section(".init0")));
void diag_capture(void)
{
  __asm__ __volatile__ (
    "sts %0, r2             \n\t"
    "in  __tmp_reg__, %4    \n\t"
    "sts %1, __tmp_reg__    \n\t"
    "in  __tmp_reg__, %5    \n\t"
    "sts %2, __tmp_reg__    \n\t"
    "in  __tmp_reg__, %6    \n\t"
    "sts %3, __tmp_reg__    \n\t"
    : "=m" (diag_r2), "=m" (diag_mcusr), "=m" (diag_tccr0b), "=m" (diag_ddrb)
    : "I" (_SFR_IO_ADDR(MCUSR)), "I" (_SFR_IO_ADDR(TCCR0B)), "I" (_SFR_IO_ADDR(DDRB))
  );
}

// count untouched canary bytes from the bottom of free RAM up
uint16_t stack_untouched()
{
  uint8_t *p = &__heap_start;
  uint8_t *sp = (uint8_t *)SP;
  uint16_t n = 0;
  while (p < sp && *p == STACK_CANARY) { p++; n++; }
  return n;
}

// count canary bytes anywhere in free RAM
uint16_t canary_total()
{
  uint16_t n = 0;
  for (uint8_t *p = &__heap_start; p < (uint8_t *)SP - 32; p++)
    if (*p == STACK_CANARY) n++;
  return n;
}

void stack_paint()
{
  uint8_t *p = &__heap_start;
  uint8_t *end = (uint8_t *)SP - 32; // keep clear of the current frame
  while (p < end) *p++ = STACK_CANARY;
}

// call as the very first thing in setup()
void diag_boot()
{
  MCUSR = 0;        // clear for the next boot
  wdt_disable();    // a watchdog reset leaves the WDT enabled

  diag_sw_jump = (diag_tccr0b != 0) || (diag_ddrb & 0x0E);

  if (diag_magic == DIAG_MAGIC) {
    diag_boot_type = BOOT_WARM;
    diag_warm_resets++;
    diag_prev_stack_free = stack_untouched();
  } else {
    diag_boot_type = (canary_total() >= DIAG_MIN_CANARIES) ? BOOT_CORRUPT : BOOT_COLD;
    diag_magic = DIAG_MAGIC;
    diag_warm_resets = (diag_boot_type == BOOT_CORRUPT) ? 1 : 0;
    diag_anim = 0;
    diag_prev_stack_free = 0;
  }
  stack_paint();
}

#else
// v2.5, normal build: no reset diagnostics, only "power-on or restart with
// power on?", to show the version only after a power-on
uint32_t diag_magic __attribute__((section(".noinit")));
byte     diag_boot_type = BOOT_COLD;

void diag_boot()
{
  if (diag_magic == DIAG_MAGIC)  diag_boot_type = BOOT_WARM;
  else                           diag_magic = DIAG_MAGIC;
}
#endif

#define X_MAX 23          // horizontal display size in pixels (number of screens*24 -1) 23 or 47 or 71
#define Y_MAX 15          // vertical display size in pixels
#define DELAY_MIN 5       // min delay in millis for frame rate in display functions
#define DELAY_MAX 2000    // max delay in millis for frame rate in display functions
#define ASSERT(condition) // ???

#define UP    1
#define DOWN  2
#define LEFT  3
#define RIGHT 4
#define X 0
#define Y 1

#define BUTTON 50 // delay used to "debounce" buttons

// global clock variables

// v2: summer time. The DS1307 always keeps standard time (CET); when
// dst_enabled is set, one hour is added during summer time (EU rule).
// RTC wraps the DS1307 so that every animation reads and sets local time:
// nothing changes twice a year and the clock can be off at the switch.
boolean dst_enabled = false;

// last Sunday of a 31-day month (March or October); dayOfWeek(): 0 = Sunday
uint8_t last_sunday(uint16_t year, uint8_t month)
{
  return 31 - DateTime(year, month, 31).dayOfWeek();
}

// EU rule, expressed in standard time: from the last Sunday of March 02:00
// to the last Sunday of October 02:00 (= 03:00 summer time)
boolean is_summer_time(const DateTime& t)
{
  uint8_t m = t.month();
  if (m < 3 || m > 10) return false;
  if (m > 3 && m < 10) return true;
  uint8_t ls = last_sunday(t.year(), m);
  boolean after = t.day() > ls || (t.day() == ls && t.hour() >= 2);
  return (m == 3) ? after : !after;
}

class LocalRTC {
public:
  uint8_t begin()     { return ds.begin(); }
  uint8_t isrunning() { return ds.isrunning(); }
  DateTime now() {
    DateTime t = ds.now();
    if (dst_enabled && is_summer_time(t)) t = DateTime(t.unixtime() + 3600);
    return t;
  }
  // local time in; in the repeated October hour the first one is assumed
  void adjust(const DateTime& local) {
    DateTime std_t(local.unixtime() - 3600);
    ds.adjust((dst_enabled && is_summer_time(std_t)) ? std_t : local);
  }
  RTC_DS1307 ds;
};
LocalRTC RTC;
DateTime time_now;
DateTime time_prev;

// Button mapping
Button b1 = Button(6,PULLUP);
Button b2 = Button(5,PULLUP);
Button b3 = Button(8,PULLUP);
Button b4 = Button(7,PULLUP);
Button b5 = Button(4,PULLUP);
Button buttons[] = { b1, b2, b3, b4, b5 };

unsigned long int b1_time;
unsigned long int b2_time;
unsigned long int b3_time;
unsigned long int b4_time;

byte display[X_MAX+1][Y_MAX+1];  // AO's display matrix

boolean twelve_hour=false;

// settings kept in the DS1307 battery-backed RAM: they survive power loss
// and do not wear out (unlike the EEPROM). Byte 0 = magic, byte 1 = flags.
#define NV_MAGIC     0xD7
#define NV_TWELVE    0x01
#define NV_DST       0x02
void settings_load()
{
  if (RTC.ds.readnvram(0) != NV_MAGIC) return;   // empty RAM: keep defaults
  uint8_t f = RTC.ds.readnvram(1);
  twelve_hour = f & NV_TWELVE;
  dst_enabled = (f & NV_DST) != 0;
}
void settings_save()
{
  RTC.ds.writenvram(1, (twelve_hour ? NV_TWELVE : 0) | (dst_enabled ? NV_DST : 0));
  RTC.ds.writenvram(0, NV_MAGIC);
}

/*** UTILITY & DISPLAY FUNCTIONS ***/

// debugging tool only:
// used to estimate available mem
// obtainted from arduino.cc forum
// not sure how accurate this is
int availableMemory()
{
  int size = 8192;
  byte *buf;
  while ((buf = (byte *) malloc(--size)) == NULL);
  free(buf);
  return size;
} 

// tests all the pixels on the screen
// used during kit packing to test screens before shipping
void screenTest()
{
  for(int y=0; y<=Y_MAX; y++){
    for(int x=0; x<=X_MAX; x++){
      plot(x, y, 1);
    }
  }
  delay(1000);
  for(int x=0; x<=X_MAX; x++){
    for(int y=0; y<=Y_MAX; y++){
      plot(x, y, 0);
    }
  }
  delay(500);
  ht1632_clear();
}

// shift the display frame left, clears the rightmost column
void shift_display_left() {
  for(int x=0; x<X_MAX; x++){
    for(int y=0; y<=Y_MAX; y++){
      display[x][y]=display[x+1][y];
    }
  }
  for(int y=0; y<=Y_MAX; y++){
    display[X_MAX][y]=0;
  }
}

// shift the display frame right, clears the leftmost column
void shift_display_right() {
  for(int x=X_MAX; x>0; x--){
    for(int y=0; y<=Y_MAX; y++){
      display[x][y]=display[x-1][y];
    }
  }
  for(int y=0; y<=Y_MAX; y++){
    display[0][y]=0;
  }
}

// shift the display frame down, clears the top row
void shift_display_down() {
  for(int x=0; x<=X_MAX; x++){
    for(int y=Y_MAX; y>0; y--){
      display[x][y]=display[x][y-1];
    }
  }
  for(int x=0; x<=X_MAX; x++){
    display[x][0]=0;
  }
}

// shift the display frame up, clears the bottom row
void shift_display_up() {
  for(int x=0; x<=X_MAX; x++){
    for(int y=0; y<Y_MAX; y++){
      display[x][y]=display[x][y+1];
    }
  }
  for(int x=0; x<=X_MAX; x++){
    display[x][Y_MAX]=0;
  }
}

// clear column "col"
// only updates the display buffer, not the actual display
void clear_column(byte col)  
{
  if(col<0 || col>X_MAX) return;

  for(int y=0; y<=Y_MAX; y++){
    display[col][y]=0;
  }
}

// clear row "row"
// only updates the display buffer, not the actual display
void clear_row(byte row)  
{
  if(row<0 || row>Y_MAX) return;

  for(int x=0; x<=X_MAX; x++){
    display[x][row]=0;
  }
}

// update the display based on the (global) display[][] array
void update_display() {
  for(int x = 0; x <= X_MAX; x++) {
    for (int y = 0; y <= Y_MAX; y++) {
      plot(x, y, display[x][y]);
    }
  }
}

void clear_shift_right()
{
  //vw_rx_stop();
  for(int x=X_MAX; x>=0; x--) {
    for(int y=0; y<Y_MAX+1; y++) { 
      display[x][y]=0;
      //update_display();
      //delay(10);
    }
    update_display();
    delay(random(1,250));
  }
  //vw_rx_start();
}

void clear_shift_left()
{
  //vw_rx_stop();
  for(int x=0; x<X_MAX+1; x++) {
    for(int y=0; y<Y_MAX+1; y++) { 
      display[x][y]=0;
      //update_display();
      //delay(10);
    }
    update_display();
    delay(random(1,250));
  }
  //vw_rx_start();
}

void clear_display()
{
  for(int x=0; x<=X_MAX; x++) {
    for(int y=0; y<=Y_MAX; y++) {
      display[x][y]=0;
    }
  }
  //update_display();
  ht1632_clear();
}

void clear_display_buffer()
{
  for(int x=0; x<X_MAX+1; x++) {
    for(int y=0; y<Y_MAX+1; y++) {
      display[x][y]=0;
    }
  }
}

// ANIMATION FUNCTIONS 

// change_animation
// used to check the animation changing buttons
// updates the animation number
boolean change_animation(){

#if DEBUG_BUILD
    diag_heartbeat(); // every animation loop passes through here
#endif

    // v2.5: a holiday/birthday animation is due: the animation returns and
    // loop() shows it
#if !DEBUG_BUILD
    // the debug build has no holiday animations, to make room for the debug code
    if (special_poll()) return true;
#endif

    // v2: B1+B2 held for SET_HOLD_MS (and nothing else) opens the settings menu
    // (v2.5: not again until both are released, after leaving it with them held)
    static unsigned long set_t0 = 0;
    if (set_lock && digitalRead(6) && digitalRead(5))  set_lock = false;
    if (!set_lock && !digitalRead(6) && !digitalRead(5) && digitalRead(7) && digitalRead(8)) {
      if (!set_t0) set_t0 = millis() | 1;
      else if (millis() - set_t0 >= SET_HOLD_MS) {
        set_t0 = 0;
        settings_menu();
        return true;               // the animation redraws from scratch
      }
    }
    else set_t0 = 0;
  
    //if(DEBUG) { Serial.println(F("change_animation: begin")); }

    // v2: B3/B4 act on release, so that holding both for DIAG_HOLD_MS can open
    // the diagnostics screen without changing animation. Pins are read
    // directly (B3 = D8, B4 = D7, active low) to leave the Button objects'
    // edge state untouched for the setting modes (B1/B2 + B3/B4).
    static uint8_t held = 0;          // bit0 = B3, bit1 = B4 seen pressed
    static bool cancel = false;       // B1/B2 involved or combo used: no action
    static unsigned long combo_t0 = 0;
    uint8_t now = (digitalRead(8) ? 0 : 1) | (digitalRead(7) ? 0 : 2);
    if (now) {
      held |= now;
      if (b1.isPressed() || b2.isPressed()) cancel = true;
#if DEBUG_BUILD
      if (now == 3 && !cancel) {
        if (!combo_t0) combo_t0 = millis() | 1;
        else if (millis() - combo_t0 >= DIAG_HOLD_MS) {
          cancel = true;
          diag_show();                // waits for B3/B4 release, then a press
          held = 0; cancel = false; combo_t0 = 0;
          return true;                // the animation redraws from scratch
        }
      }
      else combo_t0 = 0;
#endif
      return false;
    }
    // all released
    if (held) {
      uint8_t h = held;
      bool c = cancel;
      held = 0; cancel = false; combo_t0 = 0;
      delay(BUTTON); // helps debounce buttons
      if (!c && h == 1) {
        animation--;
        if(animation<1)  animation=ani_max; // roll-over
        return true;
      }
      if (!c && h == 2) {
        animation++;
        if(animation>ani_max)  animation=1; // roll-over
        return true;
      }
      // both pressed and released before DIAG_HOLD_MS: ignore
    }
    return false;
}  

// v2: non-blocking wait for the animations. Instead of delay(), poll the
// buttons until "ms" have passed; returns true as soon as change_animation()
// asks for a change (or a settings/diagnostics screen was shown), and the
// animation must then return.
boolean anim_wait(unsigned long ms)
{
  unsigned long t0 = millis();
  do {
    if (change_animation()) return true;
  } while (millis() - t0 < ms);
  return false;
}

// midnight_random()
// used to check if midnight
// and change animation randomly if the B5 (slide switch on back of klok) is activated
boolean midnight_random(){
  
  int prev_anim=animation;
 
  if( b5.isPressed() ){
    if( time_now.hour()==0 && time_prev.hour()==23 ){ 
      if(DEBUG) Serial.print(F("MIDNIGHT RANDOM "));
      while(prev_anim == animation)  animation = random(1,ani_max+1);
      if(DEBUG) Serial.println(animation);
      return true;
    }
  }
 
 return false;
} 

  
// puttime_3x5
// place the time in 3x5 font
void puttime_3x5(int x_hour, int y_hour, int x_min, int y_min, byte hour, byte minute){

  if(twelve_hour){
    if(hour>12)  hour-=12;
    if(hour==0)  hour=12;
  }
  
  // hours
  if(hour/10==1){
    putchar_3x5(x_hour,y_hour,' '); // erase the prev 0
    putchar_3x5(x_hour+1,y_hour,hour/10+48); // slide the 1 over
  }
  else{
    if(twelve_hour)  putchar_3x5(x_hour,y_hour,' ');
    else             putchar_3x5(x_hour,y_hour,hour/10+48);
  }
  
  if(hour%10==1){
    putchar_3x5(x_hour+4,y_hour,' '); // erase the prev 0
    putchar_3x5(x_hour-1+4,y_hour,hour%10+48); // slide the 1 back
  }
  else  putchar_3x5(x_hour+4,y_hour,hour%10+48);

  // minutes
  if(minute/10==1){
    putchar_3x5(x_min,y_min,' '); // erase the prev 0
    putchar_3x5(x_min+1,y_min,minute/10+48); // slide the 1 over
  }
  else  putchar_3x5(x_min,y_min,minute/10+48);

  if(minute%10==1){ 
    putchar_3x5(x_min+4,y_min,' '); // erase the prev 0
    putchar_3x5(x_min-1+4,y_min,minute%10+48); // slide thet 1 back
  }
  else putchar_3x5(x_min+4,y_min,minute%10+48);

} // end function

// puttime_4x7
// place the time in 4x7 font
void puttime_4x7(int x_hour, int y_hour, int x_min, int y_min, byte hour, byte minute){

  // hours
  if(twelve_hour){
    if(hour>12)       hour-=12;
    else if(hour==0)  hour=12;
    
    if(hour>9)  putchar_4x7(x_hour,y_hour,hour/10+48);
    else        putchar_4x7(x_hour,y_hour,' ');
    
    putchar_4x7(x_hour+5,y_hour,hour%10+48);
  }
  else{
    putchar_4x7(x_hour,y_hour,hour/10+48);
    putchar_4x7(x_hour+5,y_hour,hour%10+48);
  }

  // minutes
  putchar_4x7(x_min,y_min,minute/10+48);
  putchar_4x7(x_min+5,y_min,minute%10+48);

} // end function

/*
 * Copy a character glyph from the font_4x7 data structure to
 * the display[][] matirx, with its upper left at the given coordinate
 * This is unoptimized and simply uses plot() to draw each dot.
 */
void bufchar_4x7(byte x, byte y, char c)
{
  byte dots;
  if (c >= 'A' && c <= 'Z' ||
    (c >= 'a' && c <= 'z') ) {
    c &= 0x1F;   // A-Z maps to 1-26
  } 
  else if (c >= '0' && c <= '9') {
    //c = (c - '0') + 27;
    c = (c - '0');
  } 
  else if (c == ' ') {
    c = 10; // space
  }
  for (char col=0; col< 4; col++) {
    dots = pgm_read_byte_near(&font_4x7[c][col]);
    for (char row=0; row < 7; row++) {
      if (dots & (64>>row))   	     // only 7 rows.
        //plot(x+col, y+row, 1);
        display[x+col][y+row]=1;
      else 
        //plot(x+col, y+row, 0);
        display[x+col][y+row]=0;
    }
  }
}

// buftime_4x7
// place the time in 4x7 font into the display[][] matrix
void buftime_4x7(int x_hour, int y_hour, int x_min, int y_min, byte hour, byte minute){

  // hours
  if(twelve_hour){
    if(hour>12)       hour-=12;
    else if(hour==0)  hour=12;
    
    if(hour>9)  bufchar_4x7(x_hour,y_hour,hour/10+48);
    else        bufchar_4x7(x_hour,y_hour,' ');
    
    bufchar_4x7(x_hour+5,y_hour,hour%10+48);
  }
  else{
    bufchar_4x7(x_hour,y_hour,hour/10+48);
    bufchar_4x7(x_hour+5,y_hour,hour%10+48);
  }

  // minutes
  bufchar_4x7(x_min,y_min,minute/10+48);
  bufchar_4x7(x_min+5,y_min,minute%10+48);

} // end function

// puttime_5x12
// place the time in 5x12 font
void puttime_5x12(int x_hour, int y_hour, int x_min, int y_min, byte hour, byte minute){

  // hours
  if(twelve_hour){
    if(hour>12)       hour-=12;
    else if(hour==0)  hour=12;
    
    if(hour>9){
      putchar_5x12(x_hour+3,y_hour,' '); // clears any center characters from single digit 12-hour mode
      putchar_5x12(x_hour,y_hour,hour/10+48);
      putchar_5x12(x_hour+6,y_hour,hour%10+48);
    }
    else{
      putchar_5x12(x_hour,y_hour,' '); // clears double digits before placing centered single digit
      putchar_5x12(x_hour+6,y_hour,' ');
      putchar_5x12(x_hour+3,y_hour,hour%10+48);
    }
    
  }
  else{
    putchar_5x12(x_hour+3,y_hour,' '); // clears any center characters from single digit 12-hour mode
    putchar_5x12(x_hour,y_hour,hour/10+48);
    putchar_5x12(x_hour+6,y_hour,hour%10+48);
  }

  // minutes
  putchar_5x12(x_min,y_min,minute/10+48);
  putchar_5x12(x_min+6,y_min,minute%10+48);

} // end function

// v2.5: one function draws (v = 1) and erases (v = 0) each sprite
void put_sprite(int x, int y, const uint8_t sprite[8], byte v)
{
  for (char col=0; col<= 7; col++) {
    byte dots = pgm_read_byte_near(&sprite[col]);
    for (char row=0; row <= 7; row++)
      if (dots & (128>>row))
        if(x+row>=0 && x+row<=X_MAX && y+col>=0 && y+col<=Y_MAX) plot(x+row, y+col, v);
  }
}


// invader()
// a space invader randomly wanders in and out of the screen
// used in game_time() animation
boolean invader()
{

  int steps=0;
  int x;
  int y;
  int x_inc;
  int y_inc;

  int this_sprite=random(0,2);  
  int start=random(0,4);

  switch(start) {

  case 0:  // start in the upper left corner
    x=-8;
    x_inc=1;
    y=-8;
    y_inc=1;
    break;
  case 1: // start in the upper right corner
    x=X_MAX+1;
    x_inc=-1;
    y=-8;
    y_inc=1;
    break;
  case 2: // start in the lower left corner
    x=-8;
    x_inc=1;
    y=Y_MAX+1;
    y_inc=-1;
    break;
  case 3: // start in the lower right corner
    x=X_MAX+1;
    x_inc=-1;
    y=Y_MAX+1;
    y_inc=-1;
    break;
  } // end switch(start)          

  //while(x>-9 && x<X_MAX+8 && y>-9 && y<Y_MAX+8) {
  while(x>-8 && x<X_MAX+8 && y>-8 && y<Y_MAX+8) {
    if(this_sprite) {
      put_sprite(x,y, sprite_00, 1);
      while( PAUSE && b5.isPressed( )); // pause mode for photos
      if( anim_wait(100) )  return true; // v2: button pressed
      put_sprite(x,y, sprite_00, 0);
      put_sprite(x,y, sprite_01, 1);
      while( PAUSE && b5.isPressed( )); // pause mode for photos
      if( anim_wait(100) )  return true; // v2: button pressed
      put_sprite(x,y, sprite_01, 0);
    }
    else {
      put_sprite(x,y, sprite_02, 1);
      while( PAUSE && b5.isPressed( )); // pause mode for photos
      if( anim_wait(100) )  return true; // v2: button pressed
      put_sprite(x,y, sprite_02, 0);
      put_sprite(x,y, sprite_03, 1);
      while( PAUSE && b5.isPressed( )); // pause mode for photos
      if( anim_wait(100) )  return true; // v2: button pressed
      put_sprite(x,y, sprite_03, 0);
    }

    //if(this_sprite)  put_sprite(x,y, sprite_01, 0);
    //else             put_sprite(x,y, sprite_03, 0);

    if(random(0,2))      x+=x_inc;
    else { 
      if (steps>32) x-=x_inc; 
    }
    if(random(0,2))      y+=y_inc;
    else { 
      if (steps>16) y-=y_inc; 
    }

    steps++;
    //ht1632_clear();
    
  }
  return false;
} // end function invader()

/*
 * Copy a character glyph from the tetris_8x8 data structure to
 * display memory, with its upper left at the given coordinate
 * This is unoptimized and simply uses plot() to draw each dot.
 */
void put_tetris(byte x, byte y, char c, byte v)
{
  for (char col=0; col< 8; col++) {
    byte dots = pgm_read_byte_near(&tetris_8x8[c][col]);
    for (char row=0; row < 8; row++)
      if (dots & (128>>row))  plot(x+col, y+row, v);   // 8 rows
  }
}


boolean tetris_fall(int del){
  
  int x=random(-2,X_MAX-6);
  int y=-8;
  
  int shape=random(0,8);
  
  for(int i=0; i<24; i++){
    put_tetris(x,y,shape,1);
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    if( anim_wait(del) )  return true; // v2: button pressed
    put_tetris(x,y,shape,0);
    y++;
  }
  return false;
}

/*
 * Copy a character glyph from the pacman data structure to
 * display memory, with its upper left at the given coordinate
 * This is unoptimized and simply uses plot() to draw each dot.
 */
void put_pacman(byte x, byte y, char c, byte v)
{
  for (char col=0; col< 12; col++) {
    uint16_t dots = pgm_read_word_near(&pacman_12x12[c][col]);
    for (byte row=0; row < 11; row++)
      if (dots & (1024>>row))  plot(x+col, y+row, v);  // 11 rows
  }
}


// pacman(del)
// pacman eats across the screen from right to left
// used in game_time()
boolean pacman(int del){
  
  int x=X_MAX+1;
  int y=2;
  
  for(int i=0; i<18; i++){
    put_pacman(x,y,0,1);
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    if( anim_wait(del) )  return true; // v2: button pressed
    put_pacman(x,y,0,0);
    put_pacman(x,y,1,1);
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    if( anim_wait(del) )  return true; // v2: button pressed
    put_pacman(x,y,1,0);
    x--;
    put_pacman(x,y,2,1);
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    if( anim_wait(del) )  return true; // v2: button pressed
    put_pacman(x,y,2,0);
    put_pacman(x,y,1,1);
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    if( anim_wait(del) )  return true; // v2: button pressed
    put_pacman(x,y,1,0);
    x--;
  }
  return false;
}
 

// print a number (right aligned, zero padded) with the 3x5 font
void putnum_3x5(byte x, byte y, unsigned int value, byte digits)
{
  for (int i = digits - 1; i >= 0; i--) {
    putchar_3x5(x + 4 * i, y, '0' + (value % 10));
    value /= 10;
  }
}

/*** v2: DATE DISPLAY AND SETTINGS MENU ***/

// one column of a 5x7 glyph from myfont (font.h): A-Z, 0-9, space and '/'
byte glyph_5x7(char c, byte col)
{
  byte i;
  if (c >= 'A' && c <= 'Z')      i = c - 'A' + 1;
  else if (c >= '0' && c <= '9') i = c - '0' + 27;
  else if (c >= '!' && c <= '/') i = c - '!' + 47;  // ! " # $ % & ' ( ) * + , - . /
  else if (c >= ':' && c <= '?') i = c - ':' + 65;  // : ; < = > ?
  else                           i = 0;   // space
  return pgm_read_byte_near(&myfont[i][col]);
}

void put_5x7(byte x, byte y, const char *s)
{
  for (; *s; s++, x += 6)
    for (byte col = 0; col < 5; col++) {
      byte dots = glyph_5x7(*s, col);
      for (byte row = 0; row < 7; row++)  plot(x + col, y + row, (dots & (64 >> row)) ? 1 : 0);
    }
}

// a 3-column slash for the 4x7 digits (rows 0..6)
void put_slash_4x7(byte x, byte y)
{
  for (byte row = 0; row < 7; row++) {
    plot(x,     y + row, row >= 5);
    plot(x + 1, y + row, row >= 2 && row <= 4);
    plot(x + 2, y + row, row <= 1);
  }
}

void put2_4x7(byte x, byte y, byte v)
{
  putchar_4x7(x, y, '0' + v / 10);
  putchar_4x7(x + 5, y, '0' + v % 10);
}

boolean any_button() { return !digitalRead(5) || !digitalRead(6) || !digitalRead(7) || !digitalRead(8); }

const char weekdays[] PROGMEM = STR_WEEKDAYS;  // dayOfWeek(): 0 = Sunday

// big_time interlude: the calendar (weekday, day/month) for 3 s.
// Any button ends it early (the press is then handled by the animation).
void show_date(const DateTime& t)
{
  char s[4];
  memcpy_P(s, weekdays + 3 * t.dayOfWeek(), 3);
  s[3] = '\0';
  ht1632_clear();
  put_5x7(3, 0, s);              // weekday
  put2_4x7(1, 9, t.day());
  put_slash_4x7(11, 9);
  put2_4x7(15, 9, t.month());
  // v2.5: after 2 s the year takes the place of the weekday, for 2 s
  for (int i = 0; i < 400 && !any_button(); i++) {
    if (i == 200) {
      for (byte x = 0; x <= X_MAX; x++)  for (byte y = 0; y < 8; y++)  plot(x, y, 0);
      put2_4x7(2, 0, t.year() / 100);
      put2_4x7(12, 0, t.year() % 100);
    }
    delay(10);
  }
}

uint8_t days_in_month(uint8_t y, uint8_t m)   // y = 0..99 (2000..2099)
{
  if (m == 2) return (y % 4) ? 28 : 29;
  return 30 + ((m ^ (m >> 3)) & 1);
}

#define SET_PAGES   7      // year, month, day, hours, minutes, 12/24 h, summer time
#define SET_BLINK   400
#define SET_DEBOUNCE 5     // ms a button must be stable to count
#define SET_DELAY   400    // ms held before B3/B4 start repeating
#define SET_REPEAT  150    // then one step every SET_REPEAT ms: +-1 the first 4, then +-2, +-3, +-4 (4 each), at most +-5

// v[]: 0 year (0..99), 1 month, 2 day, 3 hour, 4 minute, 5 twelve_hour, 6 dst
void settings_draw(byte page, const int8_t *v, boolean on)
{
  if (page <= 2) {               // dd/mm on top, 20yy below; the edited field blinks
    if (on || page != 2) put2_4x7(1, 1, v[2]); else { putchar_4x7(1, 1, ' '); putchar_4x7(6, 1, ' '); }
    put_slash_4x7(11, 1);
    if (on || page != 1) put2_4x7(15, 1, v[1]); else { putchar_4x7(15, 1, ' '); putchar_4x7(20, 1, ' '); }
    if (on || page != 0) putnum_3x5(5, 9, 2000 + v[0], 4);
    else for (byte i = 0; i < 4; i++) putchar_3x5(5 + 4 * i, 9, ' ');
  }
  else if (page <= 4) {          // hh:mm
    if (on || page != 3) put2_4x7(1, 1, v[3]); else { putchar_4x7(1, 1, ' '); putchar_4x7(6, 1, ' '); }
    plot(12, 3, 1); plot(12, 5, 1);
    if (on || page != 4) put2_4x7(15, 1, v[4]); else { putchar_4x7(15, 1, ' '); putchar_4x7(20, 1, ' '); }
  }
  else if (page == 5) {          // 12 or 24 hours
    put_5x7(3, 0, STR_SET_12_24);
    if (on) put2_4x7(7, 8, v[5] ? 12 : 24); else { putchar_4x7(7, 8, ' '); putchar_4x7(12, 8, ' '); }
  }
  else {                         // summer time on/off
    put_5x7(3, 0, STR_SET_DST);
    put_5x7(6, 8, on ? (v[6] ? STR_YES : STR_NO) : "   ");
  }
  for (byte i = 0; i < SET_PAGES; i++) {   // page indicator on the bottom row
    byte x = 3 + 3 * i;
    plot(x, 15, 1);
    plot(x - 1, 15, i == page);
    plot(x + 1, 15, i == page);
  }
}

// B1 next page, B2 previous page, B3/B4 -/+ (held: repeat, faster and faster),
// B1+B2 together: save and exit (as soon as they have been held SET_HOLD_MS, or
// when released if pressed shortly). The first page is shown at once, while
// B1+B2 (that opened the menu) are still held: they count again once released.

void settings_menu()
{
  static const int8_t lo[SET_PAGES] = { 0,  1,  1,  0,  0, 0, 0 };
  static const int8_t hi[SET_PAGES] = { 99, 12, 31, 23, 59, 1, 1 };
  DateTime t = RTC.now();
  int8_t v[SET_PAGES] = { (int8_t)(t.year() - 2000), (int8_t)t.month(), (int8_t)t.day(),
                          (int8_t)t.hour(), (int8_t)t.minute(), twelve_hour, dst_enabled };
  byte page = 0, held = 0, prev = 0x03, raw_prev = 0x03, ticks = 0;
  boolean on = true, redraw = true, armed = false;
  unsigned long blink_t = millis(), repeat_t = 0, raw_t = millis(), both_t = 0;

  ht1632_clear();

  while (1) {
    // debounce: a change counts only once the buttons are stable for SET_DEBOUNCE ms
    byte raw = (!digitalRead(6)) | (!digitalRead(5) << 1) | (!digitalRead(8) << 2) | (!digitalRead(7) << 3);
    if (raw != raw_prev) { raw_prev = raw;  raw_t = millis(); }
    byte now = (millis() - raw_t >= SET_DEBOUNCE) ? raw : prev;
    if (!now)  armed = true;     // B1+B2 that opened the menu are released

    // B3/B4: change the value; held, it repeats and speeds up
    if ((now & 0x0C) && (!(prev & 0x0C) || (long)(millis() - repeat_t) >= 0)) {
      ticks = (prev & 0x0C) ? min(ticks + 1, 16) : 0;
      repeat_t = millis() + (ticks ? SET_REPEAT : SET_DELAY);
      int n = hi[page] - lo[page] + 1;
      int step = (n < 10) ? 1 : 1 + ticks / 4;      // +-1, +-2 after 4 steps, +-3 after 8 ... at most +-5
      if (!(now & 0x08))  step = n - step;          // B3: back (wrapping around)
      v[page] = lo[page] + (v[page] - lo[page] + step) % n;
      on = true; blink_t = millis(); redraw = true;
    }
    if (!(now & 0x0C))  ticks = 0;
    // B1+B2 held SET_HOLD_MS: save and exit at once, without waiting for the release
    if (armed && (now & 0x03) == 0x03) {
      if (!both_t)  both_t = millis() | 1;
      else if (millis() - both_t >= SET_HOLD_MS) { set_lock = true;  break; }
    }
    else both_t = 0;
    // B1/B2: act on release, so that pressing both means "exit"
    if (armed && (now & 0x03)) held |= now & 0x03;
    else if (held && !(now & 0x03)) {
      if (held == 0x03) break;
      page = (held == 0x01) ? (page + 1) % SET_PAGES : (page + SET_PAGES - 1) % SET_PAGES;
      held = 0; on = true; blink_t = millis();
      ht1632_clear(); redraw = true;
    }
    prev = now;

    byte dim = days_in_month(v[0], v[1]);
    if (v[2] > dim) { v[2] = dim; redraw = true; }
    if (millis() - blink_t >= SET_BLINK) { on = !on; blink_t = millis(); redraw = true; }
    if (redraw) { settings_draw(page, v, on); redraw = false; }
  }

  // save: rewrite the RTC only if something about the time changed
  DateTime cur = RTC.now();      // still with the old summer-time setting
  boolean tchg = v[3] != t.hour() || v[4] != t.minute();
  boolean dchg = v[0] != t.year() - 2000 || v[1] != t.month() || v[2] != t.day();
  boolean dstchg = v[6] != dst_enabled;
  twelve_hour = v[5];
  dst_enabled = v[6];
  settings_save();
  if (tchg || dchg || dstchg)
    RTC.adjust(DateTime(2000 + v[0], v[1], v[2],
                        tchg ? v[3] : cur.hour(), tchg ? v[4] : cur.minute(), tchg ? 0 : cur.second()));
  delay(BUTTON);
  ht1632_clear();
}

#if DEBUG_BUILD
// diagnostics screen about the last boot, opened by holding B3+B4 for 1 s
// (see change_animation) and closed by pressing any of B1-B4
//   row 1:  T RRR   T   = boot type: 1 cold (power lost), 2 warm, 3 warm + diag data overwritten
//                   RRR = warm resets since power-on
//   row 2:  SSS AA  SSS = min free stack bytes in the previous run (0 = stack overflow) [T=2 only]
//                   AA  = animation that was running when it reset                      [T=2 only]
//   row 2 when T=1 or 3:  TT DDD  = TCCR0B and DDRB at boot (decimal, both 0 after a clean power-on)
//   row 3:  MM  J   MM  = MCUSR (1 power-on, 2 reset pin, 4 brown-out, 8 watchdog; 0 = cleared by bootloader)
//                   J   = 1 crash (program jumped to 0, no real reset), 0 real hardware reset
void diag_show()
{
  ht1632_clear();
  putnum_3x5(0,  0, diag_boot_type, 1);
  putnum_3x5(8,  0, diag_warm_resets, 3);
  if (diag_boot_type == BOOT_WARM) {
    putnum_3x5(0,  6, diag_prev_stack_free, 3);
    putnum_3x5(16, 6, diag_anim, 2);
  }
  else {
    // cold boot: raw TCCR0B / DDRB at boot (both 0 after a clean power-on)
    putnum_3x5(0,  6, diag_tccr0b, 2);
    putnum_3x5(12, 6, diag_ddrb, 3);
  }
  putnum_3x5(0,  11, diag_mcusr, 2);
  putnum_3x5(16, 11, diag_sw_jump ? 1 : 0, 1);

  // shown on demand (B3+B4 held): wait until every button is released,
  // then for a press and release of any of B1-B4 (pins 5..8, active low)
  while (!digitalRead(5) || !digitalRead(6) || !digitalRead(7) || !digitalRead(8));
  delay(BUTTON);
  while (digitalRead(5) && digitalRead(6) && digitalRead(7) && digitalRead(8));
  delay(BUTTON);
  while (!digitalRead(5) || !digitalRead(6) || !digitalRead(7) || !digitalRead(8));
  delay(BUTTON);
  ht1632_clear();
}

// one line per minute on the serial port: if the clock resets while logging,
// the last heartbeat tells what it was doing
#define HEARTBEAT_MS 60000UL
void diag_heartbeat()
{
  static unsigned long last = 0;
  if (millis() - last < HEARTBEAT_MS) return;
  last = millis();
  Serial.print(F("hb up="));      Serial.print(millis() / 1000);
  Serial.print(F("s rtc="));      Serial.print(time_now.hour());
  Serial.print(':');              Serial.print(time_now.minute());
  Serial.print(':');              Serial.print(time_now.second());
  Serial.print(F(" anim="));      Serial.print(animation);
  Serial.print(F(" stack_min=")); Serial.println(stack_untouched());
}

void diag_print()
{
  Serial.print(F("boot type="));
  Serial.print(diag_boot_type);
  Serial.print(diag_boot_type == BOOT_COLD ? F(" COLD (power lost)") :
               diag_boot_type == BOOT_WARM ? F(" WARM (power on)") : F(" WARM, diag vars overwritten"));
  Serial.print(F("  warm resets=")); Serial.print(diag_warm_resets);
  Serial.print(F("  MCUSR=0x")); Serial.print(diag_mcusr, HEX);
  Serial.print(F("  r2=0x")); Serial.print(diag_r2, HEX);
  Serial.print(F("  TCCR0B=0x")); Serial.print(diag_tccr0b, HEX);
  Serial.print(F("  DDRB=0x")); Serial.print(diag_ddrb, HEX);
  Serial.println(diag_sw_jump ? F("  -> CRASH (jump to 0)") : F("  -> hardware reset"));
  // fuses: BODLEVEL (efuse bits 2..0) 7=BOD off, 6=1.8V, 5=2.7V, 4=4.3V
  uint8_t efuse = boot_lock_fuse_bits_get(GET_EXTENDED_FUSE_BITS);
  Serial.print(F("fuses: low=0x"));  Serial.print(boot_lock_fuse_bits_get(GET_LOW_FUSE_BITS), HEX);
  Serial.print(F(" high=0x"));       Serial.print(boot_lock_fuse_bits_get(GET_HIGH_FUSE_BITS), HEX);
  Serial.print(F(" ext=0x"));        Serial.print(efuse, HEX);
  switch (efuse & 0x07) {
    case 7:  Serial.println(F("  BOD DISABLED")); break;
    case 6:  Serial.println(F("  BOD 1.8V (too low for 16 MHz)")); break;
    case 5:  Serial.println(F("  BOD 2.7V")); break;
    case 4:  Serial.println(F("  BOD 4.3V")); break;
    default: Serial.println(F("  BOD ?")); break;
  }
  if (diag_boot_type == BOOT_WARM) {
    Serial.print(F("previous run: min free stack=")); Serial.print(diag_prev_stack_free);
    Serial.print(F(" bytes, animation=")); Serial.println(diag_anim);
  }
}
#endif

/***********************************************************************
 * traditional Arduino sketch functions: 
 and loop.
 ***********************************************************************/

void setup() 
{
  diag_boot(); // must be first: reads reset cause and previous-run stack usage

  // init the button inputs
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
  pinMode(7, INPUT);
  pinMode(8, INPUT);
  digitalWrite(4, HIGH);       
  digitalWrite(5, HIGH);
  digitalWrite(6, HIGH);
  digitalWrite(7, HIGH);
  digitalWrite(8, HIGH);

  // debug mode forced by B4 pressed during start up
#if DEBUG_BUILD
  if(!digitalRead(7))  DEBUG=true;
#endif
  
#if DEBUG_BUILD
  Serial.begin(57600);
  Serial.print(F("DOTKLOK ")); Serial.println(REV);
  diag_print();
  // v2: the serial port stays open, a heartbeat line is printed every minute
  if(DEBUG)  Serial.println(F("DEBUG true"));
#endif

  // display screen setup, software version display, (and test)
  ht1632_setup();
  ht1632_clear();
  if (diag_boot_type == BOOT_COLD) {
    // normal power-on: show the version for a second.
    // After a restart with power on, go straight back to the clock:
    // (debug build: the diagnostics are shown by holding B3+B4 for 1 s)
    putchar_3x5(7, 5, REV[0]);
    putchar_3x5(13, 5, REV[2]);
    plot(11, 9, 1);
    delay(1000);
    ht1632_clear();
  }
  if(DEBUG)  screenTest();
  
  // general set up
  //pinMode(13, OUTPUT);
  randomSeed(analogRead(0));

  // RTC setup
  Wire.begin();
  // without a timeout a glitch on the I2C bus can hang the clock forever
  Wire.setWireTimeout(25000, true);
  RTC.begin();
  settings_load();

  if (!RTC.isrunning()) {
    // the DS1307 oscillator was stopped: it lost power with no (or a flat)
    // backup battery, so time, date and settings are gone
#if DEBUG_BUILD
    Serial.println(F("RTC was stopped (backup battery?): time set to compile time"));
#endif
    // following line sets the RTC to the date & time this sketch was compiled
    RTC.adjust(DateTime(__DATE__, __TIME__));
  }
  else { 
    if(DEBUG) Serial.println(F("RTC is running.")); 
  }
  
  // test buttons
  /*
  while( b5.isPressed() ){
    for(int i=0; i<4; i++){
      if( buttons[i].isPressed() )  plot(i,0,1);
      else                          plot(i,0,0);
    } 
  } */
  
} // end setup()  

void loop()
{    
  // all time and button checking handled in animation fucntions
  // main loop just handles animation number (init. to 1)
  
  // bound the animation number
  //animation = constrain(animation,1,ani_max);
  //if(DEBUG)  animation=6; // used to force any animation during testing/debugging
#if !DEBUG_BUILD
  // v2.5: holiday / birthday animation requested by special_poll()
  if (special_pending) {
    byte what = special_pending;
    special_pending = 0;
    special_show(what);
  }
#endif


#if DEBUG_BUILD
  diag_anim = animation; // remembered across a warm reset
#endif

#if DEBUG_BUILD
  if(DEBUG) {
    Serial.print(F("loop / animation: ")); Serial.print(animation);
    Serial.print(F("  min free stack so far: ")); Serial.println(stack_untouched());
  }
#endif

  // run the clock animation
  switch(animation) {
  case 1:
    big_time();
    break;
  case 2:
    basic_date_time();
    break;
  case 3:
    game_time();
    break;
  case 4:
    pong_time();
    break;
  case 5:
    analog_dot_time();
    break;
  } // end switch(animation)

} // end main loop

