from __future__ import annotations
from pathlib import Path
from pypdf import PdfReader
import re, json

ROOT = Path('/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版')
VOLS = ['七上','七下','八上','八下','九上','九下']
GRADE_NAMES = {'七上':'七年级上册','七下':'七年级下册','八上':'八年级上册','八下':'八年级下册','九上':'九年级上册','九下':'九年级下册'}

def volume_path(key):
    name=GRADE_NAMES[key]
    matches=[p for p in ROOT.glob('*.pdf') if name in p.name]
    assert len(matches)==1, (key,matches)
    return matches[0]

def page_items(pg):
    items=[]
    def visitor(text,cm,tm,font,font_size):
        raw=text.replace('\u00a0',' ').replace('\n','').strip()
        if not raw:
            return
        items.append({'x':round(float(tm[4]),1),'y':round(float(tm[5]),1),
                      'size':round(float(tm[0]),1),'text':raw,
                      'font':str(font.get('/BaseFont','')) if font else ''})
    pg.extract_text(visitor_text=visitor)
    return items

def group_lines(spans, tol=0.9):
    """Group spans by baseline y; preserve x order for ties (stable)."""
    buckets=[]
    for idx,it in enumerate(spans):
        found=None
        for b in buckets:
            if abs(b['y']-it['y'])<=tol:
                found=b; break
        if found is None:
            found={'y':it['y'],'spans':[]}
            buckets.append(found)
        found['spans'].append((idx,it))
    lines=[]
    for b in buckets:
        # sort by x, retaining stream order for equal x
        parts=[it for _,it in sorted(b['spans'], key=lambda z:(z[1]['x'],z[0]))]
        lines.append({'y':b['y'],'text':''.join(p['text'] for p in parts),'spans':parts})
    return sorted(lines,key=lambda z:-z['y'])

def get_reader(key):
    return PdfReader(str(volume_path(key)))

def layout_string(text):
    return text

def extract_notes(items):
    """Extract size-9 dictionary notes from one page, grouped by their label markers."""
    note_items=[s.copy() for s in items if 8.5<=s['size']<=9.5 and 55<s['y']<690]
    markers=[(i,s) for i,s in enumerate(note_items) if __import__('re').fullmatch(r'[a-z]',s['text'])]
    if not markers: return []
    # cluster marker x positions into note columns (gap > 80 pt)
    xs=sorted(set(round(s['x'],1) for _,s in markers))
    cols=[]
    for x in xs:
        if not cols or x-cols[-1][-1]>80: cols.append([x])
        else: cols[-1].append(x)
    col_starts=[min(c) for c in cols]
    def col_of(x):
        ci=0
        for j,st in enumerate(col_starts):
            if x>=st-1: ci=j
        return ci
    notes=[]
    for mi,(ii,m) in enumerate(markers):
        ci=col_of(m['x']); colstart=col_starts[ci]
        # next marker in same column below this one
        below=[s for _,s in markers if col_of(s['x'])==ci and s['y']<m['y']-1 and s['x']<m['x']+30]
        # safer: next marker in column with y less than m.y and greatest y
        ys=[s['y'] for s in below]
        nexty=max(ys) if ys else 55
        spans=[s for s in note_items if col_of(s['x'])==ci and s['y']<=m['y']+0.8 and s['y']>nexty+0.8]
        # a marker spans on boundary; ensure only text at/after marker y
        # group lines
        ls=group_lines(spans)
        text=''.join(l['text'] for l in ls)
        # remove the leading marker letter (marker is a single span line usually)
        if text.startswith(m['text']): text=text[len(m['text']):]
        notes.append({'marker':m['text'],'text':text.strip(),'x':m['x'],'y':m['y'],'column':ci})
    return notes
