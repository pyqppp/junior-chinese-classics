import json,re
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text()); ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}
note_start=re.compile(r'^\s*(?:[\u2460-\u24ff]|[\u3251-\u32bf]|[0-9]{1,2})?\s*(?:〔|选自)')
def parse_page(p,start,end=None):
    t=ocr[p]; i=t.find(start); assert i>=0,(p,start)
    t=t[i:]
    if end:
        # only use an end anchor if it occurs after the first note start
        k=t.find(end); assert k>=0,(p,end); t=t[:k]
    notes=[]; cur=[]
    for ln in t.splitlines():
        if not ln.strip(): continue
        if ('〔' in ln[:8]) or re.match(r'^\s*[^\s]{0,4}\s*选自',ln):
            if cur: notes.append('\n'.join(cur))
            cur=[ln.strip()]
        elif cur:
            cur.append(ln.strip())
        else: print('orphan',p,repr(ln[:80]))
    if cur: notes.append('\n'.join(cur))
    while notes and notes[-1].splitlines()[-1].strip() and (re.fullmatch(r'\d+', notes[-1].splitlines()[-1].strip()) or notes[-1].splitlines()[-1].strip() in ('阅读','课外古诗词诵读') or re.fullmatch(r'第[一二三四五六]单元', notes[-1].splitlines()[-1].strip()) or re.match(r'^(?:9 鱼我所欲也|10 唐雎不辱使命|11 送东阳马生序|12 词四首)$', notes[-1].splitlines()[-1].strip())):
        notes[-1]='\n'.join(notes[-1].splitlines()[:-1]).strip()
        if not notes[-1]: notes.pop()
    return notes

spec={
 '9B-09-01':[(52,'① 选自《孟子·告子上》',None,11),(53,'①〔蹴', None,9)],
 '9B-10-01':[(55,'① 选自《战国策·魏策四》',None,12),(56,'①〔布衣〕',None,16)],
 '9B-11-01':[(58,'① 选自《宋濂全集》',None,15),(59,'①〔俯身倾耳以请〕',None,34),(60,'①〔馁（něi）〕',None,11)],
 '9B-12-01':[(61,'① 选自《范仲淹全集》',None,6)],
 '9B-12-02':[(62,'① 选自《东坡乐府笺》',None,13)],
 '9B-12-03':[(63,'① 选自《稼轩词编年笺注》',None,8)],
 '9B-12-04':[(64,'① 选自《秋瑾集》',None,13)],
 '9B-EX1-01':[(75,'① 选自《东坡乐府笺》',None,11)],
 '9B-EX1-02':[(75,'① 选自《东坡乐府笺》',None,11)],
 '9B-EX1-03':[(76,'① 选自《稼轩词编年笺注》',None,7)],
 '9B-EX1-04':[(76,'① 选自《稼轩词编年笺注》',None,7)],
 '9B-EX2-01':[(165,'① 选自《文天祥诗集校笺》',None,8)],
 '9B-EX2-02':[(165,'① 选自《文天祥诗集校笺》',None,8)],
 '9B-EX2-03':[(166,'① 选自《全元散曲》','朝天子',4)],
 '9B-EX2-04':[(166,'⑤ 选自《王西楼乐府》',None,5)],
}
out={}
for wid,parts in spec.items():
    arr=[]
    for p,start,end,n in parts:
        a=parse_page(p,start,end)
        if len(a)!=n: print('MISMATCH',wid,p,len(a),n)
        arr+=a
    if wid=='9B-EX1-01': arr=arr[:8]
    elif wid=='9B-EX1-02': arr=arr[8:11]
    elif wid=='9B-EX1-03': arr=arr[:3]
    elif wid=='9B-EX1-04': arr=arr[3:7]
    elif wid=='9B-EX2-01': arr=arr[:3]
    elif wid=='9B-EX2-02': arr=arr[3:8]
    elif wid=='9B-EX2-03': arr=arr[:4]
    out[wid]=arr
    print(wid,len(arr),'first',repr(arr[0][:50]),'last',repr(arr[-1][:60]))
(B/'parsed_ocr_notes_raw2.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
