"""
Generates the 72 watercolor-style microseason paintings as SVG.

Each painting is built from simple shapes (washes, leaves, petals, birds...)
passed through SVG filters that roughen edges and soften washes so they read
like gansai watercolor. render.py turns the SVGs into WebP images for the app.

    python3 paint.py out/svg     # writes ko_01.svg ... ko_72.svg
"""
import math
import random
import sys
from pathlib import Path

W, H = 340, 320

# ---------- palette ----------
INK = "#3A332C"
BARK = "#6B4A34"
LEAF = "#5E8A4E"
LEAF_D = "#3F6B3A"
LEAF_L = "#8DB26A"
SKY = "#C3D1DC"
SKY_D = "#8FA6BA"
WATER = "#9DBFCF"
EARTH = "#B89A72"
SAND = "#E8D7B0"
SAKURA = "#F2B8C6"
PEACH = "#E98AA4"
GOLD = "#EDB33C"
GOLD_L = "#F8D772"
RUST = "#C25B2A"
RED = "#C8343A"
PLUM = "#8C6BB1"
WHITE = "#FBFAF6"
GREY = "#A9A49B"
SNOW = "#B9C6D2"


class P:
    """Collects SVG elements for one painting."""

    def __init__(self, seed):
        self.r = random.Random(seed)
        self.seed = seed
        self.els = []

    def add(self, s):
        self.els.append(s)

    def big(self, cx, cy, s):
        """Start a group scaled by s around (cx, cy); close with end()."""
        self.add(f'<g transform="translate({cx} {cy}) scale({s}) translate({-cx} {-cy})">')

    def end(self):
        self.add("</g>")

    def j(self, a):
        """Small random jitter."""
        return self.r.uniform(-a, a)

    # ----- base strokes -----
    def wash(self, cx, cy, rx, ry, color, op=0.45):
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx}" ry="{ry}" fill="{color}" opacity="{op}" filter="url(#wash)"/>')

    def ground(self, y, color=EARTH, op=0.35):
        self.add(f'<path d="M-20 {y} Q 90 {y-12} 170 {y-2} T 360 {y-6} L 360 340 L -20 340 Z" fill="{color}" opacity="{op}" filter="url(#wash)"/>')

    def stroke(self, d, color=BARK, w=5, op=0.72):
        self.add(f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" opacity="{op}" filter="url(#edge)"/>')

    def blob(self, d, color, op=0.7):
        self.add(f'<path d="{d}" fill="{color}" opacity="{op}" filter="url(#edge)"/>')

    def ell(self, cx, cy, rx, ry, color, op=0.65, rot=0):
        self.add(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({rot:.0f} {cx:.1f} {cy:.1f})" fill="{color}" opacity="{op}" filter="url(#edge)"/>')

    def circ(self, cx, cy, r, color, op=0.7, filt="edge"):
        f = f' filter="url(#{filt})"' if filt else ""
        self.add(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{color}" opacity="{op}"{f}/>')

    # ----- plants -----
    def leaf(self, cx, cy, length, angle, color=LEAF, op=0.62):
        self.ell(cx, cy, length / 2, length / 5.5, color, op, angle)

    def branch(self, pts, w=6):
        d = f"M{pts[0][0]} {pts[0][1]} " + " ".join(f"Q {a} {b} {c} {d_}" for (a, b), (c, d_) in zip(pts[1::2], pts[2::2]))
        self.stroke(d, BARK, w)

    def blossom(self, cx, cy, r, color=SAKURA, center="#D9667F", op=0.7):
        for k in range(5):
            a = math.radians(k * 72 + self.j(10))
            self.circ(cx + math.cos(a) * r * 0.62, cy + math.sin(a) * r * 0.62, r * 0.5, color, op)
        self.circ(cx, cy, r * 0.22, center, 0.8, None)

    def fruit(self, cx, cy, r, color=GOLD, hl=GOLD_L, edge="#C9801E"):
        self.circ(cx, cy, r, color, 0.82)
        self.circ(cx - r * 0.3, cy - r * 0.3, r * 0.5, hl, 0.65)
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r-1}" fill="none" stroke="{edge}" stroke-width="2.5" opacity="0.45" filter="url(#edge)"/>')

    def grass(self, x, y, h, lean, color=LEAF, w=3):
        self.stroke(f"M{x} {y} Q {x+lean*0.3} {y-h*0.6} {x+lean} {y-h}", color, w, 0.6)

    def tuft(self, x, y, n=6, h=50, color=LEAF):
        for _ in range(n):
            self.grass(x + self.j(14), y, h + self.j(h * 0.35), self.j(30), color, 2.5 + self.r.random() * 1.5)

    def reed(self, x, y, h, lean=10):
        self.stroke(f"M{x} {y} Q {x+lean*0.3} {y-h*0.6} {x+lean} {y-h}", "#9C8A5A", 2.5, 0.65)
        self.ell(x + lean, y - h - 8, 4, 14, "#A07B4E", 0.6, lean)

    def flower_spike(self, x, y, h, color=PLUM, n=6):
        self.stroke(f"M{x} {y} L {x} {y-h}", LEAF_D, 3, 0.6)
        for k in range(n):
            yy = y - h + k * 7
            self.circ(x - 4, yy, 5, color, 0.6)
            self.circ(x + 4, yy + 3, 5, color, 0.6)

    def maple(self, cx, cy, s, color=RUST, rot=0):
        pts = []
        for k in range(10):
            a = math.radians(rot + k * 36 - 90)
            rr = s if k % 2 == 0 else s * 0.45
            pts.append(f"{cx+math.cos(a)*rr:.1f},{cy+math.sin(a)*rr:.1f}")
        self.add(f'<polygon points="{" ".join(pts)}" fill="{color}" opacity="0.65" filter="url(#edge)"/>')

    def chrysanthemum(self, cx, cy, r, color=GOLD):
        for k in range(22):
            a = k * 360 / 22
            self.ell(cx + math.cos(math.radians(a)) * r * 0.55, cy + math.sin(math.radians(a)) * r * 0.55, r * 0.45, r * 0.11, color, 0.55, a)
        self.circ(cx, cy, r * 0.25, "#C9801E", 0.7)

    # ----- water, sky, weather -----
    def waves(self, y0, n=4, color=WATER, gap=16):
        for k in range(n):
            y = y0 + k * gap
            x0 = self.j(20)
            self.stroke(f"M{x0-10} {y} q 20 -6 40 0 t 40 0 t 40 0 t 40 0 t 40 0 t 40 0 t 40 0 t 40 0 t 40 0", color, 2.5, 0.5)

    def water(self, y, color=WATER):
        self.add(f'<rect x="-10" y="{y}" width="360" height="{H-y+10}" fill="{color}" opacity="0.35" filter="url(#wash)"/>')

    def rain(self, n=40, color=SKY_D, length=18, slant=6, y0=0, y1=300):
        for _ in range(n):
            x, y = self.r.uniform(0, W), self.r.uniform(y0, y1)
            self.stroke(f"M{x:.0f} {y:.0f} l {-slant} {length}", color, 1.6, 0.45)

    def snow(self, n=40, color=SNOW):
        for _ in range(n):
            self.circ(self.r.uniform(0, W), self.r.uniform(0, H), self.r.uniform(2, 4.5), color, 0.55, None)

    def mist(self, y, color="#DCE3E8", op=0.7):
        self.add(f'<ellipse cx="170" cy="{y}" rx="220" ry="26" fill="{color}" opacity="{op}" filter="url(#wash)"/>')

    def wind(self, y, color=SKY_D, x=40):
        self.stroke(f"M{x} {y} q 60 -20 120 0 t 110 -10 q 30 -6 26 -24 q -6 -14 -20 -6", color, 2.5, 0.45)

    def cloud(self, cx, cy, s=1.0, color=GREY, op=0.5):
        for dx, dy, r in [(-40, 6, 26), (-12, -10, 34), (22, -4, 30), (46, 8, 22), (0, 14, 30)]:
            self.circ(cx + dx * s, cy + dy * s, r * s, color, op, "wash")

    def rainbow(self, cx, cy, r, op=0.35):
        for k, c in enumerate(["#E58A8A", "#EDB86A", "#E7DB7A", "#9CC58A", "#8AB3D6", "#A595CF"]):
            self.add(f'<path d="M{cx-r+k*7} {cy} A {r-k*7} {r-k*7} 0 0 1 {cx+r-k*7} {cy}" fill="none" stroke="{c}" stroke-width="7" opacity="{op}" filter="url(#edge)"/>')

    def sun(self, cx, cy, r, color="#F2C36B", op=0.55):
        self.circ(cx, cy, r, color, op, "wash")

    def ice(self, y):
        self.add(f'<path d="M-10 {y} L 120 {y-8} L 230 {y+4} L 350 {y-6} L 350 {y+50} L -10 {y+55} Z" fill="#D7E6EE" opacity="0.7" filter="url(#edge)"/>')
        for x in (60, 150, 250):
            self.stroke(f"M{x} {y} l 14 22 l -8 18", WHITE, 2, 0.9)

    def frost(self, n=26):
        for _ in range(n):
            x, y = self.r.uniform(10, W - 10), self.r.uniform(220, 300)
            for a in (0, 60, 120):
                dx, dy = math.cos(math.radians(a)) * 6, math.sin(math.radians(a)) * 6
                self.stroke(f"M{x-dx:.0f} {y-dy:.0f} L {x+dx:.0f} {y+dy:.0f}", "#AFC3D3", 1.4, 0.7)

    def mountain(self, y, color=SKY_D, op=0.35):
        self.add(f'<path d="M-10 {y} L 70 {y-70} L 130 {y-30} L 210 {y-100} L 300 {y-40} L 350 {y-60} L 350 {y+20} L -10 {y+20} Z" fill="{color}" opacity="{op}" filter="url(#wash)"/>')

    # ----- creatures -----
    def bird(self, cx, cy, s=1.0, body="#8A6B4A", belly="#D9C7A6", face=1, tail=None):
        f = face
        self.ell(cx, cy, 22 * s, 14 * s, body, 0.75, -10 * f)
        self.ell(cx + 4 * s * f, cy + 5 * s, 14 * s, 8 * s, belly, 0.7)
        self.circ(cx + 20 * s * f, cy - 10 * s, 10 * s, body, 0.8)
        self.add(f'<path d="M{cx+29*s*f:.1f} {cy-11*s:.1f} l {7*s*f:.1f} 2 l {-7*s*f:.1f} 3 Z" fill="{INK}" opacity="0.8"/>')
        self.circ(cx + 23 * s * f, cy - 12 * s, 1.6 * s, INK, 0.9, None)
        t = tail or (-30, 8)
        self.stroke(f"M{cx-18*s*f:.1f} {cy:.1f} l {t[0]*s*f:.1f} {t[1]*s:.1f}", body, 7 * s, 0.75)
        self.stroke(f"M{cx-2*s*f:.1f} {cy+12*s:.1f} l 0 {9*s:.1f} M{cx+6*s*f:.1f} {cy+12*s:.1f} l 0 {9*s:.1f}", INK, 1.5, 0.7)

    def flyer(self, cx, cy, s=1.0, color=INK, op=0.7):
        self.stroke(f"M{cx-14*s:.0f} {cy:.0f} Q {cx-7*s:.0f} {cy-8*s:.0f} {cx:.0f} {cy:.0f} Q {cx+7*s:.0f} {cy-8*s:.0f} {cx+14*s:.0f} {cy:.0f}", color, 2.5 * s, op)

    def swallow(self, cx, cy, s=1.0, face=1):
        f = face
        self.ell(cx, cy, 16 * s, 6 * s, "#2E3A52", 0.8, 0)
        self.ell(cx - 2 * s * f, cy - 8 * s, 18 * s, 4 * s, "#2E3A52", 0.75, -35 * f)
        self.ell(cx - 2 * s * f, cy + 8 * s, 18 * s, 4 * s, "#2E3A52", 0.75, 35 * f)
        self.stroke(f"M{cx-14*s*f:.0f} {cy:.0f} l {-14*s*f:.0f} -6 M{cx-14*s*f:.0f} {cy:.0f} l {-14*s*f:.0f} 6", "#2E3A52", 2, 0.8)
        self.circ(cx + 14 * s * f, cy, 3 * s, "#B4483A", 0.8, None)

    def fish(self, cx, cy, s=1.0, color="#7E93A3", face=1, rot=0):
        f = face
        self.add(f'<g transform="rotate({rot} {cx} {cy})">')
        self.ell(cx, cy, 26 * s, 10 * s, color, 0.7)
        self.add(f'<path d="M{cx-24*s*f:.0f} {cy:.0f} l {-14*s*f:.0f} -10 l 0 20 Z" fill="{color}" opacity="0.7" filter="url(#edge)"/>')
        self.circ(cx + 16 * s * f, cy - 2 * s, 1.8 * s, INK, 0.9, None)
        self.add("</g>")

    def frog(self, cx, cy, s=1.0):
        self.ell(cx, cy, 26 * s, 18 * s, "#6E9A4A", 0.75)
        self.circ(cx - 12 * s, cy - 16 * s, 7 * s, "#6E9A4A", 0.8)
        self.circ(cx + 12 * s, cy - 16 * s, 7 * s, "#6E9A4A", 0.8)
        self.circ(cx - 12 * s, cy - 17 * s, 2.5 * s, INK, 0.9, None)
        self.circ(cx + 12 * s, cy - 17 * s, 2.5 * s, INK, 0.9, None)
        self.stroke(f"M{cx-24*s:.0f} {cy+10*s:.0f} q -10 8 -4 14 M{cx+24*s:.0f} {cy+10*s:.0f} q 10 8 4 14", "#557A38", 4 * s, 0.7)

    def butterfly(self, cx, cy, s=1.0, color="#F0D27A"):
        for dx, dy, rx, ry, rot in [(-11, -8, 13, 9, -30), (11, -8, 13, 9, 30), (-8, 8, 8, 6, 30), (8, 8, 8, 6, -30)]:
            self.ell(cx + dx * s, cy + dy * s, rx * s, ry * s, color, 0.7, rot)
        self.stroke(f"M{cx} {cy-10*s:.0f} L {cx} {cy+12*s:.0f}", INK, 2, 0.8)

    def bug(self, cx, cy, s=1.0, color="#5A4A3A", antenna=12):
        self.ell(cx, cy, 12 * s, 7 * s, color, 0.8)
        self.circ(cx + 11 * s, cy - 1, 4.5 * s, color, 0.85)
        for k in (-6, 0, 6):
            self.stroke(f"M{cx+k*s:.0f} {cy+5*s:.0f} l {-4*s:.0f} 7 M{cx+k*s:.0f} {cy-5*s:.0f} l {-4*s:.0f} -6", color, 1.2, 0.7)
        self.stroke(f"M{cx+14*s:.0f} {cy-4*s:.0f} q 8 -{antenna} {antenna*1.6:.0f} -{antenna}", color, 1.2, 0.7)

    def caterpillar(self, x, y, n=7, color="#8DB26A"):
        for k in range(n):
            self.circ(x + k * 9, y + math.sin(k) * 3, 6, color, 0.75)
        self.circ(x + n * 9, y - 2, 6.5, "#6E9A4A", 0.85)

    def worm(self, x, y):
        self.stroke(f"M{x} {y} q 15 -14 30 0 t 30 0 t 30 0", "#C98C86", 6, 0.7)

    def mantis(self, cx, cy):
        g = "#7FAE4E"
        self.stroke(f"M{cx-30} {cy+10} L {cx+10} {cy-6}", g, 6, 0.75)
        self.stroke(f"M{cx+10} {cy-6} L {cx+22} {cy-30}", g, 4, 0.75)
        self.circ(cx + 24, cy - 33, 5, g, 0.85)
        self.stroke(f"M{cx+18} {cy-22} l 14 4 l -2 10 M{cx-6} {cy+4} l -6 20 M{cx-18} {cy+8} l -10 18 M{cx+2} {cy+0} l 4 20", g, 2, 0.7)

    def cicada(self, cx, cy):
        self.ell(cx, cy, 8, 16, "#5A4A3A", 0.8, 0)
        self.ell(cx - 10, cy + 6, 7, 22, "#B8C7C4", 0.45, 18)
        self.ell(cx + 10, cy + 6, 7, 22, "#B8C7C4", 0.45, -18)
        self.circ(cx - 5, cy - 14, 2.4, INK, 0.9, None)
        self.circ(cx + 5, cy - 14, 2.4, INK, 0.9, None)

    def firefly(self, cx, cy):
        self.circ(cx, cy, 10, "#F3E27A", 0.5, "glow")
        self.circ(cx, cy, 2.5, "#FFF7C2", 0.95, None)

    def deer_antler(self, cx, cy, flip=1):
        f = flip
        self.stroke(f"M{cx} {cy} q {20*f} -30 {14*f} -70 M{cx+8*f} {cy-24} l {22*f} -16 M{cx+14*f} {cy-50} l {20*f} -8 M{cx+12*f} {cy-62} l {-12*f} -16", "#8A6A48", 5, 0.75)

    def bear(self, cx, cy):
        self.blob(f"M{cx-100} {cy+60} Q {cx-90} {cy-90} {cx} {cy-96} Q {cx+90} {cy-90} {cx+100} {cy+60} Z", "#6F6A60", 0.35)
        self.ell(cx, cy + 22, 46, 30, "#3E3530", 0.8)
        self.circ(cx + 36, cy + 2, 18, "#3E3530", 0.85)
        self.circ(cx + 28, cy - 14, 6, "#3E3530", 0.85)
        self.circ(cx + 44, cy - 12, 6, "#3E3530", 0.85)

    def bamboo_shoot(self, cx, cy, s=1.0):
        self.blob(f"M{cx-22*s} {cy} Q {cx-12*s} {cy-50*s} {cx} {cy-80*s} Q {cx+12*s} {cy-50*s} {cx+22*s} {cy} Z", "#9C7A4E", 0.75)
        for k in range(4):
            yy = cy - 14 * s - k * 16 * s
            self.stroke(f"M{cx-16*s+k*3*s:.0f} {yy:.0f} q {16*s:.0f} -10 {32*s-k*6*s:.0f} 0", "#6B4A34", 2, 0.6)

    def wheat(self, x, y, h, lean=8, color="#D8B25A"):
        self.stroke(f"M{x} {y} Q {x+lean*0.4} {y-h*0.6} {x+lean} {y-h}", "#B89A5A", 2.5, 0.65)
        for k in range(6):
            yy = y - h + k * 6
            xx = x + lean - k * lean * 0.05
            self.ell(xx - 4, yy, 3.5, 6, color, 0.75, -25)
            self.ell(xx + 4, yy + 2, 3.5, 6, color, 0.75, 25)

    def rice(self, x, y, h, color="#D9B95E"):
        self.stroke(f"M{x} {y} Q {x+6} {y-h} {x+30} {y-h+18}", "#A39A55", 2.5, 0.65)
        for k in range(7):
            t = k / 7
            self.circ(x + 10 + t * 22, y - h + 4 + t * 16, 3.6, color, 0.8)

    def cotton(self, cx, cy):
        self.stroke(f"M{cx} {cy+20} L {cx} {cy+80}", BARK, 3, 0.7)
        for dx, dy in [(-12, -4), (10, -6), (0, 8), (-10, 12), (12, 10)]:
            self.circ(cx + dx + 2, cy + dy + 3, 13, "#B8AE9A", 0.45)
            self.circ(cx + dx, cy + dy, 12, "#FFFFFF", 0.95)
        for a in (210, 270, 330):
            self.ell(cx + math.cos(math.radians(a)) * 6, cy + 24, 10, 4, "#8A6B4A", 0.6, a + 90)

    def iris(self, cx, cy, color="#6B5BA8"):
        self.stroke(f"M{cx} {cy+90} L {cx} {cy}", LEAF_D, 3, 0.65)
        self.ell(cx - 12, cy + 6, 14, 6, color, 0.65, 60)
        self.ell(cx + 12, cy + 6, 14, 6, color, 0.65, -60)
        self.ell(cx, cy - 10, 6, 14, color, 0.7)
        self.ell(cx, cy + 6, 4, 3, GOLD, 0.8)
        self.leaf(cx - 14, cy + 60, 70, -78, LEAF, 0.55)
        self.leaf(cx + 12, cy + 64, 66, -100, LEAF_D, 0.5)

    def lotus(self, cx, cy):
        for rot in (-55, -25, 0, 25, 55):
            self.ell(cx + rot * 0.4, cy - 4, 9, 24, "#EFA3B5", 0.6, rot)
        self.circ(cx, cy + 4, 7, GOLD, 0.7)
        self.stroke(f"M{cx} {cy+10} L {cx+4} {cy+70}", LEAF_D, 3, 0.6)

    def lily_pad(self, cx, cy, r):
        self.ell(cx, cy, r, r * 0.35, LEAF, 0.55)

    def peony(self, cx, cy, r, color="#E58FA6"):
        for k in range(10):
            a = math.radians(k * 36 + self.j(8))
            self.circ(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.45, r * 0.45, color, 0.45)
        self.circ(cx, cy, r * 0.4, "#D06A86", 0.55)
        self.circ(cx, cy, r * 0.15, GOLD, 0.7)

    def camellia(self, cx, cy, r):
        self.blossom(cx, cy, r, RED, GOLD, 0.72)

    def daffodil(self, cx, cy, r):
        for k in range(6):
            a = math.radians(k * 60)
            self.ell(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, r * 0.5, r * 0.25, WHITE, 0.95, k * 60)
            self.ell(cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, r * 0.5, r * 0.25, "#E4DCC8", 0.35, k * 60)
        self.circ(cx, cy, r * 0.3, "#F0C24A", 0.85)

    def safflower(self, cx, cy):
        self.circ(cx, cy + 10, 11, LEAF, 0.65)
        for k in range(12):
            a = math.radians(-160 + k * 12)
            self.stroke(f"M{cx} {cy+4} l {math.cos(a)*22:.0f} {math.sin(a)*22:.0f}", "#E8822E", 3, 0.7)

    def arum(self, cx, cy):
        self.stroke(f"M{cx} {cy+70} L {cx} {cy}", LEAF, 3, 0.65)
        self.blob(f"M{cx} {cy+6} Q {cx-20} {cy-20} {cx+4} {cy-46} Q {cx+12} {cy-16} {cx} {cy+6} Z", "#7FA65A", 0.7)
        self.stroke(f"M{cx+2} {cy-40} q 18 -16 30 -40", "#7FA65A", 2, 0.7)

    def butterbur(self, cx, cy):
        for k, rot in enumerate((-50, -20, 20, 50)):
            self.ell(cx + rot * 0.2, cy - 10, 10, 18, LEAF_L, 0.7, rot)
        self.circ(cx, cy - 18, 10, "#E7E3A8", 0.75)

    def seri(self, x, y):
        for k in range(5):
            xx = x + k * 22 + self.j(5)
            self.stroke(f"M{xx} {y} L {xx+self.j(6)} {y-40}", LEAF, 2, 0.6)
            for dy in (-40, -28):
                self.leaf(xx - 6, y + dy, 16, -30, LEAF_L, 0.65)
                self.leaf(xx + 6, y + dy + 4, 16, 30, LEAF, 0.6)


# ---------- scenes ----------
def branch_across(p, y=80, sag=40):
    p.branch([(10, y), (120, y + sag), (190, y + sag * 1.3), (270, y + sag * 1.6), (335, y + sag * 2.4)])


def scene(i, p):
    k = i + 1
    r = p.r
    if k == 1:   # East wind melts the ice
        p.wash(170, 110, 160, 90, SKY, 0.45)
        p.ice(210)
        p.water(250)
        p.waves(262, 3)
        for y in (70, 110):
            p.wind(y, SKY_D, 30 + r.uniform(0, 30))
    elif k == 2:  # Bush warblers sing in the mountains
        p.mountain(230, LEAF_L, 0.3)
        p.wash(170, 120, 150, 100, "#E6E2C4", 0.4)
        branch_across(p, 110, 20)
        for x in (60, 120, 220, 290):
            p.blossom(x, 128 + r.uniform(-14, 30), 9, "#F7E3E8", "#D9667F")
        p.bird(170, 108, 1.5, "#7F7E3E", "#C9C79A", 1)
    elif k == 3:  # Fish rise up through the ice
        p.ice(110)
        p.water(160, WATER)
        p.fish(130, 220, 1.2, "#7E93A3", 1, -20)
        p.fish(230, 250, 0.9, "#8FA2B0", -1, 15)
        p.waves(180, 5, "#B9D3DE", 22)
    elif k == 4:  # Rain moistens the soil
        p.wash(170, 80, 170, 70, SKY, 0.45)
        p.ground(220, "#8D7353", 0.45)
        p.rain(45, SKY_D, 20, 5, 10, 230)
        p.tuft(90, 250, 4, 22, LEAF_L)
        p.tuft(240, 245, 3, 18, LEAF_L)
    elif k == 5:  # Mist begins to linger
        p.mountain(200, SKY_D, 0.4)
        for y in (150, 190, 230):
            p.mist(y, "#E3E8EC", 0.75)
        p.mountain(290, SKY, 0.35)
    elif k == 6:  # Grass and trees sprout
        p.ground(250, EARTH, 0.35)
        branch_across(p, 70, 18)
        for x in range(40, 330, 30):
            p.leaf(x, 90 + (x - 40) * 0.25 + p.j(6), 16, r.uniform(-60, 60), LEAF_L, 0.6)
        for x in (60, 140, 220, 290):
            p.tuft(x, 280, 4, 26, LEAF_L)
    elif k == 7:  # Hibernating insects open their doors
        p.ground(170, "#8D7353", 0.5)
        p.blob("M120 240 Q 170 200 220 240 Z", "#5E4A36", 0.7)
        p.bug(180, 222, 1.8, "#4C3E30")
        p.tuft(60, 175, 3, 26, LEAF_L)
        p.tuft(280, 172, 3, 22, LEAF_L)
    elif k == 8:  # First peach blossoms
        p.wash(170, 150, 150, 120, "#F6E2E6", 0.5)
        branch_across(p, 60, 30)
        p.stroke("M150 100 Q 170 150 160 210", BARK, 4)
        for x, y in [(70, 85), (110, 98), (150, 120), (200, 118), (250, 140), (300, 160), (165, 175), (158, 205)]:
            p.blossom(x, y + p.j(6), 13, PEACH, "#B44A6A")
    elif k == 9:  # Caterpillars become butterflies
        p.wash(170, 170, 160, 110, "#EFF0D2", 0.5)
        for x in (60, 120):
            p.leaf(x, 250, 70, -20, LEAF, 0.5)
        p.big(80, 238, 1.6); p.caterpillar(60, 238, 6); p.end()
        p.butterfly(200, 130, 2.4, "#EFC453")
        p.butterfly(280, 70, 1.4, "#F0D9A0")
    elif k == 10:  # Sparrows begin to nest
        branch_across(p, 120, 18)
        p.blob("M150 180 Q 190 230 230 180 Q 190 196 150 180 Z", "#B89A5A", 0.7)
        for _ in range(16):
            x = r.uniform(150, 230)
            p.stroke(f"M{x:.0f} {r.uniform(182,205):.0f} l {r.uniform(-14,14):.0f} {r.uniform(-4,4):.0f}", "#9C7A4E", 1.5, 0.7)
        p.bird(100, 116, 1.4, "#8A6B4A", "#E1D3BC", 1)
        p.circ(128, 101, 7, "#5E3E2A", 0.8)
    elif k == 11:  # First cherry blossoms
        p.wash(170, 140, 160, 120, "#F8E4EA", 0.55)
        branch_across(p, 70, 24)
        p.stroke("M120 94 Q 150 150 130 220", BARK, 3)
        for _ in range(16):
            p.blossom(r.uniform(40, 320), r.uniform(80, 220), r.uniform(9, 14), SAKURA, "#D9667F")
        for _ in range(8):
            p.ell(r.uniform(20, 320), r.uniform(230, 300), 4, 2.5, SAKURA, 0.7, r.uniform(0, 180))
    elif k == 12:  # Distant thunder sounds
        p.cloud(120, 100, 1.4, "#7F8792", 0.5)
        p.cloud(240, 80, 1.1, "#9AA1AA", 0.45)
        p.stroke("M250 140 l -14 34 l 16 -4 l -18 40", "#E9C46A", 3, 0.75)
        p.mountain(290, SKY_D, 0.35)
    elif k == 13:  # Swallows return
        p.wash(170, 130, 170, 120, "#DDE8F0", 0.55)
        p.swallow(130, 120, 2.0, 1)
        p.swallow(240, 80, 0.9, 1)
        p.swallow(220, 190, 0.7, -1)
        p.stroke("M0 260 Q 170 248 340 262", INK, 1.5, 0.5)
    elif k == 14:  # Wild geese fly north
        p.wash(170, 130, 170, 110, "#E6ECEF", 0.5)
        p.mountain(300, SKY_D, 0.3)
        for n in range(7):
            p.flyer(170 + (n - 3) * 26, 90 + abs(n - 3) * 18, 1.0, INK, 0.6)
    elif k == 15:  # First rainbows appear
        p.wash(170, 120, 170, 120, "#E9EEF2", 0.5)
        p.rainbow(170, 250, 150, 0.4)
        p.rain(18, SKY_D, 14, 4, 220, 300)
    elif k == 16:  # First reeds sprout
        p.water(220)
        p.waves(240, 4)
        for x in (80, 110, 150, 210, 250):
            p.grass(x, 240, r.uniform(50, 90), r.uniform(-10, 10), LEAF_L, 3)
    elif k == 17:  # Frost ends, rice seedlings grow
        p.water(150, "#BFD6DE")
        for row in range(4):
            y = 180 + row * 34
            for x in range(30 + row * 6, 330, 44):
                p.tuft(x, y, 3, 18 + row * 4, LEAF_L)
        p.wash(170, 70, 170, 50, "#F1E8CF", 0.5)
    elif k == 18:  # Peonies bloom
        p.wash(170, 160, 150, 120, "#F6E1E6", 0.45)
        for x, y in [(110, 200), (220, 190), (170, 260)]:
            p.leaf(x - 30, y + 20, 50, -20, LEAF, 0.5)
        p.peony(130, 150, 46)
        p.peony(230, 175, 38, "#F0B2C2")
    elif k == 19:  # Frogs begin to sing
        p.water(210)
        p.lily_pad(170, 250, 70)
        p.lily_pad(280, 230, 40)
        p.frog(170, 232, 1.2)
        for a in (0, 1, 2):
            p.stroke(f"M{205+a*10} {195-a*6} q 10 6 0 14", SKY_D, 2, 0.5)
    elif k == 20:  # Earthworms surface
        p.wash(170, 80, 170, 60, "#E8E7D4", 0.45)
        p.ground(160, "#8D7353", 0.55)
        p.worm(110, 220)
        p.worm(190, 260)
        p.tuft(60, 165, 4, 26, LEAF_L)
    elif k == 21:  # Bamboo shoots sprout
        for x in (40, 300):
            p.stroke(f"M{x} 320 L {x+4} 0", "#7FA65A", 12, 0.5)
        p.ground(250, EARTH, 0.4)
        p.bamboo_shoot(150, 270, 1.3)
        p.bamboo_shoot(230, 270, 0.9)
    elif k == 22:  # Silkworms feast on mulberry
        p.wash(170, 160, 150, 120, "#E8EED8", 0.45)
        for x, y, a in [(110, 140, -30), (200, 160, 20), (160, 230, -5), (250, 230, 40)]:
            p.ell(x, y, 50, 32, LEAF, 0.55, a)
        p.caterpillar(150, 150, 6, "#F2EEE2")
        p.caterpillar(180, 230, 5, "#F2EEE2")
    elif k == 23:  # Safflowers bloom
        p.wash(170, 160, 150, 120, "#F8E8D4", 0.45)
        for x, y in [(110, 150), (180, 120), (250, 160), (150, 210), (230, 230)]:
            p.stroke(f"M{x} {y+20} L {x+p.j(8)} 300", LEAF_D, 2.5, 0.6)
            p.safflower(x, y)
    elif k == 24:  # Wheat ripens for harvest
        p.wash(170, 90, 170, 70, "#F3E6C6", 0.55)
        for x in range(40, 320, 24):
            p.wheat(x, 300, r.uniform(150, 200), r.uniform(-6, 14))
    elif k == 25:  # Praying mantises hatch
        p.wash(170, 160, 150, 120, "#E6EED8", 0.45)
        p.stroke("M20 240 Q 170 200 330 230", LEAF_D, 5, 0.55)
        p.mantis(170, 190)
        p.circ(100, 225, 5, "#9C7A4E", 0.7)
        p.circ(240, 214, 4, "#9C7A4E", 0.7)
    elif k == 26:  # Rotting grass becomes fireflies
        p.wash(170, 160, 190, 170, "#33415A", 0.6)
        for x in (40, 90, 260, 300):
            p.tuft(x, 310, 5, 60, "#3E5A3A")
        for _ in range(9):
            p.firefly(r.uniform(40, 300), r.uniform(60, 260))
    elif k == 27:  # Plums turn yellow
        p.rain(20, SKY_D, 14, 3)
        branch_across(p, 70, 30)
        for x, y in [(110, 130), (200, 150), (250, 170)]:
            p.leaf(x - 20, y - 30, 40, -30, LEAF)
            p.fruit(x, y, 17, "#E7C24A", "#F6E18A", "#B9932A")
    elif k == 28:  # Self-heal withers
        p.wash(170, 140, 160, 120, "#EFE6CF", 0.45)
        for x in (110, 170, 230):
            p.leaf(x - 14, 270, 40, -30, "#9C8A5A", 0.55)
            p.big(x, 280, 1.6); p.flower_spike(x, 280, r.uniform(70, 95), "#8A6A48", 7); p.end()
    elif k == 29:  # Irises bloom
        p.water(250)
        p.iris(120, 150)
        p.iris(200, 120, "#5A4E9C")
        p.iris(260, 170)
    elif k == 30:  # Crow-dipper sprouts
        p.wash(170, 160, 150, 120, "#E5EDD9", 0.45)
        p.ground(260, EARTH, 0.3)
        p.arum(130, 200)
        p.arum(220, 220)
    elif k == 31:  # Warm winds blow
        p.sun(250, 80, 46, "#F2C36B", 0.5)
        for y in (130, 180, 230):
            p.wind(y, "#E3A46A", 20 + r.uniform(0, 40))
    elif k == 32:  # First lotus blossoms
        p.water(170, "#A9C9C2")
        p.lily_pad(90, 250, 60)
        p.lily_pad(260, 270, 50)
        p.lotus(170, 170)
        p.lotus(260, 200)
    elif k == 33:  # Young hawks learn to fly
        p.wash(170, 130, 170, 120, "#E6EDF2", 0.5)
        p.mountain(300, SKY_D, 0.35)
        p.ell(130, 128, 60, 16, "#6E5642", 0.7, -14)
        p.ell(212, 128, 60, 16, "#6E5642", 0.7, 14)
        p.ell(170, 142, 24, 15, "#6E5642", 0.85)
        p.add('<path d="M160 152 l -14 22 l 28 0 Z" fill="#6E5642" opacity="0.75" filter="url(#edge)"/>')
        p.circ(170, 124, 10, "#6E5642", 0.9)
        p.add('<path d="M166 128 l 4 8 l 4 -8 Z" fill="#E0B04A" opacity="0.9"/>')
        p.flyer(90, 220, 0.8, "#6E5642", 0.6)
    elif k == 34:  # Paulownia trees set seed
        branch_across(p, 70, 20)
        for x, y in [(90, 110), (190, 120), (270, 150)]:
            p.ell(x, y + 30, 40, 26, LEAF, 0.5, 10)
            for d in (0, 1, 2):
                p.ell(x + d * 12 - 12, y + 70 + d * 4, 7, 11, "#9C7A4E", 0.75)
    elif k == 35:  # Damp earth, humid heat
        p.wash(170, 140, 170, 140, "#E5E6C3", 0.55)
        p.ground(250, "#7F6B4E", 0.45)
        for x in (80, 150, 220, 280):
            p.stroke(f"M{x} 240 q 10 -20 0 -40 q -10 -20 0 -40", "#CFCDB6", 3, 0.5)
    elif k == 36:  # Heavy rains fall now and then
        p.cloud(110, 70, 1.4, "#6F7884", 0.5)
        p.cloud(250, 60, 1.2, "#7F8792", 0.5)
        p.rain(80, "#7F95AA", 26, 8, 80, 310)
    elif k == 37:  # Cool winds blow
        p.wash(170, 140, 170, 120, "#DFEAF0", 0.5)
        for x in range(30, 330, 28):
            p.grass(x, 300, r.uniform(60, 100), 30, LEAF, 2.5)
        for y in (90, 140):
            p.wind(y, SKY_D, 30)
    elif k == 38:  # Evening cicadas sing
        p.wash(170, 150, 180, 150, "#F0C9A3", 0.4)
        p.stroke("M120 0 Q 130 160 110 320", BARK, 22, 0.6)
        p.big(124, 150, 2.0); p.cicada(124, 150); p.end()
        for a in range(3):
            p.stroke(f"M{150+a*14} {130-a*4} q 10 10 0 22", SKY_D, 2, 0.45)
    elif k == 39:  # Thick fog descends
        for x in (60, 140, 230, 290):
            p.ell(x, 180, 26, 70, "#7F8F86", 0.35)
        for y in (130, 170, 210, 250):
            p.mist(y, "#E3E6E6", 0.85)
    elif k == 40:  # Cotton bolls open
        p.wash(170, 160, 150, 120, "#EEE6D4", 0.45)
        p.big(120, 150, 1.6); p.cotton(120, 150); p.end()
        p.big(230, 170, 1.3); p.cotton(230, 170); p.end()
    elif k == 41:  # Heaven and earth begin to cool
        p.wash(170, 100, 170, 80, "#DCE6EC", 0.55)
        p.ground(250, "#C9B48C", 0.4)
        p.sun(250, 80, 36, "#E9D7A8", 0.45)
        for x, y, c in [(190, 150, "#D9A441"), (120, 200, RUST), (240, 230, "#D9A441")]:
            p.maple(x, y, 18, c, r.uniform(0, 70))
        p.stroke("M150 120 q 30 10 40 30", SKY_D, 1.5, 0.4)
    elif k == 42:  # Rice ripens
        p.wash(170, 90, 170, 70, "#F3E6C6", 0.5)
        for x in range(20, 320, 26):
            p.rice(x, 310, r.uniform(110, 150))
    elif k == 43:  # Dew glistens white on grass
        for x in range(30, 330, 26):
            p.grass(x, 310, r.uniform(80, 150), r.uniform(-20, 20), LEAF, 3)
        for _ in range(22):
            p.circ(r.uniform(30, 320), r.uniform(170, 280), 3.2, WHITE, 0.95, None)
            p.circ(r.uniform(30, 320), r.uniform(170, 280), 2.6, "#C9DBE4", 0.8, None)
    elif k == 44:  # Wagtails sing
        p.water(220)
        p.waves(240, 3)
        p.ell(170, 225, 60, 16, GREY, 0.55)
        p.bird(170, 192, 0.9, "#4A4A4A", WHITE, 1, (-46, -6))
    elif k == 45:  # Swallows leave
        p.wash(170, 130, 170, 120, "#EADFCF", 0.5)
        for n, (x, y, s) in enumerate([(250, 70, 0.6), (210, 110, 0.7), (280, 120, 0.5), (160, 150, 0.8)]):
            p.swallow(x, y, s, -1)
        p.ground(280, "#C9B48C", 0.35)
    elif k == 46:  # Thunder falls silent
        p.wash(170, 130, 170, 120, "#E3E7EA", 0.55)
        p.cloud(180, 140, 1.1, "#B8BEC4", 0.3)
        p.sun(110, 90, 30, "#F0D9A0", 0.5)
        p.mountain(300, SKY_D, 0.4)
        for x in range(30, 330, 30):
            p.grass(x, 310, r.uniform(30, 50), 6, "#B5A26A", 2.5)
    elif k == 47:  # Insects seal their burrows
        p.ground(160, "#8D7353", 0.5)
        p.blob("M130 250 Q 170 210 210 250 Z", "#5E4A36", 0.6)
        p.blob("M140 250 Q 170 224 200 250 Z", "#8D7353", 0.8)
        for _ in range(6):
            p.maple(r.uniform(30, 310), r.uniform(170, 300), 9, RUST, r.uniform(0, 70))
    elif k == 48:  # Fields are drained
        p.wash(170, 90, 170, 70, "#E8E0CC", 0.5)
        p.ground(180, "#A8916A", 0.5)
        for row in range(4):
            for x in range(20 + row * 8, 330, 36):
                p.stroke(f"M{x} {200+row*30} l -3 -12 M{x+4} {200+row*30} l 2 -12", "#B89A5A", 2, 0.65)
    elif k == 49:  # Wild geese return
        p.wash(170, 130, 170, 120, "#EADFCF", 0.5)
        p.sun(80, 90, 30, "#E8B07A", 0.4)
        for n in range(7):
            p.flyer(200 + (n - 3) * 24, 120 + abs(n - 3) * 16, 1.0, INK, 0.6)
        p.mountain(310, "#9C8A7A", 0.3)
    elif k == 50:  # Chrysanthemums bloom
        p.wash(170, 160, 150, 120, "#F1E8D2", 0.45)
        for x, y in [(110, 160), (230, 140), (180, 230)]:
            p.leaf(x - 30, y + 40, 40, -30, LEAF_D, 0.5)
        p.chrysanthemum(110, 160, 42, GOLD)
        p.chrysanthemum(230, 140, 36, "#E7E1D2")
        p.chrysanthemum(180, 230, 30, "#D98A4A")
    elif k == 51:  # Crickets chirp by the door
        p.blob("M40 0 L 120 0 L 120 320 L 40 320 Z", "#B89A72", 0.35)
        p.stroke("M120 0 L 120 320", BARK, 4, 0.5)
        p.ground(270, EARTH, 0.35)
        p.bug(190, 258, 1.8, "#3E3328", 26)
        for a in range(3):
            p.stroke(f"M{220+a*12} {236-a*6} q 10 8 0 18", SKY_D, 2, 0.45)
    elif k == 52:  # First frost
        p.wash(170, 120, 170, 100, "#E2EAF0", 0.55)
        for x in range(20, 330, 22):
            p.grass(x, 310, r.uniform(40, 70), r.uniform(-15, 15), "#8FA07A", 2.5)
        p.frost(30)
    elif k == 53:  # Light rains fall now and then
        p.wash(170, 110, 170, 100, "#DDE3E6", 0.55)
        p.rain(30, SKY_D, 12, 2, 0, 300)
        for _ in range(5):
            p.maple(r.uniform(40, 300), r.uniform(220, 300), 10, RUST, r.uniform(0, 70))
    elif k == 54:  # Maples and ivy turn yellow
        branch_across(p, 60, 24)
        for _ in range(14):
            p.maple(r.uniform(30, 320), r.uniform(80, 200), r.uniform(12, 20), r.choice([RUST, "#D9A441", "#B8402A"]), r.uniform(0, 70))
        p.stroke("M300 320 Q 280 240 310 180", "#8A7A3A", 3, 0.6)
        for y in (200, 240, 280):
            p.leaf(296, y, 22, 40, "#C9A43A", 0.6)
    elif k == 55:  # Camellias begin to bloom
        p.wash(170, 160, 150, 120, "#EAE6DA", 0.45)
        for x, y, a in [(90, 120, -30), (240, 110, 30), (120, 240, 10), (250, 230, -20), (170, 200, 80)]:
            p.leaf(x, y, 60, a, LEAF_D, 0.55)
        p.camellia(150, 150, 34)
        p.camellia(230, 190, 26)
    elif k == 56:  # The land begins to freeze
        p.wash(170, 110, 170, 100, "#E1E7EC", 0.55)
        p.ground(200, "#A9B6BF", 0.5)
        for x, y in [(60, 240), (140, 260), (230, 230), (290, 270)]:
            p.stroke(f"M{x} {y} l 20 10 l 12 -8 l 18 14", WHITE, 2, 0.9)
        p.frost(16)
    elif k == 57:  # Daffodils bloom
        p.wash(170, 170, 150, 120, "#ECEBDD", 0.45)
        for x in (110, 170, 240):
            p.stroke(f"M{x} 310 Q {x-4} 220 {x+6} {150+(x%40)}", LEAF, 3, 0.6)
            p.leaf(x - 10, 260, 90, -95, LEAF_L, 0.5)
        p.daffodil(116, 160, 30)
        p.daffodil(176, 140, 26)
        p.daffodil(246, 170, 28)
    elif k == 58:  # Rainbows hide
        p.wash(170, 130, 180, 130, "#CDD3D8", 0.6)
        p.cloud(170, 120, 1.5, "#9AA1AA", 0.45)
        p.rainbow(170, 290, 140, 0.08)
    elif k == 59:  # North wind strips the leaves
        p.wash(170, 130, 170, 120, "#DCE2E6", 0.5)
        p.branch([(10, 90), (80, 110), (140, 120), (200, 140), (260, 150)], 5)
        for y in (180, 220):
            p.wind(y, SKY_D, 20)
        for _ in range(9):
            p.maple(r.uniform(140, 330), r.uniform(140, 300), r.uniform(8, 12), r.choice([RUST, "#D9A441", "#9C6A3A"]), r.uniform(0, 70))
    elif k == 60:  # Tachibana citrus turns yellow
        p.wash(170, 150, 150, 125, SKY, 0.5)
        p.wash(215, 215, 95, 70, SAND, 0.4)
        p.branch([(14, 62), (84, 92), (150, 116), (226, 166), (306, 244)])
        for x, y, a, c in [(62, 58, -28, LEAF), (124, 80, -52, LEAF_D), (112, 128, 34, LEAF), (198, 128, -16, LEAF),
                           (190, 178, 68, LEAF_D), (262, 190, 48, LEAF), (296, 234, 14, LEAF), (140, 168, -62, LEAF_L)]:
            p.leaf(x, y, 58, a, c)
        p.fruit(170, 236, 31)
        p.fruit(240, 218, 24)
        p.fruit(98, 106, 19)
    elif k == 61:  # Cold sets in, winter begins
        p.wash(170, 140, 180, 140, "#C9D1D8", 0.6)
        p.mountain(260, "#8A98A6", 0.4)
        p.branch([(20, 300), (60, 200), (70, 120), (100, 60), (120, 20)], 5)
        p.stroke("M70 150 l 50 -30 M66 200 l -40 -30", BARK, 3)
    elif k == 62:  # Bears retreat to their dens
        p.wash(170, 120, 170, 100, "#DDE3E8", 0.5)
        p.bear(170, 200)
        p.snow(20)
    elif k == 63:  # Salmon gather and swim upstream
        p.water(80, "#8FB2C4")
        p.waves(100, 10, "#C9DCE5", 22)
        for n in range(5):
            p.fish(80 + n * 50, 150 + (n % 2) * 60, 1.0, "#C2665A", 1, -25)
    elif k == 64:  # Self-heal sprouts
        p.wash(170, 120, 170, 100, "#E4E8EA", 0.55)
        p.ground(250, "#A8916A", 0.4)
        p.snow(14)
        for x in (130, 180, 230):
            p.stroke(f"M{x} 262 L {x} 236", LEAF, 3, 0.7)
            p.leaf(x - 12, 232, 34, -40, LEAF_L, 0.75)
            p.leaf(x + 12, 232, 34, 40, LEAF, 0.75)
    elif k == 65:  # Deer shed their antlers
        p.wash(170, 130, 170, 120, "#E4E6E2", 0.5)
        p.ground(250, "#A8916A", 0.35)
        p.deer_antler(150, 260, 1)
        p.deer_antler(210, 262, -1)
        p.snow(16)
    elif k == 66:  # Wheat sprouts under the snow
        p.wash(170, 110, 170, 100, "#E3E8EC", 0.55)
        p.ground(230, "#F2F3F2", 0.9)
        for x in range(50, 300, 40):
            p.grass(x, 240, 26, p.j(8), LEAF_L, 3)
        p.snow(30)
    elif k == 67:  # Parsley flourishes
        p.water(250, WATER)
        p.waves(266, 3)
        p.seri(80, 250)
        p.seri(180, 252)
    elif k == 68:  # Springs thaw
        p.wash(170, 110, 170, 100, "#E3E8EC", 0.5)
        p.blob("M40 320 Q 120 200 170 180 Q 230 200 300 320 Z", "#A9B6BF", 0.4)
        p.water(230, "#9DBFCF")
        for x in (120, 170, 220):
            p.stroke(f"M{x} 220 q 10 -20 0 -40 q -10 -20 0 -40", "#9FB4C2", 3, 0.6)
        p.waves(250, 4, "#E7F0F4", 18)
    elif k == 69:  # Pheasants begin to call
        p.wash(170, 140, 170, 120, "#E9E7DC", 0.5)
        p.ground(260, "#C9B48C", 0.35)
        p.bird(160, 210, 1.4, "#3F6A5A", "#8A5A3A", 1, (-60, 14))
        p.circ(189, 194, 5, RED, 0.8)
        for a in range(3):
            p.stroke(f"M{215+a*12} {175-a*6} q 10 8 0 18", SKY_D, 2, 0.45)
    elif k == 70:  # Butterburs bud
        p.wash(170, 130, 170, 120, "#E6E9E4", 0.5)
        p.ground(250, "#C9C2B2", 0.45)
        p.snow(10)
        p.big(140, 250, 1.6); p.butterbur(140, 250); p.end()
        p.big(225, 256, 1.3); p.butterbur(225, 256); p.end()
    elif k == 71:  # Ice thickens on streams
        p.water(140, "#B9CED9")
        p.ice(150)
        p.ice(220)
        p.tuft(40, 140, 4, 40, "#8FA07A")
        p.tuft(300, 140, 4, 40, "#8FA07A")
    elif k == 72:  # Hens begin to lay
        p.wash(170, 150, 160, 120, "#EEE7D6", 0.5)
        p.blob("M60 300 Q 170 210 290 300 Z", "#D8C08A", 0.55)
        p.bird(150, 200, 2.2, "#E4DACA", "#CFC2AC", 1, (-26, -22))
        p.circ(197, 162, 8, RED, 0.85)
        p.circ(196, 186, 5, RED, 0.75)
        for x in (250, 272):
            p.ell(x, 262, 13, 17, "#E9DCC2", 0.95)
            p.ell(x + 3, 266, 9, 11, "#C9B89A", 0.35)
    else:
        raise ValueError(k)


def svg(i):
    p = P(i * 7919 + 13)
    scene(i, p)
    seed = i + 3
    body = "\n".join(p.els)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W*2}" height="{H*2}">
<defs>
<filter id="edge" x="-25%" y="-25%" width="150%" height="150%">
<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="3" seed="{seed}" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="12" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feGaussianBlur in="d" stdDeviation="0.7"/>
</filter>
<filter id="wash" x="-40%" y="-40%" width="180%" height="180%">
<feTurbulence type="fractalNoise" baseFrequency="0.02" numOctaves="2" seed="{seed+50}" result="n"/>
<feDisplacementMap in="SourceGraphic" in2="n" scale="40" xChannelSelector="R" yChannelSelector="G" result="d"/>
<feGaussianBlur in="d" stdDeviation="7"/>
</filter>
<filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5"/></filter>
<filter id="paper" x="0" y="0" width="100%" height="100%">
<feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="{seed}"/>
<feColorMatrix type="saturate" values="0"/>
<feComponentTransfer><feFuncA type="table" tableValues="0 0.08"/></feComponentTransfer>
</filter>
<radialGradient id="fade" cx="50%" cy="50%" r="50%">
<stop offset="70%" stop-color="#fff"/><stop offset="100%" stop-color="#000"/>
</radialGradient>
<mask id="soft"><rect width="{W}" height="{H}" fill="url(#fade)"/></mask>
</defs>
<g mask="url(#soft)">
<g style="mix-blend-mode:multiply">
{body}
</g>
</g>
</svg>'''


if __name__ == "__main__":
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "out/svg")
    out.mkdir(parents=True, exist_ok=True)
    for i in range(72):
        (out / f"ko_{i+1:02d}.svg").write_text(svg(i))
    print(f"wrote 72 SVGs to {out}")
