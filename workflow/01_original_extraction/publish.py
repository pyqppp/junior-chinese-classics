from __future__ import annotations
import json, hashlib
from pathlib import Path
from collections import Counter

BASE=Path(__file__).parent
OUT=BASE/'output'
SRC=Path('/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版')
D=json.loads((OUT/'dataset_draft.json').read_text(encoding='utf-8'))

def range_str(nums):
    nums=sorted(nums)
    if not nums: return ''
    runs=[]; a=b=nums[0]
    for x in nums[1:]:
        if x==b+1: b=x
        else: runs.append((a,b)); a=b=x
    runs.append((a,b))
    return '、'.join(str(a) if a==b else f'{a}–{b}' for a,b in runs)

def enrich():
    D['counts']={'volumes':6}
    for v in D['volumes']:
        works=[w for l in v['lessons'] for w in l['works']]
        shared=sum(len(l['shared_notes']) for l in v['lessons'])
        v['schema_version']=D['schema_version']
        v['generated_at']=D['generated_at']
        v['name']=D['name']
        v['counts']={
            'lessons':len(v['lessons']),'works':len(works),
            'work_notes':sum(len(w['notes']) for w in works),
            'shared_notes':shared,
            'notes':sum(len(w['notes']) for w in works)+shared,
            'appreciations':sum(1 for w in works if w['appreciation'] is not None),
            'body_characters':sum(len(w['text_compact']) for w in works),
            'appreciation_characters':sum(len(w['appreciation_compact'] or '') for w in works),
            'note_characters':sum(len(n['text']) for w in works for n in w['notes'])+sum(len(n['text']) for l in v['lessons'] for n in l['shared_notes']),
            'source_textbook_pages':sum(len(w['textbook_pages']) for w in works) and len(set(w['textbook_pages'][0] for w in works)),
        }
        # remove awkward provisional source page count; use unique textbook pages below
        del v['counts']['source_textbook_pages']
        v['counts']['textbook_pages']=len({p for l in v['lessons'] for p in l['textbook_pages']})
        sec=Counter(w['section'] for w in works)
        v['counts']['sections']=dict(sec)
    D['counts']={
        'volumes':len(D['volumes']),
        'lessons':sum(v['counts']['lessons'] for v in D['volumes']),
        'works':sum(v['counts']['works'] for v in D['volumes']),
        'notes':sum(v['counts']['notes'] for v in D['volumes']),
        'work_notes':sum(v['counts']['work_notes'] for v in D['volumes']),
        'shared_notes':sum(v['counts']['shared_notes'] for v in D['volumes']),
        'appreciations':sum(v['counts']['appreciations'] for v in D['volumes']),
        'body_characters':sum(v['counts']['body_characters'] for v in D['volumes']),
        'appreciation_characters':sum(v['counts']['appreciation_characters'] for v in D['volumes']),
        'note_characters':sum(v['counts']['note_characters'] for v in D['volumes']),
    }
enrich()

# ---------- per-volume JSON and all-in-one JSON ----------
for v in D['volumes']:
    filename=v['volume']+'.json'
    (OUT/filename).write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# remove the old provisional volume_*.json files from the output directory
for p in OUT.glob('volume_*.json'):
    p.unlink()

(OUT/'全六册.json').write_text(json.dumps(D,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# ---------- JSONL ----------
works=[(v,l,w) for v in D['volumes'] for l in v['lessons'] for w in l['works']]
with (OUT/'works.jsonl').open('w',encoding='utf-8') as f:
    for v,l,w in works:
        rec={'schema_version':D['schema_version'],**w}
        f.write(json.dumps(rec,ensure_ascii=False,separators=(',',':'))+'\n')

# ---------- index.json ----------
idx={
 'schema_version':D['schema_version'],'name':D['name'],'generated_at':D['generated_at'],
 'description':D['description'],'source_directory':D['source_directory'],'counts':D['counts'],
 'schema_file':'schema.json','readme':'README.md','validation_report':'校验报告.json',
 'files':{'all_json':'全六册.json','jsonl':'works.jsonl',
          'markdown_files':[v['volume']+'.md' for v in D['volumes']],
          'json_files':[v['volume']+'.json' for v in D['volumes']]},
 'volumes':[{'volume':v['volume'],'volume_code':v['volume_code'],'edition':v['edition'],
             'source_pdf':v['source_pdf'],'source_pdf_page_count':v['source_pdf_page_count'],
             'json_file':v['volume']+'.json','markdown_file':v['volume']+'.md',
             'counts':v['counts']} for v in D['volumes']],
 'works':[{'id':w['id'],'volume':w['volume'],'volume_code':w['volume_code'],'unit':w['unit'],
           'section':w['section'],'lesson_id':w['lesson_id'],'lesson':w['lesson'],
           'title':w['title'],'author':w['author'],'dynasty':w['dynasty'],'genre':w['genre'],
           'pdf_pages':w['pdf_pages'],'textbook_pages':w['textbook_pages'],
           'has_appreciation':w['appreciation'] is not None,'note_count':len(w['notes']),
           'shared_note_count':len(w['lesson_shared_notes'])} for _,_,w in works],
}
(OUT/'index.json').write_text(json.dumps(idx,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# ---------- Markdown per volume ----------
for v in D['volumes']:
    lines=[]; A=lines.append
    A(f"# 统编版初中语文古诗文：{v['volume']}")
    A('')
    A(f"- 源 PDF：`{v['source_pdf']}`")
    A(f"- 版本标记：{v['edition']}")
    A(f"- 内容：{v['counts']['lessons']} 个古诗文板块、{v['counts']['works']} 篇作品、{v['counts']['notes']} 条注释、{v['counts']['appreciations']} 篇赏析")
    A('- 页码：教材页码与 PDF 物理页码并列；本册 PDF 页码 = 教材页码 + 7')
    A('- 说明：正文保留教材版面分行；注释依教材顺序排列；课外古诗词诵读含赏析；不含预习、课后练习。')
    A('- 完整字段说明、提取方法与校验结果见 `README.md`。')
    A('')
    units=[]
    for l in v['lessons']:
        if l['unit'] not in units: units.append(l['unit'])
    for u in units:
        A(f"## {u}")
        A('')
        for l in v['lessons']:
            if l['unit']!=u: continue
            A(f"### {l['lesson']}")
            A('')
            A(f"- 板块：{l['section']}")
            A(f"- 页码：PDF {range_str(l['pdf_pages'])}；教材 {range_str(l['textbook_pages'])}")
            if l['shared_notes']:
                A('')
                A('**本课共享注释**（与作品注释合并后才是本课完整注释）')
                A('')
                for n in l['shared_notes']:
                    A(f"{n['order']}. {n['text']}（教材第{n['textbook_page']}页）")
            for w in l['works']:
                A('')
                A(f"#### {w['title']}")
                A('')
                A(f"- 作者：{w['author']}（{w['dynasty']}）")
                A(f"- 体裁：{w['genre']}")
                A(f"- 页码：PDF {range_str(w['pdf_pages'])}；教材 {range_str(w['textbook_pages'])}")
                by=w.get('byline')
                if by:
                    A(f"- 教材署名：{by}")
                else:
                    A('- 教材署名：未单列（作者/出处据教材注释与通行归属补全）')
                if w['appreciation'] is not None:
                    A(f"- 含赏析：是")
                A('')
                for tl in w['text_lines']:
                    A(tl+'  ')
                A('')
                A('**注释**')
                A('')
                for n in w['notes']:
                    A(f"{n['order']}. {n['text']}（教材第{n['textbook_page']}页）")
                if w['appreciation'] is not None:
                    A('')
                    A('**赏析**')
                    A('')
                    for al in w['appreciation_lines']:
                        A(al+'  ')
                    A('')
    (OUT/(v['volume']+'.md')).write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8')

# ---------- JSON Schema ----------
schema={
 '$schema':'https://json-schema.org/draft/2020-12/schema',
 'title':'统编版初中语文古诗文单篇记录',
 'description':'works.jsonl 每行、或每册 JSON 的 lessons[].works[] 均使用此对象。',
 'type':'object',
 'required':['id','volume','volume_code','unit','section','lesson_id','lesson','title','author','dynasty','byline','genre','text','text_lines','text_compact','appreciation','appreciation_lines','appreciation_compact','notes','lesson_shared_notes','pdf_pages','textbook_pages','source_pdf'],
 'properties':{
  'id':{'type':'string','pattern':'^(7A|7B|8A|8B|9A|9B)-[A-Z0-9]+-\\d{2}$'},
  'volume':{'type':'string'},'volume_code':{'type':'string'},'unit':{'type':'string'},
  'section':{'enum':['课内古诗文','课外古诗词诵读']},'lesson_id':{'type':'string'},
  'lesson_no':{'type':['integer','null']},'lesson_title':{'type':'string'},'lesson':{'type':'string'},
  'title':{'type':'string'},'author':{'type':'string'},'dynasty':{'type':'string'},
  'byline':{'type':['string','null']},'genre':{'enum':['诗','词','曲','文言文']},
  'text':{'type':'string'},'text_lines':{'type':'array','items':{'type':'string'}},
  'text_compact':{'type':'string'},
  'appreciation':{'type':['string','null']},'appreciation_lines':{'type':'array','items':{'type':'string'}},
  'appreciation_compact':{'type':['string','null']},
  'notes':{'type':'array','items':{'$ref':'#/$defs/note'}},
  'lesson_shared_notes':{'type':'array','items':{'$ref':'#/$defs/note'}},
  'pdf_pages':{'type':'array','items':{'type':'integer','minimum':1}},
  'textbook_pages':{'type':'array','items':{'type':'integer','minimum':1}},
  'source_pdf':{'type':'string'},'source_directory':{'type':'string'},'extraction':{'type':'string'}
 },
 '$defs':{
  'note':{'type':'object','required':['order','text','pdf_page','textbook_page','marker','is_source_note'],
          'properties':{'order':{'type':'integer','minimum':1},'text':{'type':'string'},
                        'pdf_page':{'type':'integer'},'textbook_page':{'type':'integer'},
                        'marker':{'type':'string'},'is_source_note':{'type':'boolean'}}}
 }
}
(OUT/'schema.json').write_text(json.dumps(schema,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

print('published',len(works),'works; counts',D['counts'])
