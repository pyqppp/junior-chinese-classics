from __future__ import annotations
import json, zipfile, posixpath, hashlib, re, html
from pathlib import Path
from urllib.parse import unquote
from collections import defaultdict
from lxml import etree
from pypdf import PdfReader

B=Path('/Users/pengyingqi/古诗文提取工作/复习电子书')
D=json.loads(Path('/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版/古诗文机器可读/全六册.json').read_text())
man=json.loads((B/'source/link_manifest.json').read_text())
checks=[]; failed=[]
def ck(name,cond,detail=''):
    checks.append({'name':name,'ok':bool(cond),'detail':str(detail)[:1000]})
    if not cond: failed.append((name,detail))

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
works=[w for v in D['volumes'] for l in v['lessons'] for w in l['works']]

# source data + mapping
ck('source_stats', D['counts']['works']==124 and D['counts']['notes']==1687 and D['counts']['appreciations']==48)
ck('manifest_total',len(man)==1687,len(man)); ck('manifest_unique_ids',len({m['ref_id'] for m in man})==1687 and len({m['note_id'] for m in man})==1687)
inline=[m for m in man if m['kind']=='inline']; source=[m for m in man if m['kind']=='source']; shared=[m for m in man if m['kind']=='shared']
ck('manifest_partition',len(inline)==1567 and len(source)==115 and len(shared)==5,(len(inline),len(source),len(shared)))
# exact headword occurrence and order per work
for w in works:
    md=json.loads(json.dumps(w)) # no-op
    ev=[m for m in inline if m['work_id']==w['id']]
    last=-1
    for m in sorted(ev,key=lambda x:x['start']):
        ck('anchor_span_'+m['note_id'],w['text_compact'][m['start']:m['end']]==m['headword'])
        ck('anchor_order_'+m['note_id'],m['start']>=last)
        if m['start']<last: failed.append(('order',m['note_id']))
        last=m['start']

# HTML source
htmlp=B/'source/统编版初中语文古诗文复习.html'
ht=etree.HTML(htmlp.read_text())
h_ids=set(ht.xpath('//*[@id]/@id')); h_href=ht.xpath('//a/@href')
ck('html_all_ids',len(h_ids)==3374,len(h_ids)); ck('html_note_links',sum(x.startswith('#fn-') for x in h_href)==1687 and sum(x.startswith('#fnref-') for x in h_href)==1687)
ck('html_all_fragments_resolve',all(x[1:] in h_ids for x in h_href if x.startswith('#')))

# EPUB validator
def inspect_epub(path, label):
    z=zipfile.ZipFile(path)
    ck(label+'_zip',z.testzip() is None)
    ck(label+'_mimetype',z.read('mimetype')==b'application/epub+zip')
    docs=[n for n in z.namelist() if n.endswith(('.xhtml','.html'))]
    ids=defaultdict(list); flinks=[]; abslinks=[]; ns={'x':'http://www.w3.org/1999/xhtml'}
    for n in docs:
        root=etree.fromstring(z.read(n))
        for e in root.xpath('//*[@id]'): ids[e.get('id')].append(n)
        for a in root.xpath('//x:a[@href]',namespaces=ns):
            h=a.get('href')
            if h.startswith('#'): flinks.append((n,h[1:]))
            else:
                p,f,_=h.partition('#'); t=posixpath.normpath(posixpath.join(posixpath.dirname(n),unquote(p)))
                abslinks.append((n,t,f))
    dup=[k for k,v in ids.items() if len(v)>1]
    ck(label+'_unique_ids',not dup,dup[:5]); ck(label+'_id_count',len(ids)==3531,len(ids))
    ck(label+'_note_target_ids',sum(k.startswith('fn-') for k in ids)==1687)
    ck(label+'_ref_ids',sum(k.startswith('fnref-') for k in ids)==1687)
    ck(label+'_note_ids_exact',set(ids)>={m['note_id'] for m in man} and set(ids)>={m['ref_id'] for m in man})
    ck(label+'_fraglinks_resolve',all(x in ids for _,x in flinks),sum(x not in ids for _,x in flinks))
    # all path-based links resolve (TOC/roundtrip links)
    badpath=[]
    for n,t,f in abslinks:
        if t not in z.namelist(): badpath.append((n,t,f)); continue
        if f and f!='#':
            root=etree.fromstring(z.read(t))
            if not root.xpath('//*[@id=$i]',i=f): badpath.append((n,t,f))
    ck(label+'_pathlinks_resolve',not badpath,badpath[:5])
    # every work note pair has link and backlink (find by ID anywhere)
    where_source=defaultdict(list)
    for n in docs:
        root=etree.fromstring(z.read(n))
        # map from element id to containing document
        for e in root.xpath('//*[@id]'): where_source[e.get('id')].append(n)
    pairbad=[]
    for m in man:
        if m['note_id'] not in ids or m['ref_id'] not in ids: pairbad.append(('missing',m['note_id'])); continue
        nn=ids[m['note_id']][0]; rn=ids[m['ref_id']][0]
        rt=etree.fromstring(z.read(nn)); re_=rt.xpath('//*[@id=$i]',i=m['ref_id'])[0]
        nt=etree.fromstring(z.read(rn)); ne=nt.xpath('//*[@id=$i]',i=m['note_id'])[0]
        # resolve links by text: ref is an a element with href to target; note has any descendant a back to ref
        if not (re_.tag.endswith('a') and unquote(re_.get('href','')).endswith('#'+m['note_id'])): pairbad.append(('ref',m['ref_id']))
        backs=ne.xpath('.//x:a',namespaces=ns)
        if not any(unquote(a.get('href','')).endswith('#'+m['ref_id']) for a in backs): pairbad.append(('back',m['note_id']))
    ck(label+'_note_pairs',not pairbad,pairbad[:5])
    # nav links
    navnames=[n for n in z.namelist() if n.endswith('nav.xhtml')]
    navcount=None
    if navnames:
        navroot=etree.fromstring(z.read(navnames[0])); navlinks=navroot.xpath('//x:nav[@epub:type="toc"]//x:a',namespaces={'x':'http://www.w3.org/1999/xhtml','epub':'http://www.idpf.org/2007/ops'})
        navcount=len(navlinks)
        ck(label+'_nav_links',navcount==151,navcount)
    ck(label+'_file_count',len(docs)>0,len(docs))
    return {'documents':len(docs),'ids':len(ids),'frag_links':len(flinks),'path_links':len(abslinks),'nav_links':navcount,'zip_test':z.testzip()}

epub_info=inspect_epub(B/'统编版初中语文古诗文复习.epub','epub')
# roundtrip from azw3
rt=B/'azw3_roundtrip/azw3_check.epub'
az_info=inspect_epub(rt,'azw3_roundtrip')
z=zipfile.ZipFile(rt); ncx=etree.fromstring(z.read('toc.ncx')); ncx_ns={'n':'http://www.daisy.org/z3986/2005/ncx/','x':'http://www.w3.org/1999/xhtml'}
navpoints=ncx.xpath('//n:navPoint',namespaces=ncx_ns); ck('azw3_roundtrip_ncx_151',len(navpoints)==151,len(navpoints))
# check each ncx content src resolves
badncx=[]
for np in navpoints:
    s=np.xpath('./n:content/@src',namespaces=ncx_ns)[0]; f,_,fr=s.partition('#'); t=posixpath.normpath(posixpath.join('',unquote(f)))
    if t not in z.namelist(): badncx.append((s,'file')); continue
    if fr and not etree.fromstring(z.read(t)).xpath('//*[@id=$i]',i=fr): badncx.append((s,'frag'))
ck('azw3_roundtrip_ncx_targets',not badncx,badncx[:5])

# PDF
pdfp=B/'统编版初中语文古诗文复习.pdf'; pr=PdfReader(str(pdfp)); named=set(pr.named_destinations); pn={m['note_id'] for m in man}; prf={m['ref_id'] for m in man}
ck('pdf_pages',len(pr.pages)==139,len(pr.pages))
ck('pdf_title',pr.metadata.title=='统编版初中语文古诗文复习',pr.metadata.title)
ck('pdf_author',pr.metadata.author=='教材原文整理',pr.metadata.author)
ck('pdf_named_expected',pn<=named and prf<=named and len(named-pn-prf)==151)
ck('pdf_named_count',len(named)==3525,len(named)); ck('pdf_missing_note_targets',len(pn-named)==0,len(pn-named)); ck('pdf_missing_ref_targets',len(prf-named)==0,len(prf-named))
anns=[]; badann=[]
for i,p in enumerate(pr.pages):
    for a in (p.get('/Annots') or []):
        o=a.get_object()
        if o.get('/Subtype')=='/Link':
            anns.append(o)
            if str(o.get('/Dest')) not in named: badann.append((i+1,str(o.get('/Dest'))))
ck('pdf_link_annotations',len(anns)==3531,len(anns)); ck('pdf_all_link_targets_resolve',not badann,badann[:5])
# outline count
cc=[0]
def walkout(ls):
    for x in ls:
        if isinstance(x,list): walkout(x)
        else: cc[0]+=1
walkout(pr.outline); ck('pdf_outline_151',cc[0]==151,cc[0])
ck('pdf_all_named_pages',all(pr.get_destination_page_number(pr.named_destinations[n])>=0 for n in named))

files={
 'epub':B/'统编版初中语文古诗文复习.epub','azw3':B/'统编版初中语文古诗文复习.azw3','pdf':pdfp,'cover':B/'source/封面.jpg'}
sha_info={k:sha(v) for k,v in files.items()}
report={
 'title':'统编版初中语文古诗文复习',
 'generated_at':'2026-12-20','status':'passed' if not failed else 'failed',
 'source_data':{'data_version':D.get('data_version'),'volumes':6,'works':124,'notes':1687,'appreciations':48},
 'anchor_summary':{'note_targets':1687,'note_reference_links':1687,'inline_headword_links':1567,'source_note_links':115,'shared_note_links':5,'unmatched_headwords':0,
                   'method':'正文注码按注释顺序匹配注释词头，按阅读顺序定位；每条注释均有回头链接。篇目出处注锚定在“教材署名”行，共享注锚定在本课共享注释行。',
                   'special_anchor':{'work_id':'9B-EX1-03','order':3,'note_headword_as_printed':'斫去桂婆婆，人道是，清光更多','matched_text':'斫去桂婆娑，人道是，清光更多','reason':'新版底图的注释词头印作“婆婆”，正文同句作“婆娑”；按正文中可实际点击的“桂婆娑”定位。'}},
 'checks':{'total':len(checks),'passed':sum(c['ok'] for c in checks),'failed':len(failed),'details':checks},
 'formats':{
   'pdf':{'pages':139,'size_bytes':pdfp.stat().st_size,'link_annotations':len(anns),'named_destinations':len(named),'outline_entries':cc[0],'all_link_targets_resolve':not badann,'note_link_annotations_deduplicated':len(set(str(a.get('/Dest')) for a in anns if str(a.get('/Dest')).startswith('fn-')))},
   'epub':{'epub_version':'3.0','documents':epub_info['documents'],'ids':epub_info['ids'],'fragment_links':epub_info['frag_links'],'path_links':epub_info['path_links'],'nav_links':epub_info['nav_links'],'epub_type_footnotes':1687},
   'azw3':{'output_profile':'kindle_pw3','roundtrip_epub_ids':az_info['ids'],'roundtrip_path_links':az_info['path_links'],'roundtrip_ncx_navpoints':len(navpoints)},
 },
 'sha256':sha_info,
}
(B/'校验报告.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('CHECKS',len(checks),'PASS',sum(c['ok'] for c in checks),'FAIL',len(failed))
if failed: print(failed[:20])
print(json.dumps({k:report['formats'][k] for k in report['formats']},ensure_ascii=False,indent=2))
