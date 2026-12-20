import re, unicodedata
from pdf_utils import *
from manifest_data import BLOCKS
from notes_v3 import extract_notes3, clean_anchor_token

ANCHOR_RE = re.compile(r'^[a-z]|[!@#%]+\d+$|^[\u2460-\u2473]$')
ANCHOR_RE = re.compile(r'^(?:[a-z]|[!@#%]+\d+|[\u2460-\u2473])$')

def norm(s):
    s=s.replace('\ufeff','').replace('\u200b','').replace('\u2060','')
    return ''.join(ch for ch in s if not ch.isspace())

def tidy(s):
    s=s.replace('\ufeff','').replace('\u200b','').replace('\u2060','')
    s=re.sub(r'\s+','',s)
    return s.strip()

def get_stream(b):
    r=get_reader(b['vol']); out=[]
    for p in range(b['pages'][0], b['pages'][1]+1):
        items=page_items(r.pages[p-1])
        spans=[s for s in items if s['size']>=10.5 and 50<s['y']<695]
        for l in group_lines(spans):
            l['page']=p
            l['sizes']=sorted(set(round(s['size'],1) for s in l['spans']))
            l['mx']=max(l['sizes'])
            l['norm']=norm(l['text'])
            l['x0']=min(s['x'] for s in l['spans'])
            out.append(l)
    return out

def short_byline(s):
    s=norm(s)
    return len(s)<=14 and not any(c in s for c in '，。；：！？、“”‘’')

def parse_single(b, S):
    """Return title, byline line(s), body start/end indexes, and all owned indexes."""
    title=b['all_titles'][0]
    hi=next(i for i,l in enumerate(S) if 21.0 in l['sizes'])
    pv=next((i for i in range(hi+1,len(S)) if 15.0 in S[i]['sizes'] and ('预' in S[i]['norm'] or '阅读提示' in S[i]['norm'])),None)
    if pv is None:
        # no preview block: author/source byline is the first short line, if present
        bi=hi+1
        between=[S[bi]] if bi<len(S) and short_byline(S[bi]['norm']) else []
        start=bi+(1 if between else 0)
        pre_lines=[]
    else:
        pre_lines=list(range(hi+1,pv))
        between=[S[i] for i in pre_lines if short_byline(S[i]['norm'])]
        start=None
        for i in range(pv+1,len(S)-1):
            if 15.0 in S[i]['sizes']:
                break
            if S[i]['page']==S[i+1]['page'] and S[i]['y']-S[i+1]['y']>30:
                start=i+1; break
        if start is None:
            raise ValueError(f"cannot find body start {b['id']}")
    end=next((i for i in range(start,len(S)) if 15.0 in S[i]['sizes']),len(S))
    if end<len(S) and 15.0 not in S[end]['sizes']:
        end=len(S)
    owned=set(range(hi,end))
    byline=''.join(x['norm'] for x in between) if between else None
    return {'title':title,'byline':byline,'title_idx':hi,'body_start':start,'body_end':end,
            'body_lines':S[start:end],'appr_lines':[],'owned':owned}

def block_works(b,S):
    multi=len(b['all_titles'])>1
    out=[]
    if not multi:
        w=parse_single(b,S); w.update({'block_id':b['id'],'all_index':0}); out.append(w); return out
    tids=[i for i,l in enumerate(S) if 14.0 in l['sizes']]
    if len(tids)!=len(b['all_titles']):
        raise ValueError(f"title index count mismatch {b['id']}: {len(tids)} vs {len(b['all_titles'])}")
    for j,(title,i) in enumerate(zip(b['all_titles'],tids)):
        tt=norm(title); ln=S[i]['norm']
        if not ln.startswith(tt):
            raise ValueError(f"title mismatch {b['id']} {title!r} {ln!r}")
        extra=ln[len(tt):]
        byline=None
        rest_start=i+1
        if extra:
            byline=extra
        elif i+1<len(S) and short_byline(S[i+1]['norm']):
            # But stop at a section heading or another title.
            byline=S[i+1]['norm']; rest_start=i+2
        # Work content ends at the next title or section heading (size 15).
        end=next((k for k in range(i+1,len(S)) if (14.0 in S[k]['sizes'] or 15.0 in S[k]['sizes'])),len(S))
        rest=S[rest_start:end]
        if b['kind']=='课外古诗词诵读':
            split=next((z for z,l in enumerate(rest) if l['mx']<=10.5),len(rest))
            body_lines=rest[:split]; appr_lines=rest[split:]
        else:
            body_lines=rest; appr_lines=[]
        out.append({'title':title,'byline':byline,'title_idx':i,'body_start':rest_start,'body_end':end,
                    'body_lines':body_lines,'appr_lines':appr_lines,'owned':set(range(i,end)),
                    'block_id':b['id'],'all_index':j})
    return out

def anchors_on_page(items):
    out=[]
    for s in items:
        if 5.5<=s['size']<=8.5:
            tok=clean_anchor_token(s['text'])
            if ANCHOR_RE.fullmatch(tok):
                out.append({'token':tok,'x':s['x'],'y':s['y'],'size':s['size']})
    return out

def attach_anchors(b,S,all_works):
    """Return {(work_all_index,page): [note dicts]} and diagnostics."""
    r=get_reader(b['vol'])
    owner={}
    for w in all_works:
        for li in w['owned']: owner[li]=w['all_index']
    assigned={w['all_index']:[] for w in all_works}
    diagnostics=[]
    for p in range(b['pages'][0],b['pages'][1]+1):
        items=page_items(r.pages[p-1])
        notes=extract_notes3(items)
        aps=anchors_on_page(items)
        # map each anchor to the closest main line below it
        mapped=[]
        for a in aps:
            cand=[i for i,l in enumerate(S) if l['page']==p and 0<=a['y']-l['y']<=16]
            if not cand:
                mapped.append((None,a)); continue
            li=max(cand,key=lambda i:S[i]['y'])
            if li in owner: mapped.append((li,a))
        mapped.sort(key=lambda z:((z[0] if z[0] is not None else 10**9), z[1]['x']))
        if len(mapped)!=len(notes):
            diagnostics.append(f"{b['id']} p{p}: owned anchors={len(mapped)} notes={len(notes)}")
            # continue only if enough information
        for (li,a),n in zip(mapped,notes):
            if li is None: continue
            wid=owner[li]
            assigned[wid].append({**n,'page':p,'anchor_x':a['x'],'anchor_y':a['y']})
    return assigned,diagnostics

def tidy_join_lines(lines):
    """Join visual lines and classify paragraph starts by first-line indentation."""
    arr=[tidy(l['text']) for l in lines if tidy(l['text'])]
    if not arr: return [],''
    if len(lines)==0: return [],''
    base=min(l['x0'] for l in lines)
    paras=[]; cur=''
    for l in lines:
        t=tidy(l['text'])
        if not t: continue
        if not cur or (l['x0']-base)>12:
            if cur: paras.append(cur)
            cur=t
        else:
            cur+=t
    if cur: paras.append(cur)
    return paras,'\n\n'.join(paras)

def build_draft():
    out={}
    for b in BLOCKS:
        S=get_stream(b); ws=block_works(b,S); ass,diag=attach_anchors(b,S,ws)
        keep=set(b.get('keep_titles',b['all_titles']))
        for w in ws:
            bl=w['body_lines']; al=w['appr_lines']
            isverse=any(x in w['title'] for x in ['诗','词','歌','曲','行','吟','令','慢','赋','秋思','秋词','潼关','咏雪','陈太丘']) or b['kind']=='课外古诗词诵读'
            # For multi-work blocks we classify all works as prose except explicit poetry lessons.
            # We'll adjust via block IDs later.
            w['_body_text']='\n'.join(tidy(l['text']) for l in bl)
            w['_appr_text']='\n'.join(tidy(l['text']) for l in al)
            w['notes']=ass.get(w['all_index'],[])
        out[b['id']]={'block':b,'stream_len':len(S),'works':ws,'diagnostics':diag}
    return out
