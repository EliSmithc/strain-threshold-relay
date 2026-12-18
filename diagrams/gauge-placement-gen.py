S=70  # px per inch
X0=60 # left edge of bar
out=[]
a=out.append
W,H=900,1080
a(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Helvetica, Arial, sans-serif" font-size="14">')
a('<defs><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#333"/></marker></defs>')
a(f'<rect width="{W}" height="{H}" fill="white"/>')
a('<text x="450" y="30" text-anchor="middle" font-size="20" font-weight="bold">Strain gauge placement: 10 × 2.5 × 1/8 in aluminum test bar</text>')
a('<text x="450" y="50" text-anchor="middle" fill="#666">Bar to scale. Gauges drawn larger than life so they are visible.</text>')

def dim(x1,x2,y,label):
    a(f'<line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="#333" marker-start="url(#ar)" marker-end="url(#ar)"/>')
    a(f'<line x1="{x1}" y1="{y-6}" x2="{x1}" y2="{y+6}" stroke="#333"/><line x1="{x2}" y1="{y-6}" x2="{x2}" y2="{y+6}" stroke="#333"/>')
    a(f'<text x="{(x1+x2)/2}" y="{y-6}" text-anchor="middle" font-size="13">{label}</text>')

clampR=X0+2*S          # clamp edge
gx=clampR+1*S          # gauge center line
holex=X0+10*S-0.5*S
barR=X0+10*S
# ---------- Panel 1: side view
y=150
a(f'<text x="30" y="85" font-size="17" font-weight="bold">1. Side view</text>')
a(f'<rect x="{X0-20}" y="{y-35}" width="{2*S+20}" height="35" fill="#999" stroke="#333"/>')
a(f'<rect x="{X0-20}" y="{y+10}" width="{2*S+20}" height="45" fill="#bbb" stroke="#333"/>')
a(f'<text x="{X0+50}" y="{y-13}" text-anchor="middle" fill="white" font-weight="bold">CLAMP</text>')
a(f'<text x="{X0+50}" y="{y+38}" text-anchor="middle">bench</text>')
a(f'<rect x="{X0}" y="{y}" width="{10*S}" height="10" fill="#d9dde3" stroke="#333"/>')
# gauges
a(f'<rect x="{gx-16}" y="{y-6}" width="32" height="6" fill="#e8a33d" stroke="#333"/>')
a(f'<rect x="{gx-16}" y="{y+10}" width="32" height="6" fill="#4a90d9" stroke="#333"/>')
a(f'<text x="{gx+24}" y="{y-10}" text-anchor="start" font-weight="bold" fill="#b06b00">T1, T2 on top: stretched</text>')
a(f'<text x="{gx+24}" y="{y+30}" text-anchor="start" font-weight="bold" fill="#1f5fa8">C1, C2 underneath: squeezed</text>')
# hole and weight
a(f'<line x1="{holex}" y1="{y}" x2="{holex}" y2="{y+10}" stroke="#333" stroke-dasharray="2,2"/>')
a(f'<line x1="{holex}" y1="{y+10}" x2="{holex}" y2="{y+55}" stroke="#333"/>')
a(f'<rect x="{holex-22}" y="{y+55}" width="44" height="36" fill="#666" rx="4"/>')
a(f'<text x="{holex}" y="{y+78}" text-anchor="middle" fill="white" font-size="12">weight</text>')
a(f'<line x1="{holex+40}" y1="{y+40}" x2="{holex+40}" y2="{y+80}" stroke="#c00" stroke-width="2" marker-end="url(#ar)"/>')
a(f'<text x="{holex+48}" y="{y+65}" fill="#c00" font-size="12">pull</text>')
# dims
dim(X0,clampR,y+115,'2 in clamped')
dim(clampR,gx,y+115,'1 in')
dim(gx,holex,y+115,'6.5 in (gauges to hole)')
dim(holex,barR,y+145,'')
a(f'<text x="{barR+5}" y="{y+150}" font-size="12">½ in</text>')
dim(X0,barR,y+175,'10 in overall')

# ---------- Panels 2 & 3: top / bottom views
def face(ytop,title,l1,l2,col,note):
    a(f'<text x="30" y="{ytop-15}" font-size="17" font-weight="bold">{title}</text>')
    h=2.5*S
    a(f'<rect x="{X0}" y="{ytop}" width="{10*S}" height="{h}" fill="#d9dde3" stroke="#333"/>')
    a(f'<rect x="{X0}" y="{ytop}" width="{2*S}" height="{h}" fill="#999" fill-opacity="0.6" stroke="#333"/>')
    a(f'<text x="{X0+S}" y="{ytop+h/2+5}" text-anchor="middle" fill="white" font-weight="bold">clamped</text>')
    a(f'<line x1="{gx}" y1="{ytop}" x2="{gx}" y2="{ytop+h}" stroke="#c00" stroke-dasharray="5,4"/>')
    a(f'<text x="{gx}" y="{ytop+h+16}" text-anchor="middle" fill="#c00" font-size="12">gauge line, 1 in from clamp</text>')
    # sanded patch
    a(f'<rect x="{gx-0.5*S}" y="{ytop+h/2-S}" width="{S}" height="{2*S}" fill="none" stroke="#888" stroke-dasharray="3,3"/>')
    a(f'<text x="{gx+0.5*S+4}" y="{ytop+h/2+S-4}" text-anchor="start" font-size="11" fill="#666">sanded 1×2 in patch</text>')
    a(f'<circle cx="{holex}" cy="{ytop+h/2}" r="7" fill="white" stroke="#333"/>')
    a(f'<text x="{holex}" y="{ytop+h/2-14}" text-anchor="middle" font-size="12">hole</text>')
    sp=0.5*S  # gap between gauges
    gw,gh=40,26
    for i,(lab,cy) in enumerate([(l1,ytop+h/2-sp/2-gh/2),(l2,ytop+h/2+sp/2+gh/2)]):
        x=gx-gw/2; yy=cy-gh/2
        a(f'<rect x="{x}" y="{yy}" width="{gw}" height="{gh}" fill="{col}" fill-opacity="0.25" stroke="{col}" stroke-width="1.5"/>')
        # zig-zag grid lines running along bar length
        n=6
        pts=[]
        for k in range(n):
            yk=yy+4+k*(gh-8)/(n-1)
            if k%2==0: pts+= [(x+5,yk),(x+gw-5,yk)]
            else: pts+= [(x+gw-5,yk),(x+5,yk)]
        a('<polyline fill="none" stroke="#333" stroke-width="1" points="'+' '.join(f'{p[0]:.1f},{p[1]:.1f}' for p in pts)+'"/>')
        # leads toward free end
        a(f'<line x1="{x+gw}" y1="{cy-3}" x2="{x+gw+60}" y2="{cy-3}" stroke="#333"/>')
        a(f'<line x1="{x+gw}" y1="{cy+3}" x2="{x+gw+60}" y2="{cy+3}" stroke="#333"/>')
        a(f'<rect x="{x+gw+45}" y="{cy-10}" width="40" height="20" fill="#222" fill-opacity="0.15" stroke="#555"/>')
        a(f'<line x1="{x+gw+85}" y1="{cy-3}" x2="{x+gw+170}" y2="{cy-3}" stroke="#2a7" stroke-width="2"/>')
        a(f'<line x1="{x+gw+85}" y1="{cy+3}" x2="{x+gw+170}" y2="{cy+3}" stroke="#2a7" stroke-width="2"/>')
        a(f'<text x="{x+gw+175}" y="{cy+5}" font-size="12">{lab}-1, {lab}-2 → breadboard</text>')
        a(f'<text x="{x-8}" y="{cy+5}" text-anchor="end" font-weight="bold">{lab}</text>')
    a(f'<text x="{gx+150}" y="{ytop+18}" font-size="12" fill="#444">{note}</text>')
    # width dim
    a(f'<line x1="{barR+18}" y1="{ytop}" x2="{barR+18}" y2="{ytop+h}" stroke="#333" marker-start="url(#ar)" marker-end="url(#ar)"/>')
    a(f'<text x="{barR+24}" y="{ytop+h/2+5}" font-size="13">2.5 in</text>')
    # ½ in spacing
    return ytop+h

yb=face(370,'2. Top face (looking down)','T1','T2','#e8a33d','grey box = tape pad under solder joints, green = jumper wires')
a(f'<text x="{gx}" y="{yb+34}" text-anchor="middle" font-size="12">gauges ½ in apart, centered across the width; zig-zag runs along the length</text>')
yb2=face(680,'3. Bottom face (seen from above, as if the bar were glass)','C1','C2','#4a90d9','C1 directly under T1, C2 directly under T2')

# ---------- Panel 4: zig-zag orientation callout & bridge
y4=yb2+60
a(f'<text x="30" y="{y4}" font-size="17" font-weight="bold">4. Bridge rows on the breadboard</text>')
rows=[('Row 10','T1-1 + C2-1','E+'),('Row 14','T1-2 + C1-1','A+'),('Row 18','C2-2 + T2-1','A−'),('Row 22','C1-2 + T2-2','E−')]
for i,(r,w,h) in enumerate(rows):
    yy=y4+15+i*24
    a(f'<rect x="40" y="{yy}" width="340" height="20" fill="#f3f3f3" stroke="#bbb"/>')
    a(f'<text x="50" y="{yy+15}" font-weight="bold">{r}</text><text x="120" y="{yy+15}">{w}</text><text x="300" y="{yy+15}">→ HX711 {h}</text>')
# small square
cx,cy,r=560,y4+70,48
pts={'top':(cx,cy-r),'right':(cx+r,cy),'bot':(cx,cy+r),'left':(cx-r,cy)}
def seg(p,q,lab,col):
    a(f'<line x1="{p[0]}" y1="{p[1]}" x2="{q[0]}" y2="{q[1]}" stroke="{col}" stroke-width="3"/>')
    mx,my=(p[0]+q[0])/2,(p[1]+q[1])/2
    a(f'<text x="{mx+(10 if mx>cx else -10)}" y="{my+(10 if my>cy else -2)}" text-anchor="{"start" if mx>cx else "end"}" font-weight="bold" fill="{col}">{lab}</text>')
seg(pts['top'],pts['left'],'T1','#e8a33d'); seg(pts['left'],pts['bot'],'C1','#4a90d9')
seg(pts['top'],pts['right'],'C2','#4a90d9'); seg(pts['right'],pts['bot'],'T2','#e8a33d')
for k,lab,dx,dy,anc in [('top','E+',0,-8,'middle'),('bot','E−',0,20,'middle'),('left','A+',-10,5,'end'),('right','A−',10,5,'start')]:
    p=pts[k]; a(f'<circle cx="{p[0]}" cy="{p[1]}" r="4" fill="#333"/>')
    a(f'<text x="{p[0]+dx}" y="{p[1]+dy}" text-anchor="{anc}" font-weight="bold">{lab}</text>')
a(f'<text x="{cx+100}" y="{cy-10}" font-size="12">orange = stretched (top)</text>')
a(f'<text x="{cx+100}" y="{cy+8}" font-size="12">blue = squeezed (bottom)</text>')
a(f'<text x="{cx+100}" y="{cy+26}" font-size="12">opposite sides of the square</text>')
a(f'<text x="{cx+100}" y="{cy+42}" font-size="12">match, so signals add</text>')
a('</svg>')
open('/mnt/project-files/bench/diagrams/gauge-placement.svg','w').write('\n'.join(out))
