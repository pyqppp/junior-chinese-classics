import json, difflib
from pathlib import Path
OUT=Path(__file__).parent/'output'; OCRD=Path(__file__).parent/'ocr_volume'
D=json.loads((OUT/'dataset_draft.json').read_text())
def is_cjk(ch):
    o=ord(ch); return 0x3400<=o<=0x4dbf or 0x4e00<=o<=0x9fff or 0x20000<=o<=0x2ebef or o==0x3007
def cjk(s): return ''.join(ch for ch in s if is_cjk(ch))
mism=[]; exact=0
for v in D['volumes']:
    pages=json.loads((OCRD/f"{v['volume_code']}.pages.json").read_text())
    j=json.loads((OCRD/f"{v['volume_code']}.json").read_text())
    op={p:cjk(j['pages'][i]['text']) for i,p in enumerate(pages)}
    for l in v['lessons']:
        notes=[(l['id'],'shared',n) for n in l['shared_notes']]+[(w['id'],w['title'],n) for w in l['works'] for n in w['notes']]
        for sid,title,n in notes:
            a=cjk(n['text']); o=op[n['pdf_page']]
            if a and a in o: exact+=1; continue
            sm=difflib.SequenceMatcher(None,a,o,autojunk=False)
            # get all matching blocks covering most of a
            blocks=[b for b in sm.get_matching_blocks() if b.size]
            # Derive diff by walking through a against best local matched segment (use find_longest_match approximate)
            # compare against the region between first and last match
            if blocks:
                st=blocks[0].b; en=blocks[-1].b+blocks[-1].size
                region=o[st:en]
                sm2=difflib.SequenceMatcher(None,a,region,autojunk=False)
                ops=[x for x in sm2.get_opcodes() if x[0]!='equal']
            else:
                ops=[('nomatch',0,len(a),0,0)]
            mism.append((sid,title,n['order'],n['pdf_page'],a,ops))
print('exact',exact,'total_mismatch',len(mism))
for sid,title,ordr,p,a,ops in mism:
    print('\n',sid,title,'note',ordr,'p',p,'note=',a[:100])
    for tag,i1,i2,j1,j2 in ops:
        print('   ',tag,repr(a[i1:i2]),'->',repr(a[max(0,i1-12):i1]+'|'+a[i1:i2]+'|'+a[i2:i2+12]))
