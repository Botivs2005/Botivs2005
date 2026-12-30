"""Render a single animated scene for the profile."""
from pathlib import Path
import argparse, base64, calendar, math, os, random
from datetime import timedelta
import xml.etree.ElementTree as ET
from pixel import glyphs, label, rect, place, anim, halo, sprite, use
from calendar_data import load_calendar, load_graphql, summarize

ROOT = Path(__file__).resolve().parents[1]
WHITE, BLUE, MINT, INK = '#fafff5','#bbd8ff','#8dffe1','#061029'
CSS = '''
@keyframes pulse{0%,100%{opacity:.42}48%{opacity:1}}
@keyframes twinkle{0%,100%{opacity:.12}37%{opacity:1}}
@keyframes fire{to{transform:translateX(-1024px)}}
@keyframes spark{0%{transform:translate(1px,0);opacity:0}15%{opacity:1}55%{transform:translate(-9px,-28px)}100%{transform:translate(5px,-52px);opacity:0}}
@keyframes ripple{0%,100%{transform:translateX(-11px);opacity:.2}50%{transform:translateX(10px);opacity:.88}}
@keyframes bugs{0%,100%{transform:translate(0,0);opacity:.15}35%{transform:translate(-13px,-9px);opacity:1}70%{transform:translate(4px,-12px);opacity:.48}}
@keyframes dexPlay{to{transform:translateX(-10800px)}}
@keyframes swim{to{transform:translateX(-3483px)}}

@keyframes bob{0%,100%{transform:translateY(-1px)}50%{transform:translateY(2px)}}
@keyframes wake{0%{opacity:0;transform:scale(.7,.5)}32%{opacity:.83}100%{opacity:0;transform:scale(1.38,1.45)}}
@keyframes jelly{to{transform:translateX(-2048px)}}
@keyframes blink{0%,91%,95%,100%{opacity:0}92%,94%{opacity:1}}
@keyframes lens{0%,100%{transform:translateY(0)}50%{transform:translateY(13px)}}
@keyframes breathing{to{transform:translateX(-2816px)}}
@keyframes reflection{0%,100%{opacity:.42;transform:translateX(-22px)}50%{opacity:.85;transform:translateX(32px)}}
@keyframes meteor{0%{opacity:0;transform:translate(0,0)}3%{opacity:1}13%,100%{opacity:0;transform:translate(-350px,95px)}}
@keyframes embers{0%,100%{opacity:.38}15%{opacity:.68}31%{opacity:.49}53%{opacity:.84}75%{opacity:.56}89%{opacity:.73}}
@keyframes dream{0%{opacity:0;transform:translate(0,0) scale(.5)}20%{opacity:.95}45%{transform:translate(-12px,-17px) scale(.92)}75%{opacity:1}100%{opacity:0;transform:translate(4px,-48px) scale(1.3)}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.moving{display:none}.rest{opacity:1!important}}
'''
def img(filename,w,h):
    data=base64.b64encode((ROOT/'art'/filename).read_bytes()).decode()
    return f'<image width="{w}" height="{h}" xlink:href="data:image/png;base64,{data}" style="image-rendering:pixelated"/>'

def scale(s, body):
    return f'<g transform="scale({s})">{body}</g>'

def ball():
    return place(-7,-7,sprite('....111111.... ..1122222211.. .123322222241. .123222222241. 12222222222441 12222111124441 11111355311111 11111355311111 13333111133361 13333333333661 .133333333661. .163333336661. ..1166666611.. ....111111....',
       ['#0c1026','#ff364b','#ffffff','#b31346','#b4dffa','#87a6db'],1))

def kind(n):
    return 'orb'+('3' if n>=8 else '2' if n>=4 else '1' if n>=2 else '')

def special(i):
    base=ball().replace('#ff364b',['#268aff','#24334d','#9545fc'][i]).replace('#b31346',['#2142ba','#141733','#5728b4'][i])
    detail=['.11......11. ..11....11.. ...1....1...', '..11111111.. ..11....11.. ..11....11.. ..11....11.. ..11....11..', '.11......11. 111.2..2.111 11..2222..11 ....2..2....'][i]
    return base+place(-6,-6 if i==1 else -5,sprite(detail,[['#ff334b','#ffdb40','#ff65c0'][i],WHITE],1))

def ditto():
    body=place(-48,-70.5,scale(1.5,cel('ditto',64,52,'jelly',2)))
    for x,y in [(-34,-4),(-30,-6),(-28,-3),(-13,-1),(-9,-2),(14,-2),(17,-4),(29,-6),(32,-4),(36,-7)]:
        body+=rect(x,y,2,4,'#155057')+rect(x,y-1,2,2,'#268279')
    return body

def scanner():
    dex=anim('dexPlay',12,0,img('dex.png',10800,68),'steps(120,end)')
    bed=rect(0,98,133,5,'#08182b')
    for x in [2,6,9,17,29,53,72,78,108,124,128,134]:
        bed+=rect(x,96+x%6,2,6,'#175560')+rect(x,94+x%6,2,3,'#308775')
    return place(220,294,scale(1.5,'<g clip-path="url(#dexWindow)">'+dex+'</g>')+bed)

def lake(mobile):
    frames=anim('swim',4,0,img('lapras.png',3483,75),'steps(43,end)')
    lapras='<g id="sail" clip-path="url(#swimWindow)">'+frames+'</g>'
    body=anim('bob',3,0,lapras)
    wave='<path d="M-1 55Q30 46 79 54M1 57Q31 65 77 57" fill="none" stroke="#90e5ff" stroke-width="1.5"/>'
    water=''.join(place(40,56,anim('wake',2,i,place(-40,-56,wave),'linear')) for i in [0,1])
    mirror='<g transform="translate(0 82) scale(1 -.46)" opacity=".26">'+use('sail')+'</g>'
    for x,y,w in [(0,56,18),(11,58,16),(26,57,9),(42,58,17),(58,56,19),(28,62,18),(15,68,31),(10,74,16),(26,79,18)]:
        water+=rect(x,y,w,1.6,'#9ae6ff' if y<60 else '#23519c')
    left,right=(488 if mobile else 312),673
    size=.77 if mobile else 1
    swimmer=scale(size,'<g clip-path="url(#below)">'+mirror+'</g><g clip-path="url(#surface)">'+body+'</g>'+water)
    # Both ends of the route are fully hidden under the pine boughs.
    route=f'<style>@keyframes drift{{from{{transform:translateX({right+16}px)}}to{{transform:translateX({left-100*size}px)}}}}</style>'
    route+=f'<clipPath id="channel"><rect x="{left}" y="294" width="{right-left}" height="117"/></clipPath>'
    travel=anim('drift',24,8,swimmer,'linear')
    route+='<g clip-path="url(#channel)">'+place(0,369-57*size,travel)+'</g>'
    rng=random.Random(44)
    for edge,direction in [(left,1),(right,-1)]:
        shore=''
        if direction<0:
            shore+=place(0,398,halo('gold',67,.22))
        for x in range(-39,38,2):
            y=373+round((max(0,38-abs(x))**.5)*1.6)+rng.randint(-1,1)
            shore+=rect(x,y,3,3,'#183869')+rect(x,y+3,rng.randint(2,7),1,'#4264a1')
        for x,h in [(-45,64),(-32,53),(-23,65),(14,54),(-9,79),(0,92)]:
            pine=rect(x-2,377-h,5,h,'#091737')
            for k in range(0,h-4,2):
                half=round(.17*k+1+((k%16)/16)*k*.11)+rng.randint(0,2)
                y=377-h+k
                pine+=rect(x-half,y,2*half+1,3,'#091634' if x==0 else '#0f2050')
                if rng.random()<.78:
                    pine+=rect(x+half-2,y,rng.randint(2,5),2,rng.choice(['#1c3465','#254678','#172956']))
            shore+=pine
        for x in range(-34,29,2):
            y=370+rng.randint(-3,2)+max(0,abs(x)-19)//2
            shore+=rect(x,y,3,381-y,'#09193b')
        if direction<0:
            shore+=place(0,407,halo('gold',61,.42))
        route+=place(edge,0,f'<g transform="scale({direction} 1)">'+shore+'</g>')
    return route

def cel(name,w,h,key,period):
    # Clip each moving sheet to one native pixel frame before positioning.
    frames=anim(key,period,0,img(name+'.png',w*32,h),'steps(32,end)')
    return f'<g clip-path="url(#{name}Frame)">{frames}</g>'

def sleeping():
    shadow='<ellipse cx="125" cy="391" rx="77" ry="9" fill="#060f24" opacity=".66"/>'
    snooze='<g transform="translate(119 343) rotate(-6) scale(-2.16 2.16) translate(-44 -32)">'+cel('sleep',88,64,'breathing',4)+'</g>'
    grass=''
    rng=random.Random(135)
    for x in range(32,221,2):
        y=398-round(14*((x-125)/94)**2)+rng.randrange(-3,4)
        grass+=rect(x,y,2,rng.randint(3,8),rng.choice(['#0d3445','#174959','#135563','#256b64']))
        if rng.random()<.25:
            grass+=rect(x,y-2,2,3,'#309679')
    letter=label('Z',1,2,INK,2)+label('Z',0,0,'#d7fffc',2)
    dreams=''.join(place(53,301,anim('dream',3,i*3/3,letter,'linear')) for i in range(3))
    bank=''
    for x in range(5,130,2):
        y=round(390-61*math.exp(-((x-52)/43)**2))+rng.randrange(-2,3)
        bank+=rect(x,y,2,406-y,'#0a2132')
        bank+=rect(x,y-4,2,rng.randint(6,14),rng.choice(['#144657','#185960','#23706b']))
        for k in range(4):
            bank+=rect(x,y+5+11*k+rng.randrange(6),2,rng.randint(3,8),rng.choice(['#123947','#0f3342','#13504e']))
        if x<44:
            grass+=rect(x,y+rng.randint(-6,1),2,rng.randint(4,10),rng.choice(['#18605f','#114356','#2c8774']))
    for x in range(43,65,2):
        bank+=rect(x,337+(x-43)//2+rng.randrange(-2,2),2,rng.randint(6,11),rng.choice(['#164b51','#145e57','#1d7166']))
    for x,y in [(19,356),(32,338),(11,373),(40,345)]:
        grass+=rect(x-2,y,6,2,'#ee9463')+rect(x,y-2,2,6,'#ffe7a2')
    return shadow+bank+snooze+grass+'<g class="moving">'+dreams+'</g>'

def aurora():
    out=''
    for j in range(2):
        name='wave'+str(j)
        keys=''
        for frame in range(33):
            t=math.tau*frame/32
            def height(x):
                z=x*math.tau/960
                return (194+16*j+18*math.sin(1.65*z-t+.65*j)+
                        10*math.sin(3*z+t+1.4*j)+5*math.sin(4.5*z-2*t+j))
            d=f'M-48 {height(-48):.2f}'
            for x in range(-48,1008,48):
                y=height(x+48)
                d+=f' Q{x+24} {2*height(x+24)-.5*(height(x)+y):.2f} {x+48} {y:.2f}'
            if not frame: initial=d
            keys+=f'{frame*3.125:g}%{{d:path("{d}")}}'
        out+=f'<style>@keyframes {name}{{{keys}}}</style>'
        rng=random.Random(231+j)
        stops=''
        for k in range(321):
            light=.71+.17*math.sin(k*.077+j)+.08*math.cos(k*.164)+rng.uniform(-.064,.064)
            stops+=f'<stop offset="{k/320:.6f}" stop-color="white" stop-opacity="{light:.3f}"/>'
        out+=f'<defs><linearGradient id="veil{j}">{stops}</linearGradient><mask id="haze{j}" maskUnits="userSpaceOnUse" x="0" y="0" width="960" height="310"><rect width="960" height="310" fill="url(#veil{j})"/></mask></defs>'
        out+=f'<g fill="none" stroke-width="8" mask="url(#haze{j})">'
        for y in range(-110,23,2):
            strength=math.exp(-((y+6)/(48 if y<-6 else 13))**2)
            color=('#546bff' if y<-46 else '#22caff' if y<-16 else '#50fbea') if j else ('#277dd8' if y<-55 else '#1dffac' if y<-12 else '#74ffcc')
            alpha=(.156 if j else .245)*strength+.085*math.exp(-(y/4)**2)
            out+=f'<path transform="translate(0 {y})" style="animation:{name} 12s linear infinite" d="{initial}" stroke="{color}" opacity="{alpha:.4f}"/>'
        out+='</g>'
    return out

def sky_lights(rng):
    layers=[img('stars.png',960,464)]
    layers.append('<defs><linearGradient id="slotFade" x1="0" x2="0" y1="0" y2="1"><stop offset=".49" stop-color="white" stop-opacity="0"/><stop offset=".58" stop-color="white" stop-opacity=".09"/><stop offset=".63" stop-color="white" stop-opacity=".60"/><stop offset=".69" stop-color="white"/></linearGradient><mask id="ridge" maskUnits="userSpaceOnUse" x="0" y="0" width="960" height="310"><rect width="960" height="310" fill="url(#slotFade)"/></mask></defs><g mask="url(#ridge)">'+place(0,15,aurora())+'</g>')
    for x,y,phase in [(743,86,11.65),(519,119,5.4)]:
        streak='<path d="M0 0L135 -37 18 -3Z" fill="#b9faff" opacity=".8"/>'+halo('mint',12)+rect(-2,-2,5,4,WHITE)
        layers.append(place(x,y,'<g class="moving">'+anim('meteor',12,phase,streak,'linear')+'</g>'))
    layers.append(img('night.png',960,464))
    rays=[]
    for i in range(60):
        x=rng.randint(400,566)
        rays.append(rect(x,rng.randint(321,403),rng.randint(2,26),2,rng.choice(['#62ffd1','#53c4ff','#bbadfb']),'opacity=".64"'))
    layers.append(anim('reflection',12,0,''.join(rays)))
    layers.append(place(670,402,anim('embers',2,0,halo('gold',96,.46))))
    return layers

def scenery(rng,mobile):
    layers=sky_lights(random.Random(381))
    for x,y in [(13,148),(934,65),(328,220),(462,196),(84,204),(914,177),(797,202)]:
        layers.append(place(x,y,anim('twinkle',rng.uniform(1,4),rng.random()*2,halo('mint',14)+rect(-4,-1,9,2,WHITE)+rect(0,-5,2,10,WHITE))))
    for i in range(31):
        x,y=rng.randint(392,555),rng.randint(322,414)
        layers.append(place(x,y,anim('ripple',rng.uniform(2,5),rng.uniform(0,4),rect(0,0,rng.randint(4,21),2,rng.choice(['#99edef','#afbdff','#defdff'])))))
    for i in range(31):
        x,y=rng.randint(23,930),rng.randint(356,447)
        if 228<x<378:continue
        layers.append(place(x,y,anim('bugs',rng.uniform(3,8),rng.random()*7,halo('gold',11)+rect(0,0,3,3,'#fff78a'))))
    layers.append(lake(mobile))
    flame=place(-32,-60,scale(2,cel('campfire',32,32,'fire',2)))
    layers.append(place(670,417,anim('pulse',.9,.2,halo('gold',58,.78))+flame))
    for i in range(15):
        layers.append(place(666+rng.randint(-10,16),395+rng.randint(-9,6),anim('spark',rng.uniform(1.3,3.8),i*.54,rect(0,0,2,4,'#ffcf55'),'linear')))
    party=sleeping()+scanner()
    layers.append(place(598 if mobile else 782,433,scale(.85 if mobile else 1,ditto())))
    layers.append(place(154 if mobile else 0,44,party))
    return ''.join(layers)

def positions(days,mobile):
    start=min(days)
    first=start-timedelta(days=(start.weekday()+1)%7)
    for day,n in sorted(days.items()):
        col=(day-first).days//7
        row=(day.weekday()+1)%7
        bottom=mobile and col>=26
        x=44+17*(col-26 if bottom else col) if mobile else 64+16*col
        y=82+16*row+int(bottom)*150
        yield day,n,x,y

def calendar_layer(days,mobile):
    rng=random.Random(67)
    grid=[]
    grid.append(place(24,16,scale(2.2,place(7,7,use('orb')))))
    grid.append(label('Botivs2005',69,20,WHITE,3.4))
    if not mobile:
        grid.append(label('SKY PILLAR',291,26,MINT,1.9))
    for index,(num,caption) in enumerate([(1,'1'),(2,'2-3'),(4,'4-7'),(8,'8+')]):
        x=(293+55*index if mobile else 500+89*index)
        grid.append(place(x,31,scale(1 if mobile else 1.36,use(kind(num)))))
        grid.append(label(caption,x+(10 if mobile else 16),25,WHITE,1.6 if mobile else 2))
    for band in [0,150] if mobile else [0]:
        for i,ch in [(1,'M'),(3,'W'),(5,'F')]:
            grid.append(label(ch,18 if mobile else 32,75+band+i*16,BLUE,2,True))
    active=[]
    for d,count,x,y in positions(days,mobile):
        if d.day==1:
            grid.append(label(calendar.month_abbr[d.month],min(x,470) if mobile else x,55+150*(y>200),BLUE,2))
        tooltip=f'<title>{d.isoformat()} · {count} contribution{"s" if count!=1 else ""}</title>'
        if count:
            active.append((x,y,kind(count)))
            marker='<circle r="5.6" fill="#192953" stroke="#88efed" stroke-width="1.4"/>'+use('dot')+'<g class="rest" opacity="0">'+use(kind(count))+'</g>'
        else:
            marker=use('dot',attr=f'opacity="{rng.uniform(.78,.97):.2f}"')
        grid.append(place(x,y,tooltip+marker))
    return ''.join(grid),active

def flights(active,tx,ty):
    n=len(active)
    if not n:
        return '',''
    defs=[]
    objects=[]

    def loop(key,body,delay=0):
        return anim(key,12,12-delay if delay else 0,body,'linear')
    def keyframe(p,x,y,s,a):
        return f'{p:.4f}%{{transform:translate({x:.2f}px,{y:.2f}px) scale({s:.3f});opacity:{a}}}'
    width=520 if tx==224 else 960
    def bound(x): return min(width-22,max(22,x))
    for j,(x,y,style) in enumerate(active):
        lane=j/max(n-1,1)
        bend=(lane-.5)*190
        begin=10+12*lane
        arrive=35+12*lane
        launch=56+10*(1-lane)
        end=81+10*(1-lane)
        arc=[keyframe(0,x,y,1,1)]
        # Each curve has a horizontal departure and a steep arrival at the scanner.
        # Sample in time, retaining subpixel positions between display refreshes.
        for returning in (False,True):
            delta=tx-x
            cx=bound(x+delta*(.56 if returning else .24)+bend*.54)
            cy=y-(39 if returning else 17)
            dx=bound(tx-delta*(.04 if returning else .45)+bend*.86)
            dy=y+(ty-y)*(.34 if returning else .43)
            count=64 if n<50 else 24
            for i in range(count+1):
                v=i/count
                a=1-v if returning else v
                u=a*a*(1.9-.9*a)
                b=1-u
                px=b**3*x+3*b*b*u*cx+3*b*u*u*dx+u**3*tx
                py=b**3*y+3*b*b*u*cy+3*b*u*u*dy+u**3*ty
                size=(1+.53*math.sin(math.pi*u)**.7)*min(1,(1-u)*7)
                p=launch+(end-launch)*v if returning else begin+(arrive-begin)*v
                arc.append(keyframe(p,px,py,size,1 if size>.005 else 0))
        arc.append(keyframe(100,x,y,1,1))
        defs.append(f'@keyframes ball{j}{{'+''.join(arc)+'}')
        defs.append(f'@keyframes roll{j}{{0%,{begin}%{{transform:rotate(0)}}{arrive}%,{launch}%{{transform:rotate(-360deg)}}{end}%,100%{{transform:rotate(0)}}}}')
        orb=loop('roll'+str(j),use(style))
        objects.append(loop('ball'+str(j),orb))
    return ''.join(defs),'<g class="moving" clip-path="url(#clearScreen)">'+''.join(objects)+'</g>'

def sky(days,mobile):
    w,h=(520,710) if mobile else (960,560)
    dx,dy=(-184,150) if mobile else (0,0)
    grid,active=calendar_layer(days,mobile)
    extra,movement=flights(active,254+(154 if mobile else 0)+dx,362+dy)
    gradients=''
    for key,color in [('mint','#63ffe1'),('gold','#ffbc47')]:
        gradients+=f'<radialGradient id="{key}"><stop stop-color="{color}"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    shapes=('<g id="orb">'+ball()+'</g><g id="dot"><path d="M-1 -3h2v2h2v2h-2v2h-2v-2h-2v-2h2z" fill="#6990cb"/></g>')
    shapes+=''.join(f'<g id="orb{i+1}">'+special(i)+'</g>' for i in range(3))
    sx,sy=(207 if mobile else 237),366+dy
    shapes+=f'<clipPath id="clearScreen"><path clip-rule="evenodd" d="M0 0H{w}V{h}H0Z M{sx} {sy}h41v25h-41Z"/></clipPath>'
    shapes+='<clipPath id="swimWindow"><rect width="81" height="75"/></clipPath><clipPath id="below"><rect y="57" width="81" height="28"/></clipPath><clipPath id="surface"><rect width="81" height="57"/></clipPath><clipPath id="dexWindow"><rect width="90" height="68"/></clipPath>'
    shapes+='<clipPath id="dittoFrame"><rect width="64" height="52"/></clipPath>'
    for sprite_name in ('streak','campfire'):
        shapes+=f'<clipPath id="{sprite_name}Frame"><rect width="32" height="32"/></clipPath>'
    shapes+='<clipPath id="sleepFrame"><rect width="88" height="64"/></clipPath>'
    back=rect(0,0,w,h,'#060f24')
    overlay=''
    if mobile:
        gradients+='<linearGradient id="topfade" x2="0" y2="1"><stop stop-color="#08102b"/><stop offset=".52" stop-color="#101e48"/><stop offset=".67" stop-color="#101e48" stop-opacity=".85"/><stop offset="1" stop-color="#101e48" stop-opacity="0"/></linearGradient>'
        overlay=rect(0,0,520,255,'url(#topfade)')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<title>Botivs2005 at Sky Pillar · {len(active)} active days in the past {len(days)} days</title>'
            '<desc>Each ball marks an active day. Northern lights ripple over the lake. Lapras swims, Ditto sways and Snorlax sleeps while the Pokédex collects the balls and returns each to its date.</desc>'
            '<defs><style>'+CSS+extra
            +'</style>'+gradients+glyphs()+shapes+'</defs>'+back+place(dx,dy,scenery(random.Random(41),mobile))+overlay+grid+movement+stats(days,mobile)+'</svg>')

def plate(x,y,w,h,c):
    # Stepped corners keep the panel edges on the pixel grid.
    return place(x,y,f'<path fill="{c}" d="M6 0H{w-6}v3h3v3h3V{h-6}h-3v3h-3v3H6v-3H3v-3H0V6h3V3h3Z"/>')

def badge(i):
    if i==0:
        return scale(1.5,cel('streak',32,32,'fire',1.5))
    if i==1:
        return place(24,24,scale(3,ball().replace('#ff364b','#21e5c4').replace('#b31346','#13829f')))
    return sprite("""
        ..111111111111..
        ..145555555531..
        1114533333323111
        1414533433323141
        1314334543323131
        1314345554323131
        .13133343322131.
        ..113333322211..
        ....13333221....
        .....112211.....
        .......43.......
        ......1431......
        ....11433311....
        ...1555555531...
        ...1222222221...
        ..111111111111..
        """,['#60314a','#ce691e','#ffb627','#ffdf5a','#fff6c1'],3)

def stats(days,mobile):
    total, streak, best = summarize(days)
    w=520 if mobile else 960
    y=614 if mobile else 464
    content=rect(0,y,w,96,'#060f24')
    for i,(num,caption,col,rim,panel) in enumerate([
        (streak,'DAY STREAK','#ffac6e','#aa5361','#312035'),
        (total,'CONTRIBUTIONS','#73ffe0','#288d99','#0d2e40'),
        (best,'BEST STREAK','#ffdc71','#ae803d','#31283a')]):
        width=164 if mobile else 304
        x=(8+170*i if mobile else 12+316*i)
        card=plate(0,0,width,80,rim)+plate(2,2,width-4,76,'#0b152d')
        card+=plate(5,5,width-10,68,'#14223e')
        card+=rect(10,5,width-20,2,'#26395a')+rect(10,73,width-20,2,'#09142b')
        card+=rect(12,0,31,2,col)+rect(width-43,78,31,2,col)
        if mobile:
            card+=place(16,10,scale(.76,badge(i)))
            size=min(3.8,88/(6*len(str(num))-1))
            card+=label(num,100,29-3.5*size,col,size,True)
            card+=label(caption,82,54,'#e4f0ff',1.8,True)
        else:
            card+=plate(12,10,60,60,rim)+plate(14,12,56,56,panel)
            card+=place(18,16,badge(i))
            card+=label(num,89,16,'#07122d',4)
            card+=label(num,89,13,col,4)
            card+=label(caption,89,50,'#dfecff',2)
            for k in range(3):
                card+=place(252+11*k,16,'<path d="M0 13L6 0H12L6 13Z" fill="'+[rim,rim,col][k]+'"/>')
        content+=place(x,y+5,card)
    return content

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--source',type=Path)
    parser.add_argument('--username',default='Botivs2005')
    args=parser.parse_args()
    try:
        days=load_calendar(args.username,args.source)
    except (OSError,ValueError):
        if args.source or not os.getenv('GH_TOKEN'):
            raise
        days=load_graphql(args.username,os.environ['GH_TOKEN'])
    target=ROOT/'charts'
    target.mkdir(exist_ok=True)
    for mobile,suffix in [(False,''),(True,'-mobile')]:
        doc=sky(days,mobile)
        ET.fromstring(doc)
        (target/f'sky{suffix}.svg').write_text(doc,encoding='utf-8')
    print('Total, current and longest streak:',summarize(days))
    
if __name__=='__main__':
    main()
