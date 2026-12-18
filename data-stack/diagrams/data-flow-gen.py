# Generates data-flow.svg / data-flow.png. Run: python3 data-flow-gen.py
import os, cairosvg
OUT = os.path.dirname(os.path.abspath(__file__)) + '/'
W, H = 1460, 640
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" font-size="14">',
     '<defs><marker id="a" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker>'
     '<marker id="r" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#d62828"/></marker></defs>',
     f'<rect width="{W}" height="{H}" fill="white"/>',
     f'<text x="{W/2}" y="32" text-anchor="middle" font-size="21" font-weight="bold">How a reading travels from the gate to your graphs</text>',
     f'<text x="{W/2}" y="55" text-anchor="middle" fill="#666">Left: the safety part, which works with no network. Right: the optional Docker stack, which only records and shows data.</text>']

def zone(x, y, w, h, fill, stroke, title):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="2" stroke-dasharray="8 5"/>')
    o.append(f'<text x="{x+14}" y="{y+24}" font-weight="bold" fill="{stroke}">{title}</text>')

def box(x, y, w, h, fill, stroke, title, lines):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    o.append(f'<text x="{x+w/2}" y="{y+24}" text-anchor="middle" font-weight="bold" font-size="15">{title}</text>')
    for i, l in enumerate(lines):
        o.append(f'<text x="{x+w/2}" y="{y+44+i*17}" text-anchor="middle" font-size="12.5" fill="#444">{l}</text>')

def arrow(pts, label=None, lx=None, ly=None, col='#333', dash=None, anchor='middle', mk='a'):
    d = 'M' + ' L'.join(f'{x},{y}' for x, y in pts)
    ds = f' stroke-dasharray="{dash}"' if dash else ''
    o.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2.5"{ds} marker-end="url(#{mk})"/>')
    if label:
        for i, l in enumerate(label):
            o.append(f'<text x="{lx}" y="{ly+i*15}" text-anchor="{anchor}" font-size="12" fill="{col}" font-style="italic">{l}</text>')

# zones
zone(20, 75, 430, 545, '#fdf3e6', '#c77d1a', 'AT THE GATE  (works with Wi-Fi off)')
zone(480, 75, 960, 545, '#eaf2fb', '#2f6fb3', 'HOME SERVER OR RASPBERRY PI  (Docker, optional)')

GA, BL, GR, PU, GY = ('#fff', '#c77d1a'), ('#fff', '#2f6fb3'), ('#fff', '#2a9d3f'), ('#fff', '#8e44ad'), ('#fff', '#888')
box(50, 115, 170, 80, *GA, 'Strain gauges', ['metal bends a tiny bit,', 'resistance changes'])
box(250, 115, 170, 80, *GA, 'HX711', ['turns that change', 'into a number'])
box(130, 265, 210, 110, *GA, 'ESP32', ['reads ~10 times a second', 'decides "too much force?"', 'bundles 1 message', 'per second to send'])
box(50, 470, 170, 95, '#fdecea', '#d62828', 'Relay → gate opens', ['decided right here,', 'on every raw reading,', 'no server involved'])
box(250, 470, 170, 95, *GY, 'Wi-Fi', ['if Wi-Fi or server is down,', 'the message is skipped;', 'the gate is still safe'])

arrow([(220, 155), (248, 155)])
arrow([(335, 195), (335, 225), (270, 225), (270, 263)], ['~10 numbers/s'], 345, 222, anchor='start')
arrow([(170, 375), (140, 468)], ['trip!'], 128, 430, col='#d62828', anchor='end', mk='r')
arrow([(300, 375), (330, 468)])

box(560, 265, 220, 110, *BL, 'Mosquitto', ['the post office', 'copies each message to', 'everyone subscribed', 'stores nothing'])
arrow([(420, 517), (455, 517), (455, 320), (558, 320)],
      ['1 bundle/s:', 'avg kg + peak kg', 'topic gate/force', '+ gate/event on trips'], 492, 405, anchor='start')

box(860, 115, 230, 125, *BL, 'Telegraf', ['the clerk', 'subscribes to gate/*', 'JSON → rows, adds', 'timestamps, writes', 'in batches'])
box(1170, 115, 240, 125, *BL, 'InfluxDB', ['the filing cabinet', 'keeps every reading', '(can\'t subscribe itself:', 'it doesn\'t speak MQTT)'])
box(1170, 300, 240, 100, *GR, 'Grafana', ['the graphs you look at', 'asks InfluxDB for data', 'and draws it'])
box(860, 440, 230, 115, *PU, 'Home Assistant', ['optional, another subscriber', 'phone alert on a trip', 'no ESP32 changes needed'])

arrow([(780, 300), (820, 300), (820, 178), (858, 178)], ['copy'], 826, 250, anchor='start')
arrow([(1090, 178), (1168, 178)], ['writes'], 1129, 170)
arrow([(1290, 298), (1290, 242)], ['reads'], 1298, 275, anchor='start')
arrow([(780, 345), (820, 345), (820, 497), (858, 497)], ['copy'], 826, 430, anchor='start', dash='7 5')
o.append(f'<text x="960" y="600" text-anchor="middle" font-size="12.5" fill="#555">If the server is off, messages sent meanwhile are lost (Mosquitto stores nothing). The gate keeps working.</text>')
o.append('</svg>')
s = '\n'.join(o)
open(OUT + 'data-flow.svg', 'w').write(s)
cairosvg.svg2png(bytestring=s.encode(), write_to=OUT + 'data-flow.png', output_width=W)
