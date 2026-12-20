from __future__ import annotations
import json, re, html, hashlib
from pathlib import Path
from collections import defaultdict

DATA=Path('/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版/古诗文机器可读/全六册.json')
OUT=Path('/Users/pengyingqi/古诗文提取工作/复习电子书')
SRC=OUT/'source'; SRC.mkdir(parents=True,exist_ok=True)
BOOK_TITLE='统编版初中语文古诗文复习'
BOOK_SUBTITLE='全六册 · 原文 · 注释 · 赏析'
BOOK_AUTHOR='教材原文整理'
BOOK_DATE='2026-12-20'

D=json.loads(DATA.read_text(encoding='utf-8'))
vols=D['volumes']; works=[w for v in vols for l in v['lessons'] for w in l['works']]
assert len(works)==124

def esc(s): return html.escape(s, quote=True)
def norm_head(s):
    s=s.strip()
    s=re.sub(r'（[^）]*）','',s)
    s=re.sub(r'\([^)]*\)','',s)
    s=re.sub(r'\s+','',s)
    return s

def headword(note):
    if note.get('is_source_note'): return None
    m=re.match(r'^〔(.*?)〕',note['text'])
    if not m: raise AssertionError(('no headword',note))
    return norm_head(m.group(1))

def anchor_ids(wid, order, shared=False, lesson_id=None):
    base = f'shared-{lesson_id.lower()}-{order:02d}' if shared else f'{wid.lower()}-{order:02d}'
    return f'fnref-{base}', f'fn-{base}'

link_manifest=[]
inline_count=0; source_count=0; shared_count=0
missing=[]

for w in works:
    text=w['text_compact']; cursor=0
    for n in sorted(w['notes'],key=lambda x:x['order']):
        rid,nid=anchor_ids(w['id'],n['order'])
        if n.get('is_source_note'):
            link_manifest.append({'kind':'source','work_id':w['id'],'order':n['order'],'ref_id':rid,'note_id':nid,'headword':None})
            source_count+=1; continue
        h=headword(n)
        if w['id']=='9B-EX1-03' and n['order']==3:
            h='斫去桂婆娑，人道是，清光更多'
        pos=text.find(h,cursor)
        if pos<0:
            missing.append((w['id'],n['order'],h)); continue
        cursor=pos+len(h)
        link_manifest.append({'kind':'inline','work_id':w['id'],'order':n['order'],'ref_id':rid,'note_id':nid,'headword':h,'start':pos,'end':cursor})
        inline_count+=1

for v in vols:
    for l in v['lessons']:
        for n in l['shared_notes']:
            rid,nid=anchor_ids(None,n['order'],shared=True,lesson_id=l['id'])
            link_manifest.append({'kind':'shared','lesson_id':l['id'],'order':n['order'],'ref_id':rid,'note_id':nid,'headword':None})
            shared_count+=1
if missing:
    raise SystemExit(f'missing headwords: {missing[:20]} total {len(missing)}')

for w in works:
    last=-1
    for e in [x for x in link_manifest if x.get('work_id')==w['id'] and x['kind']=='inline']:
        if e['start']<last: raise AssertionError(('not sequential',w['id'],e))
        last=e['start']

expected=sum(len(w['notes']) for w in works)+sum(len(l['shared_notes']) for v in vols for l in v['lessons'])
assert len(link_manifest)==expected==1687, (len(link_manifest),expected)
assert inline_count==1567 and source_count==115 and shared_count==5, (inline_count,source_count,shared_count)
assert len({x['ref_id'] for x in link_manifest})==len(link_manifest)
assert len({x['note_id'] for x in link_manifest})==len(link_manifest)
(SRC/'link_manifest.json').write_text(json.dumps(link_manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

# Build references quickly
by_pair={(x.get('work_id'),x.get('order')):x for x in link_manifest if x['kind'] in ('inline','source')}
by_shared={(x.get('lesson_id'),x.get('order')):x for x in link_manifest if x['kind']=='shared'}

def ref_html(x, cls='fnref'):
    return f'<sup class="{cls}"><a id="{x["ref_id"]}" href="#{x["note_id"]}">{x.get("order","")}</a></sup>'

def body_html(w, inline_events):
    full=w['text_compact']; lines=w['text_lines']
    # Events are (absolute end offset <= ...): map end offsets to sup string.
    # We attach a reference just after the headword (end offset), before punctuation.
    ev=sorted((x['end'],x) for x in inline_events)
    out=[]; cur_off=0; ev_i=0
    # Use the original printed lines as line breaks for verse; prose can be reflowed from compact text.
    if w['genre']=='文言文':
        chunks=[full]
        bounds=[len(full)]
    else:
        chunks=lines; bounds=[]; s=0
        for ln in lines:
            s+=len(ln); bounds.append(s)
    for ci,ch in enumerate(chunks):
        end=bounds[ci]
        pos=cur_off
        while ev_i<len(ev) and ev[ev_i][0]<=end:
            end_ev,x=ev[ev_i]
            # If headword spans a line break, its event could land at next line's start:
            # insertion position is absolute end_ev.
            if end_ev>pos:
                out.append(esc(full[pos:end_ev])); out.append(ref_html(x)); pos=end_ev
            ev_i+=1
        if pos<end: out.append(esc(full[pos:end]))
        if ci < len(chunks)-1: out.append('<br/>')
        cur_off=end
    if ev_i<len(ev):
        # should not happen
        out.append(esc(full[cur_off:]))
    return ''.join(out)

# CSS for the HTML/EPUB. md2pdf also receives this via the inline style block.
CSS='''
body { line-height: 1.85; }
h1, h2, h3 { line-height: 1.3; }
h1 { break-before: page; }
h3 { margin-top: 1.7em; }
.work-meta { color: #555; font-size: 0.94em; margin: 0.35em 0 0.75em; }
.yuanwen { margin: 0.9em 0 1.1em; line-height: 1.95; }
.appreciation { border-left: 3px solid #9bb7ad; padding: 0.4em 0 0.4em 1em; margin: 1em 0; }
.notes-block { margin: 1.2em 0 1.8em; padding-top: 0.4em; border-top: 1px solid #c4d2cb; }
.block-label { font-weight: 700; margin: 0.7em 0 0.35em; }
.notes-list { padding-left: 1.6em; font-size: 0.9em; }
.notes-list li { margin: 0.35em 0; }
.backlink { font-size: 0.85em; color: #666; margin-left: 0.5em; }
.shared-ref { margin: 0.4em 0 1.3em; font-size: 0.94em; color: #555; }
.shared-notes-block { border-top: 1px solid #c4d2cb; border-bottom: 1px solid #c4d2cb; padding: 0.2em 0 0.7em; margin: 1.5em 0; }
.selection-note { color: #555; font-size: 0.92em; }
.fnref a { text-decoration: none; }
sup.fnref { vertical-align: super; font-size: 0.72em; line-height: 0; }
a { word-break: break-word; }
'''

md=[]
md.append(f'---\ntitle: "{BOOK_TITLE}"\nsubtitle: "{BOOK_SUBTITLE}"\nauthor: "{BOOK_AUTHOR}"\ndate: {BOOK_DATE}\n---\n')
md.append('<style>\n'+CSS+'\n</style>\n')
md.append('# 使用说明\n')
md.append('本书依据已经整理的统编版初中语文六册古诗文数据排成，收录课内古诗文和“课外古诗词诵读”的**原文、教材注释、赏析**，共 6 册、53 个古诗文板块、124 篇作品、1687 条注释、48 篇赏析。\n')
md.append('- **注释跳转**：正文中的上标数字是注释链接。点击后会跳到本篇下方的“教材注释”对应条目；点击每条注释末尾的“返回”可回到原注码位置。\n- **本课共享注释**：少数课文有整课共用的出处或作者简介，单独列在“本课共享注释”中，并可从本课开头的链接跳转。\n- **编排方式**：文言文正文按连续文本排版；诗、词、曲及课外古诗词诵读保留原文分行。赏析保留在对应篇目内。\n- **注码**：每篇的注码按该篇注释顺序从 1 开始；点击目录可按册、单元、作品跳转。\n')
md.append('六册数量如下：\n')
md.append('| 册 | 板块 | 作品 | 注释 | 赏析 |\n|---|---:|---:|---:|---:|\n')
for v in vols:
    c=v['counts']; md.append(f"| {v['volume']} | {c['lessons']} | {c['works']} | {c['notes']} | {c['appreciations']} |\n")
md.append(f"| **合计** | **{D['counts']['lessons']}** | **{D['counts']['works']}** | **{D['counts']['notes']}** | **{D['counts']['appreciations']}** |\n")
md.append('\n> 说明：本电子书只收古诗文相关课文，不收现代文、预习、思考探究和课后练习。正文、注释和赏析均来自整理数据；新版九年级下册按 2027 年春季统编修订版图片数据。\n')

# map of works by volume->unit->lesson
for v in vols:
    md.append(f"\n# {v['volume']}\n")
    c=v['counts']; md.append(f"本册：{c['lessons']} 个古诗文板块，{c['works']} 篇作品，{c['notes']} 条注释，{c['appreciations']} 篇赏析。\n")
    units=[]
    for l in v['lessons']:
        if l['unit'] not in units: units.append(l['unit'])
    for u in units:
        md.append(f"\n## {u}\n")
        for l in [x for x in v['lessons'] if x['unit']==u]:
            if l.get('selection_note'):
                md.append(f"\n<p class=\"selection-note\">{esc(l['selection_note'])}</p>\n")
            if l['shared_notes']:
                refs=' '.join(ref_html(by_shared[(l['id'],n['order'])]) for n in l['shared_notes'])
                md.append(f"\n<p class=\"shared-ref\">本课共享注释：{refs}</p>\n")
            for w in l['works']:
                if len(l['works'])==1:
                    heading=l['lesson']
                else:
                    heading=f"{l['lesson']} · {w['title']}"
                md.append(f"\n### {esc(heading)}\n")
                # metadata / source note link
                src_notes=[n for n in w['notes'] if n.get('is_source_note')]
                if src_notes:
                    srcsup=''.join(ref_html(by_pair[(w['id'],n['order'])]) for n in src_notes)
                else:
                    srcsup=''
                byline=w.get('byline') or '未单列'
                md.append(f"\n<p class=\"work-meta\">作者：{esc(w['author'])}（{esc(w['dynasty'])}）　体裁：{esc(w['genre'])}　教材署名：{esc(byline)}{srcsup}</p>\n")
                inl=[x for x in link_manifest if x.get('work_id')==w['id'] and x['kind']=='inline']
                md.append('\n<div class="yuanwen">'+body_html(w,inl)+'</div>\n')
                if w.get('appreciation'):
                    md.append('\n<div class="appreciation"><p class="block-label">赏析</p><p>'+esc(w['appreciation_compact'])+'</p></div>\n')
                md.append('\n<div class="notes-block"><p class="block-label">教材注释</p><ol class="notes-list">\n')
                for n in sorted(w['notes'],key=lambda x:x['order']):
                    x=by_pair[(w['id'],n['order'])]
                    md.append(f'<li id="{x["note_id"]}" epub:type="footnote">{esc(n["text"])} <a class="backlink" href="#{x["ref_id"]}">返回</a></li>\n')
                md.append('</ol></div>\n')
            if l['shared_notes']:
                md.append('\n<div class="shared-notes-block"><p class="block-label">本课共享注释</p><ol class="notes-list">\n')
                for n in l['shared_notes']:
                    x=by_shared[(l['id'],n['order'])]
                    md.append(f'<li id="{x["note_id"]}" epub:type="footnote">{esc(n["text"])} <a class="backlink" href="#{x["ref_id"]}">返回</a></li>\n')
                md.append('</ol></div>\n')

md_text=''.join(md).rstrip()+'\n'
(SRC/'统编版初中语文古诗文复习.md').write_text(md_text,encoding='utf-8')
(SRC/'review.css').write_text(CSS,encoding='utf-8')
print('markdown chars',len(md_text),'lines',md_text.count(chr(10))+1)
print('link_manifest',len(link_manifest),'inline',inline_count,'source',source_count,'shared',shared_count)
print('wrote',SRC/'统编版初中语文古诗文复习.md')
