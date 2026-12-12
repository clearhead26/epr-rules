"""Turn pdftotext -layout output (English part) into paragraph lines, one paragraph per line.
usage: prep.py file.txt startline endline > out.txt"""
import sys, re
L = open(sys.argv[1], encoding='utf-8').read().split('\n')[int(sys.argv[2]) - 1:int(sys.argv[3])]
out = []; buf = ''
ROM = r'(?:i|ii|iii|iv|v|vi|vii|viii|ix|x|xi|xii)'
def flush():
    global buf
    if buf.strip(): out.append(re.sub(r'\s+', ' ', buf).strip())
    buf = ''
for raw in L:
    s = raw.strip()
    if not s or re.search(r'GAZETTE OF INDIA|भारत का|^\d+$', s):
        continue
    s = re.sub(r'^(%s)\.\s+' % ROM, r'(\1) ', s)       # i.  -> (i)
    s = re.sub(r'^([a-h])\.\s+', r'(\1) ', s)          # a.  -> (a)
    s = s.replace('▪', '').strip()
    new = (re.match(r'^(\(\w{1,4}\)|\d+\.\s|CHAPTER|Provided|Explanation|Note|[A-H]\.\s|TABLE|\|)', s) or
           re.match(r'^[A-Z][A-Z ,/&-]{6,}$', s))
    if new: flush()
    buf += ' ' + s
    if re.match(r'^(CHAPTER|TABLE)', s) or re.match(r'^[A-Z][A-Z ,/&-]{6,}$', s): flush()
flush()
print('\n'.join(out))
