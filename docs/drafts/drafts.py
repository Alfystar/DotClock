"""Previews of the seasons, Easter (Golgotha, tomb), snowball fight and pong mascots.
  cd docs && python3 drafts/drafts.py img/anim
(to be merged into animations.py when they go into the firmware)"""
import math
import os
import sys

OUTDIR = sys.argv[1] if len(sys.argv) > 1 else "img/anim"
sys.argv = ["animations.py", OUTDIR]
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import animations as A  # noqa: E402
from animations import Frame, rnd, W, H  # noqa: E402

SUN = [['#...#...#', '.#.....#.', '...###...', '..#...#..', '#.#.#.#.#', '..#...#..', '..#.#.#..', '...###...', '.#.....#.', '#...#...#'],
       ['....#....', '.........', '#..###..#', '..#...#..', '..#.#.#..', '..#...#..', '#.#.#.#.#', '...###...', '.........', '....#....']]
ICECREAM = [['..##...', '.####..', '######.', '######.', '.#####.', '..###..', '..###..', '...#...', '...#...'],
            ['...##..', '..####.', '.######', '.######', '.#####.', '..###..', '..###..', '...#...', '...#...']]
LEAF = [['....#....', '..#.#.#..', '#.#####.#', '#########', '.#######.', '..#####..', '#########', '.#..#..#.', '....#....', '....#....'],
        ['....#....', '#.#.#.#.#', '.#######.', '#########', '.#######.', '..#####..', '.#######.', '#..###..#', '....#....', '...#.....']]
MUSHROOM = [['..#####..', '.##.#.##.', '####.####', '#.#####.#', '#########', '...#.#...', '...#.#...', '...###...'],
            ['..#####..', '.#.##.##.', '###.#####', '##.###.##', '#########', '...#.#...', '...#.#...', '...###...']]
FLAKE = [['#..#..#', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '#..#..#'],
         ['...#...', '.#.#.#.', '..###..', '###.###', '..###..', '.#.#.#.', '...#...']]
BUTTERFLY = [['##.##', '#####', '.#.#.', '##.##'], ['.#.#.', '#####', '.#.#.', '.#.#.']]
MINI_SNOWMAN = [['.###.', '.###.', '#####', '.#.#.', '.###.', '#...#', '#...#', '.###.'],
                ['.###.', '.###.', '#####', '.#.#.', '.###.', '#...#', '#...#', '.###.']]


def ground(f, y=15):
    for x in range(W):
        f.p(x, y)


def spring():
    fr = []
    for s in range(36):
        f = Frame(); ground(f)
        for k, x in enumerate((0, 8, 16)):                    # three tulips grow, one after the other
            h = min(8, max(0, s - k * 5))
            if h:
                rows = A.FLOWER[1 if s - k * 5 > 10 else 0]
                f.sprite(x, 15 - h, rows[:h])
        bx = int(12 + 8 * math.sin(s / 4)); by = int(4 + 2 * math.sin(s / 2))
        f.sprite(bx, by, BUTTERFLY[s % 2])
        fr.append(f)
    fr += A.scroll_frames("BENVENUTA PRIMAVERA!")
    A.save("season_spring", fr)


def summer():
    fr = []
    for s in range(30):
        f = Frame()
        f.sprite(3, 2, SUN[(s // 2) % 2]) if False else None
        cx, cy = 7, 6                                          # the sun, its rays turn
        for x in range(W):
            for y in range(H):
                if (x - cx) ** 2 + (y - cy) ** 2 <= 9:
                    f.p(x, y)
        for k in range(8):
            a = k * math.pi / 4 + (s % 2) * math.pi / 8
            r0, r1 = 5, 6 + (k + s) % 2
            f.p(cx + r0 * math.cos(a), cy + r0 * math.sin(a)); f.p(cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        for x in range(W):                                     # the sea
            f.p(x, 14 + (1 if (x + s) % 6 < 3 else 0))
            if (x + s) % 6 == 0:
                f.p(x, 13)
        f.sprite(15, 9, ['..#....', '.###...', '#####..', '..#....', '..#....'])   # sailboat
        fr.append(f)
    fr += A.scroll_frames("BENVENUTA ESTATE!")
    A.save("season_summer", fr)


def autumn():
    fr = []
    leaves = [[rnd.randrange(W), rnd.randrange(-16, 0), rnd.randrange(2)] for _ in range(6)]
    for s in range(40):
        f = Frame(); ground(f)
        for y in range(9, 15):                                 # the trunk
            f.p(4, y); f.p(5, y)
        f.line(5, 10, 8, 7); f.line(4, 11, 1, 8)
        for x in range(0, 10):                                 # the crown, losing leaves
            for y in range(1, 8):
                if (x - 5) ** 2 / 25 + (y - 4) ** 2 / 9 <= 1 and (x * 7 + y * 3) % 4 != 0:
                    f.p(x, y)
        for l in leaves:
            l[1] += 1 if s % 2 else 0
            l[0] += rnd.choice([-1, 0, 1])
            if l[1] > 13:
                l[0], l[1] = rnd.randrange(2, 10), 4
            f.sprite(l[0] + 8, l[1], LEAF[(s // 3 + l[2]) % 2][:3])
        fr.append(f)
    fr += A.scroll_frames("BENVENUTO AUTUNNO!")
    A.save("season_autumn", fr)


def winter():
    fr = []
    flakes = A.new_flakes()
    for s in range(36):
        f = Frame(); ground(f)
        f.sprite(8, 3, FLAKE[(s // 3) % 2])                    # a big snowflake twinkles
        A.snow(f, flakes, s)
        fr.append(f)
    for s in range(16):                                    # then the big snowflake, the winter sun
        f = Frame(); ground(f)
        f.sprite(8, 3, FLAKE[(s // 3) % 2])
        A.snow(f, flakes, s)
        fr.append(f)
    fr += A.scroll_frames("BENVENUTO INVERNO!")
    A.save("season_winter", fr)


def hill(f):
    for x in range(W):
        y = int(15 - 5 * math.exp(-((x - 12) / 6.5) ** 2))
        for yy in range(y, 16):
            if yy == y or yy == 15:
                f.p(x, yy)


def cross(f, x, y, h, arm):
    for yy in range(y, y + h):
        f.p(x, yy)
    for xx in range(x - arm, x + arm + 1):
        f.p(xx, y + 2)


def golgotha():
    fr = []
    for s in range(36):
        f = Frame()
        a = math.radians(95 - s * 2.6)                        # it turns to the right as it goes down
        sx, sy = 12 + 11 * math.cos(a), 15 - 13 * math.sin(a)
        disc(f, sx, sy, 2, fill=True)
        for x in range(W):                                     # the hill hides the sun
            y = int(15 - 5 * math.exp(-((x - 12) / 6.5) ** 2))
            for yy in range(y, 16):
                f.px[x][yy] = 0
        hill(f)
        cross(f, 12, 1, 10, 2)                                 # the middle cross is the tallest
        cross(f, 5, 6, 7, 1); cross(f, 19, 6, 7, 1)
        fr.append(f)
    A.save("easter_golgotha", fr, 200)


RISEN = [['..#..', '#####', '..#..', '.###.', '.#.#.'],      # arms open
         ['#.#.#', '.###.', '..#..', '.###.', '.#.#.']]      # arms raised


def tomb():
    fr = []
    for s in range(48):
        f = Frame()
        for x in range(W):
            f.p(x, 15)
        for x in range(1, 15):                                 # the rock tomb
            y = int(15 - 11 * math.sqrt(max(0, 1 - ((x - 8) / 7) ** 2)))
            f.p(x, y)
        f.p(1, 14); f.p(15, 14)
        for x in range(5, 12):                                 # the dark opening
            for y in range(8, 15):
                if (x - 8) ** 2 / 9 + (y - 15) ** 2 / 49 <= 1:
                    f.px[x][y] = 0
        for y in range(9, 15):
            f.p(4 if y > 10 else 5, y); f.p(12 if y > 10 else 11, y)
        for x in range(6, 11):
            f.p(x, 8)
        sx = 8 + min(11, max(0, s - 6) * 0.6)                  # the stone rolls away to the right
        for x in range(W):
            for y in range(8, 15):
                d = (x - sx) ** 2 + (y - 11.5) ** 2
                if d <= 12:
                    f.px[x][y] = 1 if d >= 5 else 0
        a = (sx - 8) / 3.5                                     # a mark on the stone: it turns
        f.p(sx + 1.6 * math.cos(a), 11.5 + 1.6 * math.sin(a))
        if s >= 26:                                            # open: the risen Jesus comes out
            t = s - 26
            rows = RISEN[t // 2 % 2] if t >= 8 else RISEN[0]
            y = 10 + max(0, 4 - t // 2)                        # rises from the dark doorway
            f.sprite(6, y, rows[:15 - y])
        fr.append(f)
    A.save("easter_tomb", fr, 200)


def disc(f, cx, cy, r, fill=False):
    for x in range(W):
        for y in range(H):
            d = (x - cx) ** 2 + (y - cy) ** 2
            if d <= r * r + r and (fill or d >= (r - 1) ** 2 + (r - 1)):
                f.p(x, y)


UMBRELLA = [['....#....', '..#####..', '.#######.', '#########', '#.#.#.#.#', '....#....', '....#....', '....#....', '...###...'],
            ['....#....', '..#####..', '.#######.', '#########', '.#.#.#.#.', '....#....', '....#....', '....#....', '...###...']]
CRAB = [['#.......#', '##.....##', '.#.#.#.#.', '..#####..', '#.#####.#', '.#######.', '#.#...#.#', '..#...#..'],
        ['.#.....#.', '##.....##', '#..#.#..#', '..#####..', '..#####..', '#########', '..#...#..', '.#.....#.']]


def pong_wave(side):
    """summer: a wave flows across the field from the side of who scored, its crest curling"""
    fr = []
    for i in range(0, W + 12, 2):
        f = Frame()
        A.two(f, f.d35, 4, 0, 14, 4); A.two(f, f.d35, 13, 0, 6, 4)
        for y in range(6, 16, 2):
            f.p(11, y)
        front = i if side == 'L' else W - 1 - i
        for x in range(W):
            behind = x <= front if side == 'L' else x >= front
            d = abs(x - front)
            if behind and d < 14:
                h = max(0, 4 - d // 3)                    # higher at the front
                y = 15 - h + (1 if (x + i) % 4 < 2 and d > 2 else 0)
                f.p(x, y); f.p(x, 15)
        sx = 1 if side == 'L' else -1                     # the crest curls forward
        f.p(front + sx, 11); f.p(front + 2 * sx, 12)
        fr.append(f)
    A.save("draft_pong_wave", fr, 120)


SNOWMAN2 = ['.###.', '#...#', '#...#', '.###.']            # head, on top of
BASE2 = ['..###..', '.#...#.', '#.....#', '#.....#', '.#...#.', '..###..']


def winter_sun(f, s, cx=11, cy=4):
    """a small sun, its rays turning"""
    disc(f, cx, cy, 2, fill=True)
    for k in range(8):
        a = k * math.pi / 4 + (s // 2 % 2) * math.pi / 8
        f.p(cx + 4 * math.cos(a), cy + 4 * math.sin(a))


def build_snowmen():
    """winter: the snow falls, the sun in the middle, two snowmen are built"""
    fr = []
    flakes = A.new_flakes()
    men = [1, 16]                                          # left x of each snowman
    for s in range(48):
        f = Frame(); ground(f)
        winter_sun(f, s)
        for n, x0 in enumerate(men):
            t = s - 4 - n * 12                             # each snowman is built in 12 frames
            if t >= 0:
                if t < 6:                                  # the base is rolled: it grows
                    r = 1 + t // 2
                    disc(f, x0 + 3, 14 - r, r)
                else:
                    f.sprite(x0, 9, BASE2)
                if t >= 8:
                    f.sprite(x0 + 1, 5 + max(0, 10 - t), SNOWMAN2)   # the head is put on top
        if s >= 34:                                        # both done: they wave
            up = s % 4 < 2
            for x0 in men:
                f.p(x0 - 1, 9 if up else 11); f.p(x0 - 2, 8 if up else 11)
                f.p(x0 + 7, 9 if up else 11); f.p(x0 + 8, 8 if up else 11)
        A.snow(f, flakes, s)
        fr.append(f)
    fr += A.scroll_frames("BENVENUTO INVERNO!")
    A.save("season_winter", fr, 180)


def snowball_fight():
    """two snowmen (two balls, no hat) throw snowballs at each other"""
    fr = []
    L, R = 1, 16
    throws = [(L, R), (R, L), (L, R)]
    for t, (a, b) in enumerate(throws):
        for s in range(14):
            f = Frame(); ground(f)
            for x0 in (L, R):
                f.sprite(x0 + 1, 5, SNOWMAN2); f.sprite(x0, 9, BASE2)
                up = (x0 == a and s < 3)                      # the thrower raises its arm
                side = 1 if x0 == L else -1
                ax = x0 + 7 if side > 0 else x0 - 1
                f.p(ax, 9 if up else 11); f.p(ax + side, 8 if up else 11)
            if s < 10:                                         # the ball flies in an arc
                u = s / 9
                x = (a + 3) + (b - a) * u
                y = 7 - 6 * math.sin(math.pi * u)
                f.p(x, y)
            else:                                              # hit! a puff of snow on the head
                A.burst(f, b + 3, 6, (s - 9) * 0.9)
            fr.append(f)
    A.save("xmas_snowball", fr, 120)


def pong_mascot(name, frames, side):
    """the mascot comes in from the side of the player who scored and crosses the whole field"""
    fr = []
    w, h = len(frames[0][0]), len(frames[0])
    for i in range(0, W + w + 1, 2):
        f = Frame()
        A.two(f, f.d35, 4, 0, 14, 4); A.two(f, f.d35, 13, 0, 6, 4)
        for y in range(6, 16, 2):
            f.p(11, y)
        x = W - i if side == 'R' else -w + i
        y = 16 - h - ((i // 2) % 2)                            # it hops along the bottom
        f.sprite(x, y, frames[(i // 2) % len(frames)])
        fr.append(f)
    A.save("pong_" + name, fr, 120)


if __name__ == "__main__":
    spring(); summer(); autumn(); build_snowmen()
    golgotha(); tomb(); snowball_fight()
    g = A.GAME_SPRITES
    man = ['.' + r + '.' for r in SNOWMAN2] + BASE2          # two balls, no hat
    pong_mascot("tulip", A.FLOWER, 'R')
    pong_mascot("umbrella", UMBRELLA, 'L')
    pong_mascot("mushroom", MUSHROOM, 'R')
    pong_mascot("snowman", [man, man], 'L')
    pong_mascot("ghost", g["ghost"], 'R')
    pong_mascot("bunny", g["bunny"], 'R')
