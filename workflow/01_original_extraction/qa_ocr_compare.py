import json, unicodedata, difflib
from pathlib import Path

OUT=Path(__file__).parent/'output'
D=json.loads((OUT/'dataset_draft.json').read_text())
OCRD=Path(__file__).parent/'ocr_volume'
def is_cjk(ch):
    o=ord(ch); return 0x3400<=o<=0x4dbf or 0x4e00<=o<=0x9fff or 0x20000<=o<=0x2ebef or o==0x3007
def cjk(s): return ''.join(ch for ch in s if is_cjk(ch))
for vi,v in enumerate(D['volumes']):
    pages=json.loads((OCRD/f"{v['volume_code']}.pages.json").read_text())
    j=json.loads((OCRD/f"{v['volume_code']}.json").read_text())
    pageocrc={p:cjk(j['pages'][i]['text']) for i,p in enumerate(pages)}
    for l in v['lessons']:
        for w in l['works']:
            ot=''.join(pageocrc.get(p,'') for p in w['pdf_pages'])
            nt=cjk(w['text']+' '+(w['appreciation'] or ''))
            sm=difflib.SequenceMatcher(None,nt,ot,autojunk=False)
            ops=[x for x in sm.get_opcodes() if x[0]!='equal']
            # report only blocks that could indicate missing from text layer: insert into n or replace with meaningful difference
            for tag,i1,i2,j1,j2 in ops:
                if tag=='insert' and j2-j1<=5:
                    print(w['id'],w['title'],tag,repr(nt[i1:i2]),'OCRADD',repr(ot[j1:j2]),'ctx',nt[max(0,i1-14):i1]+'|'+nt[i1:i1+14])
                elif tag in ('replace','delete') and i2-i1<=5:
                    print(w['id'],w['title'],tag,repr(nt[i1:i2]),'OCR',repr(ot[j1:j2]),'ctx',nt[max(0,i1-14):i1]+'|'+nt[i1:i1+14])
