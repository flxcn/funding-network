"""Build the local funding network from the audited records."""
import json
from pathlib import Path
from collections import Counter
from schmidt import insert as insert_schmidt

here = Path(__file__).resolve().parent
repo = here.parent
def read(path):
    return json.loads((repo / path).read_text())

old = read('ai_evaluation_startup_funding/events.json')
leads = {
 ('Braintrust','Seed'): ['Greylock'],
 ('LangChain','Series A'): ['Sequoia Capital'], ('LangChain','Series B'): ['IVP'],
 ('Distributional','Seed'): ['Andreessen Horowitz'], ('Distributional','Series A'): ['Two Sigma Ventures'],
 ('HoneyHive','Seed'): ['Insight Partners'], ('HoneyHive','Earlier pre-seed'): ['Zero Prime Ventures'],
 ('Vals AI','Series A'): ['Andreessen Horowitz'], ('Vals AI','Seed'): [],
 ('RagaAI','Seed'): ['pi Ventures'], ('Freeplay','Seed'): ['Renegade Partners'],
 ('Maxim AI','Seed'): ['Elevation Capital'], ('Athina AI','Seed'): ['Y Combinator'],
 ('Alinia AI','Pre-seed'): ['Speedinvest','Precursor Ventures'], ('Alinia AI','Seed'): ['Mouro Capital'],
 ('Log10','Seed'): ['TQ Ventures','Quiet Capital'], ('Gray Swan','Series A'): ['Wing Venture Capital','Madrona'],
 ('Promptfoo','Seed'): ['Andreessen Horowitz'], ('Promptfoo','Series A'): ['Insight Partners'],
 ('Vellum','Series A'): ['Leaders Fund'], ('LangWatch','Pre-seed'): ['Passion Capital'],
 ('Langfuse','Seed'): ['Lightspeed Venture Partners','General Catalyst','Y Combinator'],
 ('Haize Labs','Seed'): ['General Catalyst'], ('Composo','Pre-seed'): ['Twin Path Ventures'],
 ('Root Signals','Funding announcement'): ['Angular Ventures','Business Finland'],
 ('Artificial Analysis','Backing unquantified'): ['Nat Friedman','Daniel Gross','Andrew Ng'],
 ('Relari','Backing unquantified'): ['Y Combinator'],
}
# Explicit aliases only: keep distinct campuses separate.
UNIVERSITY_ALIASES = {
    'OHIO STATE UNIVERSITY, THE': 'Ohio State University',
    'University of California-Berkeley': 'University of California, Berkeley',
    'University of California-Santa Barbara': 'University of California, Santa Barbara',
    'University of California-Los Angeles': 'University of California, Los Angeles',
    'University of Illinois at Urbana-Champaign': 'University of Illinois Urbana-Champaign',
    'University of Virginia Main Campus': 'University of Virginia',
    'University of Wisconsin-Madison': 'University of Wisconsin–Madison',
}
records = []
def add(channel, funders, recipient, title, status, **kw):
    records.append(dict(id=len(records)+1, channel=channel, funders=funders, recipient=recipient,
                        title=title, status=status, **kw))
for r in read('ai_evaluation_funding_overview/sources.json'):
    if r['channel']=='Startup' or r['entity']=='Schmidt Sciences': continue
    nsf = r['channel']=='NSF'
    if nsf:
        name, title, funders = r['entity'], r['recipient'], ['National Science Foundation']
    else:
        name, title, funders = r['recipient'], r['scope'], [r['entity']]
        if name.startswith('METR General support'): name='METR'
        if name.startswith('Apollo Research General support'): name='Apollo Research'
    annual = {str(y):r[f'fy{y}'] for y in (2024,2025,2026)} if nsf else {}
    count = nsf and r['included']=='Yes'
    add(r['channel'],funders,name,title,r['status'], classification=r['classification'],
        domain=r['domain'], date=r['date'], fy=r['fiscal_year'], annual=annual,
        amount=r['amount'], currency=r['currency'], counted=count,
        institution=UNIVERSITY_ALIASES.get(name, name) if nsf else ('Stanford University' if name.startswith('Stanford STAIR') else ''),
        context=(nsf and not count) or r['classification'] in ('Adjacent','Unverified'),
        note=r['qualification'], source=r['source'], qualifier=r['qualifier'])

insert_schmidt(add)

for r in read('ai_evaluation_startup_round_audit/rounds.json'):
    company,event = r['company'],r['event']
    key=(company,event)
    funders=leads.get(key,[])
    if key not in leads and r['status']=='Counted':
        match=next((x for x in old if (x['company'],x['event'])==key),None)
        if match:
            names=match['funders_or_customer'].split('; ')
            funders=[{'a16z':'Andreessen Horowitz','YC':'Y Combinator'}.get(n,n)
                     for n in names if n not in ('others','AI Grant')]
    count=r['status']=='Counted'
    channel='Venture' if r['category']!='Context' and event not in ('Funding announcement','Public funding and earlier equity') else 'Other'
    add(channel,funders,company,event,r['status'],classification=r['category'],
        domain='',date=r['event_date'] or r['date_basis'],fy=r['fiscal_year'],annual={},
        amount=r['amount'],currency=r['currency'],counted=count,context=not count,
        note=r['audit_note'],source=r['source_url'],qualifier='Company round' if count else 'Outside venture subtotal')

for r in old:
    if r['funding_type'] not in ('Public grant','Public contract'): continue
    add('Other',[r['funders_or_customer']],r['company'],r['event'],r['funding_type'],
        classification='Public funding',domain='',date=r['event_date'],fy=r['fiscal_year'],
        annual={},amount=r['amount'],currency=r['currency'],counted=False,context=False,
        note=r['interpretation'],source=r['source_url'],qualifier='Public funding outside NSF sample')

for funders,recipient,title,note,source,amount,fy,date in [
    ([], 'Harbor framework','Terminal-Bench evaluation infrastructure','Open-source project. No separately verified project budget or venture round.', 'https://www.harborframework.com/',None,None,''),
    (['UK AI Security Institute','Meridian Labs'], 'Inspect AI','Open-source frontier evaluation framework','Development relationship, not a transfer of funds. Project budget unverified; the Inspect Evals maintenance fundraiser is a separate record.', 'https://inspect.aisi.org.uk/',None,None,''),
    (['Base10 Partners','Abstract','8VC'], 'Harbor (harbor.ai)','Seed','AI agent risk and insurance company distinct from Harbor framework. Announced October 2026, outside the FY2024–FY2026 window.', 'https://harbor.ai/ai',10000000,2027,'2026-10'),
]:
    add('Venture' if fy==2027 else 'Other',funders,recipient,title,
        'Outside period' if fy==2027 else 'Project context', classification='Context',domain='',date=date,fy=fy,
        annual={},amount=amount,currency='USD' if amount else '',counted=False,context=True,
        note=note,source=source,qualifier='Outside venture subtotal')

# Keep public disclosures in a separate layer. An amount here describes the
# source record and is never an input to the audited dollar series.
support_details = {
    'Phase II SBIR award': ('Public award', 2025, '2025-07-22'),
    'Aggregate funding commitments': ('Commitment', 2026, '2026-08-14'),
    'Named organizational backers': ('Disclosed backing', None, ''),
    'In-kind model access': ('In-kind support', None, ''),
    'Grant and donation disclosures': ('Grants and donations', None, ''),
    'Expected government contract': ('Expected contract', None, '2025-09-29'),
    'EU grant contribution': ('Public award', 2023, '2023-08-22'),
    'Philanthropic grant': ('Philanthropic award', None, '2025 start year'),
    'In-kind compute and API access': ('In-kind support', None, ''),
    'Paper acknowledgments': ('Research acknowledgments', None, ''),
    'Doctoral funding and implementation support': ('Related support', None, ''),
    'Additional named individual backers': ('Disclosed backing', None, ''),
    'Co-investors in recorded rounds': ('Existing-round co-investors', None, ''),
}
support_targets = {
    'Inspect Evals / Arcadia Impact ASET': ('Arcadia Impact / ASET Inspect Evals', ''),
    'University of California, Irvine / Anna Leshinskaya': ('Anna Leshinskaya', 'University of California, Irvine'),
    'University of Wisconsin–Madison / Sharon Li': ('Sharon Li', 'University of Wisconsin–Madison'),
    'Oxford / Johanna Barop and Joseph Levine': ('Johanna Barop & Joseph Levine', 'University of Oxford'),
}
for finding in read('funding-network/recipient-support-audit.json')['findings']:
    title = finding['type']
    category, fy, date = support_details[title]
    target = finding['recipient']
    recipient, institution = support_targets.get(target, (target, ''))
    evidence = finding['evidence']
    funders = finding['sources']
    if category == 'Commitment':
        funders = ['Funding commitments (donor amounts undisclosed)']
    if category == 'Existing-round co-investors':
        series_a = ['Lightspeed Venture Partners', 'Datadog', 'Factorial Capital']
        for round_name, investors in [
            ('Series A', series_a),
            ('Series B', series_a + ['Notable Capital', 'Samsung', 'Gokul Rajaram']),
        ]:
            round_record = next(r for r in records if r['channel'] == 'Venture' and
                                r['recipient'] == recipient and r['title'] == round_name and r['counted'])
            add('Support', investors, recipient, round_name + ' co-investors', category,
                support_type=category, classification='', domain='', date=round_record['date'],
                fy=round_record['fy'], annual={}, amount=None, currency='', counted=False,
                context=False, institution=institution, note=finding['interpretation'],
                source=evidence[0], qualifier='Included in the existing round',
                related_record=round_record['id'])
        continue
    add('Support', funders, recipient, title, category, support_type=category,
        classification='', domain='', date=date, fy=fy, annual={},
        amount=finding['amount'], currency=finding['currency'], counted=False,
        context=False, institution=institution, note=finding['interpretation'],
        source=evidence[0], additional_sources=evidence[1:], qualifier='Outside audited dollar totals')

assert sum(sum(v or 0 for v in r['annual'].values()) for r in records if r['channel']=='NSF' and r['counted'])==80886236
assert sum(r['amount'] for r in records if r['channel']=='Venture' and r['counted'] and r['currency']=='USD')==906400000
assert sum(r['amount'] for r in records if r['channel']=='Venture' and r['counted'] and r['currency']=='EUR')==1000000
print(dict(Counter(r['channel'] for r in records)))
(here/'dist/data.js').write_text('window.FUNDING = '+json.dumps(records,ensure_ascii=True,separators=(',',':'))+';\n')
