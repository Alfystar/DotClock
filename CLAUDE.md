# DOTKLOK / DotClock — firmware

Firmware per il **DOTKLOK** (Andrew O'Malley, 2011), venduto in kit da Futura Elettronica come "Green DotKlok".
È un orologio con matrice LED Sure Electronics 24x16 (driver HT1632/HT1632C), RTC DS1307 su I²C,
5 pulsanti e un ATmega328P a 16 MHz (profilo Arduino Duemilanove/Nano).
Lo schema e la descrizione del kit sono nel PDF `docs/RivistaFuturaGropDotClock.pdf`.

## Struttura

Repo git `github.com/Alfystar/DotClock`: qui si lavora. Il push lo fa l'utente, o lo si fa solo se lo chiede.

```
DotClock/
├── dotklok_v1_5_1/      v1.5.1: codice originale 1.5 + solo le mini-fix per compilare sull'IDE 2. NON SVILUPPARE QUI.
├── libraries/           librerie (Button, RTClib, ht1632) per la 1.5.1, già sistemate per l'IDE moderno
├── dotklok_v2/          v2: QUI si sviluppa. Le librerie sono incluse in dotklok_v2/src/ (modificabili)
│   ├── lang.h           tutti i testi del display, un blocco per lingua (LANG_IT, LANG_EN)
│   ├── my_data_example.h  lingua e date di esempio (anonime) per compleanni/anniversari/onomastici
│   └── my_data.h        lingua (`#define LANGUAGE`) e date vere dell'utente: in .gitignore, mai nel repo
│                        (se esiste, `__has_include` lo preferisce all'esempio)
├── docs/                PDF del kit (schema a pag. 2, piano di montaggio a pag. 3), foto, disegni del pinout
│   ├── DIAGNOSTICS.md   come leggere la schermata di diagnostica (foto annotata), memoria, fuse, alimentazione
│   ├── ANIMATIONS.md    tutte le animazioni (v2.5) con GIF di anteprima, feste e compleanni
│   ├── animations.py    rigenera le GIF in docs/img/anim (`cd docs && python3 animations.py img/anim`)
│   ├── diag_images.py   rigenera le foto annotate della diagnostica (docs/img/diagnostics_*.jpg)
│   └── pinout_svg.py    rigenera docs/img/hdr1_pinout.svg e programmer_pinout.svg (`cd docs && python3 pinout_svg.py img`)
├── build.sh             compila/carica una delle due versioni
├── logs/                log seriali delle prove sulla scheda (in .gitignore, solo locale)
├── README.md            in inglese (repo pubblico): solo progetto, build, pinout HDR1, programmatore FT232RL, pulsanti
├── CHANGELOG.md         modifiche v2 / v1.5.1 + note di revisione originali dell'autore (1.0 → 1.5)
└── readme.txt           readme originale dell'autore (storico delle revisioni 1.0 → 1.5)
```

- L'originale 1.5 intatto (lo zip di Futura) sta in `../DotClock_original/` e in `~/Scaricati/DOTKLOK_source_1-5.zip`.
- In Arduino la cartella dello sketch e il file `.ino` principale devono avere lo stesso nome.
  Tutti i `.ino` della cartella vengono concatenati in un'unica unità di compilazione, e l'IDE genera da solo i prototipi.
- Programmatore dell'utente: modulo FT232RL con fili VCC rosso, GND nero, TXD blu, RXD verde, RTS arancione e CTS bianco,
  ponticello TTL LEVEL su 5V. Collegamenti su HDR1: TXD→pin 3, RXD→pin 2, RTS→pin 1, VCC→pin 4, GND→pin 6.

## Build

Nel PATH non ci sono né `arduino-cli` né `avr-gcc`: si usa la CLI inclusa nell'IDE 2 (`/opt/arduino-ide/...`) con il core
`arduino:avr` 1.8.6 installato in `~/.arduino15`. Non c'è niente da scaricare.

```bash
./build.sh v2                          # compila la v2  -> build/dotklok_v2/
./build.sh 1.5                         # compila la 1.5.1 (con ./libraries)
./build.sh v2 upload /dev/ttyUSB0      # compila e carica
FQBN=arduino:avr:nano:cpu=atmega328old ./build.sh v2   # bootloader vecchio (ATmegaBOOT)
```

- `--config-dir ~/.arduino15` è obbligatorio: senza, la CLI dà l'errore "L'istanza non è più valida".
- FQBN: `arduino:avr:nano:cpu=atmega328` (Optiboot). Verificato il 2026-12-12: l'upload su `/dev/ttyUSB0` (adattatore FTDI su HDR1) funziona.
  Il bootloader azzera MCUSR e non passa r2 (al boot si legge 0x0), quindi per distinguere crash e reset vale il campo J.
- Log seriale: `stty -F /dev/ttyUSB0 57600 raw -echo -hupcl` e poi lettura riga per riga con timestamp in `logs/`. Aprire la porta resetta la scheda (DTR).
- Attenzione: in `~/.arduino15/libraries` ci sono copie di Button/RTClib/ht1632. La v2 include le sue con `"src/..."`, quindi non le usa.
- Per vedere lo stack usato da ogni funzione:
  `--build-property "compiler.cpp.extra_flags=-fstack-usage -fno-lto"`, poi leggere i file `*.su` in `build/.../sketch`.
- Disassemblato: `~/.arduino15/packages/arduino/tools/avr-gcc/7.3.0-atmel3.6.1-arduino7/bin/avr-objdump -d build/dotklok_v2/dotklok_v2.ino.elf`

Memoria misurata con l'LTO attivo (ATmega328P: 2048 B di RAM, 30720 B di flash):

| versione | flash   | RAM globale | liberi per lo stack |
|----------|---------|-------------|---------------------|
| 1.5.1    | 25880 B | 1497 B      | 551 B               |
| v2.0     | 29074 B | 1122 B      | 926 B               |
| v2.5     | 30514 B | 846 B       | 1202 B              |
| v2.5 DEBUG_BUILD 1 | 24196 B | 1027 B | 1021 B   |

## Architettura del firmware

- `loop()` fa solo uno `switch(animation)`. Ogni animazione (`time_animations.ino`) contiene il **proprio** `do{...}while(1)`:
  legge l'RTC, ridisegna, controlla i pulsanti ed esce con `return` quando `change_animation()` o `midnight_random()` lo richiedono.
- v2.5: le animazioni sono 5, in ordine: big_time, basic_date_time, game_time, pong_time, analog_dot_time (`ani_max 5`).
  Le altre 7 (float, seconds, percent, column, random_dot, binary_year, scroll_time) e il codice morto sono stati tolti:
  stanno nel tag git `v2.0`. Tutte mostrano anche la data (big/game/pong: `show_date()` al secondo 30; basic e analog fissa).
- Stagioni (`HOL_SEASON`, `season_day()`), Golgota (Venerdì Santo, `hol_easter == -2`), sepolcro (Pasqua e Pasquetta),
  palle di neve (Natale), mascotte del pong (`sprite_cross()`): tutto solo nella build normale.
- Feste e compleanni (`specials.ino`): `special_poll()`, chiamata da `change_animation()` una volta al secondo, imposta
  `special_pending` e fa uscire l'animazione; `loop()` chiama `special_show()` e poi riparte l'animazione.
  Ogni 5 min ai secondi 15–25; conto alla rovescia il 31/12 alle 23:59:50. Periodi in `holiday_today()`
  (Pasqua cattolica e ortodossa calcolate, da 2 settimane prima a Pasquetta). Compleanni: tabella `birthdays[]` in `dotklok_v2.ino`.
  Le animazioni speciali disegnano in `display[][]` e `fb_flush()` invia solo i pixel cambiati. Un tasto le interrompe.
- Sprite: `sprites.h` è **generato** da `docs/animations.py --header` (stessi disegni delle GIF di `docs/ANIMATIONS.md`): non modificarlo a mano.
- Display: `plot(x,y,val)` aggiorna `ht1632_shadowram` e invia subito un nibble all'HT1632 in bit-bang su PORTB
  (pin 9 = data, 10 = wrclk, 11 = cs; profilo `REV_1`, `SURE_NEW=1`).
  `display[24][16]` (384 B) è un buffer di frame usato solo da alcune animazioni.
- Font in PROGMEM: `fonts.h` (3x5, 4x7, 5x12, sprite) e `font.h` della libreria ht1632 (5x7 ASCII, per scroll_text).
  `putchar_3x5()` e simili accettano '0'–'9' oppure l'indice grezzo 0–10: **le lettere non esistono** in questi font.
- Pulsanti: B1=D6, B2=D5, B3=D8, B4=D7, B5=D4 (interruttore a slitta "midnight random"). Pull-up interni, attivi bassi.
  B3/B4 cambiano animazione al rilascio. B3+B4 tenuti 1 s = diagnostica (solo con `DEBUG_BUILD 1`), B1+B2 tenuti 1 s = menu impostazioni
  (`settings_menu()`: anno, mese, giorno, ore, minuti, 12/24, ora legale; B1/B2 pagine, B3/B4 valore, B1+B2 insieme = salva ed esce).
  Il menu si apre subito dopo 1 s, senza aspettare il rilascio, e allo stesso modo B1+B2 tenuti 1 s salvano ed escono
  (`set_lock` impedisce di riaprirlo finché non si rilasciano); debounce 5 ms; B3/B4 tenuti: ripetizione ogni 150 ms
  dopo 0,4 s, ±1 per 4 passi, poi ±2, ±3, ±4 (4 passi ciascuno), poi ±5 (costanti `SET_DEBOUNCE`, `SET_DELAY`, `SET_REPEAT`).
  Entrambe le combinazioni si intercettano in `change_animation()`.
- Nelle animazioni niente `delay()`: si usa `if( anim_wait(ms) ) return;`, che fa polling di `change_animation()` finché non è
  passato il tempo (le funzioni di supporto invader/tetris_fall/pacman restituiscono true per far uscire l'animazione).
  L'utente non vuole interrupt né longjmp per questo: solo polling.
- Ora legale: `RTC` è un `LocalRTC` che avvolge il DS1307. Il DS1307 tiene sempre l'ora solare; `now()` aggiunge 1 h col calendario UE
  se `dst_enabled`, `adjust()` riceve l'ora locale. Verificato contro Europe/Rome 2024–2030. Impostazioni (12/24, ora legale) nella
  NVRAM del DS1307 (byte 0 magic 0xD7, byte 1 flag), non in EEPROM. big_time ogni minuto al secondo 30
  chiama `show_date()` (calendario 3 s).
  Con B4 premuto all'accensione si entra in DEBUG (seriale a 57600), solo se compilato con `DEBUG_BUILD 1`.
- All'avvio mostra la versione `REV[0].REV[2]` per 1 s: è la scritta "1.5" che compare a ogni reset.

## Problema principale: reset ogni ~1 ora (in indagine)

Sintomo: l'orologio si spegne e ricompare la scritta della versione. Il firmware non usa il watchdog, quindi un reset può venire da:
alimentazione (power-on o brown-out), pin RESET (DTR dell'USB-seriale, disturbi) oppure crash software (corruzione dello stack →
salto a 0x0000).

Risultati dell'analisi statica della 1.5.1:
- Restano solo 551 B per lo stack. `game_time` allocava `byte display_status[24][16]` sullo stack (frame da 398 B) → rischio overflow.
  Nella README originale c'è "DEBUG mode crashes in game_time", coerente con questa ipotesi.
- `scroll_time`: `char string[30]` va in overflow alle 00:25 ("it's twenty five past midnight." = 32 B).
- **Però** dopo un reset `animation` torna a 1 (`big_time`, frame di 28 B). Se l'orologio resta su big_time e si resetta lo stesso,
  la causa più probabile è hardware o alimentazione, non lo stack.

Hardware (schema a pag. 2 del PDF): l'alimentatore del kit **non è stabilizzato** e passa per un 7805 (VR1, TO-220 senza dissipatore)
con soli C4 10 µF + C5 100 nF in uscita, senza condensatore in ingresso. Il display può assorbire ~200 mA, quindi ~1–1,5 W da dissipare
sul 7805: un intervento della protezione termica dopo un po' di riscaldamento è un'ipotesi compatibile con "ogni ~ora". La batteria
CR1220 mantiene l'ora nel DS1307, quindi dopo il reboot l'ora risulta giusta. Il reset ha il pull-up R3 e C3 verso il DTR dell'header
FTDI (HDR1): se il modulo FTDI resta collegato al PC, qualunque apertura della porta resetta la scheda. JP1 chiuso = niente 7805
(serve un alimentatore da 5 V stabilizzati).

Cosa fa la v2 per capirlo (`dotklok_v2.ino`, sezione RESET DIAGNOSTICS). **Dalla v2.5 è tutto compilato solo con `DEBUG_BUILD 1`**
(diagnostica, seriale, heartbeat); la build normale distingue solo accensione/riavvio per mostrare la versione:
- `diag_capture()` sta in `.init0` e salva MCUSR, r2, TCCR0B e DDRB prima del runtime C. Lo sketch imposta TCCR0B (timer0) e DDRB
  (pin 9-11 del display), e solo un reset hardware vero li azzera: se all'avvio sono ancora impostati, il programma è saltato a 0x0000 = **crash**.
- Le variabili in `.noinit` sopravvivono finché c'è alimentazione: dal magic si distingue un avvio cold da uno warm.
- La RAM libera viene riempita con il canary 0xC5. Al warm boot si contano i byte intatti, cioè lo stack minimo libero della run precedente.
  Se il magic è rovinato ma in RAM ci sono ancora molti canary, l'alimentazione non è mancata: un overflow ha sovrascritto le variabili (tipo 3).
- All'avvio: dopo un'accensione (T=1) mostra la versione 1 s e parte; dopo qualunque altro reset riparte subito, senza versione.
  La schermata di diagnostica si apre **tenendo premuti B3+B4 (i due tasti a destra) per 1 s** e si chiude premendo B1–B4.
  Per questo B3/B4 cambiano animazione al rilascio (`change_animation()` legge D8/D7 direttamente). Contenuto:
  - riga 1: `T RRR`. T = tipo di avvio (1 = alimentazione persa, 2 = reset con alimentazione presente, 3 = come 2 ma variabili diagnostiche
    sovrascritte → probabile overflow dello stack; atteso dopo un upload che cambia la dimensione delle globali, perché `.noinit`
    si sposta e il magic non si trova più); RRR = reset warm dall'accensione
  - riga 2 (solo se T=2): `SSS AA`. SSS = stack minimo libero nella run precedente (≈0 → overflow); AA = animazione attiva al reset
  - riga 3: `MM J`. MM = MCUSR (1 = power-on, 2 = pin reset, 4 = brown-out, 8 = watchdog, 0 = azzerato dal bootloader);
    J = 1 crash software (salto a 0), 0 reset hardware vero
- Gli stessi dati (più r2, TCCR0B e DDRB) escono sulla seriale a 57600 all'avvio. La v2 tiene la porta aperta e stampa ogni
  minuto un heartbeat `hb up=… rtc=… anim=… stack_min=…` da `change_animation()`.

Come interpretarla:
- T=1 → è mancata l'alimentazione o è sceso il 5 V: 7805 in protezione termica, alimentatore o contatti. Controllare quanto scalda VR1.
- T=2, J=0 → reset hardware con alimentazione presente: pin RESET/DTR (FTDI collegato?), disturbi o brown-out (MM=4 se il bootloader non lo azzera).
- T=2 o 3, J=1 → crash firmware. SSS e AA dicono se è stato lo stack e in quale animazione.

Altre fix già fatte nella v2: `display_status` diventa una bitmap `uint16_t[24]`; `string[40]` in scroll_time; `F()` su tutte le stringhe
della seriale; `Wire.setWireTimeout()`; `RTC.now()` restituisce l'ultima lettura valida se l'I²C fallisce o i valori sono fuori range;
`isrunning()` non reimposta più l'ora alla data di compilazione quando c'è un errore sul bus.

Prove sulla scheda (2026-12-12, alimentazione USB dal modulo FT232RL):
- Con la 1.5 i reset ogni ~ora capitavano **anche da USB**, ma l'orologio ripartiva subito. Col 7805 (già sostituito dall'utente,
  insieme a vari condensatori) dopo il reset spesso restava bloccato, anche togliendo e ridando alimentazione.
- v2 su big_time: 65 minuti senza reset, stack minimo libero 444 B (log in `logs/serial_20261212_1342.log`).
- Fuse letti dalla v2: low=0xFF high=0xDE ext=0xFD → BOD 2,7 V (fuse standard Uno/Optiboot). Con un calo lento del 5 V il micro
  a 16 MHz può impazzire senza resettarsi, ed è coerente con i blocchi col 7805. Per alzare il BOD a 4,3 V (ext=0xFC) serve un ISP.
- Avvio a freddo da USB (VCC/GND collegati a mano, 10 s spento): T=1, tutto il resto a 0 → accensione pulita, come previsto.
  Staccando e riattaccando al volo invece la RAM conserva il magic e l'avvio risulta warm.
  Con T=1 la riga 2 mostra TCCR0B/DDRB grezzi: servono a riconoscere un'eventuale accensione sporca (J=1).
- 2026-12-12/13, da ciabatta USB su big_time: 2–3 reset in una notte, tutti T=2, J=0, SSS=444, AA=01 → reset hardware con alimentazione
  presente (calo breve del 5 V sotto il BOD o disturbo sul pin RESET), non firmware. Prove suggerite: altro alimentatore, collegamento
  5 V saldato, elettrolitico 470–1000 µF su 5 V, 4,7–10 nF tra RESET e GND.
- L'utente lo tiene alimentato da USB. Prossimi test: qualche ora su big_time, poi game_time (3) e pong_time (4).

## Bug noti non ancora corretti (v2)

- Ora legale: l'ultima domenica di marzo con LEG=SI le 02:xx locali non esistono; impostare un'ora 02:xx dà 03:xx. Il menu non ha timeout.
- Flash v2.5: **99 % con `DEBUG_BUILD 0` (solo ~200 B liberi)**: ogni aggiunta va compensata. Già fatto: coordinate a 8 bit
  in fb_set/fb_dot/put_bmp, sfondi statici come sprite, `sprite_cross()` comune a game e pong, una sola funzione
  put_X(…, v) per disegnare/cancellare invader, tetris e pac-man. Gli sprite si specchiano con `put_bmpf(…, FLIP_H|FLIP_V)`:
  non aggiungere copie specchiate in sprites.h. Gli sprite simmetrici sinistra-destra sono salvati a metà
  (altezza | `SYM_HALF`, lo decide `c_sprite()` in animations.py): l'altezza va letta con `bmp_h()`.
  Preferenza dell'utente: scene montate da pezzi atomici riusabili (fb_ground, fb_box, fb_disc, fb_rays, fb_sun, fb_arm,
  fb_snowman2, fb_snow, sprite) invece di un disegno unico; un pezzo usato una volta sola resta sprite se costa meno. Costi misurati (togliendo
  la funzione): sp_tomb ~500 B, sp_winter ~440, sp_snowball ~390, sp_autumn ~360, sp_golgotha ~340, sp_summer ~240,
  sp_spring ~230. Con `DEBUG_BUILD 1` 78 % (~6,7 KB liberi), perché la build di debug
  **non ha le animazioni delle feste e dei compleanni** (`special_poll()`/`special_show()` dietro `#if !DEBUG_BUILD`, l'LTO
  toglie il resto). A ogni modifica compilare anche con `DEBUG_BUILD 1`: se supera il 100 %, nascondere altro nella build
  di debug (`#if !DEBUG_BUILD`). La build normale ha sempre tutto.
- Testi del display solo in `lang.h` (mai stringhe fisse nel codice): ogni nuova scritta va aggiunta a tutti i blocchi lingua.
- Dati personali: nomi e date veri SOLO in `dotklok_v2/my_data.h` (ignorato da git). Nel repo, nelle GIF e nei documenti
  usare solo i dati di esempio (MARIO/MARIA ROSSI).
- `display[24][16]` globale (384 B) si potrebbe ridurre a bitmap (48 B).
- `bufchar_4x7` scrive in `display[][]` senza controllare i limiti.

## Convenzioni

- Ogni modifica funzionale alla v2 va annotata in `CHANGELOG.md`; se cambia la diagnostica, aggiornare `docs/DIAGNOSTICS.md`.
- Rispondere all'utente in italiano. I commenti nel codice restano in inglese, come nell'originale.
- Nessuna modifica funzionale in `dotklok_v1_5_1/` e `libraries/`: servono da riferimento.
- Dopo ogni modifica alla v2: `./build.sh v2` e controllare la RAM rispetto alla tabella qui sopra.
- Non caricare firmware sulla scheda senza che l'utente lo chieda: l'hardware ce l'ha solo lui.
