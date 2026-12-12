"""Builder for new Acts/Rules entries in EPR Rules Search data.json.

Source markup (one .txt per document):
  @key value            header fields: id title short code kind label upto section
  @pdf t|file|page|gz   one per PDF (order = pi index). gz=1 Gazette copy, 0 consolidated copy
  @note n|text|pi,pi    amendment note n; pi = indexes of the Gazette PDFs that made the change
  @chapter Chapter I – Preliminary     (applies to following units)
  == PRE | title
  == R no | title                 rule/section/paragraph
  == FORM no | title | desc | pi:page | refs(comma)
  == SCH no | title | see | pi:page
  body lines: paragraph text. Lines starting with '|' are table rows (cells split by ' | ').
  Inline amendment marker: [[n]]{text}  -> ⟦n⟧[text]   ;  [[n]]{} -> ⟦n⟧[***] (omitted)
"""
import re, json

ROMAN = r'(?:i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii|xiii|xiv|xv|xvi|xvii|xviii|xix|xx|xxi|xxii|xxiii|xxiv|xxv|xxvi|xxvii|xxviii|xxix|xxx|xxxi|xxxii|xxxiii|xxxiv|xxxv|xxxvi)'

def mark(t):
    t = re.sub(r'\[\[(\d+)\]\]\{\}', lambda m: '⟦%s⟧[* * *]' % m.group(1), t)
    return re.sub(r'\[\[(\d+)\]\]\{', lambda m: '⟦%s⟧[' % m.group(1), t).replace('}]', ']')

def fix_braces(t):
    # convert [[n]]{...} with balanced braces
    out = ''; i = 0
    while i < len(t):
        m = re.match(r'\[\[(\d+)\]\]\{', t[i:])
        if m:
            j = i + m.end(); depth = 1; k = j
            while k < len(t) and depth:
                if t[k] == '{': depth += 1
                elif t[k] == '}': depth -= 1
                k += 1
            inner = t[j:k-1]
            out += '⟦%s⟧[%s]' % (m.group(1), fix_braces(inner) if inner else '* * *')
            i = k
        else:
            out += t[i]; i += 1
    return out

def para(text, cur):
    """cur keeps the current sub-paragraph (s), alpha clause (c/alpha) and roman level (rom)."""
    s = re.sub(r'^\s*(?:\[\[\d+\]\]\{|⟦\d+⟧\[)?', '', text)
    p = {'t': 'p'}
    m1 = re.match(r'\((\d+[A-Z]?)\)', s)
    mt = re.match(r'\(([a-z]{1,4})\)', s)
    if re.match(r'(Provided|Explanation|Note|Illustration)', s):
        p['lvl'] = 2 if cur.get('s') else 1; p['sub'] = 1
        if cur.get('s'): p['path'] = cur['s'] + (cur.get('c') or '')
    elif m1:
        cur['s'] = '(%s)' % m1.group(1); cur['c'] = ''; cur['alpha'] = None; cur['rom'] = None
        mi = re.match(r'\(\d+[A-Z]?\)\s*\(([a-z])\)', s)
        if mi: cur['alpha'] = mi.group(1); cur['c'] = '(%s)' % mi.group(1)
        p['lvl'] = 1; p['path'] = cur['s']
    elif mt:
        t = mt.group(1)
        is_rom = re.fullmatch(ROMAN, t) is not None
        prev = cur.get('alpha')
        alpha_next = bool(prev) and len(t) == 1 and ord(t) == ord(prev[0]) + 1
        if is_rom and not alpha_next and (cur.get('rom') or t == 'i'):
            lvl = cur.get('rom') or (((3 if cur.get('s') else 2)) if prev else (2 if cur.get('s') else 1))
            cur['rom'] = lvl
            p['lvl'] = lvl; p['path'] = (cur.get('s') or '') + ((cur.get('c') or '') if prev else '') + '(%s)' % t
        elif len(t) <= 2:
            cur['alpha'] = t; cur['c'] = '(%s)' % t; cur['rom'] = None
            p['lvl'] = 2 if cur.get('s') else 1; p['path'] = (cur.get('s') or '') + cur['c']
        else:
            p['lvl'] = 1 if cur.get('s') else 0
    else:
        p['lvl'] = 1 if cur.get('s') else 0
        if cur.get('s'): p['path'] = cur['s']
    p['text'] = fix_braces(text.strip())
    return p

def parse(path):
    hdr = {}; pdfs = []; notes = {}; nsrc = {}; units = []; chapter = None
    u = None; cur = {}; rows = None
    def flush_rows():
        nonlocal rows
        if rows and u is not None:
            u['paras'].append({'t': 'tbl', 'lvl': 0, 'rows': rows})
        rows = None
    for raw in open(path, encoding='utf-8').read().split('\n'):
        line = raw.rstrip()
        if line.startswith('#'):
            continue
        if line.startswith('@pdf '):
            t, f, pg, gz = line[5:].split('|'); pdfs.append({'t': t.strip(), 'f': f.strip(), 'page': int(pg), 'gz': int(gz)}); continue
        if line.startswith('@note '):
            n, t, pis = line[6:].split('|'); notes[n.strip()] = t.strip(); nsrc[n.strip()] = [int(x) for x in pis.split(',') if x.strip()]; continue
        if line.startswith('@chapter'):
            flush_rows(); chapter = line[8:].strip() or None; continue
        if line.startswith('@'):
            k, _, v = line[1:].partition(' '); hdr[k] = v.strip(); continue
        if line.startswith('== '):
            flush_rows()
            parts = [x.strip() for x in line[3:].split('|')]
            head = parts[0]
            kind, _, no = head.partition(' ')
            cur = {}
            if kind == 'PRE':
                u = {'no': '', 'title': parts[1], 'kind': 'preamble', 'chapter': None, 'paras': [], 'fns': []}
            elif kind == 'R':
                u = {'no': no, 'title': parts[1], 'kind': 'rule', 'chapter': chapter, 'paras': [], 'fns': []}
            elif kind == 'FORM':
                pi, pg = parts[3].split(':')
                fn_ = re.findall(r'\[\[(\d+)\]\]\{\}', parts[2]); u = {'no': no, 'title': parts[1], 'kind': 'form', 'chapter': None, 'paras': [], 'fns': [], '_fn': fn_, 'desc': re.sub(r'\s*\[\[\d+\]\]\{\}', '', parts[2]).strip(), 'pdf': {'pi': int(pi), 'page': int(pg)}, 'refs': [x.strip() for x in parts[4].split(',') if x.strip()] if len(parts) > 4 else []}
            elif kind == 'SCH':
                u = {'no': no, 'title': parts[1], 'kind': 'schedule', 'chapter': None, 'paras': [], 'fns': []}
                if len(parts) > 2 and parts[2]: u['see'] = parts[2]
                if len(parts) > 3 and parts[3]:
                    pi, pg = parts[3].split(':'); u['pdf'] = {'pi': int(pi), 'page': int(pg)}
            units.append(u); continue
        if not line.strip():
            continue
        if line.lstrip().startswith('|'):
            cells = [fix_braces(c.strip()).replace('\\n', '\n') for c in line.strip()[1:].split(' | ')]
            rows = (rows or []) + [cells]; continue
        flush_rows()
        u['paras'].append(para(line.strip(), cur))
    flush_rows()
    # footnotes per unit
    for x in units:
        s = json.dumps(x['paras'], ensure_ascii=False) + x['title']
        x['fns'] = sorted(set(re.findall(r'⟦(\d+)⟧', s)) | set(x.pop('_fn', [])), key=int)
    # definitions: “term” means / includes
    defs = {}
    for ui, x in enumerate(units):
        if x['kind'] != 'rule' or not re.search(r'[Dd]efinition', x['title']):
            continue
        for pi_, p in enumerate(x['paras']):
            if p['t'] != 'p': continue
            for m in re.finditer(r'[“"‘]([^”"’]{2,80})[”"’],?\s+(?:means|includes|shall mean|shall include|has the meaning)', p['text']):
                term = re.sub(r'⟦\d+⟧\[|\]', '', m.group(1)).strip()
                defs.setdefault(term.lower(), [ui, pi_, term])
    d = {'id': hdr['id'], 'title': hdr['title'], 'short': hdr['short'], 'kind': hdr.get('kind', 'Rules'),
         'label': hdr.get('label', 'Rule'), 'upto': hdr['upto'], 'src': 'gazette', 'units': units,
         'notes': notes, 'defs': defs, 'section': 1, 'pdfs': pdfs, 'nsrc': nsrc,
         'gazette': [{'t': p['t'], 'pi': i} for i, p in enumerate(pdfs) if p['gz']]}
    if hdr.get('code'): d['code'] = hdr['code']
    return d

def install(d, data_path, after=None):
    data = json.load(open(data_path, encoding='utf-8'))
    acts = [a for a in data['acts'] if a['id'] != d['id']]
    idx = len(acts)
    if after:
        for i, a in enumerate(acts):
            if a['id'] == after: idx = i + 1
    acts.insert(idx, d); data['acts'] = acts
    json.dump(data, open(data_path, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    return idx
