"""Build consolidated markup for the Air and Water Uniform Consent Guidelines, 2025 as amended by
G.S.R. 62(E)/63(E) of 23.01.2026.  usage: consent.py air|water"""
import re, sys
V = sys.argv[1]
CFG = {
 'air': dict(id='aircons', title='Control of Air Pollution (Grant, Refusal or Cancellation of Consent) Guidelines, 2025', short='Air Consent', code='ACG',
             src='/home/claude/src/b6/air_p.txt', sec='21', fund='33', act='Air (Prevention and Control of Pollution) Act, 1981',
             p0=('Principal Guidelines – G.S.R. 84(E), 29.01.2025', 'pdf/g/aircons/00_Principal_GSR84E_2025-01-29.pdf', 33),
             p1=('Amendment – G.S.R. 62(E), 23.01.2026', 'pdf/g/aircons/01_Amendment_GSR62E_2026-01-23.pdf', 5),
             gsr='G.S.R. 62(E), dated 23.01.2026', amname='Control of Air Pollution (Grant, Refusal or Cancellation of Consent) Amendment Guidelines, 2026',
             unit='plant', ctrl='chimney', f1=42, f2=50, s2=61, s1see='See paragraphs 2(1)(d), 3(1), 10(1), 11(2) and 12(1)'),
 'water': dict(id='watercons', title='Control of Water Pollution (Grant, Refusal or Cancellation of Consent) Guidelines, 2025', short='Water Consent', code='WCG',
             src='/home/claude/src/b6/water_p.txt', sec='25', fund='36', act='Water (Prevention and Control of Pollution) Act, 1974',
             p0=('Principal Guidelines – G.S.R. 85(E), 30.01.2025', 'pdf/g/watercons/00_Principal_GSR85E_2025-01-30.pdf', 32),
             p1=('Amendment – G.S.R. 63(E), 23.01.2026', 'pdf/g/watercons/01_Amendment_GSR63E_2026-01-23.pdf', 1),
             gsr='G.S.R. 63(E), dated 23.01.2026', amname='Control of Water Pollution (Grant, Refusal or Cancellation of Consent) Amendment Guidelines, 2026',
             unit='unit', ctrl='outlet', f1=37, f2=45, s2=54, s1see=''),
}[V]
C = CFG; S = C['sec']
lines = [l for l in open(C['src'], encoding='utf-8').read().split('\n') if l.strip()]

# ---------- split into units ----------
units = []; chapter = None; pre = []; i = 0
while i < len(lines):
    l = lines[i]
    if l.startswith('CHAPTER'):
        chapter = l.title().replace('Chapter', 'Chapter') + ' – ' + lines[i + 1].strip().title().replace('Monintoring', 'Monitoring')
        i += 2; continue
    m = re.match(r'^(\d+)\.\s*(.+?)\s*(?:\.\s*-+|\.\s*—|\s*-{2,}|\.\s(?=[A-Z(])|\.(?=-))\s*(.*)$', l)
    if m and int(m.group(1)) <= 18 and (not units or int(m.group(1)) == int(units[-1]['no']) + 1):
        units.append({'no': m.group(1), 'title': m.group(2).strip(' .-'), 'chapter': chapter, 'paras': [m.group(3).strip()] if m.group(3).strip() else []})
    elif units:
        units[-1]['paras'].append(l)
    else:
        if not re.match(r'^(MINISTRY|NOTIFICATION|New [Dd]elhi)', l): pre.append(l)
    i += 1
U = {u['no']: u for u in units}
assert len(units) == 18, [u['no'] for u in units]

def norm_items(ps):
    out = []
    for p in ps:
        p = re.sub(r'^(\d)\)\s', r'(\1) ', p)
        # split inline "a) ... b) ..." committee lists
        if re.search(r' - a\) | -a\) ', p) or re.search(r'namely: - a\)', p):
            head, _, rest = re.split(r'(namely:\s*-?\s*)(?=a\))', p, maxsplit=1)[0], None, None
            parts = re.split(r'\s(?=[a-d]\)\s)', p)
            out.append(parts[0].strip())
            out += ['(' + x.strip()[0] + ')' + x.strip()[2:] for x in parts[1:]]
            continue
        # 16: "... notification of these guidelines. 2) After ..."
        if ' 2) After the portal' in p:
            a, b = p.split(' 2) After the portal'); out += [a, '(2) After the portal' + b]; continue
        out.append(p)
    return out
for u in units: u['paras'] = norm_items(u['paras'])
for u in units:
    if u['paras'] and not u['paras'][0].startswith('(') and u['no'] in ('16',):
        u['paras'][0] = '(1) ' + u['paras'][0]

notes = {}; N = [0]
def note(text):
    N[0] += 1; notes[str(N[0])] = text; return str(N[0])
A = 'by the ' + C['amname'] + ', ' + C['gsr']
def find(u, start):
    for k, p in enumerate(U[u]['paras']):
        if p.startswith(start): return k
    raise KeyError((u, start))

# ---------- tables in para 3 and 8 ----------
def drop_table(u, after_start, until_start):
    ps = U[u]['paras']; k = find(u, after_start); j = k + 1
    while j < len(ps) and not ps[j].startswith(until_start): j += 1
    del ps[k + 1:j]; return k

# ---------- amendments (G.S.R. 62(E)/63(E)) ----------
# para 2
ps = U['2']['paras']
k = find('2', '(b)'); n = note('Clause (ba) inserted ' + A + '.')
ps.insert(k + 1, f'[[{n}]]{{(ba) ‘Registered Environment Auditor’, means Environment Auditor as defined under the Environment Audit Rules, 2025;}}')
k = find('2', '(e)'); n = note('Clause (ea) inserted ' + A + '.')
ps.insert(k + 1, f'[[{n}]]{{(ea) ‘online portal’, means the unified consent and authorization management portal;}}')
k = find('2', '(i) The words'); old = ps[k]
n = note('Substituted ' + A + '. It earlier appeared as clause (i) of sub-paragraph (1): “' + old + '”')
ps[k] = f'[[{n}]]{{(2) The words and expression used but not defined in these guidelines and defined in the Act or rules shall have the meaning respectively assigned to them in Act and rules.}}'
# para 3 (substituted)
old3 = ' '.join(x for x in U['3']['paras'] if not x.startswith('TABLE'))
n = note('Paragraph 3 substituted ' + A + '. Earlier it read: “(1) ' + U['3']['paras'][0][4:] + ' (2) ' + U['3']['paras'][1][4:] + ' (3) Every consent renewal application under section ' + S + ' of the Act shall be liable to pay late fee, at the rate specified in the Table below: [Table – one time additional fee as late fee: between 120–45 days of the validity, 25% of the fee; between 45 days to till the validity, 50% of the fee; after expiry of validity, 100% the fee.]”')
U['3']['paras'] = [f'[[{n}]]{{Every application for consent to establish or operate an industrial plant under section {S} of the Act shall be made in the Form set out under the First Schedule and shall contain the particulars of the industrial plant and such other particulars as set out in the Form and also shall be accompanied by the fee as specified by state government or Union territory Administration, as the case may be in accordance with provisions of para 5 of these guidelines.}}']
# para 4(3)
ps = U['4']['paras']; k = find('4', '(3)'); j = k + 1
while j < len(ps) and re.match(r'^\([a-d]\)', ps[j]): j += 1
old = ' '.join(ps[k:j]) + ('' if V == 'water' else '')
n = note('Sub-paragraph (3) substituted ' + A + '. Earlier it read: “' + old + '”')
ps[k:j] = [f'[[{n}]]{{(3) Once granted, the consent to operate shall continue to remain valid till it is cancelled in accordance with the provisions of paragraph 13 of these guidelines.}}']
# para 5
ps = U['5']['paras']; k = find('5', '(1)'); old = ps[k]
n = note('Sub-paragraph (1) substituted ' + A + '. Earlier it read: “' + old + '”')
ps[k:k + 1] = [f'[[{n}]]{{(1) The State Government or Union territory Administration may determine one-time fee for consent to operate for any duration of period of 5 to 25 years as may be applied for by the Project Proponent:}}',
               f'[[{n}]]{{Provided that the Project Proponent shall have to pay such fee for further extension of period from 5 to 25 years, after the expiry of such period for which one-time fee has been paid earlier.}}']
k = find('5', '(2)'); n = note('The words “the State Government” substituted by “the State Government in consultation with State Board” ' + A + '.')
ps[k] = ps[k].replace('the State Government may', f'[[{n}]]{{the State Government in consultation with State Board}} may', 1)
assert f'[[{n}]]' in ps[k]
# para 6 (substituted)
old = ' '.join(U['6']['paras'])
n = note('Paragraph 6 substituted ' + A + '. Earlier it read: “' + old + '”')
REA = 'or the concerned Project Proponent may engage the services of Registered Environment Auditor for visiting any place or premises under the control of the applicant or the occupier, for verifying the correctness or otherwise of the particulars furnished in the application or for obtaining such further particulars or information, which in the opinion of such Registered Environment Auditor are essential'
DEEM = '(7) For Micro and Small units located in Industrial Estates or Industrial area duly notified by the State Government / Union Territory Administration or the concerned local body, consent to establish shall be deemed to be granted once the self-certified application is submitted in Form-I by the concerned Project Proponent.'
U['6']['paras'] = [f'[[{n}]]{{' + x + '}' for x in [
 '(1) On receipt of an application for consent, the State Board may depute any of its officers to visit and inspect any place or premises under the control of the applicant or the occupier, for verifying the correctness or otherwise of the particulars furnished in the application or for obtaining such further particulars or information, which in the opinion of such officer are essential ' + REA + '.',
 '(2) The officer of the State Board referred to in sub-paragraph (1), for that purpose, may inspect any place or premises where solid, liquid or gaseous emission from the chimney or fugitive emissions from any location within the premises are discharged, and such officer may require the applicant or the occupier to furnish to him any plans, specifications or other data relating to control equipment or systems or any part thereof that he considers necessary.',
 '(3) The Registered Environment Auditor referred to in sub-paragraph (1), for that purpose, may visit any place or premises where solid, liquid or gaseous emission from the chimney or fugitive emissions from any location within the premises are discharged, and such Registered Environment Auditor may require the applicant or the occupier to furnish to him any plans, specifications or other data relating to control equipment or systems or any part thereof that he considers necessary.',
 '(4) The officer referred to in sub-paragraph (1) shall, before visiting any of the premises of the applicant, give notice to the applicant of his intention to do so.',
 '(5) The applicant shall furnish to such officer all information and provide all facilities for inspection as reasonably may be necessary.',
 '(6) For the purpose of enabling a State Board to perform any of its functions including the functions conferred on it by or under this guideline, the State Board may engage Registered Environment Auditor in accordance with the Environment Audit Rules, 2025, and its amendments from time to time.',
 DEEM]]
# para 7 (substituted, with heading)
old = U['7']['title'] + '. – ' + ' '.join(U['7']['paras'])
n = note('Paragraph 7 (including its heading) substituted ' + A + '. Earlier it read: “' + old + '”')
U['7']['title'] = 'Consolidated Consent and Authorization for Hazardous and Other Wastes'
U['7']['paras'] = [f'[[{n}]]{{A single-step procedure shall be adopted for granting consent under section {S} of the Act along with authorization under various Waste Management Rules notified under the Environment (Protection) Act, 1986, as may be applicable.}}']
# para 8 table
k = drop_table('8', '(1)', '(2)')
n1 = note('In Sl. No. 1, column (2), the words “or refusal” omitted ' + A + '. Earlier it read: “Grant or refusal of consent to establish”.')
n2 = note('Sl. No. 3 and the entries against it substituted ' + A + '. Earlier they read: “3 – Grant or refusal of renewal of consent or expansion or amendment – Red 120, Orange 60, Green 30”.')
U['8']['paras'][k + 1:k + 1] = ['| Sl. No. | Application | Period (in days) – Red | Orange | Green',
    '| (1) | (2) | (3) | (4) | (5)',
    f'| 1 | Grant [[{n1}]]{{}} of consent to establish | 60 | 45 | 30',
    '| 2 | Grant or refusal of consent to operate, first time | 90 | 60 | 30',
    f'| [[{n2}]]{{3}} | [[{n2}]]{{Grant or refusal of consent to operate for expansion or amendment}} | [[{n2}]]{{90}} | [[{n2}]]{{60}} | [[{n2}]]{{30}}']
# para 9 (substituted)
old = ' '.join(U['9']['paras'])
n = note('Paragraph 9 substituted ' + A + '. Earlier it read: “' + old + '”')
U['9']['paras'] = [f'[[{n}]]{{Specific and /or General conditions related to establishing a new industrial unit at a location along with the appropriate environment safeguards and/ or mitigation measures, in view of site condition on the ground shall be imposed, in the case of an industrial unit requiring Environment Clearance (EC), by the concerned Expert Appraisal Committee (EAC) at the Central /State level, and in other cases, by the concerned State Board.}}']
# para 10
ps = U['10']['paras']; k = find('10', '(4)'); old = ps[k]
n = note('Sub-paragraph (4) substituted ' + A + '. Earlier it read: “' + old + '”')
ps[k] = f'[[{n}]]{{(4) On receipt of an application for consent, the State Board may depute any of its officers to visit and inspect any place or premises under the control of the applicant or the occupier, for verifying the correctness or otherwise of the particulars furnished in the application or for obtaining such further particulars or information, which in the opinion of such officer are essential {REA}.}}'
INS = 'by the officer deputed by the State Board or by the Registered Environment Auditor engaged by the Project Proponent, as the case may be'
k = find('10', '(5)'); n = note('Words inserted after “sub-paragraph (4)” ' + A + '.')
ps[k] = re.sub(r'(sub-paragraph \(4\))', lambda m: m.group(1) + f' [[{n}]]{{{INS}}}', ps[k], count=1); assert f'[[{n}]]' in ps[k]
k = find('10', '(6)'); n = note('Sub-paragraph (7) inserted ' + A + '.')
ps.insert(k + 1, f'[[{n}]]{{' + DEEM.replace('State Government / Union Territory', 'State Government or Union territory') + '}')
# para 11
ps = U['11']['paras']; k = find('11', '(3)'); old = ps[k]
n = note('Sub-paragraph (3) substituted ' + A + '. Earlier it read: “' + old + '”')
ps[k] = f'[[{n}]]{{(3) On receipt of an application for consent, the State Board may depute any of its officers to visit and inspect any place or premises under the control of the applicant or the occupier, for verifying the correctness or otherwise of the particulars furnished in the application or for obtaining such further particulars or information, which in the opinion of such officer are essential {REA}.}}'
k = find('11', '(4)'); n = note('Words inserted after “sub-paragraph (3)” ' + A + '.')
ps[k] = re.sub(r'(sub- ?paragraph \(3\))', lambda m: m.group(1) + f' [[{n}]]{{{INS}}}', ps[k], count=1); assert f'[[{n}]]' in ps[k]
k = find('11', '(6)'); old = ps[k]
n = note('Sub-paragraph (6) omitted ' + A + '. Earlier it read: “' + old + '”')
ps[k] = f'[[{n}]]{{}}'
# para 12 omitted
old = U['12']['title'] + '. – ' + ' '.join(U['12']['paras'])
n = note('Paragraph 12 omitted ' + A + '. Earlier it read: “' + old + '”')
U['12']['title'] = 'Renewal of consent to operate [omitted]'
U['12']['paras'] = [f'[[{n}]]{{}}']
# para 13
ps = U['13']['paras']; k = find('13', '(1)'); n = note('The words “or refuse the renewal of the consent expiry” omitted ' + A + '.')
ps[k] = ps[k].replace(' or refuse the renewal of the consent expiry', f' [[{n}]]{{}}'); assert f'[[{n}]]' in ps[k]
k = find('13', '(ix)'); n = note('The words “non-payment of any fee,” substituted by “non-payment of any prescribed fee,” ' + A + '.')
ps[k] = ps[k].replace('non-payment of any fee,', f'[[{n}]]{{non-payment of any prescribed fee,}}'); assert f'[[{n}]]' in ps[k]
# para 16 substituted
old = ' '.join(U['16']['paras'])
n = note('Paragraph 16 substituted ' + A + '. Earlier it read: “' + old + '”')
U['16']['paras'] = [f'[[{n}]]{{' + x + '}' for x in [
 '(1) The Central Board, in consultation with the State Boards, shall develop an online portal for the purposes of these guidelines, preferably within six months, and not later than one year from the date of notification of these guidelines.',
 f'(2) After the portal is operational, all applications for grant of consent under section {S} of the Act, verification, site inspection, refusal or cancellation, shall be processed and disposed of only through such portal, in all states and union territories.',
 f'(3) Till the portal becomes operational, applications for grant of consent under section {S} of the Act, including verification, site inspection, refusal or cancellation may be processed through the existing arrangement in accordance with these guidelines.',
 '(4) The portal shall act as a single point data repository with respect to management and implementation of these guidelines.',
 f'(5) The Central Board may charge five per cent of the fee received with applications for consent to establish and operate, as service fee which shall be credited to the fund of the Central Pollution Control Board in accordance with the section {C["fund"]} of the Act.']]

# ---------- forms & schedules ----------
nF = note('In the First Schedule, ' + A + ': (i) in Form II, the words “or renewal of consent” omitted; (ii) in Part A: General, against S. No. 1.2, the entries “Expansion/Renewal/ Validity Extension/ Transfer” substituted by “Expansion/ Transfer”; (iii) under “Mandatory Documents to be enclosed for grant of Consent to Operate”, in paragraph 3, the words “and renewal” omitted. The form pages in the PDF are as originally published; read them with these changes.')
nA = note('Note inserted after clause (g) ' + A + '.')
nC = note('The words “of consent as given in para 4(3)” substituted by “in accordance with sub-paragraph (1) of paragraph 5 of these guidelines.” ' + A + '. Earlier it read: “The fee for obtaining consent to operate shall not be more than that determined by multiplying annual fee of consent and period of consent as given in para 4(3) of these guidelines.”')
UN = C['unit']; UNS = UN + 's'
water = V == 'water'
sew = [('1', 'Up to 10 KLD', '5,000', '7,500'), ('2', 'Above 10 - 50 KLD', '15,000', '22,500'), ('3', 'Above 50 - 100 KLD', '25,000', '37,500'),
       ('4', 'Above 100 - 300 KLD', '35,000', '52,500'), ('5', 'Above 300 - 500 KLD', '55,000', '82,500'), ('6', 'Above 500 - 1 MLD', '65,000', '97,500'),
       ('6' if water else '7', 'Above 1 to 5 MLD', '75,000', '1,12,500'), ('7' if water else '8', 'Above 5 to 10 MLD', '1,00,000', '15,00,00'),
       ('8' if water else '9', 'Above 10 MLD to 25 MLD', '2,00,000', '30,00,00'), ('9' if water else '10', 'Above 25 MLD', '4,00,000', '60,00,00')]
SCH2 = f"""A. Annual Fees applicable for Consent:
1. Capital investment slabs. - The Capital Investment slabs are as follows: -
(a) Rs. 1 Crore and below
(b) Exceeding Rs. 1 Crore but not exceeding Rs. 10 Crore
(c) Exceeding Rs. 10 Crore but not exceeding Rs.50 Crore
(d) Exceeding Rs. 50 Crore but not exceeding Rs.250 Crore
(e) Exceeding Rs. 250 Crore but not exceeding Rs.500 Crore
(f) Exceeding Rs. 500 Crore but not exceeding Rs.1000 Crore
(g) Exceeding Rs. 1000 Crore
[[{nA}]]{{Note: - “Capital Investment” means the investment made on fixed assets i.e. Land, Buildings including Staff Quarters, Guest House etc. within industrial premises (or) townships, plants and machinery or equipment including the cost of investment on pollution control without depreciation. The running Operation and Maintenance cost and other revenue expenditure shall not be included under this head. In case of an industry operating in lease land and / or building or any other assets, ten times the annual lease value is to be taken as equivalent as land cost in Capital Investment (or) Guidance Value of property / land, whichever is higher.}}
2. Annual Fee for Industrial {UNS}. – (a) The annual fee for grant of consent is determined based on the capital investment and categorization of the industrial {UN}, using the following formula, as follows: - CF = CI * SF * PIF, where CF : Annual Fee for consent (in Rs.); CI : Capital Investment (in Rs.); SF : Scale Factor (based on Capital Investment); PIF : Pollution Index Factor (based on category).
(b) The Scale Factor (SF) according to capital investment slabs is as under: -
| S. No. | Capital Investment | SF
| (1) | (2) | (3)
| (i) | Rs. 1 Crore and below | 0.100%
| (ii) | Exceeding Rs. 1 Crore but not exceeding Rs.10 Crores | 0.080%
| (iii) | Exceeding Rs. 10 Crores but not exceeding Rs.50 Crores | 0.060%
| (iv) | Exceeding Rs. 50 Crores but not exceeding Rs.250 Crores | 0.040%
| (v) | Exceeding Rs. 250 Crores but not exceeding Rs.500 Crores | 0.030%
| (vi) | Exceeding Rs. 500 Crores but not exceeding Rs.1000 Crores | 0.020%
| (vii) | Exceeding Rs. 1000 Crores | 0.010%
(c) The Pollution Index Factor (PIF) based on categorization of Industry is as under: -
| S. No. | Category of Industrial | PIF
| (1) | (2) | (3)
| (i) | Green | 1.00
| (ii) | Orange | 1.50
| (iii) | Red | 2.00
(d) The maximum annual fee of the preceding slab shall serve as the base fee for the next slab, with the Scale Factor (SF) applicable on the difference amount. The details are as under: - Annual Fee (CF) = Max. fee of the preceding slab + {{(Diff. of CI) * SF * PIF}}
(e) The minimum annual fee for grant of consent shall be Rs.5,000, Rs. 7,500 and Rs. 10,000 for Green, Orange and Red Category industry / activity respectively.
3. Annual Fee for local bodies and infrastructure projects (residential and others). - (a) The capital investment for the purpose of determining annual fee for consent to establish w.r.t. infrastructure projects, as covered under the notification of the Government of India number S.O.1533 (E), dated the 14th September, 2006, as amended from time to time, shall be based on the capital investment during the establishment phase. This includes Residential (Standalone Apartment / complexes), Layouts, Integrated projects, Commercial Complex, Office Complex, Education Institutions, Township and Local Body including Water Supply and Sewerage Board. The annual fee for Consent to Establish shall be calculated using the formula adopted for the industrial {UNS}, as above at para. 2 above.
(b) The annual fee for consent to operate of the projects at sub para (a) above, shall be based on the quantity of sewage generated / handled, as given below: -
| S. No. | Sewage generated /handled | Annual Fee for Consent to Operate – Local Bodies and Residential (Rs.) | Other than Residential (Rs.)
| (1) | (2) | (3) | (4)
""" + '\n'.join('| ' + ' | '.join(r) for r in sew) + f"""
4. Annual Fees for mining projects. – (a) The annual fee for grant of consent for mining project / activity will be determined based on the consented capacity of the mineral to be mined, the type of mineral, the mining area, and the type of mining. The fee shall be calculated using the following formula - CF = CC * MF * AF * TMF, where CF: Annual Consent fees (in Rs.); CC: Consented Capacity of Mineral to be mined (in Tonne / Annum); MF: Mineral Factor (based on type of Mineral); AF: Area Factor (in Rs. based on mining area); TMF: Type of Mining Factor (based on type of mining).
Note: Minimum fees: Rs. 5,000 per annum
(b) The Mineral Factor (MF) based on type of mineral mined are:
| S. No. | Minerals | Mineral Factor (MF)
| 1 | Manganese, Chromite, Steatite, Barites, Mica, Gold, Uranium, Silver, Copper, Lead, Zinc | 1.0
| 2 | Iron, Bauxite, Coal | 0.8
| 3 | Dolomite, Limestone, Gypsum, Feldspar, Garnet, Quartz, Silica State Stone, Bentonite, Pyropylite, Graphite, Phosphorite, Clays – China, White, Fire and Ball | 0.6
| 4 | Other minerals such as stone quarry, Granite, Marble, River Sand / River bed material etc. | 0.4
(c) The Area Factor (AF) based on mining area:
| S. No. | Lease hold area in ha | Area Factor (AF)
| 1 | Up to 5 | 1.0
| 2 | Above 5 to 25 | 1.2
| 3 | Above 25 to 100 | 1.4
| 4 | Above 100 to 500 | 1.6
| 5 | Above 500 | 1.7
(d) The Type of Mining Factor (TMF) based on types of mining:
| S. No. | Types of Mining | Types of Mining Factor (TMF)
| 1 | Open cast mining | 1.25
| 2 | Underground mining | 1.00
5. Annual Fees for coffee pulping activities. - (a) The annual fee for coffee pulping shall be determined on the basic fee and pulping factor, taking into account the types of pulping (i.e. wet and dry pulping) irrespective of capacity of operation, as it is a seasonal production. The fees is calculated using the following formula - CF = BF * PF, where CF: Fee (in Rs); BF: Basic Fee (i.e. Rs. 2,500 per annum); PF: Pulping Factor (based on type of pulping).
(b) The Pulping Factor (PF) based on the type of pulping:
| S. No. | Types of Pulping | Pulping Factor (PF)
| 1 | Wet pulping | 1.25
| 2 | Dry pulping | 1.00
6. Annual Fees for Aqua Culture activities. – The annual fee for aqua culture shall be determined based on the lease hold area, and the fees as follows : -
| S. No. | Lease hold area | Fees (Rs.)
| 1 | Up to 5 Ha | Nil
| 2 | Between 5 to 25 Ha | 5,000
| 3 | Above 25 to 100 Ha | 25,000
| 4 | More than 100 Ha | 1,00,000
7. Annual Fees for establishment having diesel generator as the only source. For any industrial {UN} having diesel generator set as the only source of air pollution, the annual fee will be as under-
| S. No. | Rating of diesel generator set | Fee (Rs.)
| 1 | > 250 KVA | Nil
| 2 | 250 KVA to <500 KVA | 1,000
| 3 | 500 KVA to <1 MVA | 2,000
| 4 | >1 MVA | 5,000
8. Incentives to industrial {UNS}. - The industrial {UNS} that adopt environmental conservation measures to reduce water, air and land pollutions, conserve natural resources (resource consumption per unit production) and undertake voluntary initiatives without directions of the Central Board or State Board to protect the environment using best technologies, cleaner technology, achieving levels below the national or location specific standards, shall be identified. Further Incentives may be given by the State Board after consulting the Central Board.
B. Fee for consent to Establish: The fee for obtaining consent to establish shall not exceed twice the annual fee of consent as prescribed in this Schedule.
C. Fee for consent to operate: The fee for obtaining consent to operate shall not be more than that determined by multiplying annual fee of consent and period [[{nC}]]{{in accordance with sub-paragraph (1) of paragraph 5 of these guidelines.}}
"""

# ---------- emit markup ----------
out = [f"@id {C['id']}", f"@title {C['title']}", f"@short {C['short']}", f"@code {C['code']}", '@kind Guidelines', '@label Para',
       f"@upto As amended up to {C['gsr']} (in force from 27.01.2026, date of Gazette publication)",
       f"@pdf {C['p0'][0]}|{C['p0'][1]}|{C['p0'][2]}|1", f"@pdf {C['p1'][0]}|{C['p1'][1]}|{C['p1'][2]}|1",
       f"@pdf Consolidated reference copy|pdf/{C['id']}.pdf|1|0"]
for k, v in notes.items():
    out.append(f'@note {k}|{v.replace("|", "/")}|1')
out.append('== PRE | Preamble & notification')
out.append({'air':'G.S.R. 84(E).— In exercise of the powers conferred by section 21A of the Air (Prevention and Control of Pollution) Act, 1981 (14 of 1981), the Central Government, after consultation with Central Pollution Control Board, hereby makes the following guidelines, namely: -',
 'water':'G.S.R. 85(E).—In exercise of the powers conferred by section 27A of the Water (Prevention and Control of Pollution) Act, 1974 (6 of 1974), the Central Government, after consultation with Central Pollution Control Board, hereby makes the following guidelines, namely: -'}[V])
out.append('[This text incorporates the amendments made by the ' + C['amname'] + ', ' + C['gsr'] + ', published in the Gazette on 27.01.2026 and in force from that date.]')
chap = None
for u in units:
    if u['chapter'] != chap:
        chap = u['chapter']; out.append('@chapter ' + chap)
    out.append(f"== R {u['no']} | {u['title']}")
    out += u['paras']
out.append('@chapter')
out.append(f"== FORM Form I | Application for consent to establish | Application form (First Schedule) for consent to establish under section {S}: Part A general details, plant and process, pollution control, and the list of mandatory documents. [[{nF}]]{{}} | 0:{C['f1']} | 3, 10(1), 6(7)")
out.append(f"== FORM Form II | Application for consent to operate | Application form (First Schedule) for consent to operate under section {S}, with compliance reports and mandatory documents. Since 2026 it is no longer used for renewal, because consent to operate now stays valid until cancelled. | 0:{C['f2']} | 3, 11(2)")
out.append(f"== SCH Second Schedule | Fees for consent | See paragraphs 3 and 5 | 0:{C['s2']}")
out += [l for l in SCH2.strip().split('\n')]
open(f"/home/claude/build_new/{C['id']}.txt", 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('notes', len(notes), 'units', len(units))
