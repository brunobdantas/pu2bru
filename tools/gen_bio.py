#!/usr/bin/env python3
"""Página nativa para a biografia do QRZ (sem iframe, sem JavaScript).
Gera <site>/qrz/bio.html (fragmento para colar na biografia) e <site>/qrz/map-base.svg (fundo do mapa, renderizado em PNG à parte).
Uso: python3 gen_bio.py /home/claude/site"""
import sys, os, math, json
sys.argv = [sys.argv[0], sys.argv[1] if len(sys.argv) > 1 else '/home/claude/site']
import gen
from gen import E, IT, PINS, BYK, ORDER, WALLK, PIN_OF, PSLUG, CO, NAMES, CT, CTE, num, fd, fx, pn, CTL, LV, ML, dirn, slug

SITE = sys.argv[1]
OUT = os.path.join(SITE, 'qrz')
BASE = 'https://brunobdantas.github.io/pu2bru/'
os.makedirs(OUT, exist_ok=True)


def bi(en, pt):
    """texto bilíngue"""
    if en == pt: return E(en)
    return f'<span class="en">{E(en)}</span><span class="pt">{E(pt)}</span>'


def biH(en, pt):  # já em HTML
    return f'<span class="en">{en}</span><span class="pt">{pt}</span>'


def qlink(path, L='en'):
    return f'{BASE}q/{L}/{path}'


def crop(it, j, lazy=True):
    sc, sr = it['sc'], it['sr']
    c, r = j % sc, j // sc
    return (f'<span class="pb-cr"><img src="{BASE}img/l/{it["k"]}.jpg" alt=""{" loading=\"lazy\"" if lazy else ""} '
            f'style="width:{sc*100}%;height:{sr*100}%;left:-{c*100}%;top:-{r*100}%"></span>')


# ---------- fundo do mapa (oceano, terra, anéis) ----------
def base_svg():
    o = ['<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 880 880" width="880" height="880"><defs>'
         '<radialGradient id="oc" cx="440" cy="440" r="430" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#EEF5F8"/><stop offset="1" stop-color="#C7DDE8"/></radialGradient>'
         f'<mask id="lm"><image href="{BASE}img/mask.png" x="0" y="0" width="880" height="880"/></mask></defs>'
         '<circle cx="440" cy="440" r="430" fill="url(#oc)" stroke="#8FB3C6"/><rect width="880" height="880" mask="url(#lm)" fill="#A8936A"/>']
    for k in (5000, 10000, 15000):
        r = k / 20015 * 430
        o.append(f'<circle cx="440" cy="440" r="{r:.1f}" fill="none" stroke="#7FA6BA" stroke-dasharray="2 5"/>')
        o.append(f'<text x="{440 - r*.7071 - 4:.1f}" y="{440 + r*.7071 + 13:.1f}" text-anchor="end" font-family="Courier New,monospace" font-size="12" fill="#3B4A54">{k//1000}.000 km</text>')
    for lab, x, y in (('N', 440, 24), ('S', 440, 870), ('E', 866, 444), ('W', 14, 444)):
        o.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Arial" font-weight="700" font-size="14" fill="#55646E">{lab}</text>')
    o.append('</svg>')
    return ''.join(o)


# ---------- partes ----------
def hero():
    farkm = max(p['km'] for p in PINS)
    stats = [(str(len(IT)), 'awards', 'diplomas'), (str(len(PINS)), 'countries', 'países'), ('6', 'continents', 'continentes'),
             (f'{num(farkm, "en")} km', 'farthest contact', 'contato mais distante')]
    st = ''.join(f'<div><b>{v}</b><small>{bi(a, b)}</small></div>' for v, a, b in stats)
    return f'''<div class="pb-hero">
<div class="pb-top"><div class="pb-id"><span class="pb-call">PU2BRU</span><span class="pb-loc">Bruno Oliveira · Brasília, DF · GH64</span></div>
<div class="pb-lang"><label for="pbL1">EN</label><label for="pbL2">PT</label></div></div>
<p class="pb-lead">{bi("Digital-mode DXer from the heart of Brazil. Every award below was earned from Brasília, contact by contact.",
                      "DXista de modos digitais no coração do Brasil. Cada diploma abaixo foi conquistado de Brasília, contato a contato.")}</p>
<div class="pb-stats">{st}</div></div>'''


def tabs():
    t = [('pbT1', 'Hall of fame', 'Quadro de honra'), ('pbT2', 'World map', 'Mapa-múndi'), ('pbT3', 'By continent', 'Por continente'), ('pbT4', 'Full collection', 'Acervo completo')]
    return '<div class="pb-tabs">' + ''.join(f'<label for="{i}">{bi(a, b)}</label>' for i, a, b in t) + '</div>'


def hall():
    frames, panels = [], []
    for n, k in enumerate(WALLK):
        it = BYK[k]; p = PIN_OF.get(k)
        cls = 'pb-f pb-hero-f' if n == 0 else 'pb-f'
        frames.append(f'<label for="pbH{n}" class="{cls}"><span class="pb-fr">{crop(it, it["ti"], lazy=False)}</span>'
                      f'<span class="pb-plq"><b>{E(it["a"])}</b>{E(LV(it.get("top") or "", "en"))}</span></label>')
        Ls = it.get('L') or []
        dated = [l for l in Ls if l[1]]
        facts = []
        facts.append((bi('Club', 'Clube'), E(NAMES.get(it['c'], it['c']))))
        facts.append((bi('Country', 'País'), bi(pn(p, 'en'), pn(p, 'pt')) if p else bi(fx(it, 'p', 'en') or 'Worldwide', fx(it, 'p', 'pt') or 'Mundial')))
        if it.get('top'): facts.append((bi('Highest level', 'Nível mais alto'), bi(LV(it['top'], 'en'), it['top'])))
        facts.append((bi('Certificates', 'Certificados'), str(len(Ls))))
        if it.get('d1') and it.get('d2'):
            facts.append((bi('Period', 'Período'), biH(f'{fd(it["d1"], "en")} – {fd(it["d2"], "en")}' if it['d1'] != it['d2'] else fd(it['d1'], 'en'),
                                                       f'{fd(it["d1"], "pt")} – {fd(it["d2"], "pt")}' if it['d1'] != it['d2'] else fd(it['d1'], 'pt'))))
        fh = ''.join(f'<div><small>{a}</small><b>{b}</b></div>' for a, b in facts)
        lv = ''
        if len(Ls) > 1:
            lv = '<div class="pb-lvs">' + ''.join(f'<span>{crop(it, j)}<em>{E(LV(l[0], "en"))}</em></span>' for j, l in enumerate(Ls[:12])) + '</div>'
            if len(Ls) > 12: lv += f'<p class="pb-mute">+{len(Ls)-12}</p>'
        panels.append(f'''<div class="pb-hd pb-hd{n}"><div class="pb-hdimg">{crop(it, it["ti"], lazy=n > 0)}</div><div class="pb-hdtx">
<small class="pb-k">{E(it["c"])} · {E(it["a"])}</small><h3>{E(it.get("nm") or it["a"])}</h3><p>{bi(fx(it, "d", "en"), fx(it, "d", "pt"))}</p>
<p class="pb-why">★ {bi(fx(it, "x", "en"), fx(it, "x", "pt"))}</p><div class="pb-facts">{fh}</div>
<a class="pb-btn" href="{qlink(f"award/{k}.html")}" target="_blank" rel="noopener">{bi("All levels and dates ↗", "Todos os níveis e datas ↗")}</a></div>{lv}</div>''')
    mob = []
    for n, k in enumerate(WALLK):
        it = BYK[k]; p = PIN_OF.get(k)
        mob.append(f'<details class="pb-hm"{" open" if n == 0 else ""}><summary><span class="pb-fr">{crop(it, it["ti"], lazy=n > 1)}</span><span class="pb-plq"><b>{E(it["a"])}</b>{E(LV(it.get("top") or "", "en"))}</span></summary>'
                   f'<div class="pb-hmx"><h3>{E(it.get("nm") or it["a"])}</h3><p>{bi(fx(it, "d", "en"), fx(it, "d", "pt"))}</p><p class="pb-why">★ {bi(fx(it, "x", "en"), fx(it, "x", "pt"))}</p>'
                   f'<a class="pb-btn" href="{qlink(f"award/{k}.html")}" target="_blank" rel="noopener">{bi("All levels and dates ↗", "Todos os níveis e datas ↗")}</a></div></details>')
    return f'''<div class="pb-pane pb-p1"><div class="pb-hmob">{"".join(mob)}</div><p class="pb-intro">{bi("The classics every ham knows, next to the ones that took the most distance and persistence. Tap a frame.",
                                                              "Os clássicos que todo radioamador conhece, ao lado dos que exigiram mais distância e persistência. Toque num quadro.")}</p>
<div class="pb-wall">{"".join(frames)}</div>{"".join(panels)}</div>'''


def worldmap():
    dots = []
    for i, p in enumerate(PINS):
        rr = 4.5 + min(len(p['aw']), 8) * .65
        side = 'r' if p['x'] > 700 else ('l' if p['x'] < 180 else 'c')
        dots.append(f'<a class="pb-dot pb-s{side}" href="{qlink("country/" + PSLUG[p["name"]] + ".html")}" target="_blank" rel="noopener" '
                    f'style="left:{p["x"]/8.8:.2f}%;top:{p["y"]/8.8:.2f}%;width:{rr*2/8.8:.2f}%"><span>{bi(p["ne"], p["name"])} · {len(p["aw"])}</span></a>')
    svg = (f'<div class="pb-map"><img src="{BASE}qrz/map-base.png" alt="">{"".join(dots)}<div class="pb-qth">&nbsp;</div></div>')
    far = sorted(PINS, key=lambda p: -p['km'])[:5]
    fr = ''.join(f'<li><b>{num(p["km"], "en")} km</b>{bi(p["ne"], p["name"])}<em>{p["az"]:03d}°</em></li>' for p in far)
    return f'''<div class="pb-pane pb-p2"><p class="pb-intro">{bi("An azimuthal map centred on Brasília: straight lines from the centre are the true short-path headings. Hover a dot for the country, click it for its awards.",
                                                              "Mapa azimutal centrado em Brasília: as retas que saem do centro são os rumos reais de caminho curto. Passe o mouse num ponto para ver o país e clique para ver os diplomas.")}</p>
<div class="pb-mapwrap">{svg}<div class="pb-far"><small class="pb-k">{bi("Farthest", "Mais distantes")}</small><ol>{fr}</ol>
<a class="pb-btn" href="{BASE}" target="_blank" rel="noopener">{bi("Interactive map with antenna rotor ↗", "Mapa interativo com rotor de antena ↗")}</a></div></div></div>'''


def continents():
    cnt = {c: [p for p in PINS if p['ct'] == c] for c in CT}
    out = []
    for c in sorted(CT, key=lambda c: -sum(len(p['aw']) for p in cnt[c])):
        ps = sorted(cnt[c], key=lambda p: (-len(p['aw']), p['ne']))
        naw = sum(len(p['aw']) for p in ps)
        rows = []
        for p in ps:
            aws = [BYK[k] for k in p['aw'] if k in BYK]
            li = ''.join(f'<li><a href="{qlink(f"award/{a["k"]}.html")}" target="_blank" rel="noopener">{E(a.get("nm") or a["a"])}</a><em>{E(a["c"])}{" · " + E(LV(a.get("top") or "", "en")) if a.get("top") else ""}</em></li>' for a in aws)
            rows.append(f'<details class="pb-cty"><summary><b>{bi(p["ne"], p["name"])}</b><em>{p["az"]:03d}° · {num(p["km"], "en")} km</em><span class="pb-n">{len(aws)}</span></summary><ul>{li}</ul></details>')
        out.append(f'<details class="pb-ct"><summary><b>{bi(CTE[c], c)}</b><em>{len(ps)} {bi("countries", "países")} · {naw} {bi("awards", "diplomas")}</em></summary><div class="pb-ctin">{"".join(rows)}</div></details>')
    world = [it for it in ORDER if not it.get('ct')]
    li = ''.join(f'<li><a href="{qlink(f"award/{a["k"]}.html")}" target="_blank" rel="noopener">{E(a.get("nm") or a["a"])}</a><em>{E(a["c"])}</em></li>' for a in world)
    out.append(f'<details class="pb-ct"><summary><b>{bi("Worldwide", "Mundiais")}</b><em>{len(world)} {bi("awards", "diplomas")}</em></summary><div class="pb-ctin"><ul class="pb-wl">{li}</ul></div></details>')
    return f'''<div class="pb-pane pb-p3"><p class="pb-intro">{bi("Open a continent, then a country, to see every award earned there.", "Abra um continente e depois um país para ver todos os diplomas conquistados lá.")}</p>{"".join(out)}</div>'''


def collection():
    recent = sorted(IT, key=lambda it: it.get('d2') or it.get('dt') or '', reverse=True)[:8]
    def cardh(it, lazy=True):
        p = PIN_OF.get(it['k'])
        sub = ' · '.join(x for x in [LV(it.get('top') or '', 'en'), p['ne'] if p else ''] if x)
        return (f'<a class="pb-card" href="{qlink(f"award/{it["k"]}.html")}" target="_blank" rel="noopener">{crop(it, it["ti"], lazy)}'
                f'<b>{E(it.get("nm") or it["a"])}</b><em>{E(sub)}</em></a>')
    rec = ''.join(cardh(it, lazy=False) for it in recent)
    clubs = []
    for c in CO:
        its = [it for it in ORDER if it['c'] == c]
        if not its: continue
        clubs.append(f'<details class="pb-club"><summary><b>{E(NAMES.get(c, c))}</b><em>{E(c)}</em><span class="pb-n">{len(its)}</span></summary><div class="pb-grid">{"".join(cardh(it) for it in its)}</div></details>')
    return f'''<div class="pb-pane pb-p4"><small class="pb-k">{bi("Latest", "Mais recentes")}</small><div class="pb-grid pb-rec">{rec}</div>
<small class="pb-k" style="margin-top:22px">{bi("By club — open one to browse its certificates", "Por clube — abra um para ver os certificados")}</small>{"".join(clubs)}</div>'''


def footer():
    links = [('LoTW', 'https://lotw.arrl.org/'), ('QRZ', 'https://www.qrz.com/db/PU2BRU'), ('WRL', 'https://app.worldradioleague.com/profile/PU2BRU'),
             ('eQSL', 'https://www.eqsl.cc/Member.cfm?PU2BRU'), ('Club Log', 'https://clublog.org/dx-dash/PU2BRU?theme=light'), ('HRDLog', 'https://www.hrdlog.net/')]
    b = ''.join(f'<a href="{u}" target="_blank" rel="noopener">{bi("Confirm on LoTW", "Confirmar no LoTW") if n == "LoTW" else E(n)}</a>' for n, u in links)
    return f'''<div class="pb-foot"><div><h3>{bi("Worked PU2BRU?", "Trabalhou PU2BRU?")}</h3><p>{bi("All QSOs are uploaded to LoTW, QRZ, Club Log, eQSL, WRL and HRDLog. Glad to confirm.", "Todos os QSOs vão para LoTW, QRZ, Club Log, eQSL, WRL e HRDLog. Confirmo com prazer.")}</p><div class="pb-fb">{b}</div></div>
<div class="pb-73">73<i>.</i></div></div>
<p class="pb-full"><a href="{BASE}" target="_blank" rel="noopener">{bi("Open the full interactive portal ↗", "Abrir o portal interativo completo ↗")}</a></p>'''


CSS = r"""
.pb-guard{display:block}
.pb{--ink:#1E2A32;--soft:#3B4A54;--mute:#55646E;--line:#DCE3E6;--line2:#C3CFD5;--ipe:#C8312B;--ipeT:#A72720;--paper:#fff;--bg:#FBFAF7;--wall:#ECE6DA;
 font:15px/1.5 'Space Grotesk',Inter,system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif;color:var(--ink);background:var(--bg);text-align:left;margin:0;position:relative;min-height:100vh}
.pb *{box-sizing:border-box}.pb p{margin:0}.pb h3{margin:0}
.pb a{color:inherit!important;text-decoration:none!important}
.pb img{border:0!important;max-width:none!important;box-shadow:none!important;padding:0!important;margin:0!important;border-radius:0!important}
.pb-r{display:none!important}
.pb .pt{display:none}#pbL2:checked~.pb-in .en{display:none}#pbL2:checked~.pb-in .pt{display:inline}
.pb label{cursor:pointer}
.pb-k{display:block;font:700 11.5px 'Courier Prime','Courier New',monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--soft);margin-bottom:10px}
.pb-mute{color:var(--mute);font-size:13px}
/* abertura */
.pb-hero{background:var(--ink);color:#fff;padding:26px 26px 22px}
.pb-top{display:flex;justify-content:space-between;align-items:flex-start;gap:16px}
.pb-call{display:block;font-size:44px;font-weight:700;letter-spacing:-.02em;line-height:1}
.pb-loc{display:block;font:13px 'Courier Prime','Courier New',monospace;letter-spacing:.06em;color:#B9C4CB;margin-top:8px}
.pb-lang{display:flex;border:1px solid #5B6B75}.pb-lang label{font:700 12px 'Courier Prime',monospace;padding:7px 11px;color:#B9C4CB}
#pbL1:checked~.pb-in .pb-lang label[for=pbL1],#pbL2:checked~.pb-in .pb-lang label[for=pbL2]{background:#fff;color:var(--ink)}
.pb-lead{font-size:17px;line-height:1.45;color:#E4E9EC;max-width:560px;margin-top:16px!important}
.pb-stats{display:grid;grid-template-columns:repeat(4,auto);justify-content:start;gap:8px 34px;margin-top:20px;padding-top:18px;border-top:1px solid #3A4852}
.pb-stats b{display:block;font-size:30px;font-weight:700;line-height:1.05}.pb-stats small{font-size:13px;color:#B9C4CB}
/* abas */
.pb-tabs{display:flex;gap:2px;background:var(--ink);padding:0 18px;overflow-x:auto}
.pb-tabs label{padding:13px 16px 12px;font-weight:500;color:#B9C4CB;border-bottom:3px solid transparent;white-space:nowrap}
.pb-tabs label:hover{color:#fff}
#pbT1:checked~.pb-in label[for=pbT1],#pbT2:checked~.pb-in label[for=pbT2],#pbT3:checked~.pb-in label[for=pbT3],#pbT4:checked~.pb-in label[for=pbT4]{color:#fff;border-bottom-color:var(--ipe);font-weight:700}
.pb-pane{display:none;padding:24px 26px 30px}
#pbT1:checked~.pb-in .pb-p1,#pbT2:checked~.pb-in .pb-p2,#pbT3:checked~.pb-in .pb-p3,#pbT4:checked~.pb-in .pb-p4{display:block}
.pb-intro{color:var(--soft);font-size:15px;max-width:640px;margin-bottom:18px!important}
.pb-btn{display:inline-block;margin-top:16px;font-weight:700;font-size:14px;border:1.5px solid var(--ink);padding:9px 14px;background:var(--paper)}
.pb-btn:hover{background:var(--ink);color:#fff!important}
/* recorte das folhas */
.pb-cr{display:block;position:relative;overflow:hidden;aspect-ratio:440/311;background:#E6E0D3}
.pb-cr img{position:absolute!important;display:block}
/* quadro de honra */
.pb-wall{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;background:var(--wall);padding:20px;margin:0 -26px}
.pb-f{display:block;transition:transform .15s}.pb-f:hover{transform:translateY(-3px)}
.pb-fr{display:block;background:#2B2019;padding:7px;box-shadow:0 8px 18px rgba(40,25,10,.28)}
.pb-fr .pb-cr{outline:6px solid #F4EFE4;outline-offset:-6px}
.pb-hero-f{grid-column:span 2;grid-row:span 2}.pb-wall .pb-f:nth-last-child(2){grid-column:2}
.pb-plq{display:block;margin:9px auto 0;background:linear-gradient(#D8BD7E,#B99A55);color:#3A2C12;font-size:11px;text-align:center;padding:3px 6px;width:max-content;max-width:100%}
.pb-plq b{margin-right:5px;letter-spacing:.06em}
.pb-hd{display:none;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:22px;margin-top:22px;background:var(--paper);border:1px solid var(--line);border-top:4px solid var(--ipe);padding:20px}
.pb-hd h3{font-size:26px;line-height:1.15;letter-spacing:-.01em;margin:2px 0 8px}
.pb-why{background:#FBF4E6;padding:9px 12px;margin-top:12px!important;font-size:14px}
.pb-facts{display:grid;grid-template-columns:1fr 1fr;gap:10px 16px;margin-top:14px}.pb-facts small{display:block;font:700 10.5px 'Courier Prime',monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}.pb-facts b{font-weight:500}
.pb-lvs{grid-column:1/-1;display:grid;grid-template-columns:repeat(6,1fr);gap:8px}.pb-lvs em{display:block;font-style:normal;font-size:11px;color:var(--soft);margin-top:3px}
.pb-hmob{display:none}
.pb-hm{border:0!important;margin:0 0 22px}.pb .pb-hm>summary{display:block;padding:0}.pb .pb-hm>summary::before{content:none}.pb-hm .pb-plq{font-size:13px}
.pb-hmx{background:var(--paper);border:1px solid var(--line);border-top:4px solid var(--ipe);padding:16px;margin-top:12px}.pb-hmx h3{font-size:22px;margin-bottom:6px}
/* mapa */
.pb-mapwrap{display:grid;grid-template-columns:minmax(0,1fr) 220px;gap:24px;align-items:start}
.pb-map{position:relative;width:100%;aspect-ratio:1/1}.pb-map img{display:block;width:100%!important;height:auto!important;position:static!important}
.pb-dot{position:absolute;aspect-ratio:1/1;transform:translate(-50%,-50%);z-index:1;border-radius:50%;background:var(--ipe);border:1.5px solid #fff;box-sizing:border-box}
.pb-dot::before{content:'';position:absolute;inset:-60%;}
.pb-dot span{display:none;position:absolute;bottom:130%;left:50%;transform:translateX(-50%);white-space:nowrap;background:var(--ink);color:#fff;font:700 12.5px 'Space Grotesk',Arial,sans-serif;padding:4px 8px;pointer-events:none}
.pb-sr span{left:auto;right:0;transform:none}.pb-sl span{left:0;transform:none}
.pb-dot:hover{z-index:5;background:var(--ink);transform:translate(-50%,-50%) scale(1.3)}.pb-dot:hover span{display:block}
.pb-qth{position:absolute;left:50%;top:50%;width:1.7%;aspect-ratio:1/1;border-radius:50%;background:var(--ink);transform:translate(-50%,-50%);box-shadow:0 0 0 5px rgba(30,42,50,.18);font-size:0;line-height:0;overflow:hidden}
.pb-far ol{list-style:none;margin:0;padding:0}.pb-far li{display:grid;grid-template-columns:auto 1fr auto;gap:10px;padding:9px 0;border-bottom:1px solid var(--line);font-size:14px}
.pb-far li b{font:700 13px 'Courier Prime',monospace}.pb-far li em{font:12px 'Courier Prime',monospace;color:var(--mute);font-style:normal}
/* continentes */
.pb details{border-top:1px solid var(--line)}.pb details:last-of-type{border-bottom:1px solid var(--line)}
.pb summary{list-style:none;display:flex;align-items:baseline;gap:12px;padding:13px 4px;cursor:pointer}.pb summary::-webkit-details-marker{display:none}
.pb summary::before{content:'+';font:700 16px 'Courier Prime',monospace;color:var(--ipe);width:12px}.pb details[open]>summary::before{content:'–'}
.pb summary:hover b{color:var(--ipeT)}
.pb summary em{font:13px 'Courier Prime',monospace;color:var(--mute);font-style:normal}
.pb summary .pb-n{margin-left:auto;font:700 13px 'Courier Prime',monospace;background:var(--wall);padding:2px 8px}
.pb-ct>summary b{font-size:19px}
.pb-ctin{padding:0 0 12px 24px}.pb-cty{border-top:1px dashed var(--line2)!important;border-bottom:0!important}.pb-cty summary{padding:10px 4px}
.pb-cty ul,.pb-wl{list-style:none;margin:0 0 10px;padding:0 0 0 24px;columns:2;column-gap:24px}
.pb-cty li,.pb-wl li{break-inside:avoid;padding:4px 0;font-size:14px}.pb-cty li a,.pb-wl li a{font-weight:500;border-bottom:1px solid var(--line2)}.pb-cty li a:hover,.pb-wl li a:hover{color:var(--ipeT)!important}
.pb-cty li em,.pb-wl li em{display:block;font:11.5px 'Courier Prime',monospace;color:var(--mute);font-style:normal}
/* acervo */
.pb-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;padding:6px 0 16px}
.pb-card{display:block;background:var(--paper);border:1px solid var(--line);transition:transform .15s,box-shadow .15s}.pb-card:hover{transform:translateY(-2px);box-shadow:0 8px 18px rgba(30,42,50,.12)}
.pb-card b{display:block;font-size:13px;line-height:1.25;padding:8px 9px 0}.pb-card em{display:block;font-style:normal;font-size:11.5px;color:var(--mute);padding:3px 9px 9px}
.pb-club>summary b{font-size:17px}
/* rodapé */
.pb-foot{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap;border-top:1px solid var(--line);padding:26px}
.pb-foot h3{font-size:28px;letter-spacing:-.02em}.pb-foot p{color:var(--soft);font-size:14px;margin-top:6px!important;max-width:420px}
.pb-fb{display:flex;flex-wrap:wrap;gap:7px;margin-top:14px}.pb-fb a{border:1px solid var(--line2);background:var(--paper);padding:9px 13px;font-weight:700;font-size:13.5px}.pb-fb a:hover{border-color:var(--ink)}
.pb-fb a:first-child{background:var(--ink);color:#fff!important;border-color:var(--ink)}
.pb-73{margin-left:auto;font-size:88px;font-weight:700;line-height:.8;letter-spacing:-.05em}.pb-73 i{font-style:normal;color:var(--ipe)}
.pb-full{text-align:center;padding:0 0 22px}.pb-full a{font-weight:700;color:var(--ipeT)!important;border-bottom:1px solid currentColor}
/* larguras menores */
@media (max-width:720px){.pb-wall{grid-template-columns:repeat(2,1fr)}.pb-wall .pb-f:nth-last-child(2){grid-column:auto}.pb-hd{grid-template-columns:1fr}.pb-lvs{grid-template-columns:repeat(3,1fr)}
 .pb-mapwrap{grid-template-columns:1fr}.pb-grid{grid-template-columns:repeat(2,1fr)}.pb-stats{grid-template-columns:repeat(2,auto)}.pb-cty ul,.pb-wl{columns:1}}
/* telas de toque: o QRZ encolhe a página inteira no celular */
@media (pointer:coarse) and (min-width:600px){.pb{zoom:1.9;min-height:0}}
@media (pointer:coarse){.pb-p1 .pb-intro,.pb-wall,.pb-hd{display:none!important}.pb-hmob{display:block}.pb-tabs{display:grid;grid-template-columns:1fr 1fr;padding:0 8px}.pb-tabs label{text-align:center}.pb-wall{grid-template-columns:repeat(2,1fr)}.pb-wall .pb-f:nth-last-child(2){grid-column:auto}.pb-hd{grid-template-columns:1fr}.pb-lvs{grid-template-columns:repeat(3,1fr)}
 .pb-mapwrap{grid-template-columns:1fr}.pb-grid{grid-template-columns:repeat(2,1fr)}.pb-stats{grid-template-columns:repeat(2,auto)}.pb-cty ul,.pb-wl{columns:1}
 .pb-dot{pointer-events:none}.pb-tabs label{padding:14px 12px}.pb-call{font-size:38px}}
"""


def build():
    nH = len(WALLK)
    css = CSS
    css += ''.join(f'#pbH{n}:checked~.pb-in .pb-hd{n}{{display:grid}}#pbH{n}:checked~.pb-in label[for=pbH{n}] .pb-fr{{outline:3px solid var(--ipe);outline-offset:3px}}' for n in range(nH))
    radios = ('<input class="pb-r" type="radio" name="pbL" id="pbL1" checked><input class="pb-r" type="radio" name="pbL" id="pbL2">'
              + ''.join(f'<input class="pb-r" type="radio" name="pbT" id="pbT{i}"{" checked" if i == 1 else ""}>' for i in range(1, 5))
              + ''.join(f'<input class="pb-r" type="radio" name="pbH" id="pbH{n}"{" checked" if n == 0 else ""}>' for n in range(nH)))
    html_ = (f'<style>{css}</style><div class="pb">{radios}<div class="pb-in">{hero()}{tabs()}'
             f'{hall()}{worldmap()}{continents()}{collection()}{footer()}</div></div>')
    open(os.path.join(OUT, 'bio.html'), 'w').write(html_)
    open(os.path.join(OUT, 'map-base.svg'), 'w').write(base_svg())
    # página de pré-visualização: simula a biografia do QRZ
    open(os.path.join(OUT, 'preview.html'), 'w').write(
        '<!DOCTYPE html><html><head><meta charset="utf-8"><title>Prévia da biografia QRZ</title></head><body style="margin:0;background:#eef1f5">'
        '<div style="max-width:780px;margin:20px auto;background:#fff;padding:5px">' + html_ + '</div></body></html>')
    print('bio.html', len(html_) // 1024, 'KB')


build()
