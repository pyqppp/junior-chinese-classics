from __future__ import annotations
import json, hashlib
from pathlib import Path
from collections import Counter

BASE=Path('/Users/pengyingqi/古诗文提取工作')
OUT=BASE/'output'
NEW=BASE/'新版九下'
D=json.loads((BASE/'output_backup_before_new_9b'/'全六册.json').read_text(encoding='utf-8'))
newv=json.loads((NEW/'新九年级下册.draft.json').read_text(encoding='utf-8'))
assert D['volumes'][-1]['volume_code']=='九下'
oldv=D['volumes'][-1]
oldids=[w['id'] for l in oldv['lessons'] for w in l['works']]

# preserve a machine-readable record of what was removed relative to the prior edition
def details(w):
    return {'id':w['id'],'title':w['title'],'unit':w['unit'],'lesson':w['lesson']}
removed=[details(w) for l in oldv['lessons'] for w in l['works'] if w['id'] not in {x['id'] for l in newv['lessons'] for x in l['works']}]
D['volumes'][-1]=newv

def recalc_v(v):
    works=[w for l in v['lessons'] for w in l['works']]
    shared=sum(len(l['shared_notes']) for l in v['lessons'])
    return {
        'lessons':len(v['lessons']),'works':len(works),
        'work_notes':sum(len(w['notes']) for w in works),'shared_notes':shared,
        'notes':sum(len(w['notes']) for w in works)+shared,
        'appreciations':sum(1 for w in works if w['appreciation'] is not None),
        'body_characters':sum(len(w['text_compact']) for w in works),
        'appreciation_characters':sum(len(w['appreciation_compact'] or '') for w in works),
        'note_characters':sum(len(n['text']) for w in works for n in w['notes'])+sum(len(n['text']) for l in v['lessons'] for n in l['shared_notes']),
        'textbook_pages':len({p for l in v['lessons'] for p in l['textbook_pages']}),
        'sections':dict(Counter(w['section'] for w in works)),
    }
for v in D['volumes']:
    v['counts']=recalc_v(v)
D['counts']={'volumes':len(D['volumes'])}
for key in ['lessons','works','notes','work_notes','shared_notes','appreciations','body_characters','appreciation_characters','note_characters']:
    D['counts'][key]=sum(v['counts'][key] for v in D['volumes'])
D['description']='从统编版初中语文六册教材抽取的课内古诗文及课外古诗词诵读正文、教材注释和赏析；九年级下册已按2027年春季统编修订版分享图片重新整理。'
D['revision']={
    'id':'2027年春季统编修订版九年级下册',
    'applied_on':'2026-12-20',
    'source_url':'https://mp.weixin.qq.com/s/0gNspadGuTL3_K6WDOt82g',
    'source_account':'微信公众号 聂成华',
    'source_images':166,
    'image_pdf':'语文九年级下册（2027年春季统编修订版，公众号分享图片）.pdf',
    'previous_lessons':oldv['counts']['lessons'],
    'previous_works':oldv['counts']['works'],
    'previous_notes':oldv['counts']['notes'],
    'current_lessons':newv['counts']['lessons'],
    'current_works':newv['counts']['works'],
    'current_notes':newv['counts']['notes'],
    'removed_works':removed,
    'note':'旧版九年级下册的24篇作品已全部替换为新版6个古诗文板块、15篇作品；未与旧版混合保留。',
}
D['scope']['note']='六年级下册（九年级下册）为2027年春季统编修订版；前五册仍为原六册PDF中的依据2022年版课程标准修订版本。'
# normalise wording for user-facing
D['scope']['note']='九年级下册为2027年春季统编修订版；前五册仍为原六册PDF中的依据2022年版课程标准修订版本。'
D['generated_at']='2026-12-20'
D['data_version']='1.1.0'
# record exactly which unchanged-ID works have changed text/notes/appreciation
oldw={w['id']:w for l in oldv['lessons'] for w in l['works']}
neww={w['id']:w for l in newv['lessons'] for w in l['works']}
D['revision']['text_changed_works']=[k for k in neww if oldw[k]['text_compact']!=neww[k]['text_compact']]
D['revision']['appreciation_changed_works']=[k for k in neww if (oldw[k]['appreciation_compact'] or '')!=(neww[k]['appreciation_compact'] or '')]
D['revision']['note_text_changed_works']=[k for k in neww if [n['text'] for n in oldw[k]['notes']]!=[n['text'] for n in neww[k]['notes']]]
D['revision']['source_anomalies']=newv.get('source_anomalies',[])

def write_json(path,obj):
    path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

for v in D['volumes']:
    v['schema_version']=D['schema_version']; v['generated_at']=D['generated_at']; v['name']=D['name']
    write_json(OUT/(v['volume']+'.json'),v)
write_json(OUT/'全六册.json',D)

works=[(v,l,w) for v in D['volumes'] for l in v['lessons'] for w in l['works']]
with (OUT/'works.jsonl').open('w',encoding='utf-8') as f:
    for v,l,w in works:
        rec={'schema_version':D['schema_version'],**w}
        f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')

idx={
 'schema_version':D['schema_version'],'data_version':D['data_version'],'name':D['name'],'generated_at':D['generated_at'],
 'description':D['description'],'source_directory':D['source_directory'],'counts':D['counts'],
 'schema_file':'schema.json','readme':'README.md','validation_report':'校验报告.json','revision':D['revision'],
 'files':{'all_json':'全六册.json','jsonl':'works.jsonl',
          'markdown_files':[v['volume']+'.md' for v in D['volumes']],
          'json_files':[v['volume']+'.json' for v in D['volumes']]},
 'volumes':[{'volume':v['volume'],'volume_code':v['volume_code'],'edition':v['edition'],
             'source_pdf':v['source_pdf'],'source_pdf_page_count':v['source_pdf_page_count'],
             'json_file':v['volume']+'.json','markdown_file':v['volume']+'.md','counts':v['counts']} for v in D['volumes']],
 'works':[{'id':w['id'],'volume':w['volume'],'volume_code':w['volume_code'],'unit':w['unit'],
           'section':w['section'],'lesson_id':w['lesson_id'],'lesson':w['lesson'],
           'title':w['title'],'author':w['author'],'dynasty':w['dynasty'],'genre':w['genre'],
           'pdf_pages':w['pdf_pages'],'textbook_pages':w['textbook_pages'],
           'has_appreciation':w['appreciation'] is not None,'note_count':len(w['notes']),
           'shared_note_count':len(w['lesson_shared_notes'])} for _,_,w in works],
}
write_json(OUT/'index.json',idx)

def range_str(nums):
    nums=sorted(nums)
    if not nums: return ''
    runs=[]; a=b=nums[0]
    for x in nums[1:]:
        if x==b+1: b=x
        else: runs.append((a,b)); a=b=x
    runs.append((a,b))
    return '、'.join(str(a) if a==b else f'{a}–{b}' for a,b in runs)

for v in D['volumes']:
    A=[]; lines=A
    def add(x): lines.append(x)
    add(f"# 统编版初中语文古诗文：{v['volume']}"); add('')
    add(f"- 源文件：`{v['source_pdf']}`")
    add(f"- 版本标记：{v['edition']}")
    add(f"- 内容：{v['counts']['lessons']} 个古诗文板块、{v['counts']['works']} 篇作品、{v['counts']['notes']} 条注释、{v['counts']['appreciations']} 篇赏析")
    if v['volume_code']=='九下':
        add('- 页码：教材页码与 PDF 物理页码并列；本册新版图片 PDF 的页码与教材印刷页码相同')
    else:
        add('- 页码：教材页码与 PDF 物理页码并列；本册 PDF 页码 = 教材页码 + 7')
    add('- 说明：正文保留分行；注释依教材顺序排列；课外古诗词诵读含赏析；不含预习、课后练习。')
    add('- 完整字段说明、提取方法与校验结果见 `README.md`。')
    add('')
    units=[]
    for l in v['lessons']:
        if l['unit'] not in units: units.append(l['unit'])
    for u in units:
        add(f"## {u}"); add('')
        for l in v['lessons']:
            if l['unit']!=u: continue
            add(f"### {l['lesson']}"); add('')
            add(f"- 板块：{l['section']}")
            add(f"- 页码：PDF {range_str(l['pdf_pages'])}；教材 {range_str(l['textbook_pages'])}")
            if l['shared_notes']:
                add(''); add('**本课共享注释**（与作品注释合并后才是本课完整注释）'); add('')
                for n in l['shared_notes']:
                    add(f"{n['order']}. {n['text']}（教材第{n['textbook_page']}页）")
            for w in l['works']:
                add(''); add(f"#### {w['title']}"); add('')
                add(f"- 作者：{w['author']}（{w['dynasty']}）")
                add(f"- 体裁：{w['genre']}")
                add(f"- 页码：PDF {range_str(w['pdf_pages'])}；教材 {range_str(w['textbook_pages'])}")
                if w.get('byline'): add(f"- 教材署名：{w['byline']}")
                else: add('- 教材署名：未单列（作者/出处据教材注释与通行归属补全）')
                if w['appreciation'] is not None: add('- 含赏析：是')
                add('')
                for tl in w['text_lines']: add(tl+'  ')
                add(''); add('**注释**'); add('')
                for n in w['notes']: add(f"{n['order']}. {n['text']}（教材第{n['textbook_page']}页）")
                if w['appreciation'] is not None:
                    add(''); add('**赏析**'); add('')
                    for al in w['appreciation_lines']: add(al+'  ')
                    add('')
    (OUT/(v['volume']+'.md')).write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8')
print('published',D['counts'])
