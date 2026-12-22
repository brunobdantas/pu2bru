#!/usr/bin/env python3
"""Gera a versão sem JavaScript do portal (para o QRZ, que bloqueia scripts).
Saída: <site>/q/{en,pt}/...  Uso: python3 gen.py /home/claude/site"""
import json, math, os, re, sys, shutil, unicodedata, html

SITE = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site'
OUT = os.path.join(SITE, 'q')
D = json.load(open(os.path.join(SITE, 'data.json')))
IT, PINS = D['items'], D['pins']
E = lambda s: html.escape(str(s if s is not None else ''), quote=True)

CO = ['LABRE', 'EPC', 'ERC', 'FT8DMC', 'AGB', 'YB6DXC', 'FT4DMC', 'CDG', 'NDG', 'WRL']
NAMES = {'LABRE': 'LABRE', 'EPC': 'European PSK Club', 'ERC': 'European ROS Club', 'FT8DMC': 'FT8 Digital Mode Club',
         'AGB': 'AGB Digital (Belarus)', 'YB6DXC': 'YB6 DX Club', 'FT4DMC': 'FT4 Digital Mode Club', 'CDG': 'CDG',
         'NDG': 'Natal Digital Group', 'WRL': 'World Radio League'}
CT = ['Europa', 'Ásia', 'África', 'América do Norte e Central', 'América do Sul', 'Oceania']
CTE = {'Europa': 'Europe', 'Ásia': 'Asia', 'África': 'Africa', 'América do Norte e Central': 'North and Central America',
       'América do Sul': 'South America', 'Oceania': 'Oceania'}
MODES_EN = {'Misto': 'Mixed', 'Modos digitais': 'Digital modes'}
WALL = [('LABRE', 'WAB'), ('FT8DMC', 'WPX'), ('FT8DMC', 'WAE'), ('FT8DMC', 'OHCA'), ('FT8DMC', 'WPA'), ('FT8DMC', 'WAC'),
        ('EPC', 'DXDA'), ('EPC', 'CQPSK'), ('FT8DMC', 'WAS'), ('YB6DXC', 'WDMJA'), ('FT8DMC', 'WUSSA')]
PER = 24

T = {
 'pt': dict(map='Mapa', hall='Quadro de honra', coll='Acervo', full='Site completo ↗', other='EN', otherL='en',
            title='PU2BRU — diplomas', rot='RUMO', byHdg='PAÍSES POR RUMO', from_='DE ONDE VIERAM', countries='países',
            farthest='MAIS DISTANTES', award='diploma', awards='diplomas', hint='Clique num ponto do mapa ou num país da lista.',
            hallSub='Os clássicos que todo radioamador conhece, ao lado dos que exigiram mais distância e persistência.',
            all='Todos', clubs='CLUBE', conts='CONTINENTE', noC='Mundial', page='Página', prev='‹ Anterior', next='Próxima ›',
            shown='diplomas', kCountry='País', kCont='Continente', kHdg='Rumo', kDist='Distância', kTop='Nível mais alto',
            certs='Certificados', kPeriod='Período', kMode='Modo', levels='NÍVEIS', site='Site do clube ↗',
            story='Conquistado em {n} etapas, de {a} a {b}.', story1='Conquistado em {a}.', sameC='MAIS DESTE PAÍS',
            back='Voltar ao mapa', worked='Trabalhou PU2BRU?', lotw='Confirmar no LoTW', toTop='↑ Topo', why='POR QUE ESTÁ NO QUADRO', prevA='‹ Diploma anterior', nextA='Próximo diploma ›', tapLv='Toque num nível para ampliar.',
            dirs=['N', 'NE', 'L', 'SE', 'S', 'SO', 'O', 'NO'], loc='pt', world='Mundial', byCont='PAÍSES POR CONTINENTE', bandT='Diplomas conquistados a partir de Brasília', nAw='diplomas', nCt='países', nCo='continentes', nFar='o mais distante', seeHall='Ver o quadro de honra →', zoomEu='Ampliar a Europa', euT='Europa ampliada', sort='ORDEM', byClub='Por clube', az='A–Z', recent='Mais recentes'),
 'en': dict(map='Map', hall='Hall of fame', coll='Collection', full='Full site ↗', other='PT', otherL='pt',
            title='PU2BRU — awards', rot='HEADING', byHdg='COUNTRIES BY HEADING', from_='WHERE THEY CAME FROM', countries='countries',
            farthest='FARTHEST', award='award', awards='awards', hint='Click a dot on the map or a country in the list.',
            hallSub='The classic awards every ham knows, next to the ones that took the most distance and persistence.',
            all='All', clubs='CLUB', conts='CONTINENT', noC='Worldwide', page='Page', prev='‹ Previous', next='Next ›',
            shown='awards', kCountry='Country', kCont='Continent', kHdg='Heading', kDist='Distance', kTop='Highest level',
            certs='Certificates', kPeriod='Period', kMode='Mode', levels='LEVELS', site='Club website ↗',
            story='Earned in {n} steps, from {a} to {b}.', story1='Earned on {a}.', sameC='MORE FROM THIS COUNTRY',
            back='Back to the map', worked='Worked PU2BRU?', lotw='Confirm on LoTW', toTop='↑ Top', why='WHY IT IS IN THE HALL OF FAME', prevA='‹ Previous award', nextA='Next award ›', tapLv='Tap a level to enlarge it.',
            dirs=['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'], loc='en', world='Worldwide', byCont='COUNTRIES BY CONTINENT', bandT='Awards earned from Brasília', nAw='awards', nCt='countries', nCo='continents', nFar='farthest', seeHall='See the hall of fame →', zoomEu='Zoom into Europe', euT='Europe, up close', sort='SORT', byClub='By club', az='A–Z', recent='Most recent'),
}
MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def num(n, L):
    s = f'{int(n):,}'
    return s.replace(',', '.') if L == 'pt' else s


def fd(s, L):
    if not s: return ''
    y, m, d = s[:4], int(s[5:7]), int(s[8:10])
    return f'{d:02d}/{m:02d}/{y}' if L == 'pt' else f'{MON[m-1]} {d}, {y}'


def fx(it, f, L):
    if L == 'en':
        v = it.get({'d': 'de', 'x': 'xe', 'p': 'pe', 'ct': 'cte'}[f])
        if v: return v
    return it.get(f) or ''


def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def dirn(h, L): return T[L]['dirs'][round(h / 45) % 8]


def ML(m, L): return MODES_EN.get(m, m) if L == 'en' else m


def LV(s, L): return s.replace('Misto', 'Mixed') if L == 'en' else s


def pn(p, L): return p['ne'] if L == 'en' else p['name']


def CTL(c, L): return CTE.get(c, c) if L == 'en' else c


PSLUG = {p['name']: slug(p['ne']) for p in PINS}
PIN_OF = {}
for p in PINS:
    for k in p['aw']: PIN_OF[k] = p
BYK = {it['k']: it for it in IT}
ORDER = sorted(IT, key=lambda it: (CO.index(it['c']) if it['c'] in CO else 99, it['a']))
WALLK = []
for c, a in WALL:
    m = [it for it in IT if it['c'] == c and it['a'] == a]
    if m: WALLK.append(m[0]['k'])

CSS = r"""
:root{--night:#FBFAF7;--line:#DCE3E6;--line2:#C3CFD5;--mute:#55646E;--soft:#3B4A54;--ink:#1E2A32;--ipe:#C8312B;--ipeT:#A72720;--paper:#FFFFFF;--wall:#ECE6DA;--sea1:#E6F0F5;--sea2:#C7DDE8;--seaS:#8FB3C6;--land:#A8936A;--ring:#8FB3C6}
*{box-sizing:border-box}html,body{margin:0;background:var(--night);color:var(--ink);font:15px/1.5 'Space Grotesk',system-ui,sans-serif}
a{color:inherit}.mono,.lab{font-family:'Courier Prime','Courier New',monospace}.lab{font-size:12.5px;letter-spacing:.1em;color:#3F4D57;text-transform:uppercase}
header{display:flex;align-items:center;gap:20px;padding:14px 24px;border-bottom:1px solid var(--line);background:var(--night);position:sticky;top:0;z-index:5}
.brand{font-weight:700;font-size:19px;letter-spacing:.02em;text-decoration:none}.brand small{font:400 11px 'Courier Prime',monospace;color:var(--mute);margin-left:8px;letter-spacing:.08em}
header nav{display:flex;gap:4px;flex:1;justify-content:center}header nav a{text-decoration:none;padding:8px 12px;color:var(--soft);border-bottom:2px solid transparent}
header nav a:hover{color:var(--ink)}header nav a.on{color:var(--ink);border-color:var(--ipe)}
.tools{display:flex;gap:10px;align-items:center}.btn{font:700 12px 'Courier Prime',monospace;letter-spacing:.08em;border:1.5px solid var(--ink);padding:7px 11px;text-decoration:none;background:var(--paper)}
.btn:hover{background:var(--ink);color:#fff}.full{font-size:13px;color:var(--ipeT);text-decoration:none;white-space:nowrap}.full:hover{text-decoration:underline}
main{padding:24px;max-width:1400px;margin:0 auto}
h1{font-size:44px;line-height:1.05;margin:6px 0 10px;letter-spacing:-.02em}h2{font-size:26px;margin:4px 0 8px}
.sub{color:var(--soft);max-width:640px;margin:0 0 22px}
/* mapa */
.mapgrid{display:grid;grid-template-columns:210px minmax(0,1fr) 230px;gap:22px;align-items:start}
.plist details{border-top:1px solid var(--line)}.plist details:last-child{border-bottom:1px solid var(--line)}
.plist summary{cursor:pointer;list-style:none;display:flex;justify-content:space-between;padding:10px 6px;font-weight:500}.plist summary::-webkit-details-marker{display:none}
.plist summary::before{content:'+';font-family:'Courier Prime',monospace;margin-right:8px;color:var(--ipe)}.plist details[open] summary::before{content:'–'}
.plist summary span{font-family:'Courier Prime',monospace;color:var(--mute);margin-left:auto}.plist summary:hover{color:var(--ipeT)}
.eul{display:grid;grid-template-columns:1fr 1fr;column-gap:18px}@media (max-width:640px),(pointer:coarse){.eul{grid-template-columns:1fr}}
.ctiles{display:none}
@media (pointer:coarse){
 .mapbox,.zoom,.mapgrid aside .sub{display:none!important}
 .ctiles{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 22px}
 .ctiles a{display:block;text-decoration:none;background:var(--paper);border:1px solid var(--line2);padding:14px 14px 12px;border-left:4px solid var(--ipe)}
 .ctiles a b{display:block;font-size:18px;line-height:1.2}.ctiles a span{display:block;font-family:'Courier Prime',monospace;font-size:13px;color:var(--soft);margin-top:6px}
 .ctiles a:active{background:var(--wall)}
 .plist summary{padding:14px 6px;font-size:17px}.prow{padding:13px 6px;font-size:16px}
 .cty>div:first-child{order:2;margin-top:10px}.cty svg.az{max-width:260px;margin:0 auto}.cty svg.az a{pointer-events:none}.cty.eu>div:first-child{display:none}
 .crumb{padding:11px 16px;font-size:15px}.chip{padding:8px 12px;font-size:14px}
 .lvs{grid-template-columns:repeat(3,1fr)}
}
@media (pointer:coarse) and (min-width:700px){html{zoom:2}}
.band{display:grid;grid-template-columns:1fr auto;gap:10px 24px;align-items:center;background:var(--wall);margin:-24px -24px 22px;padding:18px 24px}
.band h2{font-size:15px;font-weight:500;margin:0 0 8px;color:var(--soft)}.nums{display:flex;gap:26px;flex-wrap:wrap}.nums div b{display:block;font-size:28px;font-weight:700;line-height:1}.nums div span{font-size:13px;color:var(--soft)}
.peek{display:flex;gap:10px;justify-content:flex-end}.peek a{display:block;width:118px;background:#2B2019;padding:5px;box-shadow:0 6px 14px rgba(40,25,10,.25);transition:transform .15s}.peek a:hover{transform:translateY(-3px)}.peek .mat{background:#F4EFE4;padding:4px}
.seeh{font-weight:700;text-decoration:none;color:var(--ipeT);white-space:nowrap}.seeh:hover{text-decoration:underline}
.zoom{display:inline-block;margin:10px auto 0;font-size:13px}.mapbox{text-align:center}
.prow{display:flex;gap:12px;padding:9px 6px;border-bottom:1px solid var(--line);text-decoration:none}.prow:hover{background:var(--paper);color:var(--ipeT)}
.prow .mono{color:var(--mute);font-size:13px;width:38px}.prow b{font-weight:400;flex:1}.prow.on{background:var(--paper);color:var(--ipeT);font-weight:700}
svg.az{width:100%;height:auto;display:block}
svg.az a circle.p{fill:var(--ipe);stroke:#fff;stroke-width:1.2}svg.az .hit{fill:transparent}svg.az .tip{opacity:0;pointer-events:none;transition:opacity .1s}svg.az .tip text{font-family:'Space Grotesk',sans-serif;font-weight:700;fill:#1E2A32;paint-order:stroke;stroke:#fff;stroke-linejoin:round}
svg.az a:hover circle.p,svg.az a:focus circle.p{fill:var(--ink);stroke-width:2.5}
svg.az a.on circle.p{fill:var(--ink)}
.bar{margin:0 0 14px}.bar div{display:flex;justify-content:space-between;font-size:14px}.bar i{display:block;height:5px;background:var(--line);margin-top:5px}.bar i b{display:block;height:100%;background:var(--ink)}
.far a{display:flex;gap:14px;padding:9px 0;border-bottom:1px solid var(--line);text-decoration:none}.far a:hover{color:var(--ipeT)}.far .mono{color:var(--mute);font-size:13px;width:80px}
.big{font-size:36px;font-weight:500;letter-spacing:-.01em}
/* cartões */
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:18px}
.card{text-decoration:none;background:var(--paper);border:1px solid var(--line);display:block;transition:transform .15s,box-shadow .15s}
.card:hover{transform:translateY(-3px);box-shadow:0 10px 24px rgba(30,42,50,.12)}
.thumb{position:relative;aspect-ratio:440/311;overflow:hidden;background:#E6E0D3}
.thumb img{position:absolute;display:block;max-width:none}
.card .t{padding:10px 12px 12px}.card .t b{display:block;font-size:15px;line-height:1.25}.card .t span{display:block;font-size:12px;color:var(--mute);margin-top:4px}
.star{color:var(--ipe)}
.filters{display:flex;flex-wrap:wrap;gap:6px 6px;align-items:center;margin:0 0 10px}.filters .lab{width:96px}
.chip{font-size:13px;padding:5px 10px;border:1px solid var(--line2);text-decoration:none;background:var(--paper)}.chip:hover{border-color:var(--ink)}.chip.on{background:var(--ink);color:#fff;border-color:var(--ink)}
.chip small{color:var(--mute);margin-left:4px}.chip.on small{color:#cfd6da}
.pager{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;margin:26px 0 8px}.pager a,.pager span{min-width:38px;text-align:center;padding:7px 10px;border:1px solid var(--line2);text-decoration:none;font-size:14px;background:var(--paper)}
.pager span{background:var(--ink);color:#fff;border-color:var(--ink)}.pager a:hover{border-color:var(--ink)}
/* parede */
.wallbg{background:var(--wall);margin:0 -24px;padding:30px 24px 40px}
.wall{display:grid;grid-template-columns:repeat(6,1fr);gap:26px 22px;max-width:1300px;margin:0 auto}
.frame{text-decoration:none;display:block}.frame .fr{background:#2B2019;padding:12px;box-shadow:0 14px 28px rgba(40,25,10,.28)}.frame .mat{background:#F4EFE4;padding:12px}
.frame:hover .fr{box-shadow:0 18px 36px rgba(40,25,10,.38)}.frame:hover{transform:translateY(-3px)}.frame{transition:transform .2s}
.lvs a.sel{outline:3px solid var(--ipe);outline-offset:-1px}
.frame .plq{margin:12px auto 0;background:linear-gradient(#D8BD7E,#B99A55);padding:6px 10px;text-align:center;max-width:90%;font-size:12px;color:#3A2C12}
.frame .plq b{display:block;letter-spacing:.08em;font-size:12px}
.w-hero{grid-column:3/5;grid-row:1/3;align-self:center}.w-a{grid-column:1/3;grid-row:1}.w-b{grid-column:5/7;grid-row:1}.w-c{grid-column:1/3;grid-row:2}.w-d{grid-column:5/7;grid-row:2}
.w-s{grid-column:span 2}
/* diploma */
.award{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:30px;align-items:start}
.stage{background:#E6E0D3;border:1px solid var(--line);position:relative}
.stage .lv{display:none;scroll-margin-top:90px}.stage .lv:target{display:block}.stage:not(:has(.lv:target)) .lv.top{display:block}
.stage .lv .thumb{aspect-ratio:440/311}.stage .cap{padding:10px 14px;background:var(--paper);border-top:1px solid var(--line);font-size:14px;display:flex;justify-content:space-between;gap:10px}
.lvs{display:grid;grid-template-columns:repeat(auto-fill,minmax(96px,1fr));gap:8px;margin-top:12px}
.lvs a{text-decoration:none;border:1px solid var(--line);background:var(--paper);display:block}.lvs a:hover{border-color:var(--ink)}
.lvs a .t{font-size:11px;padding:4px 6px;line-height:1.3}.lvs a .t b{display:block;font-size:12px}
.facts{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:var(--line);border:1px solid var(--line);margin:18px 0}
.facts div{background:var(--paper);padding:10px 12px}.facts div:last-child:nth-child(odd){grid-column:1/-1}.facts .lab{font-size:11.5px}.facts b{display:block;font-weight:500;margin-top:2px}
.why{background:#FBF4E6;border-left:3px solid var(--ipe);padding:12px 14px;margin:16px 0}
.navab{display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-top:30px;padding-top:18px;border-top:1px solid var(--line)}
.crumbs{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:0 0 14px}
.crumb{display:inline-flex;align-items:center;gap:8px;font-size:14px;font-weight:600;color:var(--ink);text-decoration:none;border:1.5px solid var(--ink);background:var(--paper);padding:8px 14px}
.crumb::before{content:'←';color:var(--ipe);font-weight:700}.crumb:hover{background:var(--ink);color:#fff}.crumb:hover::before{color:#fff}
.crumb.sec{border-color:var(--line2);font-weight:500}.crumb.sec::before{content:none}.crumb.sec:hover{background:var(--paper);color:var(--ipeT);border-color:var(--ink)}
.crumbs.end{margin:34px 0 0;padding-top:18px;border-top:1px solid var(--line)}
.foot{border-top:1px solid var(--line);margin-top:30px;padding:34px 24px 26px;display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;max-width:1400px;margin-left:auto;margin-right:auto}
.foot h2{margin:0;font-size:30px;letter-spacing:-.02em}.foot .b{display:flex;gap:8px;flex-wrap:wrap;margin-top:16px}
.foot .b a{display:inline-flex;align-items:center;min-height:42px;padding:0 16px;border:1px solid var(--line2);font-weight:600;font-size:14px;text-decoration:none;background:var(--paper)}
.foot .b a:hover{border-color:var(--ink)}.foot .b a:first-child{background:var(--ink);color:#fff;border-color:var(--ink)}
.foot>div:last-child{margin-left:auto}.foot .big{font-size:96px;line-height:.8;font-weight:700;letter-spacing:-.05em;text-align:right}.foot .big i{font-style:normal;color:var(--ipe)}
.foot .sig{font-family:'Courier Prime',monospace;font-size:12px;color:var(--mute);margin-top:14px;text-align:right}
.cty{display:grid;grid-template-columns:minmax(0,420px) minmax(0,1fr);gap:30px;align-items:start}.cty.eu{grid-template-columns:minmax(0,1.6fr) minmax(0,1fr)}

@media (max-width:820px),(pointer:coarse){.mapgrid{grid-template-columns:1fr 1fr}.mapbox{grid-column:1/-1;order:-1;max-width:560px;margin:0 auto;width:100%}}
@media (max-width:700px),(pointer:coarse){.award{grid-template-columns:1fr}}
@media (max-width:900px),(pointer:coarse){.cty,.cty.eu{grid-template-columns:1fr}.wall{grid-template-columns:repeat(2,1fr)}.w-hero,.w-a,.w-b,.w-c,.w-d,.w-s{grid-column:auto;grid-row:auto}.w-hero{grid-column:1/-1}h1{font-size:34px}}
@media (max-width:640px),(pointer:coarse){.band{grid-template-columns:1fr}.peek{justify-content:flex-start}.seeh{justify-self:start!important}}
@media (max-width:640px),(pointer:coarse){.peek a{width:96px}header{flex-wrap:wrap;padding:10px 14px;gap:8px}header nav{order:3;width:100%;justify-content:flex-start}main{padding:16px}.mapgrid{grid-template-columns:1fr}.cards{grid-template-columns:repeat(2,1fr);gap:10px}.filters .lab{width:100%}.wallbg{margin:0 -16px}}
"""


def thumb(it, j, root, lazy=True):
    sc, sr = it['sc'], it['sr']
    c, r = j % sc, j // sc
    return (f'<div class="thumb"><img src="{root}../../img/l/{it["k"]}.jpg" alt="" {"loading=\"lazy\"" if lazy else ""} '
            f'style="width:{sc*100}%;height:{sr*100}%;left:-{c*100}%;top:-{r*100}%"></div>')


LINKS = [('LoTW', 'https://lotw.arrl.org/'), ('QRZ', 'https://www.qrz.com/db/PU2BRU'), ('WRL', 'https://app.worldradioleague.com/profile/PU2BRU'),
         ('eQSL', 'https://www.eqsl.cc/Member.cfm?PU2BRU'), ('Club Log', 'https://clublog.org/dx-dash/PU2BRU?theme=light'), ('HRDLog', 'https://www.hrdlog.net/')]


def footer(L):
    t = T[L]
    b = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{t["lotw"] if n == "LoTW" else n}</a>' for n, u in LINKS)
    return (f'<footer class="foot"><div><h2>{t["worked"]}</h2><div class="b">{b}</div></div>'
            f'<div><div class="big">73<i>.</i></div><div class="sig">PU2BRU · Bruno Oliveira · Brasília, DF · GH64</div></div></footer>')


def page(L, rel, active, title, body, depth):
    root = '../' * depth  # até a pasta do idioma
    t = T[L]
    other = f'{root}../{t["otherL"]}/{rel}'
    nav = ''.join(f'<a href="{root}{h}" class="{"on" if k == active else ""}">{t[k]}</a>'
                  for k, h in (('map', 'index.html'), ('hall', 'hall.html'), ('coll', 'collection/index.html')))
    full = f'https://brunobdantas.github.io/pu2bru/{"#en" if L == "en" else ""}'
    return f'''<!DOCTYPE html><html lang="{"pt-BR" if L == "pt" else "en"}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;700&family=Courier+Prime:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}../q.css?v={CSSV}"></head><body>
<header><a class="brand" href="{root}index.html">PU2BRU<small>GH64 · BRASÍLIA</small></a><nav>{nav}</nav>
<div class="tools"><a class="full" href="{full}" target="_blank" rel="noopener">{t["full"]}</a><a class="btn" href="{other}">{t["other"]}</a></div></header>
<main>{body}</main>{footer(L)}</body></html>'''


def write(L, rel, html_):
    p = os.path.join(OUT, L, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(html_)


def mapsvg(root, sel=None, vb=None, only=None):
    x0, y0, w, h = vb or (0, 0, 880, 880)
    sc = w / 880
    out = [f'<svg class="az" viewBox="{x0:.1f} {y0:.1f} {w:.1f} {h:.1f}" role="img"><defs>'
           '<radialGradient id="oc" cx="440" cy="440" r="430" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#E6F0F5"/><stop offset="1" stop-color="#C7DDE8"/></radialGradient>'
           f'<mask id="lm"><image href="{root}../../img/mask.png" x="0" y="0" width="880" height="880"/></mask>'
           '<radialGradient id="bg" cx="440" cy="440" r="430" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#C8312B" stop-opacity=".45"/><stop offset="1" stop-color="#C8312B" stop-opacity=".05"/></radialGradient></defs>'
           f'<circle cx="440" cy="440" r="430" fill="url(#oc)" stroke="#8FB3C6" stroke-width="{sc:.2f}"/><rect width="880" height="880" mask="url(#lm)" fill="#A8936A" opacity="{.35 if vb else 1}"/>']
    for k in (5000, 10000, 15000):
        r = k / 20015 * 430
        out.append(f'<circle cx="440" cy="440" r="{r:.1f}" fill="none" stroke="#8FB3C6" stroke-width="{sc:.2f}" stroke-dasharray="{2*sc:.2f} {5*sc:.2f}"/>')
        if not vb:  # rótulos no quadrante sudoeste (Pacífico), longe dos pontos
            out.append(f'<text x="{440 - r*.7071 - 4:.1f}" y="{440 + r*.7071 + 13:.1f}" text-anchor="end" font-family="Courier Prime,monospace" font-size="12" fill="#3B4A54">{k//1000}.000 km</text>')
    if sel:
        hh = sel['az']; R = 430; wd = 9 * math.pi / 180; t = (hh - 90) * math.pi / 180
        p1 = (440 + R * math.cos(t - wd), 440 + R * math.sin(t - wd)); p2 = (440 + R * math.cos(t + wd), 440 + R * math.sin(t + wd))
        out.append(f'<path d="M440 440 L{p1[0]:.1f} {p1[1]:.1f} A430 430 0 0 1 {p2[0]:.1f} {p2[1]:.1f} Z" fill="url(#bg)"/>')
        out.append(f'<line x1="440" y1="440" x2="{440 + R*math.cos(t):.1f}" y2="{440 + R*math.sin(t):.1f}" stroke="#C8312B" stroke-width="1.5"/>')
    tips = []
    pins = [p for p in PINS if (only is None or p['ct'] == only)]
    for p in pins:
        i = PINS.index(p)
        rr = (4 + min(len(p['aw']), 8) * .6) * (1 if not vb else max(sc * 1.25, .3))
        on = sel is not None and p['name'] == sel['name']
        out.append(f'<a href="{root}country/{PSLUG[p["name"]]}.html" class="k{i}{" on" if on else ""}"><title>{E(p["_lab"])}</title>'
                   f'<circle class="hit" cx="{p["x"]}" cy="{p["y"]}" r="{max(rr + 7*sc*(1.6 if vb else 1), rr*1.8):.1f}"/><circle class="p" cx="{p["x"]}" cy="{p["y"]}" r="{rr:.1f}" style="stroke-width:{1.2*sc*(1.4 if vb else 1):.2f}"/></a>')
        fs = 15 * sc * (1.5 if vb else 1)
        ty = p['y'] - rr - 6 * sc * (2 if vb else 1)
        anchor = 'end' if p['x'] > x0 + w * .8 else ('start' if p['x'] < x0 + w * .2 else 'middle')
        tips.append(f'<g class="tip t{i}"><text x="{p["x"]}" y="{ty:.1f}" text-anchor="{anchor}" font-size="{fs:.1f}" stroke-width="{4*sc*(2 if vb else 1):.1f}">{E(p["_lab"])} · {len(p["aw"])}</text></g>')
    if sel:
        out.append(f'<circle cx="{sel["x"]}" cy="{sel["y"]}" r="13" fill="none" stroke="#1E2A32" stroke-width="2"/>')
    out.append('<circle cx="440" cy="440" r="7" fill="#1E2A32"/><circle cx="440" cy="440" r="14" fill="none" stroke="#1E2A32" stroke-opacity=".4"/>')
    out.append(''.join(tips) + '</svg>')
    return ''.join(out)


def card(it, L, root):
    p = PIN_OF.get(it['k'])
    star = '<span class="star">★ </span>' if it['k'] in WALLK else ''
    sub = ' · '.join(x for x in [it['c'], LV(it.get('top') or '', L), (pn(p, L) if p else '')] if x)
    return (f'<a class="card" href="{root}award/{it["k"]}.html">{thumb(it, it["ti"], root)}'
            f'<div class="t"><b>{star}{E(it.get("nm") or it["a"])}</b><span>{E(sub)}</span></div></a>')


def build(L):
    t = T[L]
    for p in PINS: p['_lab'] = pn(p, L)
    # ---------- mapa ----------
    root = ''
    cnt = {c: [0, 0] for c in CT}
    for p in PINS:
        if p['ct'] in cnt: cnt[p['ct']][0] += 1; cnt[p['ct']][1] += len(p['aw'])
    mx = max(v[1] for v in cnt.values())
    det = ''
    for c in sorted(CT, key=lambda c: -cnt[c][0]):
        ps = sorted([p for p in PINS if p['ct'] == c], key=lambda p: (p['az'], pn(p, L)))
        rows = ''.join(f'<a class="prow" href="country/{PSLUG[p["name"]]}.html"><span class="mono">{p["az"]:03d}°</span><b>{E(pn(p, L))}</b><span class="mono">{len(p["aw"])}</span></a>' for p in ps)
        det += f'<details><summary>{E(CTL(c, L))}<span>{len(ps)}</span></summary>{rows}</details>'
    bars = ''.join(f'<div class="bar"><div><a href="collection/c-{slug(CTE[c])}-1.html">{E(CTL(c, L))}</a><span class="mono">{v[0]} {t["countries"]} · {v[1]}</span></div><i><b style="width:{v[1]/mx*100:.1f}%"></b></i></div>' for c, v in cnt.items())
    far = ''.join(f'<a href="country/{PSLUG[p["name"]]}.html"><span class="mono">{num(p["km"], L)} km</span>{E(pn(p, L))}</a>' for p in sorted(PINS, key=lambda p: -p['km'])[:6])
    peek = ''.join(f'<a href="award/{k}.html" title="{E(BYK[k]["nm"])}"><div class="mat">{thumb(BYK[k], BYK[k]["ti"], root, lazy=False)}</div></a>' for k in WALLK[:3])
    farkm = max(p['km'] for p in PINS)
    band = f'''<section class="band"><div><h2>{t["bandT"]}</h2><div class="nums"><div><b>{len(IT)}</b><span>{t["nAw"]}</span></div><div><b>{len(PINS)}</b><span>{t["nCt"]}</span></div><div><b>6</b><span>{t["nCo"]}</span></div><div><b>{num(farkm, L)} km</b><span>{t["nFar"]}</span></div></div></div>
<div class="peek">{peek}</div><a class="seeh" href="hall.html" style="grid-column:1/-1;justify-self:end">{t["seeHall"]}</a></section>'''
    tiles = ''.join(f'<a href="collection/c-{slug(CTE[c])}-1.html"><b>{E(CTL(c, L))}</b><span>{cnt[c][0]} {t["countries"]} · {cnt[c][1]} {t["awards"]}</span></a>' for c in sorted(CT, key=lambda c: -cnt[c][1]))
    nw = len([it for it in IT if not it.get('ct')])
    tiles += f'<a href="collection/c-none-1.html"><b>{t["world"]}</b><span>{nw} {t["awards"]}</span></a>'
    body = f'''{band}<div class="ctiles">{tiles}</div><div class="mapgrid"><div><div class="lab">{t["byCont"]} · {len(PINS)}</div><div class="plist" style="margin-top:10px">{det}</div></div>
<div class="mapbox">{mapsvg(root)}<a class="btn zoom" href="europe.html">⊕ {t["zoomEu"]}</a></div>
<aside><div class="lab">{t["from_"]}</div><div class="big">{len(PINS)} {t["countries"]}</div><p class="sub" style="font-size:14px">{t["hint"]}</p>{bars}
<div class="lab" style="margin-top:24px">{t["farthest"]}</div><div class="far">{far}</div></aside></div>'''
    write(L, 'index.html', page(L, 'index.html', 'map', t['title'], body, 0))

    # ---------- Europa ampliada ----------
    eu = [p for p in PINS if p['ct'] == 'Europa']
    xs = [p['x'] for p in eu]; ys = [p['y'] for p in eu]
    pad = 14; bx0, by0, bx1, by1 = min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad
    side = max(bx1 - bx0, by1 - by0); cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2
    vb = (cx - side / 2, cy - side / 2, side, side)
    rows = ''.join(f'<a class="prow" href="country/{PSLUG[p["name"]]}.html"><span class="mono">{p["az"]:03d}°</span><b>{E(pn(p, L))}</b><span class="mono">{len(p["aw"])}</span></a>' for p in sorted(eu, key=lambda p: pn(p, L)))
    cr = f'<a class="crumb" href="index.html">{t["back"]}</a>'
    body = f'''<nav class="crumbs">{cr}</nav><div class="cty eu"><div>{mapsvg(root, vb=vb, only='Europa')}</div>
<div><div class="lab">{len(eu)} {t["countries"]}</div><h1>{t["euT"]}</h1><p class="sub">{t["hint"]}</p><div class="plist eul">{rows}</div></div></div><nav class="crumbs end">{cr}</nav>'''
    write(L, 'europe.html', page(L, 'europe.html', 'map', f'{t["euT"]} — PU2BRU', body, 0))

    # ---------- países ----------
    root = '../'
    for p in PINS:
        its = [BYK[k] for k in p['aw'] if k in BYK]
        cards = ''.join(card(it, L, root) for it in its)
        cr = f'<a class="crumb" href="../index.html">{t["back"]}</a>' + (f'<a class="crumb sec" href="../europe.html">{t["euT"]}</a>' if p['ct'] == 'Europa' else '')
        body = f'''<nav class="crumbs">{cr}</nav><div class="cty"><div>{mapsvg(root, sel=p)}</div>
<div><div class="lab">{p["az"]:03d}° {dirn(p["az"], L)} · {num(p["km"], L)} km · {E(CTL(p["ct"], L))}</div><h1>{E(pn(p, L))}</h1>
<p class="sub">{len(its)} {t["awards"] if len(its) != 1 else t["award"]}</p><div class="cards">{cards}</div></div></div><nav class="crumbs end">{cr}</nav>'''
        write(L, f'country/{PSLUG[p["name"]]}.html', page(L, f'country/{PSLUG[p["name"]]}.html', 'map', f'{pn(p, L)} — PU2BRU', body, 1))

    # ---------- quadro de honra ----------
    root = ''
    cls = ['w-hero', 'w-a', 'w-b', 'w-c', 'w-d', 'w-s', 'w-s', 'w-s', 'w-s', 'w-s', 'w-s']
    # ordem de grade: hero no centro (linhas 1-2), a/b na linha 1, c/d na linha 2, WAC + 5 pequenos abaixo
    fr = []
    for i, k in enumerate(WALLK):
        it = BYK[k]
        cap = fx(it, 'x', L)
        fr.append(f'<a class="frame {cls[i]}" href="award/{k}.html"><div class="fr"><div class="mat">{thumb(it, it["ti"], root, lazy=False)}</div></div>'
                  f'<div class="plq"><b>{E(" · ".join(x for x in [it["a"], LV(it.get("top") or "", L)] if x))}</b>{E(cap)}</div></a>')
    body = f'''<h1>{t["hall"]}</h1><p class="sub">{t["hallSub"]}</p><div class="wallbg"><div class="wall">{"".join(fr)}</div></div>'''
    write(L, 'hall.html', page(L, 'hall.html', 'hall', f'{t["hall"]} — PU2BRU', body, 0))

    # ---------- acervo ----------
    root = '../'
    groups = [('all', t['all'], ORDER)]
    groups += [(f'k-{slug(c)}', c, [it for it in ORDER if it['c'] == c]) for c in CO]
    groups += [(f'c-{slug(CTE[c])}', CTL(c, L), [it for it in ORDER if it.get('ct') == c]) for c in CT]
    groups += [('c-none', t['noC'], [it for it in ORDER if not it.get('ct')])]
    srt = [('az', t['az'], sorted(IT, key=lambda it: (it.get('nm') or it['a']).lower())),
           ('recent', t['recent'], sorted(IT, key=lambda it: it.get('d2') or it.get('dt') or '', reverse=True))]

    def filt(cur):
        a = f'<div class="filters"><span class="lab">{t["sort"]}</span><a class="chip {"on" if cur == "all" else ""}" href="all-1.html">{t["byClub"]}</a><a class="chip {"on" if cur == "az" else ""}" href="az-1.html">{t["az"]}</a><a class="chip {"on" if cur == "recent" else ""}" href="recent-1.html">{t["recent"]}</a></div>'
        a += f'<div class="filters"><span class="lab">{t["clubs"]}</span><a class="chip {"on" if cur in ("all", "az", "recent") else ""}" href="all-1.html">{t["all"]}<small>{len(ORDER)}</small></a>'
        for g, lab, its in groups[1:11]:
            a += f'<a class="chip {"on" if cur == g else ""}" href="{g}-1.html">{E(lab)}<small>{len(its)}</small></a>'
        a += f'</div><div class="filters"><span class="lab">{t["conts"]}</span>'
        for g, lab, its in groups[11:]:
            a += f'<a class="chip {"on" if cur == g else ""}" href="{g}-1.html">{E(lab)}<small>{len(its)}</small></a>'
        return a + '</div>'

    for g, lab, its in groups + srt:
        n = max(1, math.ceil(len(its) / PER))
        for pg in range(1, n + 1):
            chunk = its[(pg - 1) * PER: pg * PER]
            pager = ''
            if n > 1:
                pager = '<div class="pager">' + (f'<a href="{g}-{pg-1}.html">{t["prev"]}</a>' if pg > 1 else '')
                pager += ''.join(f'<span>{i}</span>' if i == pg else f'<a href="{g}-{i}.html">{i}</a>' for i in range(1, n + 1))
                pager += (f'<a href="{g}-{pg+1}.html">{t["next"]}</a>' if pg < n else '') + '</div>'
            body = (f'<h1>{t["coll"]}</h1><p class="sub">{len(its)} {t["shown"]}{" · " + E(lab) if g not in ("all",) else ""}{f" · {t["page"]} {pg}/{n}" if n > 1 else ""}</p>'
                    f'{filt(g)}<div class="cards" style="margin-top:18px">{"".join(card(it, L, root) for it in chunk)}</div>{pager}')
            write(L, f'collection/{g}-{pg}.html', page(L, f'collection/{g}-{pg}.html', 'coll', f'{t["coll"]} — PU2BRU', body, 1))
    shutil.copy(os.path.join(OUT, L, 'collection/all-1.html'), os.path.join(OUT, L, 'collection/index.html'))
    # ---------- diplomas ----------
    root = '../'
    for idx, it in enumerate(ORDER):
        k = it['k']; p = PIN_OF.get(k)
        Ls = it.get('L') or []
        n = len(Ls)
        dated = [l for l in Ls if l[1]]
        lvs, stage = '', ''
        for j, (lab, d, no) in enumerate(Ls):
            meta = ' · '.join(x for x in [fd(d, L), (f'#{no}' if no else '')] if x)
            stage += (f'<div class="lv{" top" if j == it["ti"] else ""}" id="l{j}">{thumb(it, j, root, lazy=False)}'
                      f'<div class="cap"><b>{E(LV(lab, L))}</b><span class="mono">{E(meta)}</span></div></div>')
            lvs += f'<a href="#l{j}" class="lvl{j}">{thumb(it, j, root)}<div class="t"><b>{E(LV(lab, L))}</b>{E(fd(d, L))}</div></a>'
        if len(dated) > 1:
            story = t['story'].format(n=n, a=fd(it.get('d1'), L), b=fd(it.get('d2'), L))
        elif dated:
            story = t['story1'].format(a=fd(dated[0][1], L))
        else:
            story = ''
        span = f'{fd(it.get("d1"), L)} – {fd(it.get("d2"), L)}' if it.get('d1') and it.get('d2') and it['d1'] != it['d2'] else fd(it.get('d1') or it.get('dt'), L)
        facts = [(t['kCountry'], pn(p, L) if p else (fx(it, 'p', L) or t['world'])), (t['kCont'], CTL(it.get('ct'), L) if it.get('ct') else ''),
                 (t['kHdg'], f'{p["az"]:03d}° {dirn(p["az"], L)}' if p else ''), (t['kDist'], f'{num(p["km"], L)} km' if p else ''),
                 (t['kTop'], LV(it.get('top') or '', L)), (t['certs'], str(n)), (t['kPeriod'], span or ''), (t['kMode'], ML(it.get('m') or '', L))]
        facts = [(a_, b_) for a_, b_ in facts if b_]
        fh = ''.join(f'<div><span class="lab">{E(a)}</span><b>{E(b)}</b></div>' for a, b in facts)
        why = f'<div class="why"><div class="lab">★ {t["why"]}</div>{E(fx(it, "x", L))}</div>' if k in WALLK else ''
        more = ''
        if p:
            oth = [BYK[x] for x in p['aw'] if x != k and x in BYK][:4]
            if oth:
                more = f'<div class="lab" style="margin:28px 0 10px">{t["sameC"]} · <a href="../country/{PSLUG[p["name"]]}.html">{E(pn(p, L))}</a></div><div class="cards">{"".join(card(o, L, root) for o in oth)}</div>'
        pv, nx = ORDER[idx - 1], ORDER[(idx + 1) % len(ORDER)]
        desc = fx(it, 'd', L)
        xtxt = fx(it, 'x', L) if k not in WALLK else ''
        site = f'<p><a class="full" href="{E(it["site"])}" target="_blank" rel="noopener">{t["site"]}</a></p>' if it.get('site') else ''
        sel_css = ''.join(f'.award:has(#l{j}:target) .lvl{j}{{outline:3px solid var(--ipe);outline-offset:-1px}}' for j in range(n))
        sel_css += f'.award:not(:has(.lv:target)) .lvl{it["ti"]}{{outline:3px solid var(--ipe);outline-offset:-1px}}'
        crumbs = (f'<a class="crumb" href="../country/{PSLUG[p["name"]]}.html">{E(pn(p, L))}</a>' if p else '') + f'<a class="crumb{" sec" if p else ""}" href="../collection/k-{slug(it["c"])}-1.html">{E(NAMES.get(it["c"], it["c"]))}</a>'
        body = f'''<style>{sel_css}</style><nav class="crumbs">{crumbs}</nav>
<div class="award" style="margin-top:12px"><div><div class="stage">{stage}</div>{f'<div class="lab" style="margin-top:16px">{t["levels"]} · {n} — {t["tapLv"]}</div><div class="lvs">{lvs}</div>' if n > 1 else ''}</div>
<div><div class="lab">{E(it["c"])} · {E(it["a"])}</div><h1>{E(it.get("nm") or it["a"])}</h1><p class="sub">{E(desc)}</p>{f'<p>{E(xtxt)}</p>' if xtxt else ''}
<p class="mono" style="font-size:13px;color:var(--soft)">{E(story)}</p>{why}<div class="facts">{fh}</div>{site}</div></div>{more}
<div class="navab"><nav class="crumbs" style="margin:0">{crumbs}</nav><div style="display:flex;gap:8px"><a class="btn" href="{pv["k"]}.html">{t["prevA"]}</a><a class="btn" href="{nx["k"]}.html">{t["nextA"]}</a></div></div>'''
        write(L, f'award/{k}.html', page(L, f'award/{k}.html', '', f'{it.get("nm") or it["a"]} — PU2BRU', body, 1))


if __name__ == '__main__':
    import hashlib
    TIPCSS = ''.join(f'.az:has(.k{i}:hover) .t{i},.az:has(.k{i}:focus) .t{i},.az:has(.k{i}.on) .t{i}{{opacity:1}}' for i in range(len(PINS)))
    CSSV = hashlib.md5((CSS + TIPCSS).encode()).hexdigest()[:8]
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    open(os.path.join(OUT, 'q.css'), 'w').write(CSS + TIPCSS)
    open(os.path.join(OUT, 'index.html'), 'w').write('<!DOCTYPE html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=en/index.html"><a href="en/index.html">PU2BRU</a>')
    for L in ('en', 'pt'): build(L)
    print(sum(len(f) for _, _, f in os.walk(OUT)), 'arquivos')
