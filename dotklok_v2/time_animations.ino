// TIME ANIMATION FUNCTIONS (v2.5: big_time, basic_date_time, game_time, pong_time, analog_dot_time;
// the others are in the v2.0 tag)

// big_time()
// put the time in 5x12 font in the middle of the screen
// can set time in the mode, and change 12/24 hour mode
// 12 h: a dot in the bottom left corner = AM, bottom right = PM; 24 h: no dots
void ampm_dot(){
  boolean pm = time_now.hour() >= 12;
  plot(0, 15, twelve_hour && !pm);
  plot(23, 15, twelve_hour && pm);
}

// v2.5: the four big_time digit slots of a time: glyph (0-9, 10 = none) and x.
// In 12 h mode a one-digit hour is drawn alone, centered at x=3.
void big_slots(byte h, byte m, byte *c, byte *x){
  if(twelve_hour){ h %= 12; if(!h) h = 12; }
  c[0]=h/10; c[1]=h%10; c[2]=m/10; c[3]=m%10;
  x[0]=0;    x[1]=6;    x[2]=13;   x[3]=19;
  if(twelve_hour && h<10){ c[0]=10; x[1]=3; }
}

void big_time(){

  int shift_del=66; // delay for digit update shifting
  boolean power_up=true;
  byte date_min=255; // minute the date was last shown
  byte bar_s=255;    // v2.5: second shown by the seconds bar (255 = redraw)

  ht1632_clear();

  do{ // exits based on button press (checked later in loop)

    time_now = RTC.now();

    // v2: once a minute, at second 30, show the calendar for 3 s
    if( !power_up && time_now.second()==30 && time_now.minute()!=date_min ){
      date_min = time_now.minute();
      show_date(time_now);
      ht1632_clear();
      power_up = true; // redraw the time
      continue;
    }

    /* UPDATE DISPLAY */
    if( ( time_now.minute() != time_prev.minute() ) || power_up ) {
      
      if( midnight_random() && !power_up )  return;

      // update time display at power up
      if( power_up ){
        puttime_5x12(0,2,13,2,time_now.hour(),time_now.minute());
        //time_prev=time_now;
        //power_up=false;
      }
      
      // animated time update: the digits that changed, and those on their
      // right, scroll down (v2.5: one loop instead of four copies)
      if( ( time_now.minute() != time_prev.minute() ) && !power_up ){

        byte cn[4], xn[4], cp[4], xp[4];
        big_slots(time_now.hour(),  time_now.minute(),  cn, xn);
        big_slots(time_prev.hour(), time_prev.minute(), cp, xp);
        byte k=0;
        while( k<3 && cn[k]==cp[k] && xn[k]==xp[k] )  k++;   // first slot that changed
        byte x0 = min(xn[k], xp[k]);

        for(int y=0; y<=Y_MAX+1; y++){
          for(byte i=k; i<4; i++){
            if(cn[i]!=10)  putchar_5x12(xn[i], y-Y_MAX+1, cn[i]);   // new characters coming in
            if(cp[i]!=10)  putchar_5x12(xp[i], y+2,       cp[i]);   // old characters going out
          }
          for(byte x=x0; x<=X_MAX; x++){ // spaces above the characters
            plot(x,y-Y_MAX-0,0);
            plot(x,y-Y_MAX-1,0);
            plot(x,y,0);
            plot(x,y+1,0);
          }
          ampm_dot(); // fix the am/pm dot
          if( anim_wait(shift_del) )  return; // v2: non-blocking
        }
      }

      // change AM/PM indicator if needed
      if( ( time_now.hour() != time_prev.hour() ) || power_up ){
        ampm_dot();
      }

      // update the previous time for comparison
      time_prev = time_now;
      power_up=false;
      bar_s=255; // the digit scrolling also clears the bottom row

    } // end if now.min != prev.min

    // v2.5: seconds line, top row then bottom row: the whole width in 24 h,
    // x 1-22 in 12 h (the bottom corners are the AM/PM dots)
    if( time_now.second() != bar_s ){
      bar_s = time_now.second();
      seconds_bar(twelve_hour ? 1 : 0, twelve_hour ? 22 : 24, bar_s, 0, Y_MAX);
    }

    /* CHECK BUTTONS (return to main loop if necessary) */

    if( change_animation() )  return;
    
    while( PAUSE && b5.isPressed( )); // pause mode for photos
    
    // set the hours (B1 held) or the minutes (B2 held) with B3 (-) and B4 (+);
    // the seconds go to 0
    if( b1.isPressed() || b2.isPressed() ){
      int8_t d = b3.uniquePress() ? -1 : ( b4.uniquePress() ? 1 : 0 );
      if(d){
        int8_t h = time_now.hour(), m = time_now.minute();
        if( b1.isPressed() )  h = (h + d + 24) % 24;
        else                  m = (m + d + 60) % 60;
        RTC.adjust( DateTime(time_now.year(), time_now.month(), time_now.day(), h, m, 0) );
        time_now=RTC.now();
        puttime_5x12(0,2,13,2,time_now.hour(),time_now.minute());
        time_prev = time_now;
      }
      ampm_dot();
    }

    // v2: 12/24 h is now set in the settings menu (B1+B2 held 1 s)
    
  }
  while(1);

} // end big_time()

// basic_date_time
// v2.5: day|month in 3x5 above the time in 4x7; every 10 s the year takes
// the place of day|month for 2 s. The seconds run around the edge of the
// screen (76 dots in a minute, clockwise from the top left corner).
// The date is set in the settings menu.

// the i-th dot of the screen edge, clockwise from the top left corner
void edge_dot(byte i, byte on){
  if(i < 24)       plot(i, 0, on);                 // top, left to right
  else if(i < 38)  plot(X_MAX, i - 23, on);        // right side, going down
  else if(i < 62)  plot(61 - i, Y_MAX, on);        // bottom, right to left
  else             plot(0, 76 - i, on);            // left side, going up
}

void basic_date_time(){

  boolean power_up=true;

  ht1632_clear();
  plot(11,10,1); plot(11,12,1); // colon

  /* TIME LOOP */
  do{

    time_now=RTC.now();

    if( ( time_now.second() != time_prev.second() ) || power_up ) {

      if( !power_up && midnight_random() )  return;
      power_up=false;

      byte s = time_now.second();
      for(byte x=3; x<=20; x++)  for(byte y=2; y<=6; y++)  plot(x,y,0);
      if( s % 10 >= 8 ){                               // the year
        putnum_3x5(4, 2, time_now.year(), 4);
      }
      else{                                            // day|month
        // centered on column 11, like the colon of the time below
        putchar_3x5(4,2,'0'+time_now.day()/10);
        putchar_3x5(7,2,'0'+time_now.day()%10);
        for(byte y=3; y<=5; y++)  plot(11,y,1);
        putchar_3x5(13,2,'0'+time_now.month()/10);
        putchar_3x5(16,2,'0'+time_now.month()%10);
      }

      puttime_4x7(1,8,13,8,time_now.hour(),time_now.minute());

      byte n = 1 + s * 76 / 60;                        // seconds around the edge
      for(byte i=0; i<76; i++)  edge_dot(i, i < n);

      time_prev = time_now;
    }

    if( change_animation() )  return;

    while( PAUSE && b5.isPressed( )); // pause mode for photos

  }while(1); // end time loop

} // end fuction basic_date_time

// void pong_time()
// the score of an autonomous game of pong shows the time
// left paddle scores once an hour
// right paddle scores once a minute
// v2.5: the dashed net in the middle
void draw_net()
{
  for(byte y=6; y<=Y_MAX; y+=2)  plot(11, y, 1);
}

// v2.5: move a pong paddle (4 dots in column x, top at pad) one step towards
// the ball, or away from it when it has to miss; returns the new top
int pong_paddle(byte x, int pad, int by, boolean miss)
{
  int8_t d;
  if (by > pad + 3 && pad + 4 <= Y_MAX)  d = miss ? (pad > 0 ? -1 : 0) : 1;
  else if (by < pad + 1 && pad > 0)      d = miss ? (pad + 4 < Y_MAX ? 1 : 0) : -1;
  else return pad;
  for (byte i = 0; i < 4; i++)  plot(x, pad + i, 0);
  pad += d;
  for (byte i = 0; i < 4; i++)  plot(x, pad + i, 1);
  return pad;
}

void pong_time()
{

  boolean next_minute;
  boolean next_hour;

  unsigned long time_ball;
  unsigned long time_paddle;

  int ball_x_pos=X_MAX/2;
  int ball_y_pos=random(0,Y_MAX+1);
  int ball_x_dir=random(0,2);
  int ball_y_dir=random(0,2);
  int ball_delay=75;

  int paddle_height=4;
  int paddle_L=random(0,Y_MAX-paddle_height+1);
  int paddle_R=random(0,Y_MAX-paddle_height+1);
  int paddle_delay=ball_delay*3/4;

  byte score_L=0;
  byte score_R=0;

  static byte date_min=255; // v2.5: minute the calendar was last shown

  ht1632_clear();
  draw_net();

  // initialize the ball
  plot(ball_x_pos, ball_y_pos, 1);
  time_ball=millis()+ball_delay;
  time_paddle=millis()+paddle_delay;

  // initialize the paddles
  for(int i=0; i<paddle_height; i++) {
    plot(0, paddle_L+i, 1);
    plot(X_MAX, paddle_R+i, 1);
  }

  // initialize the score/time
  time_now = RTC.now();
  time_prev = time_now;
  puttime_3x5(4,0,13,0,time_now.hour(),time_now.minute());

  //time_prev = time_now;

  do{

    /* UPDATE BALL */
    if(millis()-time_ball >= ball_delay) {

      plot(ball_x_pos, ball_y_pos, 0);
      if( ball_x_pos==11 && ball_y_pos>=6 && !(ball_y_pos&1) )  plot(11, ball_y_pos, 1); // v2.5: the net

      // paddle hits
      if(ball_x_pos==X_MAX-1 && ball_y_pos>=paddle_R && ball_y_pos<=paddle_R+paddle_height) {
        ball_x_pos--;
        ball_x_dir=0;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      }

      else if(ball_x_pos==1 && ball_y_pos>=paddle_L && ball_y_pos<=paddle_L+paddle_height) {
        ball_x_pos++;
        ball_x_dir=1;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      }

      // top corner cases, paddle hit and bounce
      else if(ball_y_pos==0 && ball_x_pos==1 && paddle_L==1) {
        ball_x_pos++;
        ball_y_pos++;
        ball_x_dir=1;
        ball_y_dir=1;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      }

      else if(ball_y_pos==0 && ball_x_pos==X_MAX-1 && paddle_R==1) {
        ball_x_pos--;
        ball_y_pos++;
        ball_x_dir=0;
        ball_y_dir=1;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      }

      // bottome corner cases, paddle hit and bounce
      else if(ball_y_pos==Y_MAX && ball_x_pos==1 && paddle_L+paddle_height==Y_MAX-1) {
        ball_x_pos++;
        ball_y_pos--;
        ball_x_dir=1;
        ball_y_dir=0;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      }

      else if(ball_y_pos==Y_MAX && ball_x_pos==X_MAX-1 && paddle_R+paddle_height==Y_MAX-1) {
        ball_x_pos--;
        ball_y_pos--;
        ball_x_dir=0;
        ball_y_dir=0;
        ball_delay--;
        paddle_delay=ball_delay*3/4;
      } 

      // if no paddle hits
      else {

        // update x pos
        if(ball_x_dir)        ball_x_pos++;
        else                  ball_x_pos--;

        // update y pos
        if(ball_y_dir)        ball_y_pos++;
        else                  ball_y_pos--;

        // check y bounces
        if(ball_y_pos<0)      { 
          ball_y_pos=1;        
          ball_y_dir=1; 
        }
        if(ball_y_pos>Y_MAX)  { 
          ball_y_pos=Y_MAX-1;  
          ball_y_dir=0; 
        }

        // check for scores (time changes): the ball went out on either side
        if(ball_x_pos<0 || ball_x_pos>X_MAX) {
#if !DEBUG_BUILD
          // v2.5: a mascot comes in from the side of who scored (the ball went out on the other side)
          boolean big;
          if( sprite_cross(holiday_today(time_now, big), true, ball_x_pos<0) )  return;
          draw_net();
          for(int i=0; i<paddle_height; i++) {
            plot(0, paddle_L+i, 1);
            plot(X_MAX, paddle_R+i, 1);
          }
#endif
          ball_x_pos=X_MAX/2;
          ball_y_pos=random(0,Y_MAX+1);
          ball_x_dir=random(0,2);
          ball_y_dir=random(0,2);
          puttime_3x5(4,0,13,0,time_now.hour(),time_now.minute());
          ball_delay=75;
          paddle_delay=ball_delay*3/4;
          if( anim_wait(750) )  return; // v2: non-blocking
          if( midnight_random() )  return;
          time_prev=time_now;
        }

        /* redraw the score if the ball is overlapping */
        if( (ball_x_pos>3 || ball_x_pos<20) && ball_y_pos<6 )  puttime_3x5(4,0,13,0,time_prev.hour(),time_prev.minute());

        plot(ball_x_pos, ball_y_pos, 1);

        if(ball_delay<25) ball_delay=random(25,36);
        time_ball=millis();

      } // end else

    } // end if(time_ball)

    /* UPDATE PADDLES */
    // update according to time changes

      if(millis()-time_paddle>=paddle_delay && ball_x_pos>0 && ball_x_pos<X_MAX) {

      time_now = RTC.now();

      // v2.5: once a minute, at second 30, the calendar for 3 s, then the game starts again
      if( time_now.second()==30 && time_now.minute()!=date_min ){
        date_min = time_now.minute();
        show_date(time_now);
        return;
      }

      if( time_now.minute()!=time_prev.minute() && time_now.hour()==time_prev.hour() )  next_minute=true;
      else                                                                              next_minute=false;

      if(time_now.hour()!=time_prev.hour())  next_hour=true;
      else                                   next_hour=false;

      // the right paddle misses when an hour is due, the left one every minute
      if(ball_x_pos>(X_MAX+1)/3)    paddle_R = pong_paddle(X_MAX, paddle_R, ball_y_pos, next_hour);
      if(ball_x_pos<(X_MAX+1)*2/3)  paddle_L = pong_paddle(0,     paddle_L, ball_y_pos, next_minute);

      time_paddle=millis();

    } // end if(time_paddle)        

    //if( midnight_random() )  return;
    
    /* check buttons, return if necessary */
    if( change_animation() )  return; 
    
    while( PAUSE && b5.isPressed( )); // pause mode for photos

  }while(1); 

} // end function pong_time

// analog_dot_time()
// v2.5: an analog clock with real hands (long = minutes, short = hours,
// to the minute) inside 12 hour dots, a dot for the seconds running just
// inside them, and the date on the right
// (day above, month below)

// sin(i*6 degrees)*64 for i = 0..15 (a quarter of the dial)
const uint8_t SIN64[16] PROGMEM = { 0, 7, 13, 20, 26, 32, 38, 43, 48, 52, 55, 58, 61, 63, 64, 64 };

int sin60(byte i) // i = 0..59 (minutes around the dial)
{
  i %= 60;
  byte q = i / 15, r = i % 15;
  int v = pgm_read_byte_near(&SIN64[(q & 1) ? 15 - r : r]);
  return (q >= 2) ? -v : v;
}

// end point of a hand of length len at position i (0..59), from (7,7)
int hand_x(byte i, byte len) { int v = len * sin60(i);      return 7 + (v + (v >= 0 ? 32 : -32)) / 64; }
int hand_y(byte i, byte len) { int v = len * sin60(i + 15); return 7 - (v + (v >= 0 ? 32 : -32)) / 64; }

void analog_dot_time(){

  boolean power_up=true; // used to force time display on function startup

  ht1632_clear();

  /* TIME LOOP */
  do{ // exit based on button presses, checked later in loop

    time_now = RTC.now();

    if( ( time_now.second() != time_prev.second() ) || power_up ){ // v2.5: every second, for the seconds dot

      if( !power_up && midnight_random() )  return;  // check if need to switch animation at midnight

      byte m = time_now.minute();
      byte h = (time_now.hour() % 12) * 5 + m / 12;

      fb_clear();
      for( byte i=0; i<60; i+=5 )  fb_set( hand_x(i,7), hand_y(i,7), 1 );   // hour dots
      fb_line( 7, 7, hand_x(m,5), hand_y(m,5) );                           // minutes
      fb_line( 7, 7, hand_x(h,3), hand_y(h,3) );                           // hours
      fb_set( hand_x(time_now.second(),6), hand_y(time_now.second(),6), 1 ); // seconds dot, inside the hour dots
      fb_d35( 17, 2,  time_now.day()/10 );    fb_d35( 21, 2,  time_now.day()%10 );
      for( byte x=17; x<=X_MAX; x++ )  fb_set( x, 8, 1 );
      fb_d35( 17, 10, time_now.month()/10 );  fb_d35( 21, 10, time_now.month()%10 );
      fb_flush();

      power_up=false;  // power_up is only true once
      time_prev = time_now;

    } // end if time_now.min != time_prev.min

    /* CHECK BUTTONS, return if necessary */
    if( change_animation() )  return;

    while( PAUSE && b5.isPressed( )); // pause mode for photos

  }while(1);

} // end function analog_dot_time()


// game_time()
// each minute, pac man, space invaders, or tetris erase the time
// the new time fades back in
void game_time(){

  // declare + initialize local variables
  
  //boolean power_up=true; // used to force time display on function startup
  
  // v2: one bit per pixel (48 bytes) instead of byte[24][16] (384 bytes on a ~550 byte stack)
  uint16_t display_status[X_MAX+1];
  
  int updated=0;
  int all=(X_MAX+1)*(Y_MAX+1);
  int x;
  int y;
  
  int enemy;
  int falls;
  boolean big;
  static byte date_min=255; // v2.5: minute the calendar was last shown
  byte sec_shown=255;        // v2.5: second drawn on the edge
  
  /* INIT DISPLAY */
 
  ht1632_clear();  
  time_now = RTC.now();
  time_prev = time_now;
  puttime_4x7(1,4,13,4,time_now.hour(),time_now.minute());
  plot(11,5,1); plot(11,9,1); // place the colon

  /* TIME LOOP */
  do{ // exit based on button presses, checked later in loop
    
    time_now = RTC.now();

    // v2.5: once a minute, at second 30, the calendar for 3 s, then the time again
    if( time_now.second()==30 && time_now.minute()!=date_min ){
      date_min = time_now.minute();
      show_date(time_now);
      return;
    }
    
    if( time_now.minute() != time_prev.minute() ){ // condition for update based on time change
    
      // animation stuff here  

      // erase the current screen w/ a space invader, tetris, or pacman (or nothing)
      
      //if(!power_up){
        
        //enemy=random(0,4);
        enemy=random(0,6);
        //enemy=2;
        byte hol = holiday_today(time_now, big);
        if( hol && hol != HOL_SEASON )  enemy=6; // v2.5: holiday sprite
        
        switch(enemy){
          
          // only summon an enemy to erease half of the time
          // ie ignore 0-2
          
          //case 0:
            // do nothing
            //break;
          
          case 3:
            if( invader() )  return;
            break;
          
          case 4:
            falls=random(6,11);
            for(int i=0; i<falls; i++){
              if( tetris_fall(random(40,70)) )  return;
            }
            break;
          
          case 5:
            if( pacman(random(45,65)) )  return;
            break;

          case 6:
            if( game_cross(holiday_today(time_now, big)) )  return;
            break;
        } // end switch(enemy)

        if( anim_wait(1000) )  return; // v2: non-blocking
      //} // end if(!power_up)
      
      // clear the old frame
      for(x=0; x<=X_MAX; x++) {
        for(y=0; y<=Y_MAX; y++) {
          display[x][y]=0;
          display_status[x]=0;
         }
      }
      
      if( midnight_random() )  return;  // check if need to switch animation at midnight
      //power_up=false;  // power_up is only true once

      // create the new frame    
      time_now=RTC.now();
      buftime_4x7(1,4,13,4,time_now.hour(),time_now.minute());
      display[11][5]=1; display[11][9]=1; // place the colon
                  
      // update the screen w/ the new frame, ranomly dot by dot
      updated=0;
      while(updated < all){
      
          x=random(0,X_MAX+1);
          y=random(0,Y_MAX+1);
          
          if( !(display_status[x] & (1u<<y)) ){
            if(display[x][y])  plot(x, y, 1);
            else               plot(x, y, 0);
            display_status[x] |= (1u<<y);
            updated++;
            if( anim_wait(10) )  return; // v2: non-blocking
          }
      }
      
      // end of animation stuff    
      
      time_prev = time_now;

    } // end if time_now.min != time_prev.min

    // v2.5: the seconds run around the edge of the screen, as in basic_date_time
    if( time_now.second() != sec_shown ){
      sec_shown = time_now.second();
      byte n = 1 + sec_shown * 76 / 60;
      for(byte i=0; i<76; i++)  edge_dot(i, i < n);
    }

    /* CHECK BUTTONS, return if necessary */  
    if( change_animation() )  return;
            
  }while(1);
  
} // end function game_time
