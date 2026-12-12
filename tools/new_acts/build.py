"""python3 build.py <markup.txt> <after-id> [src_pdf=dest ...]
Parses markup, copies Gazette PDFs into the app, renders the consolidated PDF, installs into data.json."""
import sys, os, shutil, json
sys.path.insert(0, os.path.dirname(__file__))
from lib import parse, install
from consolidate import build_pdf

APP = '/home/claude/epr-rules/EPR_app_pwa'
src, after = sys.argv[1], sys.argv[2]
d = parse(src)
for arg in sys.argv[3:]:
    s, dst = arg.split('=')
    os.makedirs(os.path.dirname(os.path.join(APP, dst)), exist_ok=True)
    shutil.copy(s, os.path.join(APP, dst))
cons = [p for p in d['pdfs'] if not p['gz']]
if cons:
    build_pdf(d, os.path.join(APP, cons[0]['f']))
missing = [p['f'] for p in d['pdfs'] if not os.path.exists(os.path.join(APP, p['f']))]
assert not missing, missing
idx = install(d, os.path.join(APP, 'data.json'), after)
print('installed', d['id'], 'at', idx, '| units', len(d['units']), '| notes', len(d['notes']), '| defs', len(d['defs']))
for u in d['units']:
    bad = [p['text'][:60] for p in u['paras'] if p['t'] == 'p' and ('[[' in p['text'] or '}' in p['text'])]
    if bad: print('  CHECK', u['no'], bad)
json.dump(d, open(src.replace('.txt', '.json'), 'w'), ensure_ascii=False, indent=1)
