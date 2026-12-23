#!/usr/bin/env python3
"""Biografia nativa do QRZ (sem iframe, sem JavaScript, sem SVG, sem @import).
Gera <site>/qrz/bio.html e <site>/qrz/preview.html.  Uso: python3 gen_bio.py /home/claude/site"""
import sys, os
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site']
import gen
from gen import E, IT, PINS, BYK, ORDER, WALLK, PIN_OF, CO, NAMES, CT, CTE, num, fd, fx, LV

SITE = sys.argv[1]
OUT = os.path.join(SITE, 'qrz')
BASE = 'https://brunobdantas.github.io/pu2bru/'
os.makedirs(OUT, exist_ok=True)


def bi(en, pt):
    if en == pt: return E(en)
    return f'<span class="en">{E(en)}</span><span class="pt">{E(pt)}</span>'


def qlink(path): return f'{BASE}q/en/{path}'


def crop(it, j, lazy=True):
    sc, sr = it['sc'], it['sr']
    c, r = j % sc, j // sc
    return (f'<span class="pb-cr"><img src="{BASE}img/l/{it["k"]}.jpg" alt=""{" loading=\"lazy\"" if lazy else ""} '
            f'style="width:{sc*100}%;height:{sr*100}%;left:-{c*100}%;top:-{r*100}%"></span>')


RECENT = sorted(IT, key=lambda it: it.get('d2') or it.get('dt') or '', reverse=True)
CNT = {c: [p for p in PINS if p['ct'] == c] for c in CT}
CORDER = sorted(CT, key=lambda c: -sum(len(p['aw']) for p in CNT[c]))


def hero():
    farkm = max(p['km'] for p in PINS)
    stats = [(str(len(IT)), 'awards', 'diplomas'), (str(len(PINS)), 'countries', 'países'),
             ('6', 'continents', 'continentes'), (f'{num(farkm, "en")}', 'km · farthest QSO', 'km · QSO mais distante')]
    st = ''.join(f'<div><b>{v}</b><small>{bi(a, b)}</small></div>' for v, a, b in stats)
    return f'''<div class="pb-hero"><div class="pb-hin">
<div class="pb-bar"><span class="pb-live"><i>&#9679;</i> {bi("On the air from Brasília", "No ar de Brasília")}</span>
<span class="pb-lang"><label for="pbL1">EN</label><label for="pbL2">PT</label></span></div>
<div class="pb-call">PU2BRU</div>
<div class="pb-loc">Bruno Oliveira &nbsp;·&nbsp; Brasília, DF &nbsp;·&nbsp; GH64 &nbsp;·&nbsp; 15.8°S 47.9°W</div>
<p class="pb-lead">{bi("Digital-mode DXer from the heart of Brazil. Every certificate on this page was earned from Brasília, one contact at a time.",
                      "DXista de modos digitais no coração do Brasil. Cada certificado desta página foi conquistado de Brasília, um contato por vez.")}</p>
<div class="pb-stats">{st}</div>
<div class="pb-cta"><a class="pb-b1" href="{BASE}" target="_blank" rel="noopener">{bi("Open the interactive map", "Abrir o mapa interativo")} &#8599;</a>
<a class="pb-b2" href="https://lotw.arrl.org/" target="_blank" rel="noopener">{bi("Confirm on LoTW", "Confirmar no LoTW")}</a></div>
</div></div>'''


def ticker():
    items = []
    for it in RECENT[:18]:
        p = PIN_OF.get(it['k'])
        items.append(f'<span><b>{E(it["a"])}</b> {E(it.get("nm") or it["a"])}{" · " + E(LV(it["top"], "en")) if it.get("top") else ""}{" · " + E(p["ne"]) if p else ""}</span>')
    row = ''.join(items)
    return f'<div class="pb-tick"><div class="pb-tl">{bi("Latest", "Recentes")}</div><div class="pb-tw"><div class="pb-tt">{row}{row}</div></div></div>'


def tabs():
    t = [('pbT1', 'Hall of fame', 'Quadro de honra', str(len(WALLK))), ('pbT2', 'By continent', 'Por continente', '6'),
         ('pbT3', 'Full collection', 'Acervo completo', str(len(IT)))]
    return '<div class="pb-tabs">' + ''.join(f'<label for="{i}">{bi(a, b)}<em>{n}</em></label>' for i, a, b, n in t) + '</div>'


def hall():
    frames, panels, mob = [], [], []
    for n, k in enumerate(WALLK):
        it = BYK[k]; p = PIN_OF.get(k)
        top = LV(it.get('top') or '', 'en')
        frames.append(f'<label for="pbH{n}" class="pb-f pb-f{n}"><span class="pb-fr">{crop(it, it["ti"], lazy=False)}</span>'
                      f'<span class="pb-plq"><b>{E(it["a"])}</b>{(" " + E(top)) if top else ""}</span></label>')
        Ls = it.get('L') or []
        facts = [(bi('Club', 'Clube'), E(NAMES.get(it['c'], it['c']))),
                 (bi('Country', 'País'), bi(p['ne'], p['name']) if p else bi(fx(it, 'p', 'en') or 'Worldwide', fx(it, 'p', 'pt') or 'Mundial'))]
        if top: facts.append((bi('Highest level', 'Nível mais alto'), bi(top, it['top'])))
        facts.append((bi('Certificates', 'Certificados'), str(len(Ls))))
        if it.get('d1'):
            dd = it.get('d2') or it['d1']
            facts.append((bi('Earned', 'Conquistado'), bi(fd(dd, 'en'), fd(dd, 'pt'))))
        fh = ''.join(f'<div><small>{a}</small><b>{b}</b></div>' for a, b in facts)
        lv = ''
        if len(Ls) > 1:
            lv = '<div class="pb-lvs">' + ''.join(f'<span>{crop(it, j)}<em>{E(LV(l[0], "en"))}</em></span>' for j, l in enumerate(Ls[:12])) + '</div>'
        why = f'<p class="pb-why">{bi(fx(it, "x", "en"), fx(it, "x", "pt"))}</p>'
        btn = f'<a class="pb-b2" href="{qlink(f"award/{k}.html")}" target="_blank" rel="noopener">{bi("Every level and date", "Todos os níveis e datas")} &#8599;</a>'
        panels.append(f'''<div class="pb-hd pb-hd{n}"><div class="pb-hdimg"><span class="pb-fr">{crop(it, it["ti"], lazy=n > 0)}</span></div><div class="pb-hdtx">
<small class="pb-k">{E(it["c"])} &nbsp;·&nbsp; {E(it["a"])}</small><h3>{E(it.get("nm") or it["a"])}</h3><p class="pb-d">{bi(fx(it, "d", "en"), fx(it, "d", "pt"))}</p>{why}
<div class="pb-facts">{fh}</div>{btn}</div>{lv}</div>''')
        mob.append(f'<details class="pb-hm"{" open" if n == 0 else ""}><summary><span class="pb-fr">{crop(it, it["ti"], lazy=n > 1)}</span>'
                   f'<span class="pb-plq"><b>{E(it["a"])}</b>{(" " + E(top)) if top else ""}</span></summary>'
                   f'<div class="pb-hmx"><h3>{E(it.get("nm") or it["a"])}</h3><p class="pb-d">{bi(fx(it, "d", "en"), fx(it, "d", "pt"))}</p>{why}{btn}</div></details>')
    return f'''<div class="pb-pane pb-p1"><div class="pb-wallbg"><div class="pb-sec"><small class="pb-k">{bi("The wall", "A parede")}</small>
<h2>{bi("The frames that hang in the best spot", "Os quadros que ficam no melhor lugar")}</h2>
<p>{bi("The classics every ham knows, next to the ones that took the most distance and persistence. Click a frame.",
      "Os clássicos que todo radioamador conhece, ao lado dos que exigiram mais distância e persistência. Clique num quadro.")}</p></div>
<div class="pb-wall">{"".join(frames)}</div><div class="pb-hmob">{"".join(mob)}</div></div>{"".join(panels)}</div>'''


def meter(frac):
    return f'<span class="pb-m"><span style="width:{max(frac, .02)*100:.1f}%"></span></span>'


def continents():
    mx = max(sum(len(p['aw']) for p in CNT[c]) for c in CT)
    lists = []
    for c in CORDER:
        ps = sorted(CNT[c], key=lambda p: (-len(p['aw']), p['ne']))
        naw = sum(len(p['aw']) for p in ps)
        top3 = ', '.join(p['ne'] for p in ps[:3])
        rows = []
        for p in ps:
            aws = [BYK[k] for k in p['aw'] if k in BYK]
            li = ''.join(f'<li><a href="{qlink(f"award/{a["k"]}.html")}" target="_blank" rel="noopener">{E(a.get("nm") or a["a"])}</a><em>{E(a["c"])}{" · " + E(LV(a.get("top") or "", "en")) if a.get("top") else ""}</em></li>' for a in aws)
            rows.append(f'<details class="pb-cty"><summary><b>{bi(p["ne"], p["name"])}</b><em>{p["az"]:03d}° · {num(p["km"], "en")} km</em><span class="pb-n">{len(aws)}</span></summary><ul>{li}</ul></details>')
        lists.append(f'''<details class="pb-ct"><summary><span class="pb-ctn">{bi(CTE[c], c)}</span>{meter(naw / mx)}<span class="pb-ctv"><b>{naw}</b> {bi("awards", "diplomas")} · <b>{len(ps)}</b> {bi("countries", "países")}</span></summary>
<div class="pb-ctin"><p class="pb-mute">{bi("Most awards: ", "Mais diplomas: ")}{E(top3)}</p><div class="pb-ctl">{"".join(rows)}</div></div></details>''')
    world = [it for it in ORDER if not it.get('ct')]
    li = ''.join(f'<li><a href="{qlink(f"award/{a["k"]}.html")}" target="_blank" rel="noopener">{E(a.get("nm") or a["a"])}</a><em>{E(a["c"])}</em></li>' for a in world)
    lists.append(f'<details class="pb-ct"><summary><span class="pb-ctn">{bi("Worldwide", "Mundiais")}</span>{meter(len(world) / mx)}<span class="pb-ctv"><b>{len(world)}</b> {bi("awards", "diplomas")}</span></summary><div class="pb-ctin"><ul class="pb-wl">{li}</ul></div></details>')
    return f'''<div class="pb-pane pb-p2"><div class="pb-sec"><small class="pb-k">{bi("Signal report by continent", "Relatório de sinal por continente")}</small>
<h2>{bi("147 countries, heard from Brasília", "147 países, ouvidos de Brasília")}</h2><p>{bi("Open a continent, then a country, to see every award earned there.", "Abra um continente e depois um país para ver todos os diplomas conquistados lá.")}</p></div>
<div class="pb-cts">{"".join(lists)}</div></div>'''


def collection():
    def cardh(it, lazy=True):
        p = PIN_OF.get(it['k'])
        sub = ' · '.join(x for x in [LV(it.get('top') or '', 'en'), p['ne'] if p else ''] if x)
        return (f'<a class="pb-card" href="{qlink(f"award/{it["k"]}.html")}" target="_blank" rel="noopener">{crop(it, it["ti"], lazy)}'
                f'<b>{E(it.get("nm") or it["a"])}</b><em>{E(sub)}</em></a>')
    rec = ''.join(cardh(it, lazy=False) for it in RECENT[:8])
    clubs = []
    mx = max(len([i for i in IT if i['c'] == c]) for c in CO)
    for c in CO:
        its = [it for it in ORDER if it['c'] == c]
        if not its: continue
        clubs.append(f'<details class="pb-club"><summary><span class="pb-ctn">{E(NAMES.get(c, c))}</span>{meter(len(its) / mx)}<span class="pb-ctv"><b>{len(its)}</b> · {E(c)}</span></summary><div class="pb-grid">{"".join(cardh(it) for it in its)}</div></details>')
    return f'''<div class="pb-pane pb-p3"><div class="pb-sec"><small class="pb-k">{bi("Fresh from the clubs", "Recém-chegados dos clubes")}</small><h2>{bi("Latest certificates", "Certificados mais recentes")}</h2></div>
<div class="pb-grid pb-rec">{rec}</div>
<div class="pb-sec" style="margin-top:20px"><small class="pb-k">{bi("The whole collection", "O acervo inteiro")}</small><h2>{bi("By club", "Por clube")}</h2><p>{bi("Open a club to browse every certificate.", "Abra um clube para ver todos os certificados.")}</p></div>{"".join(clubs)}</div>'''


def footer():
    links = [('QRZ', 'https://www.qrz.com/db/PU2BRU'), ('WRL', 'https://app.worldradioleague.com/profile/PU2BRU'),
             ('eQSL', 'https://www.eqsl.cc/Member.cfm?PU2BRU'), ('Club Log', 'https://clublog.org/dx-dash/PU2BRU?theme=light'), ('HRDLog', 'https://www.hrdlog.net/')]
    b = f'<a class="pb-b1" href="https://lotw.arrl.org/" target="_blank" rel="noopener">{bi("Confirm on LoTW", "Confirmar no LoTW")}</a>' + ''.join(
        f'<a class="pb-b2" href="{u}" target="_blank" rel="noopener">{E(n)}</a>' for n, u in links)
    return f'''<div class="pb-foot"><div class="pb-fl"><small class="pb-k">QSL</small><h2>{bi("Worked PU2BRU?", "Trabalhou PU2BRU?")}</h2>
<p>{bi("Every QSO goes to LoTW, QRZ, Club Log, eQSL, WRL and HRDLog. Always glad to confirm.", "Todo QSO vai para LoTW, QRZ, Club Log, eQSL, WRL e HRDLog. Sempre feliz em confirmar.")}</p><div class="pb-fb">{b}</div></div>
<div class="pb-73">73<i>.</i></div></div>
<div class="pb-full"><a href="{BASE}" target="_blank" rel="noopener">{bi("Full interactive portal: azimuthal map, antenna rotor, every certificate", "Portal interativo completo: mapa azimutal, rotor de antena, todos os certificados")} &#8599;</a></div>'''


CSS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bio.css')).read()


def build():
    nH = len(WALLK)
    css = CSS.replace('BASEqrz/', BASE + 'qrz/')
    css += ''.join(f'#pbH{n}:checked~.pb-in .pb-hd{n}{{display:grid}}#pbH{n}:checked~.pb-in label[for=pbH{n}] .pb-fr{{box-shadow:0 22px 40px rgba(0,0,0,.6),0 0 0 2px var(--red)}}' for n in range(nH))
    radios = ('<input class="pb-r" type="radio" name="pbL" id="pbL1" checked><input class="pb-r" type="radio" name="pbL" id="pbL2">'
              + ''.join(f'<input class="pb-r" type="radio" name="pbT" id="pbT{i}"{" checked" if i == 1 else ""}>' for i in range(1, 4))
              + ''.join(f'<input class="pb-r" type="radio" name="pbH" id="pbH{n}"{" checked" if n == 0 else ""}>' for n in range(nH)))
    html_ = (f'<style>{css}</style><div class="pb">{radios}<div class="pb-in">{hero()}{ticker()}{tabs()}'
             f'{hall()}{continents()}{collection()}{footer()}</div></div>')
    open(os.path.join(OUT, 'bio.html'), 'w').write(html_)
    open(os.path.join(OUT, 'preview.html'), 'w').write(
        '<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Prévia da biografia QRZ — PU2BRU</title></head>'
        '<body style="margin:0;background:#eef1f5;font-family:Arial"><div style="max-width:780px;margin:20px auto;background:#fff;padding:5px">' + html_ + '</div></body></html>')
    print('bio.html', len(html_) // 1024, 'KB')


build()
