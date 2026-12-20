from __future__ import annotations
import json,re,difflib
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
OLD=json.loads(Path('/Users/pengyingqi/古诗文提取工作/output/九年级下册.json').read_text())
oldw={w['id']:w for l in OLD['lessons'] for w in l['works']}
# select psm whose line count matches visual projection
p4=json.loads((B/'ocr_body_lines_tess.json').read_text())
p6=json.loads((B/'ocr_body_lines_tess_psm6.json').read_text())

def use(p): return p4[p] if len(p4[p])>=len(p6[p]) else p6[p]  # p6 usually; p61 p4 has more
# The above chooses longer list of the two; verify by matching.
work_lines={
'9B-09-01':use('52')+use('53'),
'9B-10-01':use('55')+use('56'),
'9B-11-01':use('58')+use('59')+use('60'),
'9B-12-01':use('61'),
'9B-12-02':use('62'),
'9B-12-03':use('63'),
'9B-12-04':use('64'),
'9B-EX1-01':use('75')[:6],
'9B-EX1-02':use('75')[6:10],
'9B-EX1-03':use('76')[:3],
'9B-EX1-04':use('76')[3:6],
'9B-EX2-01':use('165')[:4],
'9B-EX2-02':use('165')[12:16],
'9B-EX2-03':use('166')[:3],
'9B-EX2-04':use('166')[3:7],
}
# Check chosen lines counts
for k,v in work_lines.items(): print(k,len(v))

def new_text(wid,old):
    s=old['text_compact']
    if wid=='9B-12-04': s=s.replace('因人常热','不因人热')
    if wid=='9B-EX1-04': s=s.replace('北风吹断马嘶声，深秋远塞若为情！','北风吹断马嘶声。深秋远塞若为情。').replace('古今幽恨几时平！','古今幽恨几时平。')
    if wid=='9B-EX2-02': s=s.replace('无限山河泪','无限河山泪')
    if wid=='9B-EX2-04': s=s.replace('哪里去辨','那里去辨')
    return s

def cjk(s): return ''.join(c for c in s if '\u4e00'<=c<='\u9fff')
OPEN='“‘（《〈【〔'
def choose_boundary_s(s, cjit, ci, tess):
    # best boundary in CJK-space near OCR length. Use whole-line CJK similarity.
    L=len(cjit); prev=ci
    lo=max(prev+1,prev+L-12); hi=min(len(s),prev+L+12)
    best=None
    for cut in range(lo,hi+1):
        r=difflib.SequenceMatcher(None,s[prev:cut],tess,autojunk=False).ratio()
        score=r-abs((cut-prev)-len(tess))*0.0015
        if best is None or score>best[0]: best=(score,cut,r)
    return best[1],best[2]

def reflow(wid,s):
    lines=work_lines[wid]
    cj_t=cjk(s)
    # map cjk index -> raw index
    pos=[i for i,c in enumerate(s) if '\u4e00'<=c<='\u9fff']
    prev_c=0; last_raw=0; out=[]
    for li,t in enumerate(lines):
        tc=cjk(t); cut,score=choose_boundary_s(cj_t,tc,prev_c,t)
        raw_end=pos[cut-1]+1 if cut>prev_c else last_raw
        # attach punctuation up to next cjk, but leave opening quotes/brackets for next line
        p=raw_end
        while p<len(s) and not ('\u4e00'<=s[p]<='\u9fff'):
            if s[p] in OPEN: break
            p+=1
        out.append(s[last_raw:p]); last_raw=p; prev_c=cut
        print(wid,li+1,round(score,3),repr(out[-1][:30]),repr(out[-1][-15:]))
    # If residual only opening punctuation/remains: attach to last? shouldn't.
    if last_raw<len(s):
        print('RESIDUAL',wid,repr(s[last_raw:]))
        # prepend residual? It should be opening punctuation at boundary; reconstruct by assigning to last? Actually we've left it unassigned.
        # Instead redoing punctuation assignment more needs. For now append.
        out[-1]+=s[last_raw:]
    assert ''.join(out)==s
    return out

result={}
for wid in work_lines:
    s=new_text(wid,oldw[wid])
    # some chosen OCR lines may not align because tesseract missing pieces; verify count & scores later
    result[wid]={'text_compact':s,'text_lines':reflow(wid,s)}
(B/'new_body_lines.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
