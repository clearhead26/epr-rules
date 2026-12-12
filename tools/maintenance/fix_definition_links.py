# Re-points every dotted-word definition link in data.json at the paragraph that actually defines the term.
# Usage: python3 tools/maintenance/fix_definition_links.py EPR_app_pwa/data.json [--write | --check]
# --check exits with an error if any link is out of line (used by the GitHub check).
import json, re, sys
path = sys.argv[1]
write = '--write' in sys.argv
raw = open(path, encoding='utf-8').read()
D = json.loads(raw)
Q = r'[“"‘\']'
QE = r'[”"’\']'
VERB = r'(?:means|includes|shall mean|shall include|has the meaning|have the meaning|shall have the meaning)'

def norm(s):
    return re.sub(r'⟦\d+⟧\[?|\]', '', s)

def find(units, ui, term):
    t = re.escape(term)
    pat = re.compile(Q + r'\s*' + t + r'\s*' + QE + r',?\s*' + VERB, re.I)
    loose = re.compile(Q + r'\s*' + t + r'\s*' + QE, re.I)
    order = [ui] + [i for i, u in enumerate(units) if i != ui and re.search('efinition', u.get('title', ''))]
    for p_ in (pat, loose):
        for i in order:
            if i >= len(units): continue
            for pi, p in enumerate(units[i]['paras']):
                if p_.search(norm(p.get('text', ''))):
                    return i, pi
    return None

changed = 0; unresolved = []
for a in D['acts']:
    defs = a.get('defs') or {}
    for k, v in defs.items():
        ui, pi, term = v[:3]
        if len(v) > 3: continue
        P = a['units'][ui]['paras'] if ui < len(a['units']) else []
        if not P:
            # term lives in a unit made of parts (e.g. a Schedule): find [ui, blockIndex, term, partIndex]
            hit = None
            pat = re.compile(Q + r'\s*' + re.escape(term) + r'\s*' + QE + r',?\s*' + VERB, re.I)
            for cand in [ui - 1, ui, ui + 1] + list(range(len(a['units']))):
                if not (0 <= cand < len(a['units'])): continue
                for pj, pt in enumerate(a['units'][cand].get('parts') or []):
                    for bi, b in enumerate(pt.get('b', [])):
                        if pat.search(norm(b.get('text', ''))):
                            hit = (cand, bi, pj); break
                    if hit: break
                if hit: break
            if hit:
                print(f"{a['id']:8} {term[:40]:40} [{ui},{pi}] -> [{hit[0]},{hit[1]}] part {hit[2]}")
                v[0], v[1] = hit[0], hit[1]; v.append(hit[2]); changed += 1
            else:
                unresolved.append((a['id'], term, ui, pi))
            continue
        ok = pi < len(P) and re.search(Q + r'\s*' + re.escape(term) + r'\s*' + QE, norm(P[pi].get('text', '')), re.I)
        if ok: continue
        r = find(a['units'], ui, term)
        if r is None:
            unresolved.append((a['id'], term, ui, pi)); continue
        print(f"{a['id']:8} {term[:40]:40} [{ui},{pi}] -> [{r[0]},{r[1]}]")
        v[0], v[1] = r; changed += 1
print('changed', changed); print('unresolved', unresolved)
if write:
    out = json.dumps(D, ensure_ascii=False, separators=(',', ':'))
    open(path, 'w', encoding='utf-8').write(out)
if '--check' in sys.argv and (changed or unresolved):
    print('Definition links are out of line. Run this script with --write and commit the result.')
    sys.exit(1)
