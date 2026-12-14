#!/usr/bin/env python3
"""Animated GIF previews of the DOTKLOK v2.5 animations, for docs/ANIMATIONS.md.

  cd docs && python3 animations.py img/anim
  cd docs && python3 animations.py --header ../dotklok_v2/sprites.h   # sprite tables for the firmware

Every frame is a 24x16 LED matrix drawn with the firmware's own fonts and
sprites (copied from dotklok_v2/fonts.h and src/ht1632/font.h), so what you
see is what the clock can show. The timing is only indicative.
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw

W, H = 24, 16
OUT = sys.argv[1] if len(sys.argv) > 1 else "img/anim"
LED = 8                      # pixels per LED in the GIF
ON, OFF, BG = (124, 255, 79), (58, 29, 20), (26, 15, 11)
FRAME_MS = 150

# ---------------------------------------------------------------- fonts ----
F35 = [[31, 17, 31], [0, 31, 0], [23, 21, 29], [17, 21, 31], [28, 4, 31], [29, 21, 23], [31, 21, 23],
       [16, 16, 31], [31, 21, 31], [28, 20, 31]]
F47 = [[62, 65, 65, 62], [16, 32, 127, 0], [39, 73, 73, 51], [34, 73, 73, 54], [120, 8, 8, 127],
       [114, 73, 73, 70], [62, 73, 73, 6], [96, 71, 88, 96], [54, 73, 73, 54], [48, 73, 73, 62]]
F512 = [[2046, 4095, 3075, 4095, 2046], [0, 1536, 4095, 4095, 0], [1567, 3711, 3315, 4039, 1927],
        [1542, 3591, 3171, 4095, 1950], [4064, 4064, 96, 4095, 4095], [4070, 4071, 3171, 3199, 3134],
        [510, 2047, 3683, 3199, 62], [3072, 3087, 3199, 4080, 3968], [1950, 4095, 3171, 4095, 1950],
        [1984, 4067, 3183, 4092, 2032]]
F57 = {  # myfont, 5 columns, bit 6 = top row
    'A': [31, 40, 72, 40, 31], 'B': [127, 73, 73, 73, 54], 'C': [62, 65, 65, 65, 34], 'D': [127, 65, 65, 34, 28],
    'E': [127, 73, 73, 73, 65], 'F': [127, 72, 72, 72, 64], 'G': [62, 65, 73, 73, 46], 'H': [127, 8, 8, 8, 127],
    'I': [0, 65, 127, 65, 0], 'J': [6, 1, 1, 1, 126], 'K': [127, 8, 20, 34, 65], 'L': [127, 1, 1, 1, 1],
    'M': [127, 32, 16, 32, 127], 'N': [127, 16, 8, 4, 127], 'O': [62, 65, 65, 65, 62], 'P': [127, 72, 72, 72, 48],
    'Q': [62, 65, 69, 66, 61], 'R': [127, 72, 76, 74, 49], 'S': [50, 73, 73, 73, 38], 'T': [64, 64, 127, 64, 64],
    'U': [126, 1, 1, 1, 126], 'V': [124, 2, 1, 2, 124], 'W': [127, 2, 4, 2, 127], 'X': [99, 20, 8, 20, 99],
    'Y': [96, 16, 15, 16, 96], 'Z': [67, 69, 73, 81, 97],
    '0': [62, 69, 73, 81, 62], '1': [0, 16, 32, 127, 0], '2': [71, 73, 73, 73, 49], '3': [66, 73, 89, 105, 70],
    '4': [8, 24, 40, 127, 8], '5': [113, 73, 73, 73, 70], '6': [62, 73, 73, 73, 6], '7': [64, 71, 72, 80, 96],
    '8': [54, 73, 73, 73, 54], '9': [48, 73, 73, 73, 62], '!': [0, 125, 0, 0, 0], '/': [2, 4, 8, 16, 32], '&': [0x36, 0x49, 0x55, 0x22, 0x05],
    '-': [8, 8, 8, 8, 8], '.': [0, 1, 0, 0, 0], "'": [0, 0, 96, 0, 0],
    ' ': [0, 0, 0, 0, 0]}
BAR5 = [0, 14, 0]            # basic_date_time separator: a 3-pixel bar
SLASH7 = [3, 28, 96]         # 4x7-height slash

INVADER = [[0x18, 0x3C, 0x7E, 0xDB, 0xFF, 0x24, 0x5A, 0xA5], [0x18, 0x3C, 0x7E, 0xDB, 0xFF, 0x5A, 0x81, 0x42]]


class Frame:
    def __init__(self):
        self.px = [[0] * H for _ in range(W)]

    def p(self, x, y, v=1):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H:
            self.px[x][y] = v

    def cols(self, x, y, cols, h):
        for i, c in enumerate(cols):
            for r in range(h):
                if c & (1 << (h - 1 - r)):
                    self.p(x + i, y + r)

    def d35(self, x, y, d):  self.cols(x, y, F35[d], 5)
    def d47(self, x, y, d):  self.cols(x, y, F47[d], 7)
    def d512(self, x, y, d): self.cols(x, y, F512[d], 12)

    def text(self, x, y, s):
        for i, c in enumerate(s):
            self.cols(x + 6 * i, y, F57.get(c, F57[' ']), 7)

    def sprite(self, x, y, rows):
        for j, r in enumerate(rows):
            for i, c in enumerate(r):
                if c == '#':
                    self.p(x + i, y + j)

    def line(self, x0, y0, x1, y1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(int(math.ceil(n)) + 1):
            self.p(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n)

    def clear_from(self, x0):
        for x in range(max(0, int(x0)), W):
            for y in range(H):
                self.px[x][y] = 0

    def image(self):
        im = Image.new("RGB", (W * LED, H * LED), BG)
        d = ImageDraw.Draw(im)
        for x in range(W):
            for y in range(H):
                cx, cy, r = x * LED + LED / 2, y * LED + LED / 2, LED * 0.38
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ON if self.px[x][y] else OFF)
        return im


def save(name, frames, ms=FRAME_MS):
    imgs = [f.image() for f in frames]
    imgs[0].save(os.path.join(OUT, name + ".gif"), save_all=True, append_images=imgs[1:], duration=ms, loop=0,
                 optimize=True)


rnd = random.Random(2026)


# ------------------------------------------------------- shared pieces ----
def two(f, fn, x, y, v, step):
    fn(x, y, v // 10)
    fn(x + step, y, v % 10)


def time_4x7(f, y, h, m, colon=True):
    two(f, f.d47, 1, y, h, 5)
    if colon:
        f.p(11, y + 2); f.p(11, y + 4)
    two(f, f.d47, 13, y, m, 5)


def time_5x12(f, h, m):
    two(f, f.d512, 0, 2, h, 6)
    two(f, f.d512, 13, 2, m, 6)


def time_side(f, h, m):          # hours above minutes, 3x5, right side
    two(f, f.d35, 15, 2, h, 4)
    two(f, f.d35, 15, 9, m, 4)


def seconds_bar(f, s, x0=0, n=W, ytop=0, ybot=15):
    """first 30 s: a line grows left to right on row ytop; last 30 s: it goes on right to left on row ybot"""
    top = 1 + s * n // 30 if s < 30 else n
    bot = 0 if s < 30 else 1 + (s - 30) * n // 30
    for i in range(n):
        if i < top: f.p(x0 + i, ytop)
        if i < bot: f.p(x0 + n - 1 - i, ybot)


def calendar(f, year=False):     # big_time interlude: weekday (then the year) + dd/mm
    if year:
        two(f, f.d47, 2, 0, 20, 5); two(f, f.d47, 12, 0, 26, 5)
    else:
        f.text(3, 0, "DOM")
    two(f, f.d47, 1, 9, 13, 5)
    f.cols(11, 9, SLASH7, 7)
    two(f, f.d47, 15, 9, 12, 5)


# ----------------------------------------------------- normal animations --
def big_time():
    fr = []
    for i in range(20):
        f = Frame(); time_5x12(f, 14, 5); seconds_bar(f, 10 + i * 2, 0, 24); fr.append(f)
    for i in range(20):
        f = Frame(); calendar(f, i >= 10); fr.append(f)
    for i in range(8):
        f = Frame(); time_5x12(f, 14, 5); seconds_bar(f, 33 + i * 3, 0, 24); fr.append(f)
    save("big_time", fr)


def basic_date_time():
    fr = []
    for s in range(0, 60, 2):
        f = Frame()
        if s % 10 >= 8:                                  # every 10 s the year, for 2 s
            for k, d in enumerate([2, 0, 2, 6]): f.d35(4 + 4 * k, 2, d)
        else:
            two(f, f.d35, 4, 2, 13, 3); f.cols(10, 2, BAR5, 5); two(f, f.d35, 13, 2, 12, 3)
        time_4x7(f, 8, 14, 5)
        edge_seconds(f, s)
        fr.append(f)
    save("basic_date_time", fr)


EDGE = [(x, 0) for x in range(24)] + [(23, y) for y in range(1, 15)] + \
       [(x, 15) for x in range(23, -1, -1)] + [(0, y) for y in range(14, 0, -1)]


def edge_seconds(f, s):
    """the seconds run around the edge of the screen, clockwise from the top left corner"""
    for (x, y) in EDGE[:1 + s * 76 // 60]:
        f.p(x, y)


def game_frames(sprite_frames, y0, bob=True, trail=None, secs=False):
    """time in 4x7, a sprite crosses right to left erasing it, then the new
    time fades back in dot by dot (as game_time does)"""
    fr = []
    w = len(sprite_frames[0][0])
    for i in range(W + w + 2):
        f = Frame(); time_4x7(f, 4, 14, 5)
        if secs:
            edge_seconds(f, 59)
        x = W - i
        f.clear_from(x + w)
        f.sprite(x, y0 + (1 if bob and i % 4 >= 2 else 0), sprite_frames[(i // 2) % len(sprite_frames)])
        if trail:
            trail(f, x + w, y0)
        fr.append(f)
    target = Frame(); time_4x7(target, 4, 14, 6)
    dots = [(x, y) for x in range(W) for y in range(H)]
    rnd.shuffle(dots)
    shown = Frame()
    for k in range(0, len(dots), 24):
        for (x, y) in dots[k:k + 24]:
            shown.px[x][y] = target.px[x][y]
        f = Frame(); f.px = [col[:] for col in shown.px]; fr.append(f)
    for s in range(6):
        if secs:
            target = Frame(); time_4x7(target, 4, 14, 6); edge_seconds(target, 5 + s)
        fr.append(target)
    return fr


TETRIS = [[0x00, 0x00, 0xFF, 0xFF, 0x00, 0x00, 0x00, 0x00], [0x03] * 8, [0x00, 0x00, 0x3C, 0x3C, 0x3C, 0x3C, 0x00, 0x00],
          [0x00, 0x3F, 0x3F, 0x03, 0x03, 0x00, 0x00, 0x00], [0x00, 0x00, 0x00, 0x30, 0x30, 0x3F, 0x3F, 0x00],
          [0x00, 0x00, 0x03, 0x03, 0x03, 0x03, 0x0F, 0x0F], [0x03, 0x03, 0x0F, 0x0F, 0x0C, 0x0C, 0x00, 0x00],
          [0x00, 0x00, 0x3C, 0x3C, 0x0F, 0x0F, 0x00, 0x00]]        # fonts.h tetris_8x8: 8 columns, bit 7 = top row
PACMAN = [[0b00000000000, 0b00100000100, 0b01100000110, 0b01100000110, 0b11010001111, 0b11111011111, 0b11111111111,
           0b11111111111, 0b01111111110, 0b01111111110, 0b00111111100, 0b00001110000],
          [0b00010001000, 0b00111011100, 0b01111011110, 0b01111111110, 0b11011111111, 0b11111111111, 0b11111111111,
           0b11111111111, 0b01111111110, 0b01111111110, 0b00111111100, 0b00001110000],
          [0b00001110000, 0b00111111100, 0b01111111110, 0b01111111110, 0b11011111111, 0b11111111111, 0b11111111111,
           0b11111111111, 0b01111111110, 0b01111111110, 0b00111111100, 0b00001110000]]  # fonts.h: 12 columns, 11 rows


def eat_frames(steps):
    """the time, eaten by a sprite: steps = list of lists of (x, y) dots, one per frame;
    each sprite draws its dots and erases them when it moves on (as put_ and del_ do)"""
    base = Frame(); time_4x7(base, 4, 14, 5); edge_seconds(base, 59)
    fr = []
    for dots in steps:
        f = Frame(); f.px = [col[:] for col in base.px]
        for (x, y) in dots:
            f.p(x, y)
            if 0 <= x < W and 0 <= y < H:
                base.px[x][y] = 0
        fr.append(f)
    return fr + fade_in()


def fade_in():
    """the new time comes back dot by dot, then the seconds start again"""
    target = Frame(); time_4x7(target, 4, 14, 6)
    dots = [(x, y) for x in range(W) for y in range(H)]
    rnd.shuffle(dots)
    shown = Frame(); fr = []
    for k in range(0, len(dots), 24):
        for (x, y) in dots[k:k + 24]:
            shown.px[x][y] = target.px[x][y]
        f = Frame(); f.px = [col[:] for col in shown.px]; fr.append(f)
    for s in range(6):
        f = Frame(); time_4x7(f, 4, 14, 6); edge_seconds(f, 5 + s); fr.append(f)
    return fr


def game_tetris():
    steps = []
    for _ in range(4):                                     # some pieces fall, one after the other
        x, shape = rnd.randrange(-2, W - 6), TETRIS[rnd.randrange(8)]
        for y in range(-8, 16, 2):
            steps.append([(x + c, y + r) for c in range(8) for r in range(8) if shape[c] & (128 >> r)])
    save("game_tetris", eat_frames(steps))


def game_pacman():
    steps = []
    for i in range(18):                                    # open, half, closed, half: one dot to the left every 2
        x = W - 2 * i
        for k, fr_ in enumerate((0, 1, 2, 1)):
            xx = x - (k >= 2)
            steps.append([(xx + c, 2 + r) for c in range(12) for r in range(11) if PACMAN[fr_][c] & (1024 >> r)])
    save("game_pacman", eat_frames(steps[::2]))


def invader_rows(spr):
    return ["".join('#' if b & (128 >> c) else '.' for c in range(8)) for b in spr]


def game_time():
    save("game_time", game_frames([invader_rows(s) for s in INVADER], 4, bob=False, secs=True))


GAME_SPRITES = {
    "ghost": [['.#####.', '#.....#', '#.#.#.#', '#.....#', '#..#..#', '#.....#', '#.#.#.#'],
              ['.#####.', '#.....#', '#.#.#.#', '#.....#', '#..#..#', '#.....#', '.#.#.#.']],
    "bat": [['#.....#', '##.#.##', '.#####.', '..#.#..'], ['..#.#..', '.#####.', '##...##', '#.....#']],
    "sleigh": None,         # filled in below: the same sleigh as the Christmas animation
    "befana": [['...#......', '..###.....', '.#####....', '..#.#.....', '.#####..##', '##########', '..#.#...##'],
               ['...#......', '..###.....', '.#####....', '..#.#.....', '.#####..##', '##########', '.#...#..##']],
    "bunny": None,          # filled in below: BUNNY mirrored (it walks right to left)
    "cake": [['.#.#.#.', '.#.#.#.', '#######', '#.#.#.#', '#######', '#.....#', '#######'],
             ['#..#..#', '.#.#.#.', '#######', '#.#.#.#', '#######', '#.....#', '#######']],
    "rocket": [['..##.....', '.#######.', '#########', '.#######.', '..##.....']],
}


BUNNY = [[".......##.##..", ".......##.##..", ".......##.##..", "........####..", ".......######.",
          ".......##.###.", "....########..", "...########...", "##.#######....", "##.#######....",
          "...######.....", "...##..###...."],
         [".........##.##", "........##.##.", ".......##.##..", "........####..", ".......######.",
          "......###.###.", "..#########...", "##########....", "##.######.....", "...#######....",
          "..##....##....", ".##......##..."]]
GAME_SPRITES["bunny"] = [[r[::-1] for r in fr] for fr in BUNNY]


def rocket_trail(f, x, y0):
    for k in range(1, 5):
        if rnd.random() < 0.6:
            f.p(x + k, y0 + 2 + rnd.choice([-1, 0, 1]))


def game_themes():
    for name, frames in GAME_SPRITES.items():
        h = len(frames[0])
        save("game_" + name, game_frames(frames, (H - h) // 2, bob=(name != "rocket"),
                                         trail=rocket_trail if name == "rocket" else None))


def pong_time():
    fr = []
    bx, by, dx, dy = 3.0, 9.0, 1, 1
    for i in range(60):
        f = Frame()
        two(f, f.d35, 4, 0, 14, 4); two(f, f.d35, 13, 0, 5, 4)
        for y in range(6, 16, 2):
            f.p(11, y)
        bx += dx; by += dy * 0.7
        if bx >= 22 or bx <= 1: dx = -dx
        if by >= 15 or by <= 6: dy = -dy
        f.p(bx, by)
        for px in (0, 23):
            ly = min(13, max(6, int(by) - 1))
            for k in range(3):
                f.p(px, ly + k)
        fr.append(f)
    save("pong_time", fr)


def analog_dot_time():
    fr = []
    cx, cy = 7, 7.5
    for i in range(48):
        f = Frame()
        for h in range(12):
            a = h * math.pi / 6
            f.p(cx + 7 * math.sin(a), cy - 7 * math.cos(a))
        mm = (5 + i * 1.25) % 60
        hh = 10 + mm / 60
        am, ah = mm / 60 * 2 * math.pi, hh / 12 * 2 * math.pi
        f.line(cx, cy, cx + 5.5 * math.sin(am), cy - 5.5 * math.cos(am))
        f.line(cx, cy, cx + 3.5 * math.sin(ah), cy - 3.5 * math.cos(ah))
        sec = i * 5 % 60                                   # the seconds dot, just inside the hour dots
        f.p(cx + 6 * math.sin(sec * math.pi / 30), cy - 6 * math.cos(sec * math.pi / 30))
        two(f, f.d35, 17, 2, 13, 4)
        for x in range(17, 24):
            f.p(x, 8)
        two(f, f.d35, 17, 10, 12, 4)
        fr.append(f)
    save("analog_dot_time", fr)


def settings_menu():
    fr = []
    def dots(f, k):
        for i in range(7):
            x = 3 + 3 * i
            f.p(x, 15)
            if i == k:
                f.p(x - 1, 15); f.p(x + 1, 15)
    for page in range(7):
        for b in range(6):
            on = b % 2 == 0
            f = Frame()
            if page <= 2:
                if on or page != 2: two(f, f.d47, 1, 1, 13, 5)
                f.cols(11, 1, SLASH7, 7)
                if on or page != 1: two(f, f.d47, 15, 1, 12, 5)
                if on or page != 0:
                    for k, d in enumerate([2, 0, 2, 6]): f.d35(5 + 4 * k, 9, d)
            elif page <= 4:
                if on or page != 3: two(f, f.d47, 1, 1, 14, 5)
                f.p(12, 3); f.p(12, 5)
                if on or page != 4: two(f, f.d47, 15, 1, 5, 5)
            elif page == 5:
                f.text(3, 0, "ORA")
                if on: two(f, f.d47, 7, 8, 24, 5)
            else:
                f.text(3, 0, "LEG")
                if on: f.text(6, 8, "SI")
            dots(f, page)
            fr.append(f)
    save("settings_menu", fr, 250)


# ---------------------------------------------------- special animations --
STAR7 = [['...#...', '...#...', '..###..', '#######', '..###..', '...#...', '...#...'],
         ['.......', '.#.#.#.', '..###..', '.#####.', '..###..', '.#.#.#.', '.......']]


SANTA = ['.......##....', '......####...', '......#.#.##.', '......####.##', '#.....###.###', '#.##########.',
         '#.#########..', '.##########..', '..#.....#....', '.###########.']
SANTA_ARM = [[(5, 2), (4, 1)], [(5, 3), (4, 3)]]          # the arm waves: up, down
DEER = [['.#.#...', '..#....', '.##....', '##.####', '..#####', '..#...#', '.#...#.'],
        ['.#.#...', '..#....', '.##....', '##.####', '..#####', '..#..#.', '..#..#.']]
SKY_STARS = [(2, 1), (9, 3), (15, 0), (21, 2), (5, 13), (19, 14), (12, 12)]
BOB8 = [0, 1, 1, 1, 0, -1, -1, -1]


def sleigh(f, x, y, i, xor=False):
    """the reindeer, the reins and Santa waving; xor: inverted over the moon"""
    def dot(a, b):
        if 0 <= a < W and 0 <= b < H:
            f.px[a][b] = f.px[a][b] ^ 1 if xor else 1
    def spr(a, b, rows):
        for j, r in enumerate(rows):
            for k, c in enumerate(r):
                if c == '#':
                    dot(a + k, b + j)
    spr(x, y + 2, DEER[(i // 2) % 2])
    for k in range(5):
        dot(x + 6 + k, y + 5 + (k >= 2))
    spr(x + 10, y, SANTA)
    for (a, b) in SANTA_ARM[(i // 2) % 2]:
        dot(x + 10 + a, y + b)


def sleigh_rows(i):
    """the sleigh as sprite rows (23x10), for game_time"""
    f = Frame(); sleigh(f, 0, 0, i)
    return ["".join('#' if f.px[x][y] else '.' for x in range(23)) for y in range(10)]


GAME_SPRITES["sleigh"] = [sleigh_rows(0), sleigh_rows(2)]


def snow(f, flakes, s, xor=False):
    """8 flakes falling slowly and swaying"""
    for fl in flakes:
        if s & 1: fl[1] += 1
        if rnd.randrange(3) == 0: fl[0] += rnd.choice([-1, 0, 1])
        if fl[1] > 15: fl[0], fl[1] = rnd.randrange(W), 0
        if 0 <= fl[0] < W:
            f.px[fl[0]][fl[1]] = f.px[fl[0]][fl[1]] ^ 1 if xor else 1


def new_flakes():
    return [[rnd.randrange(W), rnd.randrange(H)] for _ in range(8)]


def santa_stars():
    fr = []
    flakes = new_flakes()
    for s in range(52):
        f = Frame()
        for k, (a, b) in enumerate(SKY_STARS):
            if (s + k * 3) % 7:
                f.p(a, b)
        snow(f, flakes, s)
        sleigh(f, 24 - s, 3 + BOB8[(s // 2) % 8], s)
        fr.append(f)
    save("xmas_santa_stars", fr)


def in_moon(x, y):
    return (x - 15) ** 2 + (y - 7) ** 2 < 44


def santa_moon():
    fr = []
    flakes = new_flakes()
    for s in range(52):
        f = Frame()
        for x in range(W):
            for y in range(H):
                if in_moon(x, y):
                    f.p(x, y)
        snow(f, flakes, s, xor=True)
        sleigh(f, 26 - s, 4 + BOB8[(s // 2) % 8], s, xor=True)
        fr.append(f)
    save("xmas_santa_moon", fr)


TREE = ['.....#.....', '....###....', '.....#.....', '....#.#....', '...#...#...', '..##...##..', '...#...#...',
        '..#.....#..', '.#.......#.', '##.......##', '..#.....#..', '.#.......#.', '#.........#', '###########',
        '....###....']
TREE_LIGHTS = [(5, 4), (4, 6), (6, 6), (3, 8), (5, 8), (7, 8), (2, 10), (4, 10), (6, 10), (8, 10), (3, 12), (5, 11),
               (7, 12), (9, 12), (1, 12)]


SNOWMAN = [  # the whole screen: centered snowman (arms apart), snow on the ground
    '.........#####..........',
    '.........#####..........',
    '.......#########........',
    '........#.#.#.#.........',
    '........#..#..#.........',
    '........#.###.#.........',
    '.........#####..........',
    '.......#...#...#........',
    '......#.........#.......',
    '.....#.....#.....#......',
    '.....#...........#......',
    '.....#.....#.....#......',
    '.....#...........#......',
    '.#....#.........#.....#.',
    '###....#.......#.....###',
    '########################',
]
_ARM = [[(17, 7), (18, 6), (19, 5), (20, 4), (21, 4), (20, 3)],             # right arm: out, up
        [(17, 7), (18, 6), (18, 5), (18, 4), (19, 3), (17, 3)]]
SNOWMAN_ARM = [_ARM[0] + [(22 - x, y) for (x, y) in _ARM[1]],              # both arms wave, in turn
               _ARM[1] + [(22 - x, y) for (x, y) in _ARM[0]]]


def snowman():
    fr = []
    flakes = new_flakes()
    for s in range(40):
        f = Frame(); f.sprite(0, 0, SNOWMAN)
        for (a, b) in SNOWMAN_ARM[(s // 2) % 2]:
            f.p(a, b)
        snow(f, flakes, s)
        fr.append(f)
    save("xmas_snowman", fr, 200)


def tree():
    fr = []
    for i in range(30):
        f = Frame(); f.sprite(0, 0, TREE)
        f.p(4, 15); f.p(5, 15); f.p(6, 15)
        for (x, y) in TREE_LIGHTS:
            if rnd.random() < 0.45:
                f.p(x, y)
        time_side(f, 14, 5)
        fr.append(f)
    save("xmas_tree", fr)


JOSEPH = ['.#.', '###', '.#.', '###', '###']
MARY = ['##.', '###', '.#.', '###', '###']
MANGER = ['.#.', '###', '#.#']


def shed(f):
    """the lean-to: a sloping roof with straw, on two posts"""
    f.line(0, 5, 15, 9)
    for x in range(1, 15, 2):
        f.p(x, 7 + (x * 4 + 7) // 15)
    for y in range(7, 15):
        f.p(2, y)
    for y in range(10, 15):
        f.p(14, y)
    for x in range(W):
        f.p(x, 15)
    f.sprite(4, 10, JOSEPH)
    f.sprite(7, 12, MANGER)
    f.sprite(10, 10, MARY)


def nativity():
    """the twinkling comet crosses the sky above the shed from right to left"""
    fr = []
    for i in range(44):
        f = Frame(); shed(f)
        x = W + 1 - i
        y = int((x + 24) / 12) - 4
        for n in range(1, 11):
            for w in range(2):
                if rnd.randrange(12) >= n:
                    f.p(x + 6 + n, y + 3 - n // 4 + w)
        f.sprite(x, y, STAR7[(i // 2) % 2])
        fr.append(f)
    save("xmas_nativity", fr)


def burst(f, cx, cy, r):
    for k in range(8):
        a = k * math.pi / 4
        f.p(cx + r * math.cos(a), cy + r * math.sin(a))
        if r > 2:
            f.p(cx + (r - 2) * math.cos(a + 0.4), cy + (r - 2) * math.sin(a + 0.4))


def scroll_frames(text, y=4, step=2):
    fr = []
    width = len(text) * 6
    for off in range(W, -width, -step):
        f = Frame(); f.text(off, y, text); fr.append(f)
    return fr


def new_year():
    fr = []
    for n in (3, 2, 1):
        for _ in range(7):
            f = Frame(); f.d512(9, 2, n); fr.append(f)
    for k in range(30):
        f = Frame()
        burst(f, 6, 6, (k % 10) / 1.6); burst(f, 17, 8, ((k + 5) % 10) / 1.6); burst(f, 11, 4, ((k + 3) % 10) / 1.8)
        fr.append(f)
    fr += scroll_frames("BUON 2027!")
    save("newyear", fr)


BEFANA = ['......#.........', '.....###........', '....#####.......', '..#########.....', '....#...#.......',
          '...##...#.......', '....#..#........', '...######....###', '################', '....#.#.....####',
          '...##.##.....###']


def befana():
    fr = []
    for s in range(48):
        f = Frame()
        x, y = 24 - s, 2 + round(math.sin(s / 3) * 1.5)
        f.sprite(x, y, BEFANA)
        for k in range(5):
            if rnd.random() < 0.5:
                f.p(x + 17 + k * 2, y + 7 + rnd.randrange(4))
        fr.append(f)
    save("befana", fr)


EGG = ['..###..', '.#...#.', '#.....#', '#.#.#.#', '##.#.##', '#.....#', '#.#.#.#', '.#.#.#.', '..###..']


def easter_bunny():
    fr = []
    for s in range(38):
        f = Frame()
        up = s % 4 < 2
        ground(f)
        f.sprite(2, 7, FLOWER[0]); f.sprite(16, 7, FLOWER[0])   # tulips along the way
        f.sprite(s - 12, 3, BUNNY[1 if up else 0])
        fr.append(f)
    save("easter_bunny", fr)


def easter_egg():
    fr = []
    for i in range(24):
        f = Frame(); f.sprite(1 + (1 if i % 8 >= 4 else 0), 3, EGG); time_side(f, 14, 5); fr.append(f)
    save("easter_egg", fr)


PUMPKIN = ['......##.....', '.....##......', '..#########..', '.#.........#.', '#...#...#...#', '#..###.###..#',
           '#...........#', '#..#.#.#.#..#', '#...#.#.#...#', '.#.........#.', '..#########..']
PUMPKIN_FACE = [(4, 4), (3, 5), (4, 5), (5, 5), (8, 4), (7, 5), (8, 5), (9, 5), (3, 7), (5, 7), (7, 7), (9, 7), (4, 8),
                (6, 8), (8, 8)]


def pumpkin():
    fr = []
    for i in range(36):
        f = Frame(); f.sprite(5, 4, PUMPKIN)
        for (x, y) in PUMPKIN_FACE:
            if rnd.random() < 0.75:
                f.p(5 + x, 4 + y)
        bx = (i % 30) - 6
        f.sprite(23 - bx - 7, 0 if i % 4 < 2 else 1, GAME_SPRITES["bat"][i % 2])
        fr.append(f)
    save("halloween_pumpkin", fr)


GHOST_BIG = [['..#####..', '.#.....#.', '#.##.##.#', '#.##.##.#', '#.......#', '#...#...#', '#..#.#..#', '#...#...#',
              '#.......#', '#.#.#.#.#', '##.#.#.##'],
             ['..#####..', '.#.....#.', '#.##.##.#', '#.##.##.#', '#.......#', '#...#...#', '#..#.#..#', '#...#...#',
              '#.......#', '#.......#', '.#.#.#.#.']]


def ghost():
    fr = []
    for i in range(24):
        f = Frame(); f.sprite(7, [3, 4, 5, 4][(i // 2) % 4], GHOST_BIG[(i // 2) % 2]); fr.append(f)
    save("halloween_ghost", fr)


GIFT = ['...##.##...', '....###....', '###########', '#....#....#', '###########', '#....#....#', '#....#....#',
        '#....#....#', '###########']
HEART = ['.##.##.', '#######', '#######', '.#####.', '..###..', '...#...']


def cake(f, flicker):
    for c in range(4):
        x = 4 + c * 5
        for y in (5, 6, 7):
            f.p(x, y)
        if flicker():
            f.p(x, 4)
        if flicker():
            f.p(x + rnd.choice([-1, 1]), 3)
        if flicker():
            f.p(x, 3)
    for x in range(1, 23):
        f.p(x, 8); f.p(x, 14)
    for y in range(9, 14):
        f.p(1, y); f.p(22, y)
    for x in range(3, 21, 3):
        f.p(x, 11); f.p(x + 1, 10); f.p(x + 2, 11)
    for x in range(W):
        f.p(x, 15)


HEART_M = ['.#.#.', '#####', '#####', '.###.', '..#..']
RING = [['..###..', '...#...', '.##.##.', '#.....#', '.#...#.', '..###..'],      # the stone, the band
        ['.#.#.#.', '..###..', '.##.##.', '#.....#', '.#...#.', '..###..']]      # the stone sparkles
FLOWER = [['.......', '...#...', '..###..', '.#####.', '..###..', '#..#..#', '.#.#.#.', '..###..'],   # tulip bud
          ['#..#..#', '##.#.##', '#######', '.#####.', '..###..', '#..#..#', '.#.#.#.', '..###..']]   # open tulip
BALLOONS = [['###....', '###.###', '###.###', '.#..###', '.#...#.', '..#.#..', '...#...', '...#...'],
            ['....###', '###.###', '###.###', '###..#.', '.#...#.', '..#.#..', '...#...', '...#...']]
BEAT = 'LMLMMM'                     # the heart beats: lub-dub, pause


def gift_open(f, heart_y, item=None):
    if heart_y is not None:
        f.sprite(8, heart_y, item or HEART)
    for x in range(6, 17):
        for y in range(9, H):
            f.px[x][y] = 0
    f.sprite(6, 9, GIFT[3:])


def side_bursts(f, k, c):
    for b in range(2):
        phase = (k + b * 4) % 8
        if phase == 0:
            c[b] = (rnd.randrange(19, 22) if b else rnd.randrange(2, 5), rnd.randrange(2, 13))
        if phase < 6:
            burst(f, c[b][0], c[b][1], phase * 4 / 8 * 0.9)


def birthday(wedding=False, kiss=False, nameday=False):
    fr = []
    item = RING[0] if wedding else FLOWER[0] if kiss else BALLOONS[0] if nameday else HEART
    for s in range(12):                                   # the gift shakes
        f = Frame(); x = 6 + ((s % 2) * 2 - 1 if s > 5 else 0)
        f.sprite(x, 6, GIFT[:3]); f.sprite(x, 9, GIFT[3:]); fr.append(f)
    for k in range(9):                                    # the lid is lifted, the heart rises
        f = Frame(); gift_open(f, 10 - k, item); f.sprite(6, 6 - k, GIFT[:3]); fr.append(f)
    c = [(3, 5), (20, 9)]
    for k in range(36):                                   # the heart beats, firecrackers on the sides
        f = Frame()
        if wedding:
            gift_open(f, 2, RING[0] if k % 6 < 3 else RING[1])      # the stone sparkles
        elif kiss:                                               # the flower opens
            gift_open(f, 2, FLOWER[1 if k >= 6 else 0])
        elif nameday:                                            # the balloons bob
            gift_open(f, 2, BALLOONS[(k // 3) % 2])
        elif BEAT[k % 6] == 'L':
            gift_open(f, 2)
        else:
            gift_open(f, None); f.sprite(9, 3, HEART_M)
        f.sprite(6, -2, GIFT[:3])
        side_bursts(f, k, c)
        fr.append(f)
    fr += scroll_frames("BUON ANNIVERSARIO ROSSI 6 ANNI!" if wedding else "ROSSI 16 ANNI DAL PRIMO BACIO!" if kiss
                        else "BUON ONOMASTICO MARIO!" if nameday
                        else "AUGURI MARIO 36 ANNI!")
    for _ in range(26):                                   # then the cake
        f = Frame(); cake(f, lambda: rnd.random() < 0.7); fr.append(f)
    save("anniversary" if wedding else "first_kiss" if kiss else "nameday" if nameday else "birthday", fr)


def anniversary():
    birthday(wedding=True)


def first_kiss():
    birthday(kiss=True)


def nameday():
    birthday(nameday=True)


# ------------------------------------------- seasons, Easter days, more --
# Integer logic, the same as specials.ino (sin60, fb_disc, fb_rays, tables).
DIR8 = [[(8, 0), (6, 6), (0, 8), (-6, 6), (-8, 0), (-6, -6), (0, -8), (6, -6)],
        [(7, 3), (3, 7), (-3, 7), (-7, 3), (-7, -3), (-3, -7), (3, -7), (7, -3)]]
SIN64 = [0, 7, 13, 20, 26, 32, 38, 43, 48, 52, 55, 58, 61, 63, 64, 64]
HILL = [int(15 - 5 * math.exp(-((x - 12) / 6.5) ** 2)) for x in range(W)]           # Golgotha
TOMB_ARC = [int(15 - 11 * math.sqrt(max(0, 1 - ((x - 8) / 7) ** 2))) for x in range(15)]
ARC10 = [int(round(6 * math.sin(math.pi * s / 9))) for s in range(10)]              # a snowball's flight
BUTTERFLY = [['##.##', '#####', '.#.#.', '##.##'], ['.#.#.', '#####', '.#.#.', '.#.#.']]
BOAT = ['..#....', '.###...', '#####..', '..#....', '#######', '.#####.']
LEAF_S = [['.##', '##.'], ['##.', '.##']]
HEAD2 = ['.###.', '#...#', '#...#', '.###.']                                         # two-ball snowman
BASE2 = ['..###..', '.#...#.', '#.....#', '#.....#', '.#...#.', '..###..']
RISEN = [['..#..', '#####', '..#..', '.###.', '.#.#.'],          # arms open
         ['#.#.#', '.###.', '..#..', '.###.', '.#.#.']]          # arms raised
RISEN_WALK = [['..#..', '.###.', '#.#.#', '..#..', '.#.#.'], ['..#..', '.###.', '#.#.#', '..#..', '..#..']]
UMBRELLA = [['....#....', '..#####..', '.#######.', '#########', '#.#.#.#.#', '....#....', '....#....', '....#....', '...###...'],
            ['....#....', '..#####..', '.#######.', '#########', '.#.#.#.#.', '....#....', '....#....', '....#....', '...###...']]
MUSHROOM = [['..#####..', '.##.#.##.', '####.####', '#.#####.#', '#########', '...#.#...', '...#.#...', '...###...'],
            ['..#####..', '.#.##.##.', '###.#####', '##.###.##', '#########', '...#.#...', '...#.#...', '...###...']]
P_SNOWMAN = ['.' + r + '.' for r in HEAD2] + BASE2


def rows_of(f, x0, w, h=H):
    return [''.join('#' if f.px[x][y] else '.' for x in range(x0, x0 + w)) for y in range(h)]


def _tree():                          # autumn: trunk, two branches, the crown
    f = Frame()
    for y in range(9, 15):
        f.p(4, y); f.p(5, y)
    f.line(5, 10, 8, 7); f.line(4, 11, 1, 8)
    for x in range(10):
        for y in range(1, 8):
            if 9 * (x - 5) ** 2 + 25 * (y - 4) ** 2 <= 225 and (x * 7 + y * 3) % 4:
                f.p(x, y)
    return rows_of(f, 0, 10, 15)


def _crosses():                       # Golgotha: the hill's edge and three crosses
    f = Frame()
    for x in range(W):
        f.p(x, HILL[x]); f.p(x, 15)
    for x, y, h, arm in ((12, 1, 10, 2), (5, 6, 7, 1), (19, 6, 7, 1)):
        for yy in range(y, y + h):
            f.p(x, yy)
        for xx in range(x - arm, x + arm + 1):
            f.p(xx, y + 2)
    return rows_of(f, 0, W)


def _tomb():                          # the rock tomb with its dark doorway
    f = Frame()
    for x in range(1, 15):
        f.p(x, TOMB_ARC[x])
    f.p(1, 14); f.p(15, 14)
    for y in range(9, 15):
        f.p(4 if y > 10 else 5, y); f.p(12 if y > 10 else 11, y)
    for x in range(6, 11):
        f.p(x, 8)
    return rows_of(f, 1, 15, 15)     # from column 1: symmetric, half of it in sprites.h


TREE_A, CROSSES, TOMB = _tree(), _crosses(), _tomb()


def sin60(i):
    i %= 60
    q, r = i // 15, i % 15
    v = SIN64[15 - r if q & 1 else r]
    return -v if q >= 2 else v


def cdiv(a, b):                       # C integer division (truncates toward zero)
    return int(a / b)


def fb_disc(f, cx, cy, r, v=1, fill=True):
    for x in range(W):
        for y in range(H):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= r * r + r and (fill or d >= (r - 1) * (r - 1) + (r - 1)):
                f.px[x][y] = v


def fb_rays(f, cx, cy, r, k):         # 8 dots at radius r/8, DIR8 set k
    for (dx, dy) in DIR8[k]:
        f.p(cx + cdiv(dx * r, 64), cy + cdiv(dy * r, 64))


def box(f, x, y, w, h, v=0):           # fb_box()
    for i in range(w):
        for j in range(h):
            f.p(x + i, y + j, v)


def ground(f):
    for x in range(W):
        f.p(x, 15)


def season_spring():
    fr = []
    for s in range(36):
        f = Frame(); ground(f)
        for k in range(3):                                   # three tulips grow, one after the other
            t = s - k * 5
            if t > 0:
                h = min(8, t)
                f.sprite(k * 8, 15 - h, FLOWER[1 if t > 10 else 0][:h])
        f.sprite(cdiv(s * 29, 35) - 5, 3 + BOB8[s % 8], BUTTERFLY[s % 2])
        fr.append(f)
    fr += scroll_frames("BENVENUTA PRIMAVERA!")
    save("season_spring", fr)


def season_summer():
    fr = []
    for s in range(30):
        f = Frame()
        fb_disc(f, 7, 6, 3)                                  # the sun, its rays turn
        fb_rays(f, 7, 6, 44, s % 2)
        for x in range(W):                                   # the sea
            f.p(x, 14 + (1 if (x + s) % 6 < 3 else 0))
            if (x + s) % 6 == 0:
                f.p(x, 13)
        f.sprite(16 - s // 6, 8 + BOB8[s % 8] // 1, BOAT)
        fr.append(f)
    fr += scroll_frames("BENVENUTA ESTATE!")
    save("season_summer", fr)


def season_autumn():
    fr = []
    lv = [[rnd.randrange(W), rnd.randrange(-16, 0)] for _ in range(6)]
    for s in range(40):
        f = Frame(); ground(f)
        f.sprite(0, 0, TREE_A)
        for k, l in enumerate(lv):                           # the leaves fall, swaying
            if s & 1: l[1] += 1
            l[0] += rnd.choice([-1, 0, 1])
            if l[1] > 13: l[0], l[1] = rnd.randrange(2, 10), 4
            f.sprite(l[0] + 8, l[1], LEAF_S[(s // 3 + k) % 2])
        fr.append(f)
    fr += scroll_frames("BENVENUTO AUTUNNO!")
    save("season_autumn", fr)


def season_winter():
    fr = []
    flakes = new_flakes()
    for s in range(48):
        f = Frame(); ground(f)
        fb_disc(f, 11, 4, 2)                                 # the sun in the middle
        fb_rays(f, 11, 4, 32, (s >> 1) & 1)
        for n, x0 in enumerate((1, 16)):                     # two snowmen, built one after the other
            t = s - 4 - n * 12
            if t >= 0:
                if t < 6:                                    # the base is rolled: it grows
                    r = 1 + t // 2
                    fb_disc(f, x0 + 3, 14 - r, r, 1, False)
                else:
                    f.sprite(x0, 9, BASE2)
                if t >= 8:                                   # the head is put on top
                    f.sprite(x0 + 1, 5 + max(0, 10 - t), HEAD2)
        if s >= 34:                                          # both done: they wave
            up = (s & 3) < 2
            for x0 in (1, 16):
                f.p(x0 - 1, 9 if up else 11); f.p(x0 - 2, 8 if up else 11)
                f.p(x0 + 7, 9 if up else 11); f.p(x0 + 8, 8 if up else 11)
        snow(f, flakes, s)
        fr.append(f)
    fr += scroll_frames("BENVENUTO INVERNO!")
    save("season_winter", fr, 180)


def easter_golgotha():
    fr = []
    for s in range(36):
        f = Frame()
        i = 16 - s * 7 // 16                                 # the sun goes down turning right (6 degrees a step)
        fb_disc(f, 12 + cdiv(11 * sin60(i + 15), 64), 15 - cdiv(13 * sin60(i), 64), 2)
        for x in range(W):                                   # the hill hides it
            for y in range(HILL[x], H):
                f.px[x][y] = 0
        f.sprite(0, 0, CROSSES)
        fr.append(f)
    save("easter_golgotha", fr, 200)


def easter_tomb():
    fr = []
    for s in range(60):
        f = Frame()
        t = s - 22                                           # the risen Jesus comes out from inside, on the left,
        if t >= 0:                                           # walks to the middle of the doorway and waves
            x = min(6, t // 2)
            f.sprite(x, 10, RISEN_WALK[(t >> 1) & 1] if x < 6 else RISEN[(t >> 1) & 1])
            box(f, 0, 9, 5, 6)                               # hidden behind the wall on the left
        ground(f)
        f.sprite(1, 0, TOMB)                                 # the rock tomb, its dark doorway
        sx = 8 + min(11, max(0, s - 6) * 3 // 5)             # the stone rolls away to the right
        fb_disc(f, sx, 11, 3, 0); fb_disc(f, sx, 11, 3, 1, False)
        dx, dy = DIR8[0][sx & 7]
        f.p(sx + cdiv(dx * 12, 64), 11 + cdiv(dy * 12, 64))
        fr.append(f)
    save("easter_tomb", fr, 200)


def xmas_snowball():
    fr = []
    L, R = 1, 16
    for t in range(3):
        a, b = (R, L) if t & 1 else (L, R)
        for s in range(14):
            f = Frame(); ground(f)
            for x0 in (L, R):
                f.sprite(x0 + 1, 5, HEAD2); f.sprite(x0, 9, BASE2)
                up = x0 == a and s < 3                         # the thrower raises its arm
                side = 1 if x0 == L else -1
                ax = x0 + 7 if side > 0 else x0 - 1
                f.p(ax, 9 if up else 11); f.p(ax + side, 8 if up else 11)
            if s < 10:                                         # the ball flies in an arc
                f.p(a + 3 + cdiv((b - a) * s, 9), 7 - ARC10[s])
            else:                                              # hit! a puff of snow on the head
                r = (s - 9) * 7
                fb_rays(f, b + 3, 6, r, 0)
                if r > 16: fb_rays(f, b + 3, 6, r - 16, 1)
            fr.append(f)
    save("xmas_snowball", fr, 120)


def pong_mascot(name, frames, from_right):
    """a player scored: the mascot comes in from that player's side and hops across the field"""
    fr = []
    w, h = len(frames[0][0]), len(frames[0])
    if not from_right:                  # the sprites look left: mirrored to go right (put_bmpf FLIP_H)
        frames = [[r[::-1] for r in f] for f in frames]
    for i in range(0, W + w + 2, 2):
        f = Frame()
        two(f, f.d35, 4, 0, 14, 4); two(f, f.d35, 13, 0, 6, 4)
        for y in range(6, 16, 2):
            f.p(11, y)
        fr_ = (i >> 1) & 1
        x = W - i if from_right else i - w
        f.sprite(x, 16 - h - fr_, frames[fr_ % len(frames)])
        fr.append(f)
    save("pong_" + name, fr, 120)


def pong_mascots():
    g = GAME_SPRITES
    pong_mascot("tulip", FLOWER, True)
    pong_mascot("umbrella", UMBRELLA, False)
    pong_mascot("mushroom", MUSHROOM, True)
    pong_mascot("snowman", [P_SNOWMAN], False)
    pong_mascot("ghost", g["ghost"], True)
    pong_mascot("bunny", g["bunny"], True)


def c_bytes(name, vals):
    return "const uint8_t %s[] PROGMEM = { %s };" % (name, ", ".join(str(v) for v in vals))


def c_sprite(name, rows):
    """one sprite as uint16_t words: width, height, then one word per column (bit 0 = top row).
    A sprite symmetric left-right keeps only its left half (and the middle column): height | 0x80.
    A full-screen one symmetric around column 12 is stored 25 wide (column 24 is off the screen)."""
    w, h = len(rows[0]), len(rows)
    assert all(len(r) == w for r in rows) and h <= 16, name
    cols = [sum(1 << y for y in range(h) if rows[y][x] == '#') for x in range(w)]
    if w == W and cols[1:] == cols[1:][::-1]:
        cols.append(cols[0]); w += 1
    if w > 2 and cols == cols[::-1]:
        cols = cols[:(w + 1) // 2]; h |= 0x80
    return "const uint16_t %s[] PROGMEM = { %d, %d, %s };" % (name, w, h, ", ".join("0x%04X" % c for c in cols))


def c_points(name, pts):
    return "const uint8_t %s[][2] PROGMEM = { %s };" % (name, ", ".join("{%d,%d}" % p for p in pts))


def write_header(path):
    g = GAME_SPRITES
    sprites = [("SPR_SANTA", SANTA), ("SPR_DEER0", DEER[0]), ("SPR_DEER1", DEER[1]), ("SPR_STAR7A", STAR7[0]), ("SPR_STAR7B", STAR7[1]), ("SPR_TREE", TREE), ("SPR_SNOWMAN", SNOWMAN), ("SPR_BEFANA", BEFANA),
               ("SPR_GIFT_LID", GIFT[:3]), ("SPR_GIFT_BOX", GIFT[3:]), ("SPR_HEART", HEART), ("SPR_HEART_M", HEART_M), ("SPR_RING0", RING[0]), ("SPR_RING1", RING[1]), ("SPR_FLOWER0", FLOWER[0]), ("SPR_FLOWER1", FLOWER[1]), ("SPR_BALLOONS0", BALLOONS[0]), ("SPR_BALLOONS1", BALLOONS[1]),
               ("SPR_BUNNY0", BUNNY[0]), ("SPR_BUNNY1", BUNNY[1]), ("SPR_EGG", EGG),
               ("SPR_PUMPKIN", PUMPKIN), ("SPR_GHOST_BIG0", GHOST_BIG[0]), ("SPR_GHOST_BIG1", GHOST_BIG[1]),
               ("SPR_JOSEPH", JOSEPH), ("SPR_MARY", MARY), ("SPR_MANGER", MANGER),
               ("SPR_BFLY0", BUTTERFLY[0]), ("SPR_BFLY1", BUTTERFLY[1]), ("SPR_BOAT", BOAT), ("SPR_LEAF0", LEAF_S[0]), ("SPR_LEAF1", LEAF_S[1]),
               ("SPR_HEAD2", HEAD2), ("SPR_BASE2", BASE2), ("SPR_RISEN0", RISEN[0]), ("SPR_RISEN1", RISEN[1]),
               ("SPR_WALK0", RISEN_WALK[0]), ("SPR_WALK1", RISEN_WALK[1]), ("SPR_UMBRELLA0", UMBRELLA[0]), ("SPR_UMBRELLA1", UMBRELLA[1]),
               ("SPR_MUSHROOM0", MUSHROOM[0]), ("SPR_MUSHROOM1", MUSHROOM[1]), ("SPR_P_SNOWMAN", P_SNOWMAN),
               ("SPR_TREE_A", TREE_A), ("SPR_CROSSES", CROSSES), ("SPR_TOMB", TOMB)]
    for name, frames in g.items():
        if name in ("sleigh", "bunny"):  # put_sleigh() draws the sleigh; the bunny is BUNNY mirrored by put_bmpf()
            continue
        for i, fr in enumerate(frames):
            sprites.append(("SPR_G_%s%d" % (name.upper(), i), fr))
    lines = ["// Generated by docs/animations.py --header: do not edit, change the sprites there.",
             "// Each sprite: width, height, then one word per column, bit 0 = top row.", "#pragma once", ""]
    lines += [c_sprite(n, r) for n, r in sprites]
    lines += ["", c_points("TREE_LIGHTS", TREE_LIGHTS), c_points("PUMPKIN_FACE", PUMPKIN_FACE),
              c_points("SKY_STARS", SKY_STARS), c_points("SANTA_ARM", SANTA_ARM[0] + SANTA_ARM[1]),
              c_points("SNOWMAN_ARM", SNOWMAN_ARM[0] + SNOWMAN_ARM[1]),
              c_bytes("HILL", HILL), c_bytes("ARC10", ARC10)]
    open(path, "w").write("\n".join(lines) + "\n")
    print("header written to", path)


if __name__ == "__main__":
    if OUT == "--header":
        write_header(sys.argv[2])
        sys.exit(0)
    os.makedirs(OUT, exist_ok=True)
    for fn in (big_time, basic_date_time, game_time, game_tetris, game_pacman, game_themes, pong_time, analog_dot_time, settings_menu,
               santa_stars, santa_moon, tree, snowman, nativity, new_year, befana, easter_bunny, easter_egg, pumpkin, ghost, birthday, anniversary, first_kiss, nameday,
               season_spring, season_summer, season_autumn, season_winter, easter_golgotha, easter_tomb, xmas_snowball, pong_mascots):
        fn()
    print("GIFs written to", OUT)
