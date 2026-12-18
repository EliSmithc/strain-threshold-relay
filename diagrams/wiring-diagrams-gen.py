import cairosvg
OUT = '/mnt/project-files/bench/diagrams/'

def svg_start(W, H, title, sub):
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" font-size="14">',
         f'<rect width="{W}" height="{H}" fill="white"/>',
         f'<text x="{W/2}" y="30" text-anchor="middle" font-size="20" font-weight="bold">{title}</text>',
         f'<text x="{W/2}" y="52" text-anchor="middle" fill="#666">{sub}</text>']
    return o

def box(o, x, y, w, h, fill, stroke, label=None, sub=None, lc='#222'):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>')
    if label:
        o.append(f'<text x="{x+w/2}" y="{y+20}" text-anchor="middle" font-weight="bold" fill="{lc}">{label}</text>')
    if sub:
        o.append(f'<text x="{x+w/2}" y="{y+37}" text-anchor="middle" font-size="12" fill="#555">{sub}</text>')

def wire(o, pts, col, w=3, dash=None):
    d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    extra = f' stroke-dasharray="{dash}"' if dash else ''
    # dark outline so white/yellow wires stay visible
    o.append(f'<path d="{d}" fill="none" stroke="#444" stroke-width="{w+2}" stroke-linejoin="round"{extra}/>')
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"{extra}/>')

def dot(o, x, y, r=4, c='#222'):
    o.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>')

def save(o, name, width):
    o.append('</svg>')
    s = '\n'.join(o)
    open(OUT + name + '.svg', 'w').write(s)
    cairosvg.svg2png(bytestring=s.encode(), write_to=OUT + name + '.png', output_width=width)

ORANGE, BLUE = '#e8a33d', '#4a90d9'
RED, BLACK, GREEN, WHITE, YEL, PURP = '#d62828', '#222222', '#2a9d3f', '#f4f4f4', '#f2c40f', '#8e44ad'

# ============ Diagram 1: stage A breadboard ============
W, H = 1040, 760
o = svg_start(W, H, 'Stage A: gauges → breadboard → HX711 → ESP32', 'USB power only. Rows 10, 14, 18 and 22 on the breadboard form the 4 corners of the bridge.')

# breadboard
BX, BY = 290, 90
RH = 24
rows = list(range(8, 25))
ry = {r: BY + 40 + (r - 8) * RH for r in rows}
holes_x = [BX + 60 + i * 26 for i in range(5)]  # a..e
o.append(f'<rect x="{BX}" y="{BY}" width="220" height="{40 + len(rows)*RH + 10}" rx="8" fill="#f1ede4" stroke="#999" stroke-width="1.5"/>')
o.append(f'<text x="{BX+110}" y="{BY-8}" text-anchor="middle" font-weight="bold">Breadboard (left half, columns a–e)</text>')
for i, c in enumerate('abcde'):
    o.append(f'<text x="{holes_x[i]}" y="{BY+24}" text-anchor="middle" font-size="12" fill="#666">{c}</text>')
corner = {10: ('E+', RED, '#fde2e2'), 14: ('A+', GREEN, '#e0f3e4'), 18: ('A−', YEL, '#fdf5d0'), 22: ('E−', BLACK, '#e6e6e6')}
for r in rows:
    y = ry[r]
    if r in corner:
        o.append(f'<rect x="{BX+8}" y="{y-10}" width="204" height="20" rx="4" fill="{corner[r][2]}" stroke="{corner[r][1]}" stroke-width="1.5"/>')
    o.append(f'<text x="{BX+30}" y="{y+5}" text-anchor="middle" font-size="12" fill="#666" font-weight="{"bold" if r in corner else "normal"}">{r}</text>')
    for hx in holes_x:
        o.append(f'<rect x="{hx-4}" y="{y-4}" width="8" height="8" fill="#555" opacity="0.55"/>')

# gauges
gauges = [  # name, color, y, (row for wire1, row for wire2)
    ('T1', ORANGE, 'top', 150, (10, 14)),
    ('C2', BLUE, 'bottom', 290, (10, 18)),
    ('C1', BLUE, 'bottom', 430, (14, 22)),
    ('T2', ORANGE, 'top', 570, (18, 22)),
]
used = {r: 0 for r in corner}
CH = {('T1',0):276,('T1',1):264,('C2',0):252,('C2',1):240,('C1',0):228,('C1',1):216,('T2',0):204,('T2',1):192}
for name, col, face, gy, (r1, r2) in gauges:
    box(o, 20, gy, 110, 56, col + '33', col, f'{name}', f'{face} of bar')
    for k, r in enumerate((r1, r2)):
        hole = used[r]; used[r] += 1
        sx, sy = 130, gy + 18 + k * 20
        hx, hy = holes_x[hole], ry[r]
        midx = CH[(name, k)]
        lane = hy - (9 if hole == 0 else 16)  # run just above the row, between rows
        wire(o, [(sx, sy), (midx, sy), (midx, lane), (hx, lane), (hx, hy)], col, 2.5)
        dot(o, hx, hy, 4, '#111')
        o.append(f'<text x="{sx+6}" y="{sy-4}" font-size="11" fill="#333">{name}-{k+1}</text>')

# HX711
HXx, HXy, HXw = 600, ry[8] - 10, 150
HXh = ry[24] - ry[8] + 20
box(o, HXx, HXy, HXw, HXh, '#fff4dd', '#c9962a')
o.append(f'<text x="{HXx+HXw/2}" y="{HXy-8}" text-anchor="middle" font-weight="bold">HX711 board</text>')
for r, (lab, col, _) in corner.items():
    y = ry[r]
    wire(o, [(holes_x[4], y), (HXx, y)], col, 3.5)
    dot(o, holes_x[4], y, 4, '#111'); dot(o, HXx, y, 5, '#c9962a')
    o.append(f'<text x="{HXx+12}" y="{y+5}" font-weight="bold">{lab}</text>')
o.append(f'<text x="{HXx+12}" y="{ry[24]}" font-size="12" fill="#888">B+, B−: not used</text>')
# HX711 right pins
esp_rows = [(11, 'VCC', '3V3', RED), (13, 'GND', 'GND', BLACK), (16, 'DT', 'GPIO25', PURP), (19, 'SCK', 'GPIO26', '#1f77b4')]
ESPx, ESPw = 880, 130
box(o, ESPx, HXy, ESPw, HXh, '#e3f1e7', '#2a7d4a')
o.append(f'<text x="{ESPx+ESPw/2}" y="{HXy-8}" text-anchor="middle" font-weight="bold">ESP32</text>')
for r, hp, ep, col in esp_rows:
    y = ry[r]
    o.append(f'<text x="{HXx+HXw-12}" y="{y+5}" text-anchor="end" font-weight="bold">{hp}</text>')
    wire(o, [(HXx+HXw, y), (ESPx, y)], col, 3.5)
    dot(o, HXx+HXw, y, 5, '#c9962a'); dot(o, ESPx, y, 5, '#2a7d4a')
    o.append(f'<text x="{ESPx+12}" y="{y+5}" font-weight="bold">{ep}</text>')
# USB
uy = ry[23]
o.append(f'<rect x="{ESPx+ESPw/2-22}" y="{HXy+HXh-6}" width="44" height="22" rx="3" fill="#bbb" stroke="#666"/>')
o.append(f'<text x="{ESPx+ESPw/2}" y="{HXy+HXh+9}" text-anchor="middle" font-size="11">USB</text>')
o.append(f'<text x="{ESPx+ESPw/2}" y="{HXy+HXh+34}" text-anchor="middle" font-size="12">to your Mac</text>')

# notes
ny = 640
notes = [
    'T1, T2 = top of the bar (stretched). C1, C2 = bottom (squeezed). "T1-1" means T1\'s first wire; which of a gauge\'s two wires is "1" doesn\'t matter.',
    'Every hole in a numbered row (a–e) is connected inside the board, so wires sharing a row are joined. Each corner row gets 2 gauge wires plus 1 jumper to the HX711.',
    'Jumper colors follow the usual load-cell code: red E+, black E−, green A+, yellow (or white) A−. Any color works if you keep track.',
    'Check before connecting the HX711: meter across rows 10 and 22 (E+ to E−) reads about 350 Ω. Full checks are in section 2.',
]
for i, n in enumerate(notes):
    o.append(f'<text x="30" y="{ny + i*24}" font-size="13">{n}</text>')
save(o, 'breadboard-stage-a', 1560)

# ============ Diagram 2: stage B power + relay ============
W, H = 1040, 600
o = svg_start(W, H, 'Stage B: battery, buck converter and relay', 'The HX711 and gauges stay wired exactly as in stage A. The relay switches an LED, not the gate.')
# battery
box(o, 30, 100, 150, 120, '#fde2e2', RED, 'M12 battery', '12.6 V full, ~10 V empty')
o.append('<text x="105" y="175" text-anchor="middle" font-size="12">via lead adapter</text>')
# fuse
box(o, 230, 105, 90, 40, '#fff', '#888', '1 A fuse')
# buck
box(o, 380, 90, 170, 150, '#eef2fb', '#4a6fb5', 'Buck converter')
o.append('<text x="465" y="170" text-anchor="middle" font-size="12" fill="#555">12 V in → 5 V out</text>')
for lab, y in (('IN+', 125), ('IN−', 205)):
    o.append(f'<text x="392" y="{y+5}" font-weight="bold" font-size="13">{lab}</text>')
for lab, y in (('OUT+', 125), ('OUT−', 205)):
    o.append(f'<text x="538" y="{y+5}" text-anchor="end" font-weight="bold" font-size="13">{lab}</text>')
wire(o, [(180, 125), (230, 125)], RED, 3.5)
wire(o, [(320, 125), (380, 125)], RED, 3.5)
wire(o, [(180, 205), (380, 205)], BLACK, 3.5)
o.append('<text x="200" y="118" font-size="12">+</text><text x="200" y="198" font-size="12">−</text>')
# ESP32
EX, EY = 680, 80
box(o, EX, EY, 140, 230, '#e3f1e7', '#2a7d4a')
o.append(f'<text x="{EX+70}" y="{EY-8}" text-anchor="middle" font-weight="bold">ESP32</text>')
pins = {'5V': 125, 'GND': 205, 'GPIO27': 270}
for p, y in pins.items():
    o.append(f'<text x="{EX+12}" y="{y+5}" font-weight="bold">{p}</text>')
    dot(o, EX, y, 5, '#2a7d4a')
o.append(f'<text x="{EX+70}" y="{EY+75}" text-anchor="middle" font-size="12" fill="#555">(HX711 still wired</text><text x="{EX+70}" y="{EY+91}" text-anchor="middle" font-size="12" fill="#555">as in stage A)</text>')
wire(o, [(550, 125), (EX, 125)], RED, 3.5)
wire(o, [(550, 205), (EX, 205)], BLACK, 3.5)
o.append('<text x="615" y="116" text-anchor="middle" font-size="12">5 V</text>')
# relay module
RX, RY = 680, 380
box(o, RX, RY, 300, 150, '#f3ecfa', PURP)
o.append(f'<text x="{RX+150}" y="{RY+22}" text-anchor="middle" font-weight="bold">Relay module</text>')
rp = {'VCC': RY+55, 'GND': RY+85, 'IN': RY+115}
for p, y in rp.items():
    o.append(f'<text x="{RX+12}" y="{y+5}" font-weight="bold">{p}</text>')
    dot(o, RX, y, 5, PURP)
for p, y in (('COM', RY+60), ('NO', RY+110)):
    o.append(f'<text x="{RX+288}" y="{y+5}" text-anchor="end" font-weight="bold">{p}</text>')
    dot(o, RX+300, y, 5, PURP)
o.append(f'<text x="{RX+150}" y="{RY+140}" text-anchor="middle" font-size="12" fill="#555">COM and NO connect when the relay clicks on</text>')
# relay power from buck/esp 5V rail
wire(o, [(620, 125), (620, rp['VCC']), (RX, rp['VCC'])], RED, 3)
dot(o, 620, 125, 5)
wire(o, [(640, 205), (640, rp['GND']), (RX, rp['GND'])], BLACK, 3)
dot(o, 640, 205, 5)
wire(o, [(EX, 270), (660, 270), (660, rp['IN']), (RX, rp['IN'])], '#1f77b4', 3)
o.append(f'<text x="{EX+70}" y="292" text-anchor="middle" font-size="12" fill="#555">relay on/off signal</text>')
# LED circuit
LX = RX + 300
wire(o, [(LX, RY+60), (1010, RY+60), (1010, 345), (620, 345)], RED, 2.5)
dot(o, 620, 345, 5)
o.append('<text x="1000" y="338" text-anchor="end" font-size="12">5 V to COM</text>')
# resistor + LED below
wire(o, [(LX, RY+110), (1010, RY+110), (1010, 560)], '#777', 2.5)
# draw resistor & LED horizontally along bottom
wire(o, [(1010, 560), (880, 560)], '#777', 2.5)
o.append('<rect x="930" y="550" width="40" height="20" rx="3" fill="#e9d8b0" stroke="#333"/><text x="950" y="540" text-anchor="middle" font-size="12">1 kΩ resistor</text>')
o.append('<polygon points="880,548 880,572 860,560" fill="#ffd23f" stroke="#333"/><line x1="860" y1="548" x2="860" y2="572" stroke="#333" stroke-width="2"/>')
o.append('<text x="870" y="540" text-anchor="middle" font-size="12">LED</text>')
o.append('<text x="870" y="590" text-anchor="middle" font-size="11">long leg (+) faces the resistor</text>')
wire(o, [(860, 560), (640, 560), (640, rp['GND'])], BLACK, 2.5)
# notes
notes = [
    '1. Check the buck output with the meter (4.9–5.2 V) before connecting it to the ESP32.',
    '2. Don\'t plug in USB while the buck feeds the 5V pin. For the REPL, unplug the buck OUT+ wire first.',
    '3. Instead of the LED, you can put the meter on continuity (beep) across COM and NO.',
    'Red = +, black = ground (all grounds connect together).',
]
for i, n in enumerate(notes):
    o.append(f'<text x="30" y="{300 + i*24}" font-size="13">{n}</text>')
save(o, 'power-relay-stage-b', 1560)
print('ok')
