#!/usr/bin/env python3
"""Generate the HDR1 pinout drawings for the DOTKLOK README."""
import sys

OUT = sys.argv[1]

# wire colours of the user's strip (RX blue, TX green, RESET orange), GND black, VCC red
COL = {"GND": "#212121", "NC": "#9e9e9e", "WHT": "#f5f5f5", "VCC": "#d32f2f",
       "RXD": "#1565c0", "TXD": "#2e7d32", "DTR": "#ef6c00"}

# board header, left to right as seen in the kit's assembly drawing
BOARD = [  # pin, key, label, description
    (6, "GND", "GND", ["massa"]),
    (5, "NC",  "n.c.", ["non collegato"]),
    (4, "VCC", "+5V", ["alimentazione"]),
    (3, "RXD", "RXD", ["entra nel micro", "ATmega pin 2 (D0)", "via R2 1 kΩ"]),
    (2, "TXD", "TXD", ["esce dal micro", "ATmega pin 3 (D1)", "via R1 1 kΩ"]),
    (1, "DTR", "DTR", ["reset tramite C3", "100 nF → pin 1", "(pull-up R3 10 kΩ)"]),
]
XS = [130 + 110 * i for i in range(6)]
W = 820
TX_RX_BAND = "#fff3c4"


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, t, size=13, fill="#333", weight="normal", anchor="middle"):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}">{esc(t)}</text>')


def board(o, y0):
    """PCB strip with HDR1 at y0; returns y of the pin centres."""
    o.append(f'<rect x="30" y="{y0}" width="{W-60}" height="120" rx="8" fill="#2e7d4f"/>')
    o.append(text(48, y0 + 22, "PCB DOTKLOK — HDR1 (vista lato componenti)", 13, "#d6f0de", anchor="start"))
    o.append(f'<rect x="{XS[0]-40}" y="{y0+36}" width="{XS[-1]-XS[0]+80}" height="52" rx="4" fill="#1b1b1b"/>')
    for (pin, key, lab, _), x in zip(BOARD, XS):
        extra = ' stroke="#fff" stroke-width="3"' if pin == 1 else ""
        o.append(f'<rect x="{x-14}" y="{y0+48}" width="28" height="28" fill="#c9a227"{extra}/>')
        o.append(text(x, y0 + 68, str(pin), 15, "#111", "bold"))
    o.append(text(XS[0] - 70, y0 + 68, "BLK", 12, "#d6f0de"))
    o.append(text(XS[-1] + 70, y0 + 68, "GRN", 12, "#d6f0de"))
    o.append(text(W / 2, y0 + 110, "serigrafia BLK/GRN = colori del cavo FTDI originale", 11, "#d6f0de"))
    return y0 + 62


def signal_boxes(o, y, with_desc=True):
    for (pin, key, lab, desc), x in zip(BOARD, XS):
        tc = "#fff"
        o.append(f'<rect x="{x-42}" y="{y}" width="84" height="36" rx="5" fill="{COL[key]}"/>')
        o.append(text(x, y + 24, lab, 15, tc, "bold"))
        if with_desc:
            for j, d in enumerate(desc):
                o.append(text(x, y + 54 + 15 * j, d, 11.5))


def adapter(o, y0, title, pins, note=None):
    """Programmer header at y0. pins: list of (label, wire colour). Returns pin top y."""
    o.append(f'<rect x="30" y="{y0}" width="{W-60}" height="104" rx="8" fill="#0d47a1"/>')
    for (lab, c), x in zip(pins, XS):
        o.append(f'<rect x="{x-14}" y="{y0+10}" width="28" height="28" fill="#c9a227"/>')
        o.append(f'<rect x="{x-30}" y="{y0+44}" width="60" height="6" rx="3" fill="{c}" stroke="#fff" stroke-width="1"/>')
        o.append(text(x, y0 + 68, lab, 14, "#fff", "bold"))
    o.append(text(48, y0 + 94, title, 13, "#e3f2fd", "bold", anchor="start"))
    if note:
        o.append(text(W - 48, y0 + 94, note, 13, "#ffeb3b", "bold", anchor="end"))
    return y0 + 24

def wire(o, x1, y1, x2, y2, key, width=6):
    c = COL[key]
    if x1 == x2:
        o.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{width}" stroke-linecap="round"/>')
    else:
        my = (y1 + y2) / 2
        o.append(f'<path d="M{x1},{y1} C{x1},{my} {x2},{my} {x2},{y2}" fill="none" stroke="{c}" '
                 f'stroke-width="{width}" stroke-linecap="round"/>')


def svg(h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" '
            'font-family="Helvetica, Arial, sans-serif">\n<rect width="%d" height="%d" fill="#fff"/>\n%s\n</svg>\n'
            % (W, h, W, h, "\n".join(body)))


def legend(o, y):
    items = [("GND", "GND nero"), ("VCC", "+5V rosso"), ("RXD", "RX blu"), ("TXD", "TX verde"), ("DTR", "RESET arancione")]
    x = 48
    o.append(text(x, y, "Colori dei fili:", 12.5, "#222", "bold", anchor="start"))
    x += 110
    for key, lab in items:
        o.append(f'<rect x="{x}" y="{y-11}" width="22" height="12" rx="2" fill="{COL[key]}"/>')
        o.append(text(x + 28, y, lab, 12.5, "#333", anchor="start"))
        x += 128


# ---------- image 1: HDR1 + standard FTDI adapter ----------
o = [text(W / 2, 34, "HDR1 — connettore seriale / programmazione", 22, "#222", "bold"),
     text(W / 2, 58, "strip 6 vie a 90°, livelli TTL 5 V, 57600 baud", 14, "#666")]
py = board(o, 78)
signal_boxes(o, 222)
ftdi = [("GND", "GND"), ("CTS", "NC"), ("VCC", "VCC"), ("TXD", "RXD"), ("RXD", "TXD"), ("DTR", "DTR")]
o.append(f'<rect x="{XS[3]-55}" y="330" width="{XS[4]-XS[3]+110}" height="150" rx="10" fill="{TX_RX_BAND}" stroke="#f9a825" stroke-width="2" stroke-dasharray="6 4"/>')
o.append(text((XS[3] + XS[4]) / 2, 352, "TX ⇄ RX", 15, "#e65100", "bold"))
ay = adapter(o, 490, "Adattatore FTDI standard (es. FTDI5V del kit) — si innesta dritto",
             [(l, COL[k]) for l, k in ftdi], "a 5 V!")
for (lab, key), x in zip(ftdi, XS):
    if key != "NC":
        wire(o, x, 318, x, ay - 14, key)
# direction arrows on the data lines
def arrow(o, x, y, up, c):
    d = -1 if up else 1
    o.append(f'<path d="M{x-11},{y-9*d} L{x},{y+9*d} L{x+11},{y-9*d} Z" fill="{c}" stroke="#fff" stroke-width="1.5"/>')
arrow(o, XS[3], 420, True, COL["RXD"])   # adapter TXD -> board RXD
arrow(o, XS[4], 420, False, COL["TXD"])  # board TXD -> adapter RXD
arrow(o, XS[5], 420, True, COL["DTR"])
o.append(text((XS[3] + XS[4]) / 2, 462, "incrociati per nome", 11.5, "#e65100"))
legend(o, 622)
o.append(text(48, 650, "TXD dell'adattatore → RXD della scheda, RXD dell'adattatore ← TXD della scheda: con l'ordine FTDI standard", 12.5, "#333", anchor="start"))
o.append(text(48, 668, "il connettore si innesta dritto e l'incrocio è già nella piedinatura. Il pin 1 (DTR) resetta il micro.", 12.5, "#333", anchor="start"))
open(f"{OUT}/hdr1_pinout.svg", "w").write(svg(686, o))

# ---------- image 2: FT232RL module with VCC, GND, TXD, RXD, RTS, CTS ----------
o = [text(W / 2, 34, "Collegamento di un modulo FT232RL a HDR1", 22, "#222", "bold"),
     text(W / 2, 58, "piedinatura VCC · GND · TXD · RXD · RTS · CTS (es. DSD TECH SH-U09C2) — fili da strip dupont", 14, "#666")]
py = board(o, 78)
signal_boxes(o, 222, with_desc=False)
prog = [("VCC", COL["VCC"]), ("GND", COL["GND"]), ("TXD", COL["RXD"]), ("RXD", COL["TXD"]),
        ("RTS", COL["DTR"]), ("CTS", COL["WHT"])]
target = {"VCC": 2, "GND": 0, "TXD": 3, "RXD": 4, "RTS": 5}
key_of = {"VCC": "VCC", "GND": "GND", "TXD": "RXD", "RXD": "TXD", "RTS": "DTR"}
o.append(f'<rect x="{XS[2]-50}" y="272" width="{XS[4]-XS[2]+100}" height="200" rx="10" fill="{TX_RX_BAND}" stroke="#f9a825" stroke-width="2" stroke-dasharray="6 4"/>')
ay = adapter(o, 486, "Modulo FT232RL — ponticello TTL LEVEL su 5V", prog, "5 V, non 3V3!")
for lab in ["GND", "VCC", "RTS", "RXD", "TXD"]:
    i = [p[0] for p in prog].index(lab)
    wire(o, XS[target[lab]], 258, XS[i], ay - 14, key_of[lab])
o.append(text((XS[3] + XS[4]) / 2, 292, "TX ⇄ RX", 15, "#e65100", "bold"))
def pill(o, x, y, t, c):
    o.append(f'<rect x="{x-50}" y="{y-13}" width="100" height="22" rx="11" fill="#fff" stroke="{c}" stroke-width="2.5"/>')
    o.append(text(x, y + 3, t, 12, "#222", "bold"))
pill(o, (XS[2] + XS[3]) / 2, 372, "TXD → RXD", COL["RXD"])
pill(o, (XS[3] + XS[4]) / 2, 372, "RXD ← TXD", COL["TXD"])
o.append(text(XS[5], 470, "CTS (bianco): libero", 11.5, "#666"))

rows = [("VCC", "pin 4", COL["VCC"]), ("GND", "pin 6", COL["GND"]), ("TXD", "pin 3", COL["RXD"]),
        ("RXD", "pin 2", COL["TXD"]), ("RTS", "pin 1", COL["DTR"]), ("CTS", "—", COL["WHT"])]
y = 622
o.append(text(48, y, "modulo → HDR1:", 12.5, "#222", "bold", anchor="start"))
x = 160
for lab, dst, c in rows:
    o.append(f'<rect x="{x}" y="{y-11}" width="12" height="12" rx="2" fill="{c}" stroke="#999" stroke-width="0.5"/>')
    o.append(text(x + 17, y, f"{lab} → {dst}", 12, "#333", anchor="start"))
    x += 104
o.append(text(48, 652, "Il ponticello TTL LEVEL deve stare su 5V: il modulo alimenta la scheda dal pin 4 e l'ATmega328P lavora a 5 V.", 12.5, "#333", anchor="start"))
o.append(text(48, 670, "RTS fa da reset automatico (l'IDE Arduino commuta sia DTR sia RTS). I colori sono quelli dei fili del modulo.", 12.5, "#333", anchor="start"))
open(f"{OUT}/programmer_pinout.svg", "w").write(svg(688, o))
