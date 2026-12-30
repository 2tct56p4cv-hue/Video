#!/usr/bin/env python3
"""Hex-city board laid out exactly like the painted wooden board:
hexagonal board of flat-top hexes (radius 10 -> 331 tiles, 6 triangular pieces),
water/city map read from the photo (board_layout.json). Water with depth gradient,
foam, reefs, boats, sea life; city built entirely from hexagons."""
import json, math, os, random
import hex_tiles as T
from hex_tiles import (a, hx, vtx, mix, poly, hexagon, shadow_hex, tree, pyramid, hip_ring,
                       flat_roof, pick, t_stadium, t_dome, t_market, t_plaza, t_park, RC, SQ3, W, H)

random.seed(5)

# ---- Miami 80s look: pastel art deco, neon, palms ----
T.ROOFS[:] = ["#FF8FB8", "#FFB38A", "#7FE7D5", "#C3A6FF", "#FFD6A5", "#5EDFFF", "#FF6FA5", "#F9F871"]
T.GLASS[:] = ["#3A2E7A", "#5B4BC4", "#38D6E8", "#1E2A5A"]
T.WALLS[:] = ["#FFFFFF", "#FDEFF4", "#E8FBF8"]
NEON = ["#FF2E97", "#00F0FF", "#B44CFF", "#FFE600"]
def palm(x, y, r, col=None):
    col = col or random.choice(["#1FA37A", "#25B888", "#2E9E6B"])
    rot = random.uniform(0, 60)
    a(f'<ellipse cx="{x+r*0.5:.2f}" cy="{y+r*0.6:.2f}" rx="{r*1.1:.2f}" ry="{r*0.9:.2f}" fill="#000" opacity="0.15"/>')
    for k in range(7):
        t = math.radians(rot + k * 360 / 7)
        ex, ey = x + r*1.25*math.cos(t), y + r*1.25*math.sin(t)
        cx_, cy_ = x + r*0.7*math.cos(t + 0.35), y + r*0.7*math.sin(t + 0.35)
        a(f'<path d="M{x:.2f},{y:.2f} Q{cx_:.2f},{cy_:.2f} {ex:.2f},{ey:.2f}" stroke="{col}" stroke-width="{r*0.42:.2f}" stroke-linecap="round" fill="none"/>')
    a(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r*0.25:.2f}" fill="#C9874A"/>')
T.tree = palm
tree = palm
HERE = os.path.dirname(os.path.abspath(__file__))
R = 10
S, K = T.S, T.K
CX, CY = W / 2, H / 2
NB = [(1, 0), (1, -1), (0, -1), (-1, 0), (-1, 1), (0, 1)]

layout = json.load(open(os.path.join(HERE, "board_layout.json")))
zone = {tuple(map(int, k.split(","))): v for k, v in layout.items()}   # land / water / dark / island

def center(q, r):
    return CX + S * 1.5 * q, CY + S * SQ3 * (r + q / 2)

def ring(q, r):
    return (abs(q) + abs(r) + abs(q + r)) // 2

def edge_k(dq, dr):
    nx, ny = center(dq, dr)
    ang = math.degrees(math.atan2(ny - CY, nx - CX)) % 360
    k = int(round((ang - 30) / 60)) % 6
    return k, (k + 1) % 6

def edge_pts(q, r, dq, dr, s=S):
    x, y = center(q, r)
    k0, k1 = edge_k(dq, dr)
    return vtx(x, y, s, k0), vtx(x, y, s, k1)

# ----- depth (hex distance from land / islands) -----
cells = list(zone)
depth = {}
frontier = [c for c in cells if zone[c] in ("land", "island")]
for c in frontier:
    depth[c] = 0
while frontier:
    nxt = []
    for (q, r) in frontier:
        for dq, dr in NB:
            n = (q + dq, r + dr)
            if n in zone and n not in depth and zone[n] == "water":
                depth[n] = depth[(q, r)] + 1
                nxt.append(n)
    frontier = nxt

# sector (wooden piece): seams run from the centre to the six corners
def sector(q, r):
    if (q, r) == (0, 0):
        return 0
    x, y = center(q, r)
    ang = (math.degrees(math.atan2(y - CY, x - CX)) + 90 + 0.01) % 360
    return int(ang // 60)

# ======================= SVG =======================
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
water_cells = [c for c in cells if zone[c] in ("water",)]
a('<defs>')
a(f'<clipPath id="tileclip"><polygon points="{hx(0, 0, RC-2)}"/></clipPath>')
a('<clipPath id="waterclip">' + "".join(f'<polygon points="{hx(*center(*c), S + 0.6)}"/>' for c in water_cells) + '</clipPath>')
a(f'<filter id="blurL" x="0" y="0" width="{W}" height="{H}" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="{S*0.9:.1f}"/></filter>')
a(f'<filter id="blurM" x="0" y="0" width="{W}" height="{H}" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="{S*0.35:.1f}"/></filter>')
a(f'<filter id="blurS" x="0" y="0" width="{W}" height="{H}" filterUnits="userSpaceOnUse"><feGaussianBlur stdDeviation="{S*0.08:.1f}"/></filter>')
a(f'<linearGradient id="glare" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity="0.22"/>'
  f'<stop offset="0.45" stop-color="#ffffff" stop-opacity="0"/><stop offset="1" stop-color="#001d3d" stop-opacity="0.12"/></linearGradient>')
a('</defs>')
a('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1B0B3A"/><stop offset="0.35" stop-color="#5A1A7A"/>'
  '<stop offset="0.62" stop-color="#E0457B"/><stop offset="0.85" stop-color="#FF9A62"/><stop offset="1" stop-color="#FFD27A"/></linearGradient>'
  '<linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFE66D"/><stop offset="1" stop-color="#FF3E8A"/></linearGradient>'
  '<clipPath id="sunclip"><circle cx="1790" cy="300" r="230"/></clipPath></defs>')
a(f'<rect width="{W}" height="{H}" fill="url(#sky)"/>')
for _ in range(140):
    sx_, sy_ = random.uniform(0, W), random.uniform(0, H*0.45)
    a(f'<circle cx="{sx_:.0f}" cy="{sy_:.0f}" r="{random.uniform(0.8, 2.2):.1f}" fill="#fff" opacity="{random.uniform(0.3, 0.9):.2f}"/>')
a('<circle cx="1790" cy="300" r="290" fill="#FF3E8A" opacity="0.18"/>')
a('<g clip-path="url(#sunclip)"><rect x="1500" y="60" width="600" height="480" fill="url(#sun)"/>')
for i in range(7):
    yy = 330 + i*30
    a(f'<rect x="1500" y="{yy}" width="600" height="{4 + i*2.2:.1f}" fill="#7A1F6E"/>')
a('</g>')
# neon perspective grid in the bottom-left corner
for i in range(-12, 13):
    a(f'<line x1="{260 + i*16}" y1="{H-300}" x2="{260 + i*90}" y2="{H}" stroke="#FF2E97" stroke-width="1.6" opacity="0.5"/>')
for j in range(9):
    yy = H - 300 + (j**1.7)*9
    a(f'<line x1="0" y1="{yy:.0f}" x2="620" y2="{yy:.0f}" stroke="#FF2E97" stroke-width="1.6" opacity="0.5"/>')

# board shadow + wooden edge
for c in cells:
    x, y = center(*c)
    a(f'<polygon points="{hx(x + 10*K, y + 14*K, S + 1)}" fill="#000" opacity="0.10"/>')
for c in cells:
    x, y = center(*c)
    a(f'<polygon points="{hx(x + 3*K, y + 4*K, S + 1)}" fill="#D9A441"/>')

# ---------------- WATER ----------------
DEEP = ["#123E7C", "#0E5F9E", "#0C84B8", "#10A9C9", "#33CBD6", "#78E6DD", "#C6F8EC"]
a('<g clip-path="url(#waterclip)">')
a(f'<rect width="{W}" height="{H}" fill="{DEEP[0]}"/>')
# depth bands, heavily blurred -> smooth gradient from shallows to deep sea
a('<g filter="url(#blurL)">')
for lvl, col in [(5, DEEP[1]), (4, DEEP[2]), (3, DEEP[3]), (2, DEEP[4]), (1, DEEP[5])]:
    for c in cells:
        if zone[c] in ("land", "island") or depth.get(c, 99) <= lvl - 1:
            a(f'<polygon points="{hx(*center(*c), S*1.05)}" fill="{col}"/>')
a('</g>')
# painterly variation (like watercolour on the wooden board)
a('<g filter="url(#blurL)" opacity="0.55">')
for _ in range(38):
    c = random.choice(water_cells)
    x, y = center(*c)
    col = random.choice(["#0B3C6E", "#1C68A6", "#5FB8DE", "#9ADFF0", "#2B7BB9"])
    a(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="{random.uniform(1.0, 2.6)*S:.0f}" ry="{random.uniform(0.6, 1.4)*S:.0f}" '
      f'transform="rotate({random.uniform(0, 180):.0f} {x:.0f} {y:.0f})" fill="{col}" opacity="{random.uniform(0.25, 0.6):.2f}"/>')
a('</g>')
# shallow sandy glow right at the coast
a('<g filter="url(#blurM)" opacity="0.85">')
for c in cells:
    if zone[c] in ("land", "island"):
        a(f'<polygon points="{hx(*center(*c), S*1.15)}" fill="#FFF1C9"/>')
a('</g>')
# reefs & kelp in shallow-ish water
a('<g filter="url(#blurS)">')
for c in water_cells:
    if depth.get(c) in (1, 2) and random.random() < 0.22:
        x, y = center(*c)
        for _ in range(random.randint(4, 8)):
            ox, oy = random.uniform(-0.55, 0.55)*S, random.uniform(-0.55, 0.55)*S
            a(f'<ellipse cx="{x+ox:.1f}" cy="{y+oy:.1f}" rx="{random.uniform(2.5, 6)*K:.1f}" ry="{random.uniform(2, 4.5)*K:.1f}" '
              f'fill="{random.choice(["#2E8B7A", "#3FA796", "#E07A5F", "#F2A07B", "#2A6F97"])}" opacity="0.65"/>')
a('</g>')
# light caustic network in shallows
for c in water_cells:
    if depth.get(c) == 1 and random.random() < 0.7:
        x, y = center(*c)
        pts = [(x + random.uniform(-0.6, 0.6)*S, y + random.uniform(-0.6, 0.6)*S) for _ in range(4)]
        d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f} " + " ".join(f"Q{pts[i][0]+random.uniform(-6,6)*K:.1f},{pts[i][1]+random.uniform(-6,6)*K:.1f} {pts[i+1][0]:.1f},{pts[i+1][1]:.1f}" for i in range(3))
        a(f'<path d="{d}" fill="none" stroke="#ffffff" stroke-width="{1.1*K:.2f}" opacity="0.35"/>')
# wave strokes: tighter, lighter near shore, long swells offshore
for c in water_cells:
    x, y = center(*c)
    dp = depth.get(c, 5)
    for _ in range(1 if dp <= 2 else 2):
        if random.random() < 0.75:
            w = random.uniform(5, 9) * K * (1 + dp * 0.12)
            ox, oy = random.uniform(-0.5, 0.5)*S, random.uniform(-0.5, 0.5)*S
            col = "#E6F7FB" if dp <= 2 else "#8CCBEA"
            a(f'<path d="M{x+ox-2*w:.1f},{y+oy:.1f} q{w/2:.1f},{-w/1.7:.1f} {w:.1f},0 t{w:.1f},0 t{w:.1f},0" fill="none" '
              f'stroke="{col}" stroke-width="{1.8*K:.2f}" stroke-linecap="round" opacity="{0.8 if dp<=2 else 0.55}"/>')
# sun sparkles
for _ in range(90):
    c = random.choice(water_cells)
    x, y = center(*c)
    x += random.uniform(-0.6, 0.6)*S; y += random.uniform(-0.6, 0.6)*S
    s = random.uniform(1.5, 3.5) * K
    a(f'<path d="M{x-s:.1f},{y:.1f} L{x+s:.1f},{y:.1f} M{x:.1f},{y-s:.1f} L{x:.1f},{y+s:.1f}" stroke="#fff" stroke-width="{0.9*K:.2f}" opacity="0.7"/>')
a(f'<rect width="{W}" height="{H}" fill="url(#glare)"/>')
a('</g>')

# tile edges on the water (the board is still made of hexes)
segs = []
for c in water_cells:
    for dq, dr in NB:
        n = (c[0] + dq, c[1] + dr)
        if zone.get(n) == "water" and c < n:
            p0, p1 = edge_pts(*c, dq, dr)
            segs.append(f"M{p0[0]:.1f},{p0[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f}")
a(f'<path d="{" ".join(segs)}" stroke="#ffffff" stroke-width="{1.1*K:.2f}" opacity="0.22" fill="none"/>')

# foam along the coast
foam = []
for c in cells:
    if zone[c] not in ("land", "island"):
        continue
    for dq, dr in NB:
        n = (c[0] + dq, c[1] + dr)
        if zone.get(n) == "water":
            p0, p1 = edge_pts(*c, dq, dr, S + 1.5*K)
            foam.append(f"M{p0[0]:.1f},{p0[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f}")
fd = " ".join(foam)
a(f'<path d="{fd}" stroke="#ffffff" stroke-width="{12*K:.1f}" opacity="0.45" fill="none" stroke-linecap="round" filter="url(#blurS)"/>')
a(f'<path d="{fd}" stroke="#ffffff" stroke-width="{2.6*K:.1f}" opacity="0.95" fill="none" stroke-linecap="round" stroke-dasharray="{9*K:.1f} {4*K:.1f}"/>')

# ---------------- sea life & boats (canonical 64-unit coordinates) ----------------
def at(c, dx=0, dy=0, rot=0, sc=1.0):
    x, y = center(*c)
    return f'<g transform="translate({x+dx*K:.1f},{y+dy*K:.1f}) rotate({rot:.0f}) scale({K*sc:.3f})">'

def sailboat(c, rot):
    a(at(c, rot=rot))
    a('<path d="M-36,0 h-30 M-36,-6 l-26,-10 M-36,6 l-26,10" stroke="#fff" stroke-width="2.4" stroke-linecap="round" opacity="0.8"/>')
    a('<path d="M-30,5 q0,-11 12,-11 h34 l16,11 l-16,11 h-34 q-12,0 -12,-11z" fill="#000" opacity="0.18" transform="translate(4,5)"/>')
    a('<path d="M-30,0 q0,-11 12,-11 h34 l16,11 l-16,11 h-34 q-12,0 -12,-11z" fill="#FBF7EE"/>')
    a('<path d="M-20,0 q0,-6 7,-6 h24 l9,6 l-9,6 h-24 q-7,0 -7,-6z" fill="#C49A6C"/>')
    col = random.choice(["#E63946", "#FFB703", "#2A9D8F", "#FB8500", "#8338EC"])
    a(f'<path d="M-4,-2 L26,-2 L-4,-32 Z" fill="{col}"/><path d="M-4,2 L18,2 L-4,22 Z" fill="#FBF7EE" stroke="#ccd" stroke-width="0.8"/>')
    a('<line x1="-4" y1="-32" x2="-4" y2="22" stroke="#6B4F3A" stroke-width="2.2"/></g>')

def motorboat(c, rot):
    a(at(c, rot=rot))
    a('<path d="M-22,0 C-50,-4 -80,-14 -110,-22 M-22,0 C-50,4 -80,14 -110,22" stroke="#fff" stroke-width="3" fill="none" opacity="0.7"/>')
    a('<path d="M-22,0 C-55,0 -80,0 -105,0" stroke="#fff" stroke-width="6" opacity="0.35"/>')
    a('<path d="M-22,-9 h30 q16,0 22,9 q-6,9 -22,9 h-30 z" fill="#FBF7EE"/>')
    a(f'<rect x="-14" y="-6" width="16" height="12" rx="3" fill="{random.choice(["#3A86FF", "#E63946", "#264653"])}"/>')
    a('<rect x="2" y="-5" width="7" height="10" rx="2" fill="#BFE8F7"/></g>')

def ship(c, rot):
    a(at(c, rot=rot, sc=1.15))
    a('<path d="M-60,0 C-90,0 -120,-10 -150,-14 M-60,0 C-90,0 -120,10 -150,14" stroke="#fff" stroke-width="3" fill="none" opacity="0.5"/>')
    a('<path d="M-56,-15 h92 l22,15 l-22,15 h-92 z" fill="#000" opacity="0.2" transform="translate(5,6)"/>')
    a('<path d="M-56,-15 h92 l22,15 l-22,15 h-92 z" fill="#B23A48"/><path d="M-52,-11 h86 l16,11 l-16,11 h-86 z" fill="#2B2D42"/>')
    cols = ["#E76F51", "#2A9D8F", "#E9C46A", "#3A86FF", "#F4A261", "#8338EC", "#FBF7EE"]
    for i in range(6):
        for j in (-1, 1):
            a(f'<rect x="{-48 + i*13}" y="{-10 if j < 0 else 0.5}" width="12" height="9.5" rx="1" fill="{random.choice(cols)}"/>')
    a('<rect x="30" y="-9" width="12" height="18" rx="2" fill="#FBF7EE"/><rect x="33" y="-6" width="6" height="12" fill="#BFE8F7"/></g>')

def whale(c, rot):
    a(at(c, rot=rot))
    a('<ellipse cx="0" cy="0" rx="40" ry="17" fill="#000" opacity="0.15" transform="translate(4,5)"/>')
    a('<path d="M-38,0 C-38,-16 10,-20 34,-6 C40,-2 40,2 34,6 C10,20 -38,16 -38,0 Z" fill="#41658A"/>')
    a('<path d="M-38,0 L-56,-12 Q-50,0 -56,12 Z" fill="#41658A"/><path d="M-20,-4 C0,-10 20,-8 32,-3" stroke="#6C8EAD" stroke-width="5" fill="none" stroke-linecap="round"/>')
    a('<circle cx="24" cy="-6" r="2.3" fill="#fff"/><path d="M14,-12 q-4,-14 -12,-18 M14,-12 q2,-14 10,-20 M14,-12 q-1,-16 0,-22" stroke="#E0F4FF" stroke-width="2.5" stroke-linecap="round" fill="none"/></g>')

def dolphins(c, rot):
    a(at(c, rot=rot))
    for i, (dx, dy) in enumerate([(0, 0), (-18, 14), (-30, -10)]):
        a(f'<g transform="translate({dx},{dy})"><path d="M-14,0 C-8,-8 8,-8 16,-1 L22,0 L16,2 C8,7 -8,6 -14,0 Z" fill="#7B9EB8"/>'
          f'<path d="M-2,-5 L2,-12 L5,-5 Z" fill="#7B9EB8"/><path d="M-14,0 L-21,-5 L-19,0 L-21,5 Z" fill="#7B9EB8"/>'
          f'<ellipse cx="-20" cy="0" rx="9" ry="4" fill="none" stroke="#fff" stroke-width="1.5" opacity="0.6"/></g>')
    a('</g>')

def fish_school(c):
    x, y = center(*c)
    rot = random.uniform(0, 360)
    a(f'<g transform="translate({x:.1f},{y:.1f}) rotate({rot:.0f}) scale({K:.3f})">')
    col = random.choice(["#FFB703", "#FB8500", "#F28482", "#90E0EF"])
    for _ in range(9):
        fx, fy = random.uniform(-28, 28), random.uniform(-16, 16)
        a(f'<path d="M{fx-5:.1f},{fy:.1f} q5,-4 10,0 q-5,4 -10,0 z M{fx-5:.1f},{fy:.1f} l-4,-3 v6 z" fill="{col}" opacity="0.85"/>')
    a('</g>')

def buoy(c):
    x, y = center(*c)
    ox, oy = random.uniform(-20, 20)*K, random.uniform(-20, 20)*K
    a(f'<g transform="translate({x+ox:.1f},{y+oy:.1f}) scale({K:.3f})"><circle r="11" fill="none" stroke="#fff" stroke-width="1.5" opacity="0.6"/>'
      f'<circle cx="2" cy="3" r="6" fill="#000" opacity="0.2"/><circle r="6" fill="#E63946"/><path d="M-6,0 h12" stroke="#fff" stroke-width="3"/></g>')

def rocks(c):
    x, y = center(*c)
    for _ in range(random.randint(2, 4)):
        ox, oy = random.uniform(-25, 25)*K, random.uniform(-25, 25)*K
        r = random.uniform(4, 8)*K
        a(f'<ellipse cx="{x+ox:.1f}" cy="{y+oy:.1f}" rx="{r*1.6:.1f}" ry="{r*1.2:.1f}" fill="#fff" opacity="0.5"/>')
        a(f'<polygon points="{hx(x+ox, y+oy, r, random.uniform(0, 60))}" fill="#7D8597"/><polygon points="{hx(x+ox-r*0.2, y+oy-r*0.2, r*0.5, 10)}" fill="#A3AAB7"/>')

free = [c for c in water_cells]
random.shuffle(free)
used = set()
def take(cond):
    for c in free:
        if c not in used and cond(c) and all((c[0]+dq, c[1]+dr) not in used for dq, dr in NB):
            used.add(c)
            return c
    return None

start = min((c for c in water_cells if c[0] == 0), key=lambda c: c[1])
STARTS = [((0, -R), "#E63946"), ((0, R), "#FFB703"), ((-R, 0), "#3A86FF"), ((R, 0), "#B44CFF")]
for sc_, _ in STARTS:
    used.add(sc_)
    for dq, dr in NB:
        used.add((sc_[0]+dq, sc_[1]+dr))
used.add(start)
for _ in range(2):
    c = take(lambda c: depth.get(c, 0) >= 4 and ring(*c) <= R - 2); c and ship(c, random.uniform(0, 360))
for _ in range(1):
    c = take(lambda c: depth.get(c, 0) >= 4 and ring(*c) <= R - 2); c and whale(c, random.uniform(0, 360))
for _ in range(2):
    c = take(lambda c: depth.get(c, 0) >= 3 and ring(*c) <= R - 1); c and dolphins(c, random.uniform(0, 360))
for _ in range(7):
    c = take(lambda c: 2 <= depth.get(c, 0) <= 6 and ring(*c) <= R - 1); c and sailboat(c, random.uniform(0, 360))
for _ in range(4):
    c = take(lambda c: 1 <= depth.get(c, 0) <= 4); c and motorboat(c, random.uniform(0, 360))
for _ in range(7):
    c = take(lambda c: 1 <= depth.get(c, 0) <= 3); c and fish_school(c)
for _ in range(8):
    c = take(lambda c: depth.get(c, 0) >= 2); c and buoy(c)
for _ in range(4):
    c = take(lambda c: depth.get(c, 0) in (1, 2)); c and rocks(c)

# ferry routes from the city to the islands (dashed)
islands = [c for c in cells if zone[c] == "island"]
def nearest_land(c):
    return min((l for l in cells if zone[l] == "land"), key=lambda l: (l[0]-c[0])**2 + (l[1]-c[1])**2 + (l[0]-c[0])*(l[1]-c[1]))
for isl in islands:
    l = nearest_land(isl)
    (x0, y0), (x1, y1) = center(*l), center(*isl)
    mx, my = (x0 + x1) / 2 + (y1 - y0) * 0.15, (y0 + y1) / 2 - (x1 - x0) * 0.15
    a(f'<path d="M{x0:.1f},{y0:.1f} Q{mx:.1f},{my:.1f} {x1:.1f},{y1:.1f}" fill="none" stroke="#FBF7EE" stroke-width="{2.2*K:.1f}" stroke-dasharray="{7*K:.1f} {6*K:.1f}" opacity="0.85"/>')

# ---------------- CITY ----------------
land = [c for c in cells if zone[c] == "land"]
park = {c for c in land if ring(*c) <= 1}
for c in cells:
    if zone[c] in ("land", "dark"):
        a(f'<polygon points="{hx(*center(*c), S + 0.8)}" fill="#2B1F45"/>')

city = [c for c in land if c not in park]
random.shuffle(city)

def t_drivein():
    hexagon(0, 0, 46, "#2B1F45")
    a('<path d="M-30,-30 L30,-30 L44,30 L-44,30 Z" fill="#FFFFFF" opacity="0.07"/>')       # projector light
    a('<rect x="-30" y="-40" width="60" height="9" rx="1.5" fill="#FF2E97" opacity="0.45"/>')
    a('<rect x="-28" y="-39" width="56" height="7" fill="#F3F6FF"/>')
    a('<rect x="-28" y="-39" width="56" height="7" fill="none" stroke="#00F0FF" stroke-width="1.2"/>')
    cols = ["#FF2E97", "#FFFFFF", "#00F0FF", "#FFE600", "#FF7A00", "#B44CFF"]
    for row, (yy, n) in enumerate([(-18, 5), (-4, 6), (10, 6), (24, 5)]):
        for i in range(n):
            xx = (i - (n-1)/2) * 12
            a(f'<rect x="{xx-3.5:.1f}" y="{yy-5.5}" width="7" height="11" rx="2" fill="{random.choice(cols)}"/>'
              f'<rect x="{xx-2.5:.1f}" y="{yy-4}" width="5" height="3" rx="0.8" fill="#BFE8F7"/>')
    hexagon(0, 38, 5, "#FFE600")                                                              # projection booth

def t_hotel():
    flat_roof(0, 0, 44, "#FF8FB8", h=14)
    flat_roof(0, 0, 36, "#FFFFFF", h=4)
    hexagon(0, 0, 21, "#F2B8CF")
    hexagon(0, 0, 17, "#33D6E6")
    hexagon(0, 0, 12, "#7FF0F0")
    a('<path d="M-9,-2 q3,-2 6,0 t6,0 M-3,5 q3,-2 6,0 t6,0" stroke="#fff" stroke-width="1" fill="none"/>')
    for k in range(6):
        lx, ly = vtx(0, 0, 28, k, 30)
        ang = 60*k + 30 + 90
        a(f'<rect x="{lx-4.5:.1f}" y="{ly-2:.1f}" width="9" height="4" rx="1" fill="{["#FFE600","#FFFFFF","#00F0FF"][k%3]}" transform="rotate({ang} {lx:.1f} {ly:.1f})"/>')
    for k in (0, 3):
        ux, uy = vtx(0, 0, 30, k)
        for j in range(6):
            poly([(ux, uy), vtx(ux, uy, 6, j), vtx(ux, uy, 6, j+1)], "#FF2E97" if j % 2 else "#FFFFFF")

def t_casino():
    for ang, col in [(-60, "#00F0FF"), (-120, "#FF2E97"), (200, "#FFE600")]:
        a(f'<path d="M0,0 L{90*math.cos(math.radians(ang-6)):.0f},{90*math.sin(math.radians(ang-6)):.0f} '
          f'L{90*math.cos(math.radians(ang+6)):.0f},{90*math.sin(math.radians(ang+6)):.0f} Z" fill="{col}" opacity="0.22"/>')
    flat_roof(0, 0, 42, "#3A2E7A", h=10)
    hexagon(0, 0, 34, "#1E1446")
    for k in range(36):
        px, py = vtx(0, 0, 40, 0)
        t = k / 36 * 6
        kk = int(t); f = t - kk
        p0, p1 = vtx(0, 0, 39, kk), vtx(0, 0, 39, kk+1)
        a(f'<circle cx="{p0[0]+(p1[0]-p0[0])*f:.1f}" cy="{p0[1]+(p1[1]-p0[1])*f:.1f}" r="1.5" fill="#FFE600"/>')
    a('<polygon points="' + hx(0, 0, 22) + '" fill="none" stroke="#FF2E97" stroke-width="4" opacity="0.4"/>')
    a('<polygon points="' + hx(0, 0, 22) + '" fill="none" stroke="#FF2E97" stroke-width="1.5"/>')
    a('<path d="M0,-13 L4,-4 L13,-4 L6,2 L9,11 L0,5 L-9,11 L-6,2 L-13,-4 L-4,-4 Z" fill="#FFE600"/>')

def t_amusement():
    hexagon(0, 0, 47, "#A5EFC8")
    # roller coaster loop
    a('<path d="M-38,22 C-40,-10 -20,-40 0,-30 C18,-22 -8,-6 10,4 C30,16 42,-18 30,-34" fill="none" stroke="#2B0F4C" stroke-width="4" opacity="0.3" transform="translate(2,3)"/>')
    a('<path d="M-38,22 C-40,-10 -20,-40 0,-30 C18,-22 -8,-6 10,4 C30,16 42,-18 30,-34" fill="none" stroke="#FF2E97" stroke-width="3"/>')
    a('<path d="M-38,22 C-40,-10 -20,-40 0,-30 C18,-22 -8,-6 10,4 C30,16 42,-18 30,-34" fill="none" stroke="#fff" stroke-width="0.8" stroke-dasharray="2 3"/>')
    for (cx_, cy_) in [(-34, 4), (-22, -30), (14, -16)]:
        a(f'<rect x="{cx_-3}" y="{cy_-2}" width="6" height="4" rx="1" fill="#FFE600"/>')
    # ferris wheel
    wx, wy = 18, 18
    a(f'<circle cx="{wx+3}" cy="{wy+4}" r="20" fill="#000" opacity="0.15"/>')
    for k in range(12):
        t = math.radians(k*30)
        a(f'<line x1="{wx}" y1="{wy}" x2="{wx+18*math.cos(t):.1f}" y2="{wy+18*math.sin(t):.1f}" stroke="#FBEAF0" stroke-width="1"/>')
    a(f'<circle cx="{wx}" cy="{wy}" r="18" fill="none" stroke="#00F0FF" stroke-width="2.2"/>')
    for k in range(12):
        t = math.radians(k*30)
        a(f'<circle cx="{wx+19*math.cos(t):.1f}" cy="{wy+19*math.sin(t):.1f}" r="2.8" fill="{["#FF2E97","#FFE600","#B44CFF","#FF7A00"][k%4]}"/>')
    a(f'<circle cx="{wx}" cy="{wy}" r="3.5" fill="#FF2E97"/>')
    # carousel
    for j in range(6):
        poly([(-20, 26), vtx(-20, 26, 12, j), vtx(-20, 26, 12, j+1)], "#B44CFF" if j % 2 else "#FFFFFF")
    hexagon(-20, 26, 3, "#FFE600")

def t_diner():
    hexagon(0, 0, 47, "#3B2E55")
    for i in range(-3, 4):
        a(f'<line x1="{i*12}" y1="14" x2="{i*12}" y2="32" stroke="#FBEAF0" stroke-width="1" opacity="0.6"/>')
    a('<rect x="-34" y="-24" width="68" height="26" rx="13" fill="#000" opacity="0.2" transform="translate(4,5)"/>')
    a('<rect x="-34" y="-24" width="68" height="26" rx="13" fill="#DDE6EE"/>')
    a('<rect x="-34" y="-14" width="68" height="6" fill="#FF2E97"/>')
    a('<rect x="-26" y="-36" width="52" height="11" rx="2" fill="#2B0F4C"/>')
    a('<text x="0" y="-30" font-family="Arial Black, Arial" font-weight="900" font-size="8.5" fill="#00F0FF" text-anchor="middle" dominant-baseline="central" letter-spacing="1.5">DINER</text>')
    for i, col in enumerate(["#FF2E97", "#00F0FF", "#FFFFFF", "#FFE600"]):
        xx = -27 + i*18
        a(f'<path d="M{xx-5},16 h10 a2,2 0 0 1 2,2 v12 a2,2 0 0 1 -2,2 h-10 a2,2 0 0 1 -2,-2 v-12 a2,2 0 0 1 2,-2 z" fill="{col}"/>'
          f'<rect x="{xx-4}" y="19" width="8" height="5" rx="1" fill="#2B1F45" opacity="0.7"/>')     # convertibles, top down
    palm(40, -6, 7); palm(-40, 20, 6)

def t_radio():
    hexagon(0, 0, 47, "#A5EFC8")
    for k in range(6):
        px, py = vtx(0, 0, 40, k, 30)
        a(f'<line x1="0" y1="0" x2="{px:.1f}" y2="{py:.1f}" stroke="#2B0F4C" stroke-width="0.7" opacity="0.6"/>')
        a(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.6" fill="#7D8597"/>')
    a('<line x1="0" y1="0" x2="34" y2="20" stroke="#000" stroke-width="5" opacity="0.15"/>')      # long shadow
    for r in (14, 9, 4):
        a(f'<polygon points="{hx(0, 0, r)}" fill="none" stroke="#FF2E97" stroke-width="1.4"/>')
    for k in range(6):
        px, py = vtx(0, 0, 14, k)
        a(f'<line x1="0" y1="0" x2="{px:.1f}" y2="{py:.1f}" stroke="#FFFFFF" stroke-width="1"/>')
    a('<circle cx="0" cy="0" r="7" fill="#FF2E97" opacity="0.35"/><circle cx="0" cy="0" r="2.6" fill="#FF2E97"/>')
    flat_roof(-26, 22, 10, "#DDE6EE", h=3)

def t_museum():
    t_dome()
    for (sx_, sy_) in [(-38, 26), (38, 26), (0, 44)]:
        a(f'<rect x="{sx_-4}" y="{sy_-4}" width="8" height="8" rx="1" fill="#E9C3D3"/>'
          f'<circle cx="{sx_}" cy="{sy_}" r="2.6" fill="#FFFFFF"/>')

def t_lookout():
    hexagon(0, 0, 47, "#A5EFC8")
    hexagon(22, 26, 16, "#000", 'opacity="0.18"')       # tall shadow
    a('<line x1="0" y1="0" x2="22" y2="26" stroke="#000" stroke-width="10" opacity="0.15"/>')
    pyramid(0, 0, 16, "#C3A6FF", h=3, cap=False)
    hexagon(0, 0, 11, "#5EDFFF")
    hexagon(0, 0, 6, "#FFFFFF")
    for k in range(6):
        px, py = vtx(0, 0, 13.5, k, 30)
        a(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="1.2" fill="{["#FF2E97","#2B0F4C","#FFE600"][k%3]}"/>')
    palm(-32, -16, 7); palm(30, -22, 6)

forced = {city[0]: t_stadium, city[1]: t_dome, city[2]: t_market, city[3]: t_plaza, city[4]: t_dome, city[5]: t_market}
forced.update({city[6]: t_drivein, city[7]: t_hotel, city[8]: t_casino, city[9]: t_amusement,
               city[10]: t_diner, city[11]: t_radio, city[12]: t_museum, city[13]: t_lookout, city[14]: t_hotel})

def canal(c):
    x, y = center(*c)
    a(f'<g transform="translate({x:.2f},{y:.2f}) scale({K:.4f})">')
    hexagon(0, 0, 63, "#9C8F7A")                   # stone embankment
    hexagon(0, 0, 55, "#1F5FA0")
    hexagon(0, 0, 44, "#2A74B8")
    a('<path d="M-30,-8 q6,-5 12,0 t12,0 M4,14 q6,-5 12,0 t12,0" stroke="#9FD3F2" stroke-width="2" fill="none" stroke-linecap="round"/>')
    a('</g>')
for c in cells:
    if zone[c] == "dark":
        canal(c)
# water between neighbouring canal tiles + canal mouth into the sea
dark = [c for c in cells if zone[c] == "dark"]
for c in dark:
    for dq, dr in NB:
        n = (c[0]+dq, c[1]+dr)
        if zone.get(n) in ("dark", "water") or n in park:
            (x0, y0), (x1, y1) = center(*c), center(*n)
            if zone.get(n) == "dark" and n < c:
                continue
            ex, ey = (x0+x1)/2, (y0+y1)/2
            if n in park or zone.get(n) == "water":
                x1, y1 = ex, ey
            a(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#9C8F7A" stroke-width="{0.95*S:.1f}"/>')
            a(f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#1F5FA0" stroke-width="{0.8*S:.1f}"/>')
for c in dark:
    x, y = center(*c)
    a(f'<polygon points="{hx(x, y, 44*K)}" fill="#2A74B8"/>')
# bridges across the canal (roads continue over the water)
for i, c in enumerate(dark):
    x, y = center(*c)
    ang = 0
    if i % 2: continue
    a(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang}) scale({K:.3f})">'
      f'<rect x="-60" y="-9" width="120" height="18" fill="#000" opacity="0.2" transform="translate(3,5)"/>'
      f'<rect x="-60" y="-9" width="120" height="18" fill="#6B7280"/><rect x="-60" y="-11" width="120" height="3" fill="#D6CCC2"/>'
      f'<rect x="-60" y="8" width="120" height="3" fill="#D6CCC2"/><line x1="-60" y1="0" x2="60" y2="0" stroke="#F4EEE2" stroke-width="1.4" stroke-dasharray="5 5"/></g>')
    if i == 1:
        a(at(c, 0, 26, 90, 0.6)); a('<path d="M-22,-9 h30 q16,0 22,9 q-6,9 -22,9 h-30 z" fill="#FBF7EE"/><rect x="-14" y="-6" width="16" height="12" rx="3" fill="#E63946"/></g>')

coastal = {c for c in land if any(zone.get((c[0]+dq, c[1]+dr)) == "water" for dq, dr in NB)}
for c in coastal:   # sandy beach fringe along the waterfront
    for dq, dr in NB:
        n = (c[0]+dq, c[1]+dr)
        if zone.get(n) == "water":
            (x0, y0), (x1, y1) = center(*c), center(*n)
            mx, my = x0 + (x1-x0)*0.30, y0 + (y1-y0)*0.30
            a(f'<polygon points="{hx(mx, my, S*0.45)}" fill="#FFE3B0"/>')
            p0, p1 = edge_pts(*c, n[0]-c[0], n[1]-c[1], S*0.98)
            for t in (0.2, 0.5, 0.8):
                if random.random() < 0.5:
                    px_, py_ = p0[0]+(p1[0]-p0[0])*t + (x0-x1)*0.12, p0[1]+(p1[1]-p0[1])*t + (y0-y1)*0.12
                    palm(px_, py_, random.uniform(5, 7)*K)
beach_tiles = {c for c in coastal if c not in forced and c not in park and random.random() < 0.35}
glow = []
for c in city:
    x, y = center(*c)
    a(f'<g transform="translate({x:.2f},{y:.2f}) scale({K:.4f})">')
    if c in beach_tiles:
        T.t_beach(True)
    else:
        hexagon(0, 0, RC + 3, "#E9C3D3")
        hexagon(0, 0, RC, "#FBEAF0")
        (forced.get(c) or pick())()
    a('</g>')
    if c not in beach_tiles and random.random() < 0.45:
        glow.append((x, y, random.choice(NEON)))
a(f'<g filter="url(#blurS)" opacity="0.9">' + "".join(f'<polygon points="{hx(x, y, (RC+1)*K)}" fill="none" stroke="{col}" stroke-width="{5*K:.1f}"/>' for x, y, col in glow) + '</g>')
for x, y, col in glow:
    a(f'<polygon points="{hx(x, y, (RC+1)*K)}" fill="none" stroke="{col}" stroke-width="{1.6*K:.1f}"/>')
    a(f'<polygon points="{hx(x, y, (RC+1)*K)}" fill="none" stroke="#fff" stroke-width="{0.6*K:.1f}" opacity="0.8"/>')

# piers on the waterfront
for c in land:
    if c in park:
        continue
    for dq, dr in NB:
        n = (c[0]+dq, c[1]+dr)
        if zone.get(n) == "water" and random.random() < 0.18:
            (x0, y0), (x1, y1) = center(*c), center(*n)
            ang = math.degrees(math.atan2(y1-y0, x1-x0))
            ex, ey = (x0+x1)/2, (y0+y1)/2
            a(f'<g transform="translate({ex:.1f},{ey:.1f}) rotate({ang:.1f}) scale({K:.3f})">'
              f'<rect x="0" y="-5" width="34" height="10" fill="#000" opacity="0.2" transform="translate(3,4)"/>'
              f'<rect x="0" y="-5" width="34" height="10" fill="#B07A4F"/>'
              + "".join(f'<line x1="{i}" y1="-5" x2="{i}" y2="5" stroke="#8C5E3C" stroke-width="1"/>' for i in range(4, 34, 5))
              + (f'<path d="M18,8 h14 q6,0 8,4 q-2,4 -8,4 h-14 z" fill="#FBF7EE"/>' if random.random() < 0.6 else "")
              + '</g>')

# street lines + cars
cars = ["#FF2E97", "#FFFFFF", "#00F0FF", "#FFE600", "#FF7A00", "#B44CFF", "#111111"]
for c in city:
    for dq, dr in NB:
        n = (c[0]+dq, c[1]+dr)
        if n not in city or c > n:
            continue
        p0, p1 = edge_pts(*c, dq, dr)
        a(f'<line x1="{p0[0]:.1f}" y1="{p0[1]:.1f}" x2="{p1[0]:.1f}" y2="{p1[1]:.1f}" stroke="{random.choice(NEON[:2])}" stroke-width="{1.6*K:.2f}" stroke-dasharray="{5*K:.1f} {5*K:.1f}" opacity="0.95"/>')
        if random.random() < 0.3:
            t = random.uniform(0.25, 0.75)
            mx, my = p0[0]+(p1[0]-p0[0])*t, p0[1]+(p1[1]-p0[1])*t
            ang = math.degrees(math.atan2(p1[1]-p0[1], p1[0]-p0[0]))
            side = random.choice([-1, 1]) * 3.2 * K
            a(f'<g transform="translate({mx:.1f},{my:.1f}) rotate({ang:.1f}) translate(0,{side:.1f})">'
              f'<rect x="{-5*K:.1f}" y="{-2.5*K:.1f}" width="{10*K:.1f}" height="{5*K:.1f}" rx="{1.5*K:.1f}" fill="{random.choice(cars)}"/>'
              f'<rect x="{-1*K:.1f}" y="{-2*K:.1f}" width="{3.5*K:.1f}" height="{4*K:.1f}" rx="{0.8*K:.1f}" fill="#BFE8F7" opacity="0.8"/></g>')

# central park (whatever park cells are land) with the lake feeding the canal
for c in park:
    a(f'<polygon points="{hx(*center(*c), S - 1)}" fill="#8CC474"/>')
a(f'<g transform="translate({CX},{CY}) scale({K:.4f})">')
for k in range(6):
    x1, y1 = vtx(0, 0, 110, k, 30)
    nb = (NB[(1 - k) % 6]) if False else None
    a(f'<line x1="0" y1="0" x2="{x1:.1f}" y2="{y1:.1f}" stroke="#E8DFC9" stroke-width="9" stroke-linecap="round"/>')
hexagon(0, 0, 44, "#F2D49B"); hexagon(0, 0, 39, "#7FD0EE"); hexagon(0, 0, 30, "#9ADBF2")
for k in range(6):
    px, py = vtx(0, 0, 22, k, 30)
    a(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="4" ry="3" fill="#6DBA6F"/>')
pyramid(0, 0, 12, "#FBF7EE", h=4)
a('</g>')
for c in park:
    if c == (0, 0):
        continue
    x, y = center(*c)
    for _ in range(5):
        t = random.uniform(0, 2*math.pi); rr = random.uniform(0.2, 0.6)*S
        tree(x + rr*math.cos(t), y + rr*math.sin(t), random.uniform(6, 10)*K, random.choice(["#4F9D5D", "#3E8A55", "#6DAA5A"]))

# tennis court in the centre (park hex just above the lake)
def tennis_court(c):
    rr = random.Random(77)
    x, y = center(*c)
    a(f'<g transform="translate({x:.2f},{y:.2f}) scale({K:.4f})">')
    hexagon(0, 0, 63, "#6EE0A6")
    # surround + fence shadow
    a('<rect x="-50" y="-29" width="100" height="58" rx="4" fill="#000" opacity="0.18" transform="translate(4,5)"/>')
    a('<rect x="-50" y="-29" width="100" height="58" rx="4" fill="#FF8FB8"/>')
    # playing surface (doubles court 23.77 x 10.97 m)
    a('<rect x="-37" y="-17" width="74" height="34" fill="#18BFD6"/>')
    lines = ('M-37,-17 H37 V17 H-37 Z '            # doubles boundary
             'M-37,-12.8 H37 M-37,12.8 H37 '       # singles sidelines
             'M-20,-12.8 V12.8 M20,-12.8 V12.8 '   # service lines
             'M-20,0 H20 '                         # centre service line
             'M-37,0 h2 M37,0 h-2')                # centre marks
    a(f'<path d="{lines}" fill="none" stroke="#fff" stroke-width="1.1"/>')
    # net with posts
    a('<line x1="0" y1="-20" x2="0" y2="20" stroke="#000" stroke-opacity="0.25" stroke-width="2" transform="translate(1.5,1.5)"/>')
    a('<line x1="0" y1="-20" x2="0" y2="20" stroke="#FBF7EE" stroke-width="1.6" stroke-dasharray="1.2 0.8"/>')
    a('<circle cx="0" cy="-20" r="1.6" fill="#2B0F4C"/><circle cx="0" cy="20" r="1.6" fill="#2B0F4C"/>')
    # neon fence
    a('<rect x="-50" y="-29" width="100" height="58" rx="4" fill="none" stroke="#FF2E97" stroke-width="4" opacity="0.35"/>')
    a('<rect x="-50" y="-29" width="100" height="58" rx="4" fill="none" stroke="#00F0FF" stroke-width="1.2"/>')
    # floodlights in the corners
    for fx, fy in [(-50, -29), (50, -29), (-50, 29), (50, 29)]:
        a(f'<circle cx="{fx}" cy="{fy}" r="6" fill="#FFE600" opacity="0.35"/><circle cx="{fx}" cy="{fy}" r="2.4" fill="#FFF7B0"/>')
    # two players, seen from above
    for px, py, shirt in [(-27, 6, "#FFFFFF"), (26, -7, "#FFE600")]:
        a(f'<ellipse cx="{px+2}" cy="{py+2}" rx="3.4" ry="2.4" fill="#000" opacity="0.25"/>')
        a(f'<ellipse cx="{px}" cy="{py}" rx="3.4" ry="2.6" fill="{shirt}"/>')
        a(f'<circle cx="{px}" cy="{py}" r="1.6" fill="#8B5A3C"/>')
        side = 1 if px < 0 else -1
        a(f'<line x1="{px}" y1="{py}" x2="{px + 4*side}" y2="{py - 3}" stroke="#2B0F4C" stroke-width="0.9"/>')
        a(f'<ellipse cx="{px + 5.5*side}" cy="{py - 4}" rx="2" ry="1.4" fill="none" stroke="#2B0F4C" stroke-width="0.8"/>')
    # ball in flight with motion trail
    a('<path d="M-18,3 Q-4,-6 8,-4" fill="none" stroke="#F9F871" stroke-width="0.8" stroke-dasharray="1.5 1.5" opacity="0.9"/>')
    a('<circle cx="9" cy="-4" r="1.5" fill="#F9F871" stroke="#9AA400" stroke-width="0.4"/>')
    # benches and a palm on each side
    for bx in (-58, 50):
        a(f'<rect x="{bx}" y="-5" width="8" height="10" rx="1" fill="#C9874A"/>')
    a('</g>')
    for dx in (-0.62, 0.62):
        palm(x + dx*S, y - 0.62*S, 6.5*K)
        palm(x + dx*S, y + 0.62*S, 6.5*K)
tennis_court((0, -1))


# ======== extras on the water ========
def marina(c):
    land_dir = next(((dq, dr) for dq, dr in NB if zone.get((c[0]+dq, c[1]+dr)) == "land"), (0, 1))
    x, y = center(*c); lx, ly = center(c[0]+land_dir[0], c[1]+land_dir[1])
    ang = math.degrees(math.atan2(ly - y, lx - x))
    a(f'<g transform="translate({x:.1f},{y:.1f}) rotate({ang:.0f}) scale({K:.3f})">')
    a('<rect x="-40" y="-3.5" width="96" height="7" fill="#B07A4F"/>')
    for xx in (-30, -10, 10):
        a(f'<rect x="{xx-2}" y="-26" width="4" height="52" fill="#B07A4F"/>')
    for xx, yy, col in [(-38, -16, "#FFFFFF"), (-22, 16, "#FFFFFF"), (-2, -16, "#F3F6FF"), (-18, -16, "#FFFFFF"), (2, 16, "#FFFFFF")]:
        a(f'<g transform="translate({xx},{yy})"><path d="M-6,-7 q6,-6 12,0 v12 q-6,4 -12,0 z" fill="#000" opacity="0.18" transform="translate(2,2)"/>'
          f'<path d="M-6,-7 q6,-6 12,0 v12 q-6,4 -12,0 z" fill="{col}"/><rect x="-3.5" y="-3" width="7" height="6" rx="1.5" fill="{random.choice(["#00F0FF","#FF2E97","#2B0F4C"])}"/></g>')
    a('</g>')

def cruise_ship(c, rot):
    a(at(c, rot=rot, sc=1.35))
    a('<path d="M-62,0 C-90,-2 -120,-12 -150,-18 M-62,0 C-90,2 -120,12 -150,18" stroke="#fff" stroke-width="3" fill="none" opacity="0.6"/>')
    a('<path d="M-60,-16 h92 q30,0 40,16 q-10,16 -40,16 h-92 z" fill="#000" opacity="0.2" transform="translate(5,6)"/>')
    a('<path d="M-60,-16 h92 q30,0 40,16 q-10,16 -40,16 h-92 z" fill="#FFFFFF"/>')
    a('<path d="M-56,-12 h86 q22,0 30,12 q-8,12 -30,12 h-86 z" fill="#E8F4FA"/>')
    for i in range(7):
        a(f'<rect x="{-52 + i*12}" y="-13.5" width="8" height="2.5" fill="#33D6E6"/><rect x="{-52 + i*12}" y="11" width="8" height="2.5" fill="#33D6E6"/>')
    a('<rect x="-30" y="-6" width="18" height="12" rx="3" fill="#33D6E6" stroke="#fff" stroke-width="1"/>')
    a('<rect x="-6" y="-5" width="8" height="10" rx="1.5" fill="#FF2E97"/><rect x="6" y="-5" width="8" height="10" rx="1.5" fill="#FF2E97"/>')
    a('<rect x="24" y="-8" width="14" height="16" rx="3" fill="#2B0F4C"/><rect x="27" y="-5" width="8" height="10" rx="1" fill="#00F0FF"/></g>')

def floating_bar(c):
    a(at(c))
    hexagon(0, 0, 26, "#00F0FF", 'opacity="0.25"')
    hexagon(0, 0, 20, "#C9874A")
    hexagon(0, 0, 16, "#E0A86A")
    for k in range(6):
        px, py = vtx(0, 0, 13, k, 30)
        a(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2" fill="{["#FF2E97","#FFE600","#00F0FF"][k%3]}"/>')
    for j in range(6):
        poly([(0, 0), vtx(0, 0, 9, j), vtx(0, 0, 9, j+1)], "#FF2E97" if j % 2 else "#FFFFFF")
    a('<polygon points="' + hx(0, 0, 21) + '" fill="none" stroke="#FF2E97" stroke-width="1.2"/></g>')

def seaplane(c, rot):
    a(at(c, rot=rot))
    a('<g opacity="0.18" transform="translate(6,8)"><rect x="-22" y="-3" width="44" height="6" rx="3"/><rect x="-4" y="-30" width="10" height="60" rx="3"/></g>')
    a('<rect x="-10" y="-14" width="22" height="4" rx="2" fill="#FFFFFF"/><rect x="-10" y="10" width="22" height="4" rx="2" fill="#FFFFFF"/>')   # floats
    a('<rect x="-24" y="-3.5" width="48" height="7" rx="3.5" fill="#FFE600"/>')
    a('<rect x="-4" y="-30" width="10" height="60" rx="3" fill="#FFE600"/><rect x="-4" y="-30" width="10" height="5" fill="#FF2E97"/><rect x="-4" y="25" width="10" height="5" fill="#FF2E97"/>')
    a('<rect x="-24" y="-10" width="6" height="20" rx="2" fill="#FFE600"/>')
    a('<rect x="10" y="-2.5" width="8" height="5" rx="2" fill="#00B4D8"/>')
    a('<line x1="25" y1="-9" x2="25" y2="9" stroke="#2B0F4C" stroke-width="1.6"/></g>')

def shipwreck(c):
    a(at(c, rot=random.uniform(0, 360)))
    a('<g opacity="0.42"><path d="M-34,0 q0,-14 16,-14 h34 l18,14 l-18,14 h-34 q-16,0 -16,-14 z" fill="#5A3A22"/>'
      '<path d="M-26,-9 h40 M-26,9 h40 M-26,0 h46" stroke="#3B2414" stroke-width="2"/>'
      '<line x1="-6" y1="-14" x2="20" y2="-30" stroke="#3B2414" stroke-width="3"/></g>')
    for _ in range(5):
        fx, fy = random.uniform(-20, 20), random.uniform(-18, 18)
        a(f'<path d="M{fx-4:.1f},{fy:.1f} q4,-3 8,0 q-4,3 -8,0 z M{fx-4:.1f},{fy:.1f} l-3,-2 v4 z" fill="#FFE600" opacity="0.85"/>')
    a('</g>')

def water_skier(c, rot):
    a(at(c, rot=rot))
    a('<path d="M20,0 C-10,-2 -40,-12 -70,-20 M20,0 C-10,2 -40,12 -70,20" stroke="#fff" stroke-width="2.5" fill="none" opacity="0.7"/>')
    a('<path d="M20,-7 h22 q12,0 16,7 q-4,7 -16,7 h-22 z" fill="#FF2E97"/><rect x="26" y="-4" width="10" height="8" rx="2" fill="#FFFFFF"/>')
    a('<line x1="20" y1="0" x2="-22" y2="0" stroke="#FFFFFF" stroke-width="0.8"/>')
    a('<path d="M-24,0 C-40,-3 -54,-8 -66,-12 M-24,0 C-40,3 -54,8 -66,12" stroke="#fff" stroke-width="1.6" fill="none" opacity="0.8"/>')
    a('<rect x="-30" y="-6" width="10" height="2.5" rx="1" fill="#FFE600"/><rect x="-30" y="3.5" width="10" height="2.5" rx="1" fill="#FFE600"/>')
    a('<circle cx="-24" cy="0" r="3.2" fill="#00F0FF"/><circle cx="-24" cy="0" r="1.6" fill="#8B5A3C"/></g>')

def firework(x, y, r, col):
    for k in range(16):
        t = math.radians(k * 22.5)
        a(f'<line x1="{x + r*0.25*math.cos(t):.1f}" y1="{y + r*0.25*math.sin(t):.1f}" x2="{x + r*math.cos(t):.1f}" y2="{y + r*math.sin(t):.1f}" '
          f'stroke="{col}" stroke-width="{1.4*K:.2f}" stroke-linecap="round" opacity="0.9"/>')
        a(f'<circle cx="{x + r*1.08*math.cos(t):.1f}" cy="{y + r*1.08*math.sin(t):.1f}" r="{1.4*K:.2f}" fill="#fff"/>')
    a(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*0.9:.1f}" fill="{col}" opacity="0.12"/>')

def treasure(c):
    x, y = center(*c)
    a(f'<polygon points="{hx(x, y, S*0.9)}" fill="none" stroke="#FFE600" stroke-width="{2.4*K:.1f}" stroke-dasharray="{5*K:.1f} {3*K:.1f}"/>')
    a(f'<g transform="translate({x:.1f},{y:.1f}) scale({K:.3f})">'
      '<rect x="-15" y="-7" width="30" height="20" rx="2" fill="#000" opacity="0.2" transform="translate(3,4)"/>'
      '<rect x="-15" y="-7" width="30" height="20" rx="2" fill="#8B5A2B"/>'
      '<path d="M-15,-7 q15,-14 30,0 z" fill="#A86B34"/><rect x="-15" y="-2" width="30" height="3" fill="#FFD23F"/>'
      '<rect x="-3" y="-4" width="6" height="7" rx="1" fill="#FFD23F"/>'
      '<circle cx="-9" cy="-9" r="2.4" fill="#FFE600"/><circle cx="8" cy="-10" r="2.4" fill="#FFE600"/><circle cx="0" cy="-12" r="2.4" fill="#FFE600"/></g>')

def whirlpool(c):
    x, y = center(*c)
    a(f'<polygon points="{hx(x, y, S*0.9)}" fill="#0B2A5E" opacity="0.35"/>')
    pts = []
    for i in range(80):
        t = i / 80 * 4 * math.pi
        rr = S * 0.75 * (1 - i / 85)
        pts.append(f"{x + rr*math.cos(t):.1f},{y + rr*math.sin(t):.1f}")
    a(f'<polyline points="{" ".join(pts)}" fill="none" stroke="#C6F8EC" stroke-width="{2.2*K:.1f}" opacity="0.85"/>')
    a(f'<polygon points="{hx(x, y, S*0.9)}" fill="none" stroke="#FF2E97" stroke-width="{2*K:.1f}"/>')

coast_water = [c for c in water_cells if depth.get(c) == 1]
for _ in range(2):
    c = take(lambda c: depth.get(c) == 1); c and marina(c)
c = take(lambda c: 3 <= depth.get(c, 0) and ring(*c) <= R - 2); c and cruise_ship(c, random.uniform(0, 360))
for _ in range(2):
    c = take(lambda c: 1 <= depth.get(c, 0) <= 3); c and floating_bar(c)
isl_near = lambda c: any(abs(c[0]-i[0]) + abs(c[1]-i[1]) <= 3 for i in islands)
c = take(lambda c: isl_near(c) and depth.get(c, 0) >= 1); c and seaplane(c, random.uniform(0, 360))
for _ in range(2):
    c = take(lambda c: depth.get(c) in (1, 2)); c and shipwreck(c)
c = take(lambda c: 2 <= depth.get(c, 0) <= 4); c and water_skier(c, random.uniform(0, 360))
for _ in range(3):
    c = take(lambda c: 3 <= depth.get(c, 0) and ring(*c) <= R - 1); c and treasure(c)
for _ in range(3):
    c = take(lambda c: 3 <= depth.get(c, 0) and ring(*c) <= R - 1); c and whirlpool(c)
# fireworks over the bay
for _ in range(3):
    c = take(lambda c: 2 <= depth.get(c, 0) <= 3)
    if c:
        x, y = center(*c)
        firework(x, y, S * random.uniform(0.6, 0.85), random.choice(["#FF2E97", "#00F0FF", "#FFE600", "#B44CFF"]))

# flamingos by the lake in the central park
for ang in (15, 75, 135, 195):
    t = math.radians(ang)
    fx, fy = CX + 52*K*math.cos(t), CY + 52*K*math.sin(t)
    a(f'<g transform="translate({fx:.1f},{fy:.1f}) rotate({ang + 90}) scale({K:.3f})">'
      '<ellipse cx="2" cy="3" rx="6" ry="4" fill="#000" opacity="0.15"/>'
      '<ellipse cx="0" cy="0" rx="6" ry="4" fill="#FF6FA5"/><path d="M4,-1 q6,-2 6,-7" stroke="#FF6FA5" stroke-width="2" fill="none" stroke-linecap="round"/>'
      '<circle cx="10" cy="-8" r="2" fill="#FF8FB8"/><path d="M11.5,-8 l3,1" stroke="#2B0F4C" stroke-width="1.2"/></g>')

# islands: lighthouse, palm island, little villa
def island(c, kind):
    x, y = center(*c)
    a(f'<g transform="translate({x:.2f},{y:.2f}) scale({K:.4f})">')
    hexagon(0, 0, 63, "#F2D49B")
    hexagon(0, 0, 50, "#9CCB7F")
    if kind == 0:   # lighthouse
        a('<path d="M0,0 L140,-40 L140,40 Z" fill="#FFF3B0" opacity="0.35"/>')
        for r, col in [(22, "#FBF7EE"), (16, "#E63946"), (10, "#FBF7EE")]:
            flat_roof(0, 0, r, col, h=6)
        hexagon(0, 0, 6, "#FFD166"); hexagon(0, 0, 2.5, "#fff")
        tree(-30, 18, 7); tree(28, 24, 6)
    elif kind == 1:  # palms + hut
        pyramid(10, 8, 14, "#C49A6C", h=4, cap=False)
        for (px, py) in [(-22, -14), (-6, -28), (24, -22)]:
            a(f'<circle cx="{px+5}" cy="{py+6}" r="10" fill="#000" opacity="0.12"/>')
            for k in range(6):
                ex, ey = vtx(px, py, 14, k, 15)
                a(f'<path d="M{px},{py} Q{(px+ex)/2+3:.1f},{(py+ey)/2-3:.1f} {ex:.1f},{ey:.1f}" stroke="#3E8A55" stroke-width="5" stroke-linecap="round" fill="none"/>')
            a(f'<circle cx="{px}" cy="{py}" r="3" fill="#8C5E3C"/>')
    else:            # villa with pool
        hip_ring(-6, -6, 26, 11, "#E76F51", h=6)
        hexagon(-6, -6, 10, "#7FD0EE", 'stroke="#fff" stroke-width="1.5"')
        tree(26, 20, 8); tree(-30, 26, 6)
    a('</g>')
for i, c in enumerate(sorted(islands)):
    island(c, i % 3)

# START harbour
def pawn(x, y, col):
    a(f'<g transform="translate({x:.1f},{y:.1f}) scale({K:.4f})">'
      f'<ellipse cx="5" cy="26" rx="24" ry="8" fill="#000" opacity="0.2"/>'
      f'<path d="M-20,24 Q-20,4 -8,-2 A14,14 0 1 1 8,-2 Q20,4 20,24 Z" fill="{col}" stroke="#2B2D42" stroke-width="4"/>'
      f'<circle cx="-4" cy="-19" r="4" fill="#fff" opacity="0.6"/></g>')
for sc_, col in STARTS:
    sx, sy = center(*sc_)
    a(f'<polygon points="{hx(sx, sy, S - 1.5)}" fill="{mix(col, "#1b1b2f", 0.45)}" stroke="{col}" stroke-width="{3*K:.1f}"/>')
    a(f'<polygon points="{hx(sx, sy, S + 2*K)}" fill="none" stroke="{col}" stroke-width="{5*K:.1f}" opacity="0.4"/>')
    a(f'<text x="{sx:.1f}" y="{sy - 26*K:.1f}" font-family="Nunito, Arial, sans-serif" font-weight="800" font-size="{15*K:.1f}" fill="#fff" text-anchor="middle" dominant-baseline="central">START</text>')
    pawn(sx, sy + 8*K, col)

# seams between the six wooden pieces + outline
seam, rim = [], []
for c in cells:
    for dq, dr in NB:
        n = (c[0]+dq, c[1]+dr)
        p0, p1 = edge_pts(*c, dq, dr)
        seg = f"M{p0[0]:.1f},{p0[1]:.1f} L{p1[0]:.1f},{p1[1]:.1f}"
        if n not in zone:
            rim.append(seg)
        elif sector(*n) != sector(*c) and c < n:
            seam.append(seg)
a(f'<path d="{" ".join(seam)}" fill="none" stroke="#1D2B36" stroke-width="{3.2*K:.1f}" stroke-linecap="round" opacity="0.7"/>')
a(f'<path d="{" ".join(rim)}" fill="none" stroke="#1D3B4D" stroke-width="{5*K:.1f}" stroke-linecap="round" stroke-linejoin="round"/>')
a('</svg>')

svg = "\n".join(T.out)
for old, new in {"#E8DFC9": "#FDE7EF", "#8CC474": "#6EE0A6", "#9CCB7F": "#6EE0A6", "#B9D89C": "#A5EFC8",
                 "#F2D49B": "#FFE3B0", "#E3BE7C": "#F5C98A", "#9C8F7A": "#F2B8CF", "#1F5FA0": "#0E9FC0", "#2A74B8": "#18BFD6",
                 "#7FD0EE": "#4FE3E8", "#9ADBF2": "#8AF0EE", "#D9A441": "#FF2E97", "#1D3B4D": "#2B0F4C", "#1D2B36": "#2B0F4C",
                 "#C9B99A": "#F2B8CF", "#D2C6AC": "#F4C9DA"}.items():
    svg = svg.replace(old, new)
open(os.path.join(HERE, "hex_board_vice.svg"), "w").write(svg)
print("tiles", len(cells), {z: sum(1 for c in cells if zone[c] == z) for z in ("land", "water", "dark", "island")},
      "pieces", [sum(1 for c in cells if sector(*c) == i) for i in range(6)])
