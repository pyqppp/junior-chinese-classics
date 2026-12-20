import re
from pdf_utils import group_lines

def _is_marker_token(t):
    # footnote symbols used by this PDF: a-z, and later !n/@n/#n/%n variants
    return bool(re.fullmatch(r'[a-z]|[!@#%]+\d+', t))

def extract_notes2(items):
    """Extract size-9 notes by hanging indent. Return list with canonical ordinal labels."""
    its=[dict(s) for s in items if 8.5<=s['size']<=9.5 and 55<s['y']<690]
    lines=group_lines(its,tol=0.9)
    for l in lines:
        l['x0']=min(s['x'] for s in l['spans'])
        l['first']=l['spans'][0]['text'] if l['spans'] else ''
    # Candidate note-start lines: first span is a short marker-like token.
    starts=[i for i,l in enumerate(lines) if len(l['spans'])>1 and len(l['first'])<=3 and _is_marker_token(l['first'])]
    if not starts:
        return []
    # cluster starting x positions into columns
    xs=sorted(set(round(lines[i]['x0'],1) for i in starts))
    cols=[]
    for x in xs:
        if cols and x-cols[-1][-1] <= 3: cols[-1].append(x)
        else: cols.append([x])
    bases=[round(sum(c)/len(c),1) for c in cols]
    # Notes with hanging indents: map each line to nearest base at/before its x0 (+2 tolerance)
    def col_of(x):
        ci=None
        for j,b in enumerate(bases):
            if x>=b-2: ci=j
        return ci
    # Gather start indices by column in y-descending order (lines already in no guaranteed order)
    bycol={j:[] for j in range(len(bases))}
    for i in starts:
        ci=col_of(lines[i]['x0']); bycol[ci].append(i)
    for ci in bycol: bycol[ci].sort(key=lambda i:-lines[i]['y'])
    # Append continuation lines belonging to each column and mark starts
    startset=set(starts)
    all_bycol={j:[] for j in range(len(bases))}
    for i,l in enumerate(lines):
        ci=col_of(l['x0'])
        if ci is not None: all_bycol[ci].append(i)
    notes=[]
    for ci in range(len(bases)):
        indices=sorted(all_bycol[ci], key=lambda i:-lines[i]['y'])
        cur=None
        for i in indices:
            l=lines[i]
            if i in startset:
                if cur is not None: notes.append(cur)
                # skip marker span (first span)
                txt=''.join(s['text'] for s in l['spans'][1:])
                cur={'raw_marker':l['first'],'text':txt,'page_y':l['y'],'column':ci,'_x':l['x0']}
            else:
                if cur is not None: cur['text']+=l['text']
        if cur is not None: notes.append(cur)
    # sort: column-major (left to right), then top to bottom
    notes.sort(key=lambda n:(n['column'],-n['page_y']))
    for k,n in enumerate(notes,1):
        n['ordinal']=k
        n.pop('_x',None); n.pop('page_y',None)
    return notes
