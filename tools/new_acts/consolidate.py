"""Render a consolidated reference PDF from a data.json entry (dict)."""
import re, html, asyncio, sys, json
from playwright.async_api import async_playwright

CSS = """
@page{size:A4;margin:18mm 17mm 18mm 17mm}
body{font-family:'DejaVu Serif',Georgia,serif;font-size:10.6pt;line-height:1.42;color:#111}
h1{font-size:15pt;text-align:center;margin:0 0 4px}
.sub{text-align:center;font-size:9.5pt;color:#333;margin-bottom:10px}
.box{border:1px solid #999;padding:8px 10px;font-size:9pt;margin:10px 0 14px;background:#f6f6f2}
.box b{display:block;margin-bottom:3px}
.chap{font-weight:bold;text-align:center;margin:16px 0 6px;font-size:11pt;text-transform:uppercase}
.u{margin:9px 0 4px;page-break-inside:auto}
.uh{font-weight:bold}
p{margin:3px 0;text-align:justify}
.l0{margin-left:0}.l1{margin-left:0}.l2{margin-left:22px}.l3{margin-left:44px}.sub1{margin-left:22px}
.l3.sub1{margin-left:44px}
.ins{background:#eef6ea}
sup{font-size:7pt;color:#7a3b00;font-weight:bold}
.fn{font-size:8.4pt;color:#333;border-top:1px solid #bbb;margin:4px 0 8px;padding-top:3px}
.fn div{margin:1px 0}
table{border-collapse:collapse;width:100%;font-size:8.6pt;margin:5px 0}
td,th{border:1px solid #777;padding:2px 4px;vertical-align:top;white-space:pre-line}
.form{font-size:9.6pt;margin:4px 0 4px 0}
.foot{font-size:8pt;color:#555;margin-top:18px;border-top:1px solid #999;padding-top:6px}
"""

def esc(s): return html.escape(s, quote=False)

def rich(t):
    t = esc(t)
    # ⟦n⟧[text] -> <sup>n</sup><span class=ins>[text]</span>  (nested allowed)
    for _ in range(4):
        t = re.sub(r'⟦(\d+)⟧\[((?:(?!⟦)[^\[\]]|\[[^\[\]]*\])*)\]', r'<sup>\1</sup><span class="ins">[\2]</span>', t)
    return t

def render(d, extra_note=''):
    gz = [p for p in d['pdfs'] if p['gz']]
    out = [f"<h1>{esc(d['title'])}</h1><div class='sub'>Consolidated text prepared for EPR Rules Search · {esc(d['upto'])}</div>"]
    out.append("<div class='box'><b>Notifications consolidated in this text</b>" + ''.join(f"<div>{i+1}. {esc(p['t'])}</div>" for i, p in enumerate(gz)) +
               "<div style='margin-top:5px'>Text inserted or substituted by an amendment is shaded and enclosed in square brackets; the superscript number leads to a note giving the amending notification and, where relevant, the earlier text. Only the Gazette of India copies are authentic; this compilation is for reference.</div>" + (f"<div>{esc(extra_note)}</div>" if extra_note else '') + "</div>")
    chap = None
    for u in d['units']:
        if u.get('chapter') and u['chapter'] != chap:
            chap = u['chapter']; out.append(f"<div class='chap'>{esc(chap)}</div>")
        if u['kind'] == 'preamble':
            out.append("<div class='u'>" + ''.join(f"<p>{rich(p['text'])}</p>" for p in u['paras'] if p['t'] == 'p') + "</div>")
            continue
        if u['kind'] == 'form':
            out.append(f"<div class='form'><b>{esc(u['no'])}</b> – {esc(u['title'])}. <i>{esc(u.get('desc',''))}</i> [Format as published in the Gazette, page {u['pdf']['page']} of the notification copy.]</div>")
            continue
        lab = '' if u['kind'] != 'rule' else (u['no'] + '. ' if u['no'] else '')
        head = f"{esc(u['no'])} – " if u['kind'] == 'schedule' else lab
        body = []
        first = True
        for p in u['paras']:
            if p['t'] == 'tbl':
                rows = p['rows']
                body.append('<table>' + ''.join('<tr>' + ''.join(f"<td>{rich(c)}</td>" for c in r) + '</tr>' for r in rows) + '</table>'); continue
            cls = f"l{p.get('lvl',0)}" + (' sub1' if p.get('sub') else '')
            if first and u['kind'] == 'rule':
                body.append(f"<p class='{cls}'><span class='uh'>{esc(head)}{rich(u['title'])}.—</span> {rich(p['text'])}</p>"); first = False
            else:
                body.append(f"<p class='{cls}'>{rich(p['text'])}</p>")
        if first:
            body.insert(0, f"<p><span class='uh'>{esc(head)}{rich(u['title'])}</span>{(' <i>(' + esc(u['see']) + ')</i>') if u.get('see') else ''}</p>")
        fn = ''
        if u['fns']:
            fn = "<div class='fn'>" + ''.join(f"<div><sup>{n}</sup> {esc(d['notes'].get(n,''))}</div>" for n in u['fns']) + "</div>"
        out.append("<div class='u'>" + ''.join(body) + fn + "</div>")
    out.append(f"<div class='foot'>Compiled from the Gazette of India copies listed above. In case of any difference, the Gazette text prevails.</div>")
    return f"<!DOCTYPE html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{''.join(out)}</body></html>"

async def to_pdf(htm, path, title):
    async with async_playwright() as p:
        b = await p.chromium.launch(); pg = await b.new_page()
        await pg.set_content(htm); await pg.pdf(path=path, format='A4', print_background=True,
            display_header_footer=True, header_template='<span></span>',
            footer_template=f"<div style='font-size:7pt;width:100%;text-align:center;color:#666'>{html.escape(title)} – consolidated reference copy – page <span class='pageNumber'></span> of <span class='totalPages'></span></div>",
            margin={'top': '16mm', 'bottom': '16mm', 'left': '16mm', 'right': '16mm'})
        await b.close()

def build_pdf(d, path, extra_note=''):
    asyncio.run(to_pdf(render(d, extra_note), path, d['title']))
