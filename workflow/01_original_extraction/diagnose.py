import re, unicodedata
from pdf_utils import *
from manifest_data import BLOCKS

def norm(s):
    s=s.replace('\ufeff','').replace('\u200b','')
    return ''.join(ch for ch in s if not ch.isspace())

def get_stream(b):
    r=get_reader(b['vol']); out=[]
    for p in range(b['pages'][0], b['pages'][1]+1):
        items=page_items(r.pages[p-1])
        spans=[s for s in items if s['size']>=10.5 and 50<s['y']<695]
        for l in group_lines(spans):
            l['page']=p; l['sizes']=sorted(set(round(s['size'],1) for s in l['spans']))
            l['mx']=max(l['sizes']); l['norm']=norm(l['text']); l['x0']=min(s['x'] for s in l['spans'])
            out.append(l)
    return out

if __name__=='__main__':
  for b in BLOCKS:
    S=get_stream(b); ti=[i for i,l in enumerate(S) if 14.0 in l['sizes']]
    if len(b['all_titles'])>1:
        ok=len(ti)==len(b['all_titles'])
        matches=[]
        for j,i in enumerate(ti):
            exp=norm(b['all_titles'][j]); got=S[i]['norm']
            matches.append(got.startswith(exp))
        if not ok or not all(matches):
            print('MISMATCH',b['id'],'n_titles',len(ti),len(b['all_titles']))
            for i in ti: print('   ',S[i]['page'],S[i]['norm'])
            print('   expected',b['all_titles'])
    else:
        # print single header and candidate byline/preview to review
        hi=next((i for i,l in enumerate(S) if '21.0' in [str(x) for x in l['sizes']]),None)
        if hi is None: print('NOHEADER',b['id']); continue
        prev=next(((i,l['text']) for i,l in enumerate(S[hi+1:],hi+1) if 15.0 in l['sizes'] and ('预' in l['norm'] or '阅读提示' in l['norm'])),None)
        between=S[hi+1:(prev[0] if prev else min(hi+6,len(S)))]
        print(b['id'],'header=',S[hi]['text'][:30],'| between=',[(l['page'],l['norm'][:35],l['sizes']) for l in between],'| preview=',prev[1][:15] if prev else None)
