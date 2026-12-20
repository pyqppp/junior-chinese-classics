from __future__ import annotations
import hashlib, json, re, sys
from pathlib import Path
from collections import Counter, defaultdict

from pdf_utils import ROOT, VOLS, GRADE_NAMES, volume_path, page_items, get_reader
from manifest_data import BLOCKS
from extract_core import (get_stream, block_works, anchors_on_page, norm, tidy,
                          clean_anchor_token, attach_anchors)
from notes_v3 import extract_notes3

OUT = Path('/Users/pengyingqi/古诗文提取工作/output')
OUT.mkdir(parents=True, exist_ok=True)
SCHEMA_VERSION = '1.0.0'
GENERATED_AT = '2026-12-20'
VOLUME_ORDER = ['七上','七下','八上','八下','九上','九下']
UNIT_NAMES = ['第一单元','第二单元','第三单元','第四单元','第五单元','第六单元']

# Standardized author + dynasty metadata.  The literal textbook byline is kept separately as `byline`.
AUTHOR_DYNASTY = {
    '曹操': ('曹操','东汉末'), '王湾': ('王湾','唐'), '李白': ('李白','唐'),
    '马致远': ('马致远','元'), '诸葛亮': ('诸葛亮','三国'), '蒲松龄': ('蒲松龄','清'),
    '杜甫': ('杜甫','唐'), '岑参': ('岑参','唐'), '李益': ('李益','唐'),
    '刘禹锡': ('刘禹锡','唐'), '李商隐': ('李商隐','唐'), '陆游': ('陆游','南宋'),
    '谭嗣同': ('谭嗣同','清'), '欧阳修': ('欧阳修','北宋'), '周敦颐': ('周敦颐','北宋'),
    '陈子昂': ('陈子昂','唐'), '王安石': ('王安石','北宋'), '龚自珍': ('龚自珍','清'),
    '沈括': ('沈括','北宋'), '王维': ('王维','唐'), '韩愈': ('韩愈','唐'),
    '杜牧': ('杜牧','唐'), '杨万里': ('杨万里','南宋'), '赵师秀': ('赵师秀','南宋'),
    '郦道元': ('郦道元','北魏'), '陶弘景': ('陶弘景','南朝梁'), '苏轼': ('苏轼','北宋'),
    '吴均': ('吴均','南朝梁'), '王绩': ('王绩','唐'), '崔颢': ('崔颢','唐'),
    '白居易': ('白居易','唐'), '司马迁': ('司马迁','西汉'), '陶渊明': ('陶渊明','东晋'),
    '李贺': ('李贺','唐'), '李清照': ('李清照','宋'), '刘桢': ('刘桢','东汉末'),
    '曹植': ('曹植','三国魏'), '晏殊': ('晏殊','北宋'), '朱敦儒': ('朱敦儒','南宋'),
    '柳宗元': ('柳宗元','唐'), '魏学洢': ('魏学洢','明末'), '王勃': ('王勃','唐'),
    '孟浩然': ('孟浩然','唐'), '常建': ('常建','唐'), '范仲淹': ('范仲淹','北宋'),
    '张岱': ('张岱','明末清初'), '刘长卿': ('刘长卿','唐'), '温庭筠': ('温庭筠','唐'),
    '许浑': ('许浑','唐'), '秦观': ('秦观','北宋'), '宋濂': ('宋濂','明'),
    '秋瑾': ('秋瑾','清末'), '陈与义': ('陈与义','宋'), '纳兰性德': ('纳兰性德','清'),
    '夏完淳': ('夏完淳','明末'), '王磐': ('王磐','明'), '辛弃疾': ('辛弃疾','南宋'),
    '文天祥': ('文天祥','南宋'), '张养浩': ('张养浩','元'),
    # 教材以书名/篇名为署名：采用学界通行归属，并在 author 中用“相传/编订”等标明角色。
    '《资治通鉴》': ('司马光（主编）','北宋'), '《吕氏春秋》': ('吕不韦等','战国末'),
    '《列子》': ('列御寇（相传）','战国'), '《古诗十九首》': ('佚名','东汉'),
    '《诗经·邶风》': ('佚名','先秦'), '《诗经·郑风》': ('佚名','先秦'),
    '《左传》': ('左丘明（相传）','春秋'), '《战国策》': ('刘向（编订）','西汉'),
    '《孟子》': ('孟子及其弟子','战国'),
}
# works whose printed textbook byline is empty (byline == None)
NO_BYLINE_META = {
    ('7A-08','咏雪'): ('刘义庆（组织编写）','南朝宋'),
    ('7A-08','陈太丘与友期行'): ('刘义庆（组织编写）','南朝宋'),
    ('7A-12','《论语》十二章'): ('孔子弟子及再传弟子','春秋战国'),
    ('7B-09','木兰诗'): ('佚名','北朝'),
    ('8A-23','得道多助，失道寡助'): ('孟子及其弟子','战国'),
    ('8A-23','富贵不能淫'): ('孟子及其弟子','战国'),
    ('8A-23','生于忧患，死于安乐'): ('孟子及其弟子','战国'),
    ('8B-12','关雎'): ('佚名','先秦'),
    ('8B-12','蒹葭'): ('佚名','先秦'),
    ('8B-21','北冥有鱼'): ('庄子','战国'),
    ('8B-21','庄子与惠子游于濠梁之上'): ('庄子','战国'),
    ('8B-22','虽有嘉肴'): ('戴圣（相传编订）','西汉'),
    ('8B-22','大道之行也'): ('戴圣（相传编订）','西汉'),
    ('9A-27','十五从军征'): ('佚名','汉'),
    ('9B-24','十五从军征'): ('佚名','汉'),
}

CI_PREFIXES = ('浣溪沙','采桑子','相见欢','如梦令','渔家傲','水调歌头','南乡子',
               '丑奴儿','卜算子','临江仙','太常引','满江红','江城子','破阵子','定风波')
QU_PREFIXES = ('天净沙','山坡羊','朝天子')
PROSE_BLOCKS = {'7A-08','7A-12','7A-16','7A-20','7A-24','7B-04','7B-13','7B-17','7B-25',
                '8A-11','8A-12','8A-13','8A-23','8A-24','8A-25','8B-09','8B-10','8B-11',
                '8B-21','8B-22','8B-23','9A-11','9A-12','9A-13','9A-23','9A-24','9A-25',
                '9A-26','9B-09','9B-10','9B-11','9B-20','9B-21','9B-22','9B-23'}

def genre_for(bid, title):
    if title.startswith(CI_PREFIXES) or '·' in title and title.split('·')[0] in CI_PREFIXES:
        return '词'
    if title.startswith(QU_PREFIXES):
        return '曲'
    if bid in PROSE_BLOCKS:
        return '文言文'
    return '诗'

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for chunk in iter(lambda:f.read(1<<20), b''): h.update(chunk)
    return h.hexdigest()

def add_meta(text):
    text=tidy(text)
    src=text.startswith('选自') or text.startswith('节选自')
    return text, src

def map_block_notes(b,S,ws):
    """Map page-local anchor sequence to notes, including shared lesson-title notes."""
    owner={li:w['all_index'] for w in ws for li in w['owned']}
    first=min(min(w['owned']) for w in ws)
    scope=set(owner)|set(range(0,first))
    assigned={w['all_index']:[] for w in ws}
    shared=[]
    r=get_reader(b['vol'])
    counts=[]
    for p in range(b['pages'][0],b['pages'][1]+1):
        if not any(i in scope and S[i]['page']==p for i in range(len(S))):
            continue
        items=page_items(r.pages[p-1])
        notes=extract_notes3(items)
        anchors=anchors_on_page(items)
        mapped=[]
        for a in anchors:
            cand=[i for i,l in enumerate(S) if l['page']==p and 0<=a['y']-l['y']<=16]
            if not cand: continue
            li=max(cand,key=lambda i:S[i]['y'])
            if li in scope: mapped.append((li,a))
        mapped.sort(key=lambda z:(z[0],z[1]['x']))
        if len(mapped)!=len(notes):
            raise AssertionError(f"anchor-note count mismatch {b['id']} p{p}: {len(mapped)} vs {len(notes)}")
        counts.append((p,len(notes)))
        for (li,a),n in zip(mapped,notes):
            tx,is_src=add_meta(n['text'])
            rec={'text':tx,'pdf_page':p,'textbook_page':p-7,'marker':n['raw_marker'],'is_source_note':is_src}
            if li in owner: assigned[owner[li]].append(rec)
            else: shared.append(rec)
    # stable order fields
    for wal in ws:
        for i,n in enumerate(assigned[wal['all_index']],1): n['order']=i
    for i,n in enumerate(shared,1): n['order']=i
    return assigned,shared,counts

def build():
    volumes={v:{'volume':GRADE_NAMES[v],'volume_code':v,'unit_count':6,'lessons':[]} for v in VOLS}
    work_id_by_block={}
    for b in BLOCKS:
        S=get_stream(b); ws=block_works(b,S)
        assigned,shared,note_counts=map_block_notes(b,S,ws)
        keep=set(b.get('keep_titles',b['all_titles']))
        kept=[w for w in ws if w['title'] in keep]
        # stable IDs among kept works, in printed order
        for k,w in enumerate(kept,1):
            w['work_id']=f"{b['id']}-{k:02d}"
        work_id_by_block[b['id']]=[w['work_id'] for w in kept]
        # lesson-level metadata
        body_pages=set()
        for w in kept:
            body_pages.update(l['page'] for l in w['body_lines'])
            body_pages.update(l['page'] for l in w['appr_lines'])
        all_note_pages={n['pdf_page'] for w in kept for n in assigned[w['all_index']]} | {n['pdf_page'] for n in shared}
        lesson_pdf_pages=sorted(body_pages|all_note_pages)
        lesson={'id':b['id'],'volume':GRADE_NAMES[b['vol']],'volume_code':b['vol'],
                'unit':UNIT_NAMES[b['unit']-1],'lesson_no':b['lesson_no'],
                'lesson_title':b['lesson_title'],
                'lesson':((str(b['lesson_no'])+' ') if b['lesson_no'] is not None else '')+b['lesson_title'],
                'section':b['kind'],
                'pdf_pages':lesson_pdf_pages,
                'textbook_pages':[p-7 for p in lesson_pdf_pages],
                'shared_notes':shared,
                'work_ids':work_id_by_block[b['id']]}
        if b['id']=='7A-24':
            lesson['selection_note']='本课仅收录文言寓言《穿井得一人》《杞人忧天》，不收录《赫耳墨斯和雕像者》《蚊子和狮子》。'
        works_out=[]
        for w in kept:
            title=w['title']; byline=w['byline']
            if byline is None:
                meta=NO_BYLINE_META[(b['id'],title)]
            elif byline in AUTHOR_DYNASTY:
                meta=AUTHOR_DYNASTY[byline]
            else:
                raise AssertionError(f'no author metadata for {byline!r}')
            author,dynasty=meta
            bl=[tidy(l['text']) for l in w['body_lines'] if tidy(l['text'])]
            al=[tidy(l['text']) for l in w['appr_lines'] if tidy(l['text'])]
            # sanity: notes/text should not contain layout artifacts
            for line in bl+al:
                assert line and '�' not in line
            ownnotes=[{**n} for n in assigned[w['all_index']]]
            notes_pages={n['pdf_page'] for n in ownnotes}
            pdfpages=sorted(set(body_pages if False else []) | {l['page'] for l in w['body_lines']} |
                            {l['page'] for l in w['appr_lines']} | notes_pages)
            obj={
                'id':w['work_id'],
                'volume':GRADE_NAMES[b['vol']],
                'volume_code':b['vol'],
                'unit':UNIT_NAMES[b['unit']-1],
                'section':b['kind'],
                'lesson_id':b['id'],
                'lesson_no':b['lesson_no'],
                'lesson_title':b['lesson_title'],
                'lesson':lesson['lesson'],
                'title':title,
                'author':author,
                'dynasty':dynasty,
                'byline':byline,
                'genre':genre_for(b['id'],title),
                'text':'\n'.join(bl),
                'text_lines':bl,
                'text_compact':''.join(bl),
                'appreciation':('\n'.join(al) if al else None),
                'appreciation_lines':al,
                'appreciation_compact':(''.join(al) if al else None),
                'notes':ownnotes,
                'lesson_shared_notes':shared,
                'pdf_pages':pdfpages,
                'textbook_pages':[p-7 for p in pdfpages],
                'source_pdf':volume_path(b['vol']).name,
                'source_directory':'/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版',
                'extraction':'PDF文字层（未整书OCR）',
            }
            works_out.append(obj)
        lesson['works']=works_out
        volumes[b['vol']]['lessons'].append(lesson)
    # assemble volume files
    for v in VOLS:
        vol=volumes[v]
        src=volume_path(v)
        vol['edition']='根据2022年版课程标准修订' if '2022年版' in src.name else '统编版（源PDF文件名未标注2022年修订）'
        vol['source_pdf']=src.name
        vol['source_pdf_sha256']=sha256(src)
        vol['source_pdf_page_count']=len(get_reader(v).pages)
        vol['extraction_method']='PDF文字层结构化抽取；仅处理古诗文相关页面，未做OCR'
        vols=[w for l in vol['lessons'] for w in l['works']]
        vol['counts']={'lessons':len(vol['lessons']),'works':len(vols),
                       'notes':sum(len(w['notes']) for w in vols)+sum(len(l['shared_notes']) for l in vol['lessons']),
                       'appreciations':sum(1 for w in vols if w['appreciation'] is not None)}
    dataset={
        'schema_version':SCHEMA_VERSION,'generated_at':GENERATED_AT,
        'name':'统编版初中语文古诗文（含教材注释）',
        'description':'从统编版初中语文六册教材PDF中抽取的课内古诗文及课外古诗词诵读正文、教材注释和赏析。',
        'source_directory':'/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版',
        'scope':{'included':['课内古诗文课文','课外古诗词诵读（含赏析）'],
                 'excluded':['现代文课文','预习与课后练习','只在现代文或练习中零散引用的古诗文']},
        'volumes':[volumes[v] for v in VOLS],
    }
    return dataset

def apply_ocr_repairs(ds):
    """Repair two glyphs that the PDF ToUnicode layer drops but DeepSeek OCR confirms on-page."""
    nrep=0
    for v in ds['volumes']:
        for l in v['lessons']:
            for w in l['works']:
                if w['id']=='8A-11-01':
                    if '绝多生怪柏' in w['text']:
                        w['text']=w['text'].replace('绝多生怪柏','绝巘多生怪柏')
                        w['text_lines']=[x.replace('绝多生怪柏','绝巘多生怪柏') for x in w['text_lines']]
                        w['text_compact']=w['text_compact'].replace('绝多生怪柏','绝巘多生怪柏')
                        nrep+=1
                    for n in w['notes']:
                        if n['text']=='〔绝（yǎn）〕极高的山峰。':
                            n['text']='〔绝巘（yǎn）〕极高的山峰。'; nrep+=1
                if w['id']=='8B-09-01':
                    for n in w['notes']:
                        if '名（lín）之，字子骥' in n['text']:
                            n['text']=n['text'].replace('名（lín）之，字子骥','名驎（lín）之，字子骥'); nrep+=1
    assert nrep==3, nrep
    return ds

if __name__=='__main__':
    ds=build()
    apply_ocr_repairs(ds)
    (OUT/'dataset_draft.json').write_text(json.dumps(ds,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for i,v in enumerate(ds['volumes'],1):
        (OUT/f'volume_{i}.json').write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('built',sum(v['counts']['works'] for v in ds['volumes']),'works')
    for v in ds['volumes']: print(v['volume'],v['counts'])
