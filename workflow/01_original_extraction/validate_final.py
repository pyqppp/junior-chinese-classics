from __future__ import annotations
import json, re, hashlib
from pathlib import Path
from collections import Counter, defaultdict
from manifest_data import BLOCKS

OUT=Path(__file__).parent/'output'
data=json.loads((OUT/'dataset_draft.json').read_text(encoding='utf-8'))
checks=[]
def check(name,cond,detail=''):
    checks.append({'name':name,'ok':bool(cond),'detail':detail})
    if not cond: raise AssertionError(f'{name}: {detail}')

vols=data['volumes']
check('volume_count',len(vols)==6, str(len(vols)))
check('volume_order',[v['volume_code'] for v in vols]==['七上','七下','八上','八下','九上','九下'])
allworks=[w for v in vols for l in v['lessons'] for w in l['works']]
alllessons=[l for v in vols for l in v['lessons']]
check('lesson_count',len(alllessons)==58,str(len(alllessons)))
check('work_count',len(allworks)==133,str(len(allworks)))
check('unique_work_ids',len({w['id'] for w in allworks})==133)
check('unique_lesson_ids',len({l['id'] for l in alllessons})==58)
for v in vols:
    exp=sum(len(b.get('keep_titles',b['all_titles'])) for b in BLOCKS if b['vol']==v['volume_code'])
    check(f"works_{v['volume_code']}",v['counts']['works']==exp,f"{v['counts']['works']} != {exp}")
    for l in v['lessons']:
        check(f"workids_{l['id']}",l['work_ids']==[w['id'] for w in l['works']])
    for l in v['lessons']:
        for n in l['shared_notes']:
            check(f"shared_note_{l['id']}_{n['order']}", bool(n['text']), n['text'][:50])
# text integrity
for w in allworks:
    check(f"text_{w['id']}", bool(w['text']) and w['text']=='\n'.join(w['text_lines']) and w['text_compact']==w['text'].replace('\n',''))
    check(f"lines_{w['id']}",all(isinstance(x,str) and x and x==x.strip() for x in w['text_lines']))
    if w['section']=='课外古诗词诵读':
        check(f"appr_{w['id']}",w['appreciation'] is not None and len(w['appreciation_lines'])>0)
        check(f"appr_lines_{w['id']}",w['appreciation']=='\n'.join(w['appreciation_lines']) and w['appreciation_compact']==w['appreciation'].replace('\n',''))
    else:
        check(f"no_appr_{w['id']}",not w['appreciation_lines'] and w['appreciation'] is None)
    for x in [w['text'],w['appreciation'] or '']:
        check(f"no_ctrl_{w['id']}",'\ufffd' not in x and '\ufeff' not in x and '\u200b' not in x and '\t' not in x and '\u00a0' not in x)
# note integrity (including shared)
allnotes=[]
for w in allworks:
    for i,n in enumerate(w['notes'],1):
        check(f"note_order_{w['id']}_{i}",n['order']==i,str(n))
        check(f"note_text_{w['id']}_{i}",bool(n['text']) and n['text']==n['text'].strip() and '\n' not in n['text'])
        allnotes.append((w['id'],'work',n))
for l in alllessons:
    for i,n in enumerate(l['shared_notes'],1):
        check(f"shared_order_{l['id']}_{i}",n['order']==i)
        check(f"shared_text_{l['id']}_{i}",bool(n['text']) and n['text']==n['text'].strip() and '\n' not in n['text'])
        allnotes.append((l['id'],'lesson',n))
# page math
for w in allworks:
    check(f'page_map_{w["id"]}',w['textbook_pages']==[p-7 for p in w['pdf_pages']] and all(p>=1 for p in w['pdf_pages']))
for l in alllessons:
    check(f'page_map_{l["id"]}',l['textbook_pages']==[p-7 for p in l['pdf_pages']])
# no leakage of excluded modern fables or lesson apparatus
for w in allworks:
    blob=w['text']+'\n'+'\n'.join(n['text'] for n in w['notes'])
    for bad in ['赫耳墨斯','蚊子和狮子','伊索寓言']:
        check(f'no_excluded_{w["id"]}_{bad}',bad not in blob)
    for bad in ['思考·探究','思考探究','积累拓展','阅读提示','预习']:
        check(f'no_apparatus_{w["id"]}_{bad}',bad not in blob)
# common char checks
allblob=''.join(w['text']+(w['appreciation'] or '')+''.join(n['text'] for n in w['notes']+w['lesson_shared_notes']) for w in allworks)
allowed_bad=re.findall(r'[\x00-\x08\x0b\x0c\x0e-\x1f\ufffd]',allblob)
check('no_control_chars',not allowed_bad,str(allowed_bad[:20]))
# prose/verse text ends in sensible final punctuation
for w in allworks:
    check(f'endpunct_{w["id"]}',w['text'].rstrip().endswith(tuple('。！？”）》')) or w['text'].rstrip().endswith('”'),repr(w['text'][-30:]))
# numbers
notes_total=sum(len(w['notes']) for w in allworks)+sum(len(l['shared_notes']) for l in alllessons)
check('notes_total',notes_total==1963,str(notes_total))
check('appreciation_total',sum(bool(w['appreciation_lines']) for w in allworks)==48)
# metadata completeness
for w in allworks:
    check(f'meta_{w["id"]}',bool(w['author']) and bool(w['dynasty']) and bool(w['genre']) and bool(w['title']))
report={
 'schema_version':data['schema_version'],
 'generated_at':data['generated_at'],
 'summary':{'volumes':6,'lessons':len(alllessons),'works':len(allworks),'notes':notes_total,
            'appreciation_works':sum(bool(w['appreciation_lines']) for w in allworks),
            'text_chars':sum(len(w['text_compact']) for w in allworks),
            'appreciation_chars':sum(len(w['appreciation_compact'] or '') for w in allworks),
            'note_chars':sum(len(n['text']) for _,_,n in allnotes)},
 'checks':{'total':len(checks),'passed':sum(c['ok'] for c in checks),'failed':sum(not c['ok'] for c in checks)},
 'details':checks,
}
(OUT/'validation_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report['summary'],ensure_ascii=False,indent=2)); print('checks',len(checks),'passed')
