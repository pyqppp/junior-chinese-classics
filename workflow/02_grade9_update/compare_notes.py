import json,re,difflib,unicodedata
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
newraw=json.loads((B/'parsed_ocr_notes_raw2.json').read_text())
oldall=json.loads((B/'old_matching.json').read_text())
old={w['id']:w['notes'] for w in oldall}
def stripnum(s):
    s=s.strip()
    # remove leading marker (circled / ascii digit(s), possibly OCR combining like ②3 or ③0)
    m=re.match(r'^\s*([\u2460-\u24ff]|[0-9])\s*([0-9])?\s*(?=〔|选自)',s)
    if m: s=s[m.end():]
    return s.strip()
def norm(s):
    s=stripnum(s).replace('\n','')
    s=s.replace('(','（').replace(')','）').replace('?','？').replace('!','！').replace(' ','')
    return s
for wid,lst in newraw.items():
    oldl=old[wid]
    print('\n###',wid,'old',len(oldl),'new',len(lst))
    # greedily match by max ratio, monotonic-ish
    for i,n in enumerate(lst):
      nn=norm(n)
      cand=sorted([(difflib.SequenceMatcher(None,old[wid][j] if False else oldl[j],norm(nn),autojunk=False).ratio(),j) for j in range(len(oldl))],reverse=True)[:2]
      r,j=cand[0]; oo=oldl[j]
      if r<0.999:
       print(f'[{i+1}] best old#{j+1} ratio {r:.3f}')
       print('  NEW:',nn[:400])
       # punctuation-normalized compare of content (strip brackets)
       sm=difflib.SequenceMatcher(None,norm(oldl[j]),nn,autojunk=False)
       diffs=[]
       for tag,a,b,c,d in sm.get_opcodes():
        if tag!='equal': diffs.append(f"{tag}: {norm(oldl[j])[a:b]!r} -> {nn[c:d]!r}")
       print('  DIFF:',' | '.join(diffs)[:1000])
