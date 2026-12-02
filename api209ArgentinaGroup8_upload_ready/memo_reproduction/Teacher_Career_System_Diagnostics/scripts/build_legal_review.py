"""Rebuild an explicitly partial, source-traceable review of the supplied corpus.

Selections below were reviewed for the literal provision stated. They do not
verify a complete amendment chain, exhaustive absence, or survey-date applicability.
Unselected and ambiguous provisions remain unresolved, never zero.
"""
from pathlib import Path
import csv, json, re, hashlib, shutil, unicodedata, os

ROOT=Path(__file__).resolve().parents[1]
SOURCE=Path(os.environ.get('LEGAL_REVIEW_ROOT',str(ROOT.parent/'Statute_Motivation_2023')))
STATUTES=Path(os.environ.get('STATUTES_ROOT',str(ROOT.parent/'Teaching Statutes')))
INDICATORS={
 'credential_entry_clause':('Access and Stability','A credential eligibility provision for entry is explicit in the reviewed text.'),
 'employment_stability_clause':('Access and Stability','Employment stability is explicitly protected, subject to the stated conditions.'),
 'classroom_career_path':('Progress and Recognition','Explicit professional advancement through classroom-based posts. Generic seniority pay, specialist subject titles, and transfers do not qualify.'),
 'seniority_pay_clause':('Progress and Recognition','The reviewed text explicitly recognizes seniority-related pay. This does not quantify the relative weight of seniority.'),
 'annual_appraisal_clause':('Merit and Performance','An explicit annual appraisal provision. Its existence does not establish quality or implementation.'),
 'appraisal_for_promotion':('Merit and Performance','An explicit appraisal/concept requirement for at least one promotion track. Does not show merit outweighs seniority.'),
 'training_support_clause':('Conditions and Training','Explicit support for professional learning, including authority-provided courses, scholarships, or training leave. Types of entitlement differ.'),
 'substitution_procedure':('Conditions and Training','An operative provision on substitute appointments. Does not establish timely or adequate actual coverage.')}
JURIS=[
 (2,'Ciudad Autónoma de Buenos Aires','S003'),(6,'Buenos Aires','S001'),(10,'Catamarca','S004'),
 (22,'Chaco','S005'),(26,'Chubut','S007'),(14,'Córdoba','S012'),(18,'Corrientes','S009'),
 (30,'Entre Ríos','S015'),(34,'Formosa','S017'),(38,'Jujuy','S018'),(42,'La Pampa','S020'),
 (46,'La Rioja','S021'),(50,'Mendoza','S022'),(54,'Misiones','S025'),(58,'Neuquén','S016'),
 (62,'Río Negro','S027'),(66,'Salta','S028'),(70,'San Juan','S030'),(74,'San Luis','S031'),
 (78,'Santa Cruz','S034'),(82,'Santa Fe','S038'),(86,'Santiago del Estero','S041'),
 (94,'Tierra del Fuego','S046'),(90,'Tucumán','S051')]
# Page and bounded quotation selectors approved in the review. Wording is Spanish.
SELECTIONS={}
def add(sid,key,page,pattern,note=''):
 SELECTIONS[sid,key]=(page,pattern,note)

# Stability: observed clauses in the local documents, not verified 2023 rules.
for sid,page in {'S001':3,'S003':5,'S004':2,'S005':2,'S007':10,'S009':4,'S012':3,'S015':2,'S016':3,'S017':3,'S018':2,'S020':5,'S021':4,'S022':4,'S025':2,'S027':7,'S028':2,'S030':2,'S031':2,'S034':3,'S041':3,'S046':2,'S051':1}.items():
 add(sid,'employment_stability_clause',page,r'estabilidad.{0,35}cargo','Read the scope and conditions in the attached page. Does not guarantee permanent status to every appointee.')

for sid,page in {'S001':33,'S004':9,'S005':8,'S007':17,'S012':16,'S015':7,'S016':8,'S017':21,'S018':14,'S020':60,'S021':15,'S022':13,'S025':6,'S027':40,'S028':6,'S030':17,'S031':10,'S034':8,'S041':34,'S046':5,'S051':8}.items():
 add(sid,'annual_appraisal_clause',page,r'(?:calificaci[oó]n.{0,65}(?:ser[aá]\s+anual|anualmente)|calificado\s+anualmente)')
add('S003','annual_appraisal_clause',47,r'La calificaci[oó]n y el concepto ser[aá]n anuales')

for sid,page in {'S001':11,'S004':13,'S005':10,'S007':8,'S009':27,'S015':13,'S016':11,'S018':12,'S020':118,'S021':5,'S022':5,'S027':55,'S028':8,'S034':11,'S046':7,'S051':11}.items():
 add(sid,'seniority_pay_clause',page,r'bonificaci[oó]n\s+por\s+antig[uü]edad','A pay provision or pay-related reference. No numerical cross-province comparability is assumed.')
add('S017','seniority_pay_clause',26,r'suplemento por antig[uü]edad')
add('S031','seniority_pay_clause',33,r'remuneraciones por antig[uü]edad','Provision occurs in a particular statutory branch; general scope requires additional review.')

for sid,page in {'S004':9,'S005':8,'S016':9,'S022':14,'S025':6,'S028':6,'S031':10,'S046':5}.items():
 add(sid,'training_support_clause',page,r'superaci[oó]n\s+t[eé]cnica')
add('S003','training_support_clause',5,r'capacitaci[oó]n y actualizaci[oó]n integral y gratuita')
add('S018','training_support_clause',15,r'promover[aá] el perfeccionamiento')
add('S001','training_support_clause',31,r'Por estudio o perfeccionamiento docente','Training-related leave, not an unconditional funded course entitlement.')

for sid,page in {'S001':18,'S003':31,'S004':6,'S007':11,'S009':13,'S015':5,'S016':6,'S017':9,'S020':22,'S022':11,'S027':35,'S028':4,'S030':4,'S034':6,'S041':10,'S046':3}.items():
 add(sid,'credential_entry_clause',page,r'(?:poseer|tener).{0,45}t[ií]tulo.{0,35}(?:docente|habilitante)','Read exceptions and level-specific rules in the full page. Does not imply all staff meet the requirement.')

add('S003','classroom_career_path',5,r'posibilidad de ascenso en la carrera profesional a trav[eé]s de cargos de desempe[nñ]o en el aula','Explicit classroom-career right. Actual posts, implementation and dates require separate checks. CABA Law 6544/2022 provides an official historical corroboration.')
for sid,page in {'S005':8,'S017':17,'S018':6,'S016':22,'S027':83,'S034':22,'S046':13}.items():
 add(sid,'appraisal_for_promotion',page,r'(?:Haya merecido concepto|Haber merecido concepto|concepto no inferior|concepto de BUENO|haber obtenido concepto no inferior)',
  'At least one promotion track only. Not a measure of appraisal quality or its weight relative to seniority. Full level-specific scope remains to be harmonized.')
for sid,page in {'S004':29,'S005':27,'S009':72,'S015':17,'S017':61,'S022':32,'S025':23}.items():
 add(sid,'substitution_procedure',page,r'designaci[oó]n de (?:los )?suplentes?',
  'Appointment provision found in the reviewed instrument. Some examples concern a specific level; does not establish primary-school comparability.')
add('S038','substitution_procedure',20,r'Para cubrir las suplencias de cargos docentes','Explicit initial/primary/special education substitute-entry procedure.')

inventory=list(csv.DictReader((SOURCE/'evidence/local_source_inventory.csv').open()))
inv={r['source_id']:r for r in inventory};all_files=list(STATUTES.rglob('*.pdf'))
norm=lambda x:unicodedata.normalize('NFC',x)
source_rows=[];pages={}
for sid in sorted({s for _,_,s in JURIS}):
 r=inv[sid];matches=[p for p in all_files if norm(p.name)==norm(r['filename']) and (norm(p.parent.name)==norm(r['jurisdiction_folder']) or r['jurisdiction_folder']=='National')]
 if len(matches)!=1:raise ValueError((sid,matches))
 f=matches[0];sha=hashlib.sha256(f.read_bytes()).hexdigest();assert sha==r['sha256']
 pages[sid]=json.loads((SOURCE/f'evidence/text/{sid}.json').read_text())
 shutil.copy2(SOURCE/f'evidence/text/{sid}.json',ROOT/f'evidence/text/{sid}.json')
 source_rows.append(dict(source_id=sid,source_filename=f.name,jurisdiction_folder=r['jurisdiction_folder'],pages=r['pages'],sha256=sha))

rows=[];ledger=[];eid=1
for code,name,sid in JURIS:
 for key,(dim,definition) in INDICATORS.items():
  row=dict(jurisdiction_id=code,jurisdiction=name,dimension=dim,indicator=key,
   evidence_status='Unresolved',documented_value='',source_id='',pdf_page='',evidence_id='',
   complete_2022_amendment_chain_verified=0,complete_2023_amendment_chain_verified=0,
   scope='Reviewed local instruments. Levels and instrument dates differ. No causal or survey-date rule coefficient.',
   review_note='Not established in the reviewed passages. This is not evidence the provision is absent.')
  if (sid,key) in SELECTIONS:
   pg,pattern,note=SELECTIONS[sid,key];text=' '.join(pages[sid][pg-1]['text'].split())
   match=re.search(pattern,text,re.I)
   if not match:raise ValueError((sid,key,pg,pattern))
   quote=text[max(0,match.start()-100):min(len(text),match.end()+420)]
   evidence=f'L{eid:03d}';eid+=1
   ledger.append(dict(evidence_id=evidence,jurisdiction_id=code,jurisdiction=name,indicator=key,source_id=sid,pdf_page=pg,
    quote_es=quote,interpretation_en=definition,scope_note=note))
   row.update(evidence_status='Documented_in_reviewed_text',documented_value=1,source_id=sid,pdf_page=pg,evidence_id=evidence,review_note=note or 'Literal clause documented. Current and survey-date applicability not fully verified.')
  if sid in ['S016','S027','S034']:
   row['scope']+=' National-statute-derived text. Provincial adoption, amendments and implementation need verification; not an independent national rule observation.'
  rows.append(row)

def write(name,data):
 with (ROOT/name).open('w',newline='',encoding='utf-8') as f:
  writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
write('data/legal_indicator_dictionary.csv',[dict(indicator=k,dimension=v[0],definition=v[1]) for k,v in INDICATORS.items()])
write('data/legal_review_long.csv',rows);write('data/legal_evidence_ledger.csv',ledger);write('data/legal_source_manifest.csv',source_rows)
print(f'{len(rows)} jurisdiction-indicator cells; {len(ledger)} documented clauses. All other cells unresolved. No absence coded as zero.')
