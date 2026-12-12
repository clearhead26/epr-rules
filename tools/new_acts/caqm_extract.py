import fitz, re, json
doc = fitz.open('/home/claude/src/e22/caqm_act.pdf')
paras = []   # (page, y, text, kind)
for pno, p in enumerate(doc):
    for b in p.get_text('blocks'):
        x0, y0, x1, y1, t = b[:5]
        t = ' '.join(t.split())
        if not t or 'GAZETTE OF INDIA' in t or re.search(r'[ऀ-ॿ]', t) or re.match(r'^(SEC\. 1\]|\d+)$', t):
            continue
        if 'Uploaded by' in t or 'Controller of Publications' in t or 'Digitally signed' in t or re.search(r'Printing at Government', t):
            continue
        main = x0 >= 110 and x1 <= 486
        paras.append({'p': pno, 'y': y0, 'y1': y1, 't': t, 'm': not main, 'x0': x0, 'x1': x1})
main = [q for q in paras if not q['m']]
marg = [q for q in paras if q['m']]
out = []
for q in main:
    m = re.match(r'^(\d{1,2}[A-Z]?)\. ', q['t'])
    title = None
    if m:
        cands = [g for g in marg if g['p'] == q['p'] and abs(g['y'] - q['y']) < 14]
        if cands:
            title = ' '.join(c['t'] for c in sorted(cands, key=lambda c: c['y']))
    out.append({'t': q['t'], 'sec': m.group(1) if m else None, 'title': title, 'p': q['p'] + 1})
json.dump(out, open('/home/claude/src/e22/caqm_blocks.json', 'w'), ensure_ascii=False, indent=0)
for o in out:
    print(('§' + o['sec'] + ' [' + str(o['title']) + '] ') if o['sec'] else '   ', o['t'][:110])
print('MARGIN', [g['t'][:40] for g in marg][:80])
