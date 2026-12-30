from pathlib import Path
import math, random
from collections import defaultdict
from xml.sax.saxutils import escape

ROOT=Path(__file__).resolve().parent.parent
ASSETS=ROOT/'assets'
ASSETS.mkdir(exist_ok=True)
R=random.Random(27)
INK='#080d19'; PANEL='#101c36'; BORDER='#314b79'; BLUE='#7ea9df'; PALE='#dceafd'; MUTED='#91a9c8'
def svg(w,h,body,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title>{body}</svg>'
def save(name,s): (ASSETS/name).write_text(s,encoding='utf-8')
def rect(x,y,w,h,c,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" {extra}/>'
def t(x,y,s,size=16,color=PALE,anchor='start',weight='normal',font='monospace'):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(s)}</text>'
def frame(w,h):
    return (rect(0,0,w,h,INK)+rect(3,3,w-6,h-6,PANEL)+
            f'<path d="M18 7 H{w-18}V12H{w-7}V{h-12}H{w-18}V{h-7}H18V{h-12}H7V12H18Z" fill="none" stroke="{BORDER}" stroke-width="2" shape-rendering="crispEdges"/>'
            +''.join(rect(x,y,5,5,BLUE) for x,y in [(11,11),(w-16,11),(11,h-16),(w-16,h-16)]))
def rune(x,y,s=1,c=BLUE):
    return f'<g transform="translate({x} {y}) scale({s})" shape-rendering="crispEdges"><path d="M4 0H8V4H12V8H8V12H4V8H0V4H4Z" fill="{c}"/><path d="M5 4H7V8H5Z M4 5H8V7H4Z" fill="{PALE}"/></g>'
def noise(x,y,s):
    a=math.sin(x*0.098*s+y*0.147*s)*0.42
    b=math.sin(x*0.22*s-y*0.075*s+2)*0.28
    c=math.cos(x*0.43*s+y*0.29*s+1)*0.16
    return a+b+c
W,H=320,112
sky=['#080d1c','#0b1327','#0e1a34','#12223d','#152b49','#203758','#29466a']
moon=['#203655','#304968','#435e83','#56769b','#7293ba','#96b7d9','#c2dbee','#e8f1fa']
water=['#080e1b','#0a1427','#102039','#172b49','#26436a','#3e5c82','#7193b9']
pix=[]
for y in range(H):
    row=[]
    for x in range(W):
        n=noise(x,y,1)+.28*noise(x,y,2.8)
        if y<83:
            base=min(6,max(0,int(y/19+n*.55)))
            c=sky[base]
            # Broad, softly dithered moon halo
            d=math.hypot(x-238,y-40)
            if 52<d<64 and R.random()<max(0,(64-d)/20):
                c=sky[min(6,base+1)]
            if d<=52:
                shade=0.40+0.45*(1-y/92)+.25*(x-190)/100
                shade+=noise(x+30,y,1.1)*.20+noise(x,y,3.5)*.14
                # multiple lunar maria, asymmetrical and stippled
                for cx,cy,rad,depth in [(222,26,18,.23),(253,52,16,.24),(217,62,11,.20),(268,24,8,.19)]:
                    if math.hypot(x-cx,y-cy)<rad+4*n:shade-=depth*(1-math.hypot(x-cx,y-cy)/(rad+5))
                rim=(d/52)**9
                shade+=rim*.16
                c=moon[min(7,max(0,int(shade*7.5+R.random()*.85)))]
            elif R.random()<.003:
                c=R.choice(['#52769f','#94b5df','#c0d7ed'])
        else:
            n2=noise(x*0.34,y*2.2,1)+noise(x*0.6,y*3,1)*.23
            refl=max(0,1-abs(x-238)/(36+(y-83)*1.5))
            idx=int(1+n2*1.2+refl*(2.5+(R.random()-.5)*2)-((y-83)/36))
            c=water[min(6,max(0,idx))]
        row.append(c)
    pix.append(row)

def setp(x,y,c):
    if 0<=x<W and 0<=y<H:pix[y][x]=c
def fill(x,y,w,h,c):
    for yy in range(y,y+h):
        for xx in range(x,x+w):setp(xx,yy,c)
def mountains(base,amp,offset,c,start=0,end=W):
    for x in range(start,end):
        z=math.sin(x/15+offset)*.45+math.sin(x/7.6+offset+2)*.2+math.cos(x/33+offset)*.65
        top=int(base+amp*z)
        for y in range(top,83):setp(x,y,c)
mountains(74,8,1,'#30496c')
mountains(77,6,2,'#203553')
mountains(80,4,3,'#13243c')
# ruined abbey and rock island on far shore, asymmetric original skyline
for x in range(154,221):
    top=79-int(4*math.sin((x-154)/67*math.pi))
    fill(x,top,1,83-top,'#111e33')
for x,w,h in [(160,9,15),(170,5,8),(181,11,24),(196,7,15),(207,7,18)]:
    y=80-h
    fill(x,y,w,h,'#101c31')
    fill(x+1,y+2,1,h-2,'#263d5c')
    for a in range(x,x+w,3):fill(a,y-3,2,3,'#101c31')
    if w>=7:fill(x+w//2,y+5,2,5,'#597da5')
fill(169,71,39,10,'#101c31')
for a in range(174,206,7):fill(a,73,2,5,'#283e58')
# Foreground rocky shore
for x in range(W):
    if x<35:
        top=109-int((35-x)/4)-int(noise(x,0,1)*5)
    elif x>205:
        top=111-int((x-205)/9)-int(noise(x,0,1)*4)
    else:
        top=113
    for y in range(top,H):
        setp(x,y,'#080e1b' if y>top+1 else '#1b304e')
# reeds/crystal silhouettes
for x in [9,19,27,215,224,286,302,311]:
    y=H-3-int(max(0,x-205)/9)
    for i in range(R.randint(4,9)):setp(x+i//3,y-i,'#273e5e')
    for i in range(4):setp(x-i//2,y-i,'#141f33')
# pixelated wanderer, wholly original design, on rocky overlook
sprite=[
"..........HH.......",
".........HLLH......",
"........HLLLLH.....",
".......HLLCLLH.....",
".......HLLLLLH.....",
"........HLLHH......",
".........HFFH......",
".........HFFH......",
"........HHHHHH.....",
".......HBBBBBHH....",
"......HBBCCBBBHH...",
".....HBBCCCCBBBHH..",
".....HBBCCBCCCCBH..",
"....HBBBBBBCCCBHH..",
"....HBBBBBBBBBBH...",
"....HBBMMBBBBBH....",
"...HBBMMMMBBBBH....",
"...HBBMMMMMBBBH....",
"..HBBMMMMMMBBH.....",
"..HBBMMMMMBBBH.....",
".HBBMMMMMBBBBH.....",
".HBBBBBBBBBBBH.....",
"..HHHHHHHHHHH......",
"......H..H.........",
"......H..H.........",
".....HH..HH........"]
colors={'H':'#0b1425','L':'#9bbce3','F':'#38577e','B':'#24446c','C':'#759bc9','M':'#172c4a'}
for yy,line in enumerate(sprite):
    for xx,ch in enumerate(line):
        if ch in colors:setp(256+xx,83+yy,colors[ch])
# convert all contiguous color runs into compact crisp-edged paths
runs=defaultdict(list)
for y,row in enumerate(pix):
    x=0
    while x<W:
        c=row[x]; end=x+1
        while end<W and row[end]==c:end+=1
        runs[c].append(f'M{x} {y}h{end-x}v1h-{end-x}z')
        x=end
landscape='<g transform="scale(3)" shape-rendering="crispEdges">'+''.join(f'<path fill="{c}" d="{"".join(ds)}"/>'for c,ds in runs.items())+'</g>'
# star sparkles and wisps animate with SVG SMIL, static fallback visible
animated=''
for i in range(26):
    x=R.randint(370,930); y=R.randint(12,247)
    if math.hypot(x/3-238,y/3-40)<54:continue
    s=R.choice([2,3,4]); delay=R.uniform(0,4)
    animated+=f'<g opacity=".55" shape-rendering="crispEdges">{rect(x,y,s,s,PALE)}<animate attributeName="opacity" values=".2;1;.2" dur="{3+delay:.2f}s" begin="-{delay:.2f}s" repeatCount="indefinite"/></g>'
for i in range(23):
    x=R.randint(500,925);y=R.randint(252,329); w=R.randint(10,40)
    animated+=f'<g opacity=".32">{rect(x,y,w,2,"#aac9ed")}<animate attributeName="opacity" values=".08;.48;.08" dur="{2+R.random()*4:.2f}s" begin="-{R.random()*3:.2f}s" repeatCount="indefinite"/></g>'
for i in range(10):
    x=R.randint(700,940); y=R.randint(218,320)
    animated+=f'<g opacity=".65">{rect(x,y,3,3,"#b6d7fb")}<animateTransform attributeName="transform" type="translate" values="0 5;7 -12;0 5" dur="{4+R.random()*3:.2f}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".1;.8;.1" dur="5s" repeatCount="indefinite"/></g>'
# Streaks of low-lying pixel mist drift over the lake in independent loops.
for i in range(5):
    xx=460+i*85; yy=245+i*12
    animated+=f'<g opacity=".17" shape-rendering="crispEdges">{rect(xx,yy,120,3,"#8aadd6")}{rect(xx+18,yy-3,75,3,"#6787ad")}{rect(xx+88,yy+3,66,3,"#6487b1")}<animateTransform attributeName="transform" type="translate" values="-26 0;26 0;-26 0" dur="{11+i*2}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".06;.19;.06" dur="{9+i}s" repeatCount="indefinite"/></g>'
defs='<defs><linearGradient id="shade"><stop stop-color="#070b15" stop-opacity=".96"/><stop offset=".68" stop-color="#070b15" stop-opacity=".84"/><stop offset="1" stop-color="#070b15" stop-opacity="0"/></linearGradient></defs>'
hero=defs+landscape+animated+rect(0,0,630,336,'url(#shade)')+f'<path d="M19 21H941V315H19Z" fill="none" stroke="#6484ac" opacity=".6" stroke-width="1"/>'
hero+=rune(47,49,1.4)+t(75,64,'THE MOONLIT ARCHIVE',16,'#9fbce7',weight='bold')
hero+=t(46,128,'MIQUELLA',55,'#edf4ff',weight='bold',font='Georgia, serif')
hero+=t(49,158,'FULL-STACK  /  DEVELOPER',14,'#aac7e9')
hero+=rect(49,179,320,2,'#365681')+rune(377,175,.8)
hero+=t(49,211,'Building scalable systems.',17,PALE)+t(49,235,'Learning beyond the horizon.',17,MUTED)
hero+=t(49,280,'CLASS  //  SYSTEMS EXPLORER',13,'#90afd4')
save('banner.svg',svg(960,336,hero,'Miquella — The Moonlit Archive. Animated original pixel-art lunar landscape.'))

def section(title,subtitle,symbol=0):
    body=frame(960,66)+rune(28,23,1.5)+t(55,29,title,21,PALE,weight='bold')+t(55,48,subtitle,12,MUTED)
    body+=f'<path d="M650 33H916" stroke="{BORDER}" stroke-width="2"/>'+rune(914,27,1)
    return svg(960,66,body,title)
for n,a,b in [('quests','QUEST LOG','Featured projects'),('inventory','ARCANE INVENTORY','Languages, frameworks & tools'),('stats-heading','ASTRAL LEDGER','GitHub activity and milestones')]:
    save(n+'.svg',section(a,b))

# Project title cards; each original icon assembled from a pixel grid.
def icon(lines,x,y,scale=5):
    pal={'1':'#324e79','2':'#638abd','3':'#9abce4','4':'#dfedff','5':'#142945'}
    return '<g shape-rendering="crispEdges">'+''.join(rect(x+i*scale,y+j*scale,scale,scale,pal[c]) for j,line in enumerate(lines) for i,c in enumerate(line) if c in pal)+'</g>'
mask=["0030003000","0333033300","3444344430","3424342430","3344334430","0333333300","0033333000","0003330000","0000300000"]
heart=["0330003300","3443034430","3444444430","3444444430","0344344300","0034443000","0003430000","0000300000"]
for name,title,kind,p in [('cospheria','COSPHERIA','COMMUNITY / EVENTS',mask),('theramotion','THERAMOTION','AI / REHABILITATION',heart)]:
    b=frame(440,102)+rect(25,20,62,62,'#0b1428')+icon(p,31,27,5)+t(103,48,title,20,PALE,weight='bold')+t(103,71,kind,13,MUTED)+rune(402,43)
    save(name+'.svg',svg(440,102,b,title))

# Inventory panel of original pixel runes: use abstract sigils rather than copied brand logos.
groups=[
('CORE STACK',['TypeScript','React','Next.js','Expo','Tailwind','Node.js']),
('BACKEND / DATA',['Express','FastAPI','PostgreSQL','MongoDB','Supabase','Redis']),
('TOOLKIT',['JavaScript','Python','Git','Docker','Linux','Cloudflare'])]
patterns=[
["001100","012210","122221","122221","012210","001100"],
["004400","004400","444444","444444","004400","004400"],
["000300","003300","033330","333333","003300","033330"],
["003000","033000","333333","033330","003300","000300"],
["033330","330033","300003","300003","330033","033330"],
["011110","123321","134431","134431","123321","011110"],
["004400","043340","432234","432234","043340","004400"],
["003300","033330","330033","330033","033330","003300"],
["033330","344443","344443","333333","344443","033330"],
["000300","003300","033300","033300","003300","000300"],
["003300","033300","333330","003330","003300","033000"],
["033330","030030","033330","030030","033330","000000"],
["000400","004440","044444","004440","000400","000000"],
["033000","032220","033330","033330","022230","000330"],
["003300","033330","333333","033330","003300","003300"],
["033330","333333","303303","333333","033330","003300"],
["003300","033330","034430","033330","033330","030030"],
["003300","033330","333333","333333","033330","000000"],
]
b=frame(960,330)
for j,(group,names) in enumerate(groups):
    y=23+j*102
    b+=t(29,y+13,group,13,'#9fbce7',weight='bold')
    for i,name in enumerate(names):
        x=29+i*152
        b+=rect(x,y+21,140,70,'#0b1427')+rect(x,y+21,140,2,'#2d4774')+icon(patterns[j*6+i],x+56,y+29,4)
        b+=t(x+70,y+76,name,13,PALE,'middle','bold')
save('skills.svg',svg(960,330,b,'Skill inventory: TypeScript, React, Next.js, Expo, Tailwind, Node.js, Express, FastAPI, PostgreSQL, MongoDB, Supabase, Redis, JavaScript, Python, Git, Docker, Linux, Cloudflare'))
# Divider/footer decorative animated pixels
b=rect(0,0,960,34,INK)+rect(25,16,910,1,BORDER)+rune(473,10,1.2)
for x in [448,496,410,538]:
    b+=f'<g opacity=".45">{rect(x,14,4,4,BLUE)}<animate attributeName="opacity" values=".25;1;.25" dur="{3+x%5}s" repeatCount="indefinite"/></g>'
save('divider.svg',svg(960,34,b,'Moonlight divider'))

