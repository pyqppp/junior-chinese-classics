import re
from pdf_utils import group_lines

_WEIRD=re.compile(r'^[a-z]$|^[!@#%]+\d+$|^[\u2460-\u2473]$')
_CLEAN_ANCHOR=re.compile(r'^[a-z]+(?:,!+)?$|^[a-z]$|^[!@#%]+\d+$|^[\u2460-\u2473]$')

def clean_anchor_token(t):
    t=t.replace('\ufeff','').strip()
    t=t.strip(' ;,:')
    # odd trailing punctuation from extraction e.g. m,,
    t=re.sub(r',+$','',t)
    return t

def marker_norm(t):
    t=clean_anchor_token(t)
    # Keep only tokens that could be footnote markers.
    if _WEIRD.fullmatch(t): return t
    return None

def extract_notes3(items):
    """Extract size-9 notes by their label at the left margin of the note column."""
    note_items=[dict(s) for s in items if 8.5<=s['size']<=9.5 and 50<s['y']<697]
    cand=[s for s in note_items if marker_norm(s['text'])]
    if not cand: return []
    # Cluster candidate x positions into columns (gap between columns >> within-column pinyin x).
    xs=sorted(set(round(s['x'],1) for s in cand))
    clusters=[]
    for x in xs:
        if not clusters or x-clusters[-1][-1]>80: clusters.append([x])
        else: clusters[-1].append(x)
    starts=[min(c) for c in clusters]
    # Actual label sits at the column's left margin; pinyin/symbols further right are not labels.
    cand=[s for s in cand if any(abs(s['x']-st)<=5 for st in starts)]
    # dedupe (same span may string contain trailing punctuation; no duplicates expected)
    markers=[]
    for s in cand:
        m=marker_norm(s['text']); assert m
        markers.append((s,m))
    def col_of(x):
        ci=0
        for j,st in enumerate(starts):
            if x>=st-5: ci=j
        return ci
    # note columns cover ranges from their left margin to next margin
    bycol={i:[] for i in range(len(starts))}
    for s in note_items:
        # choose column with greatest start <= x+2
        ci=None
        for j,st in enumerate(starts):
            if s['x']>=st-5: ci=j
        if ci is not None: bycol[ci].append(s)
    notes=[]
    for ci in range(len(starts)):
        ms=sorted([(s,m) for s,m in markers if col_of(s['x'])==ci],key=lambda z:-z[0]['y'])
        if not ms: continue
        for k,(m,mnorm) in enumerate(ms):
            nexty=ms[k+1][0]['y'] if k+1<len(ms) else 50
            spans=[s for s in bycol[ci] if s['y']<=m['y']+0.8 and s['y']>nexty+0.8]
            ls=group_lines(spans)
            txt=''.join(l['text'] for l in ls)
            # strip marker and surrounding junk from the beginning
            if txt.startswith(m['text']):
                txt=txt[len(m['text']):]
            else:
                # group_lines may sort spans by x: marker first anyway; fallback
                pass
            notes.append({'raw_marker':m['text'],'text':txt,'column':ci,'y':m['y']})
    # ordinal order left col top-down then right col top-down; assign numeric marker
    notes.sort(key=lambda n:(n['column'],-n['y']))
    for i,n in enumerate(notes,1):
        n['marker']=str(i); n['marker_letter']=chr(96+i) if i<=26 else None
        n.pop('y',None); n.pop('column',None)
    return notes
