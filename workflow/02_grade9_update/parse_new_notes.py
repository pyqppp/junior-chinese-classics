import json,re
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text()); ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}

def clean_block(b):
    b=b.strip()
    if not b: return None
    # drop footer block
    if re.fullmatch(r'(?:\d+\n+)?(?:阅读\n+)?(?:第[一二三四五六]单元\n*)?(?:\d+\n*)?',b): return None
    return b

def split_notes(txt):
    blocks=re.split(r'\n\s*\n',txt)
    notes=[]; cur=None
    for b in blocks:
        s=clean_block(b)
        if s is None: continue
        # is new note? Allow OCR-corrupted numeral prefix (≤4 chars) or bare bracket/new selection note
        first=s.lstrip().split('\n',1)[0]
        isnew= ('〔' in first[:8]) or ('选自' in first[:12] and ('①' in first[:5] or first.lstrip().startswith('选自')))
        if isnew:
            if cur is not None: notes.append(cur)
            cur=s
        else:
            if cur is None: print('ORPHAN',repr(s[:80]))
            cur += ('\n'+s if cur is not None else s)
    if cur is not None: notes.append(cur)
    return notes

# regions and expected partition counts
regions={
 '9B-09-01':{'pages':[52,53],'counts':[11,9]},
 '9B-10-01':{'pages':[55,56],'counts':[12,16]},
 '9B-11-01':{'pages':[58,59,60],'counts':[15,34,11]},
 '9B-12-01':{'pages':[61],'counts':[6]},
 '9B-12-02':{'pages':[62],'counts':[13]},
 '9B-12-03':{'pages':[63],'counts':[8]},
 '9B-12-04':{'pages':[64],'counts':[13]},
 '9B-EX1-01':{'pages':[75],'counts':[8]},
 '9B-EX1-02':{'pages':[75],'counts':[3]},
 '9B-EX1-03':{'pages':[76],'counts':[3]},
 '9B-EX1-04':{'pages':[76],'counts':[4]},
 '9B-EX2-01':{'pages':[165],'counts':[3]},
 '9B-EX2-02':{'pages':[165],'counts':[5]},
 '9B-EX2-03':{'pages':[166],'counts':[4]},
 '9B-EX2-04':{'pages':[166],'counts':[5]},
}
def get_start(title):
    # find first source note line for each page group
    pass
# Instead take page regions using known text anchors. We'll find all note blocks by identifying first block that seems note; easier provide start index.

def notes_from_page(p,start_str,expected):
    t=ocr[p]
    # start must be at line boundary
    i=t.find(start_str)
    if i<0: raise ValueError((p,start_str))
    # move back to start of block if needed
    arr=split_notes(t[i:])
    if len(arr)!=expected:
        print('COUNT MISMATCH',p,start_str,'got',len(arr),'expected',expected)
        for i,x in enumerate(arr): print(i+1,repr(x[:120]))
        # trimming trailing page/footer blocks likely none
    return arr

spec={
 '9B-09-01':[(52,'① 选自《孟子·告子上》',11),(53,'①〔蹴',9)],
 '9B-10-01':[(55,'① 选自《战国策·魏策四》',12),(56,'①〔布衣〕',16)],
 '9B-11-01':[(58,'① 选自《宋濂全集》',15),(59,'①〔俯身倾耳以请〕',34),(60,'①〔馁（něi）〕',11)],
 '9B-12-01':[(61,'① 选自《范仲淹全集》',6)],
 '9B-12-02':[(62,'① 选自《东坡乐府笺》',13)],
 '9B-12-03':[(63,'① 选自《稼轩词编年笺注》',8)],
 '9B-12-04':[(64,'① 选自《秋瑾集》',13)],
 '9B-EX1-01':[(75,'① 选自《东坡乐府笺》',11)], # first 8 are 定风波
 '9B-EX1-02':[(75,'① 选自《东坡乐府笺》',11)],
 '9B-EX1-03':[(76,'① 选自《稼轩词编年笺注》',7)],
 '9B-EX1-04':[(76,'① 选自《稼轩词编年笺注》',7)],
 '9B-EX2-01':[(165,'① 选自《文天祥诗集校笺》',8)],
 '9B-EX2-02':[(165,'① 选自《文天祥诗集校笺》',8)],
 '9B-EX2-03':[(166,'① 选自《全元散曲》',9)],
 '9B-EX2-04':[(166,'① 选自《全元散曲》',9)],
}
out={}
for wid,parts in spec.items():
    arr=[]
    for p,start,n in parts:
        a=notes_from_page(p,start,n)
        arr.extend(a)
    if wid in ('9B-EX1-01','9B-EX1-02'):
        arr=arr[:8] if wid.endswith('01') else arr[8:11]
    if wid in ('9B-EX1-03','9B-EX1-04'):
        arr=arr[:3] if wid.endswith('03') else arr[3:7]
    if wid in ('9B-EX2-01','9B-EX2-02'):
        arr=arr[:3] if wid.endswith('01') else arr[3:8]
    if wid in ('9B-EX2-03','9B-EX2-04'):
        arr=arr[:4] if wid.endswith('03') else arr[4:9]
    out[wid]=arr
    print(wid,len(arr))
(B/'parsed_ocr_notes_raw.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
