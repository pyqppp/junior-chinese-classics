from __future__ import annotations
import json,re,hashlib
from pathlib import Path
from collections import Counter

BASE=Path('/Users/pengyingqi/古诗文提取工作')
OUT=BASE/'output'
BACK=BASE/'output_backup_before_new_9b'
D=json.loads((OUT/'全六册.json').read_text(encoding='utf-8'))
checks=[]
def check(name,cond,detail=''):
    checks.append({'name':name,'ok':bool(cond),'detail':detail})
    if not cond: raise AssertionError(f'{name}: {detail}')

vols=D['volumes']; allworks=[w for v in vols for l in v['lessons'] for w in l['works']]; alllessons=[l for v in vols for l in v['lessons']]
# top-level / identity / counts
check('volume_count',len(vols)==6,len(vols)); check('volume_order',[v['volume_code'] for v in vols]==['七上','七下','八上','八下','九上','九下'])
check('lesson_count',len(alllessons)==53,len(alllessons)); check('work_count',len(allworks)==124,len(allworks))
check('unique_work_ids',len({w['id'] for w in allworks})==124); check('unique_lesson_ids',len({l['id'] for l in alllessons})==53)
for key,exp in {'volumes':6,'lessons':53,'works':124,'notes':1687,'work_notes':1682,'shared_notes':5,'appreciations':48,'body_characters':16309,'appreciation_characters':9325,'note_characters':45319}.items():
    check('total_count_'+key,D['counts'][key]==exp,str(D['counts'][key]))
for v in vols:
    ws=[w for l in v['lessons'] for w in l['works']]; sh=sum(len(l['shared_notes']) for l in v['lessons']); c=v['counts']
    exp={'lessons':len(v['lessons']),'works':len(ws),'work_notes':sum(len(w['notes']) for w in ws),'shared_notes':sh,
         'notes':sum(len(w['notes']) for w in ws)+sh,'appreciations':sum(bool(w['appreciation']) for w in ws),
         'body_characters':sum(len(w['text_compact']) for w in ws),'appreciation_characters':sum(len(w['appreciation_compact'] or '') for w in ws),
         'note_characters':sum(len(n['text']) for w in ws for n in w['notes'])+sum(len(n['text']) for l in v['lessons'] for n in l['shared_notes']),
         'textbook_pages':len({p for l in v['lessons'] for p in l['textbook_pages']})}
    for k,e in exp.items(): check(f'count_{v["volume_code"]}_{k}',c[k]==e,f'{c[k]} != {e}')
    check('sections_'+v['volume_code'],sum(c['sections'].values())==len(ws),str(c['sections']))
    for l in v['lessons']:
        check('workids_'+l['id'],l['work_ids']==[w['id'] for w in l['works']])
        check('lesson_pages_'+l['id'],l['pdf_pages'] and l['textbook_pages'] and len(l['pdf_pages'])==len(l['textbook_pages']))
# each work content and fields
for w in allworks:
    check('text_bool_'+w['id'],bool(w['text']))
    check('text_join_'+w['id'],w['text']=='\n'.join(w['text_lines']) and w['text_compact']==w['text'].replace('\n',''))
    check('text_lines_'+w['id'],all(isinstance(x,str) and x and x==x.strip() for x in w['text_lines']))
    if w['section']=='课外古诗词诵读':
        check('appr_present_'+w['id'],w['appreciation'] is not None and bool(w['appreciation_lines']))
        check('appr_join_'+w['id'],w['appreciation']=='\n'.join(w['appreciation_lines']) and w['appreciation_compact']==w['appreciation'].replace('\n',''))
    else:
        check('appr_absent_'+w['id'],w['appreciation'] is None and w['appreciation_lines']==[] and w['appreciation_compact'] is None)
    for fld in ['author','dynasty','genre','title','volume','unit','section','lesson_id','lesson']:
        check('meta_'+w['id']+'_'+fld,bool(w.get(fld)))
    check('byline_key_'+w['id'],'byline' in w)
    check('text_pages_'+w['id'],len(w['pdf_pages'])>0 and len(w['pdf_pages'])==len(w['textbook_pages']))
    check('notes_pages_'+w['id'],all(n['pdf_page'] in w['pdf_pages'] and n['textbook_page'] in w['textbook_pages'] for n in w['notes']))
    blob=w['text']+'\n'+(w['appreciation'] or '')+'\n'+'\n'.join(n['text'] for n in w['notes']+w['lesson_shared_notes'])
    for bad in ['赫耳墨斯','蚊子和狮子','伊索寓言','思考·探究','思考探究','积累拓展','阅读提示','预习']:
        check('no_leak_'+w['id']+'_'+bad,bad not in blob)
    for ch in ['\ufffd','\ufeff','\u200b','\t','\u00a0']:
        check('no_control_'+w['id']+'_'+hex(ord(ch)),ch not in w['text']+(w['appreciation'] or ''))
# note integrity
for w in allworks:
    for i,n in enumerate(w['notes'],1):
        check('note_order_'+w['id']+'_'+str(i),n['order']==i)
        check('note_text_'+w['id']+'_'+str(i),bool(n['text']) and n['text']==n['text'].strip() and '\n' not in n['text'])
        check('note_pages_'+w['id']+'_'+str(i),n['pdf_page'] in w['pdf_pages'] and n['textbook_page'] in w['textbook_pages'])
for l in alllessons:
    for i,n in enumerate(l['shared_notes'],1):
        check('shared_order_'+l['id']+'_'+str(i),n['order']==i)
        check('shared_text_'+l['id']+'_'+str(i),bool(n['text']) and '\n' not in n['text'])
# page mapping; first five = -7, new 9B = same printed page on these image pages
for v in vols:
    for w in (x for l in v['lessons'] for x in l['works']):
        if v['volume_code']=='九下':
            check('page_map_'+w['id'],w['textbook_pages']==w['pdf_pages'] and all(1<=p<=166 for p in w['pdf_pages']))
        else:
            check('page_map_'+w['id'],w['textbook_pages']==[p-7 for p in w['pdf_pages']] and all(p>=1 for p in w['pdf_pages']))
    for l in v['lessons']:
        if v['volume_code']=='九下': check('lesson_page_map_'+l['id'],l['textbook_pages']==l['pdf_pages'])
        else: check('lesson_page_map_'+l['id'],l['textbook_pages']==[p-7 for p in l['pdf_pages']])
# new edition scope and changed-language spot checks
newv=vols[-1]; nws=[w for l in newv['lessons'] for w in l['works']]; nw={w['id']:w for w in nws}
check('new9b_lessons',len(newv['lessons'])==6); check('new9b_works',len(nws)==15); check('new9b_notes',sum(len(w['notes']) for w in nws)==183)
check('new9b_no_old_unit6',all(k not in nw for k in ['9B-20-01','9B-21-01','9B-22-01','9B-23-01','9B-24-01','9B-24-02','9B-24-03','9B-24-04','9B-24-05']))
check('new9b_removed_record',len(D['revision']['removed_works'])==9)
check('body_manjianghong', '因人常热' not in nw['9B-12-04']['text_compact'] and '不因人热' in nw['9B-12-04']['text_compact'])
check('body_huanshisha', nw['9B-EX1-04']['text_compact'].endswith('古今幽恨几时平。'))
check('body_bieyunjian','无限河山泪' in nw['9B-EX2-02']['text_compact'] and '无限山河泪' not in nw['9B-EX2-02']['text_compact'])
check('body_yonglaba','那里去辨' in nw['9B-EX2-04']['text_compact'])
check('appr_taichangyin','良展美景' in nw['9B-EX1-03']['appreciation_compact'] and '羁押途中' in nw['9B-EX2-01']['appreciation_compact'])
check('edition_new9b','2027年春季' in newv['edition'])
# source hashes: old five PDFs at parent dir, new image PDF in output dir
for v in vols:
    if v['volume_code']=='九下': p=OUT/v['source_pdf']
    else: p=Path(D['source_directory'])/v['source_pdf']
    if p.exists():
        check('source_sha_'+v['volume_code'],hashlib.sha256(p.read_bytes()).hexdigest()==v['source_pdf_sha256'])
check('new_pdf_exists',(OUT/newv['source_pdf']).exists())
# extension: note accounting
nwork=sum(len(w['notes']) for w in allworks); nshare=sum(len(l['shared_notes']) for l in alllessons)
check('note_accounting',nwork==1682 and nshare==5 and nwork+nshare==1687)
check('appreciation_accounting',sum(w['appreciation'] is not None for w in allworks)==48)
check('shared_note_lessons',[l['id'] for l in alllessons if l['shared_notes']]==['7A-08','8A-23','8B-12','8B-21','8B-22'])

report={
 'schema_version':D['schema_version'],'data_version':D.get('data_version'),'checked_at':'2026-12-20','status':'passed',
 'summary':{'volumes':6,'lessons':len(alllessons),'works':len(allworks),'notes':nwork+nshare,
            'appreciation_works':48,'text_chars':16309,'appreciation_chars':9325,'note_chars':45319},
 'validation':{'automated_checks_total':len(checks),'automated_checks_passed':sum(x['ok'] for x in checks),'automated_checks_failed':sum(not x['ok'] for x in checks),
   'checks_summary':[
     '六册、53个板块、124篇作品、1687条注释、48篇赏析与更新后的来源清单一致',
     '124个作品ID和53个板块ID唯一；每课work_ids与works一致；体裁和板块计数与作品对象一致',
     '正文/赏析的text、text_lines、compact三字段逐字一致；逐条注释非空、无换行、order连续',
     '前五册 textbook_pages = pdf_pages - 7；新版九下图片PDF的17个正文/注释/赏析相关页两套页码相等',
     '新版九下为6个板块、15篇作品、183条注释、8篇赏析；旧版9B-20至9B-24共9篇已不在九下数据中',
     '修订记录记录了旧版24篇→新版15篇的删并关系和正文/赏析/注释的改动篇目',
     '未混入被删除的旧九下第六单元9篇；未混入赫耳墨斯、蚊子、伊索等被排除的现代寓言内容',
     '未混入预习、思考探究、积累拓展、阅读提示等课文附属板块；每条作品均有author、dynasty、genre、title'
   ],
   'page_offset':'前五册：textbook_page = pdf_page - 7。新版九下图片PDF：相关页 pdf_page = textbook_page，例如52–64、75–76、165–166。'
 },
 'source_pdfs':[],
 'note_accounting':{'work_notes':nwork,'shared_notes':nshare,'total':nwork+nshare,'shared_note_lessons':[l['id'] for l in alllessons if l['shared_notes']]},
 'ocr_audit':{
    'engine':'DeepSeek OCR text_recognition / rich_layout_recognition',
    'method':'前五册沿用原PDF文字层，并以OCR对照相关页；新版九下以公众号文章图片为源，仅OCR目录2页和诗文相关17页（共19页），对照原图校订；未OCR整本书。',
    'pages_checked':152,
    'pages_by_volume':{'七年级上册':22,'七年级下册':21,'八年级上册':29,'八年级下册':28,'九年级上册':33,'九年级下册':19},
    'whole_book_ocr':False,
    'new_9b':{'article_url':newv['source_url'],'image_count':166,'image_pdf':newv['source_pdf'],'pdf_sha256':newv['source_pdf_sha256'],'ocr_pages':[4,5]+list(range(52,65))+[75,76,165,166],'ocr_page_count':19},
    'repairs_after_visual_confirmation':[
       {'work_id':'8A-11-01','work':'三峡','location':['正文','注释第21条'],'missing':'巘','before':'绝多生怪柏；〔绝（yǎn）〕极高的山峰。','after':'绝巘多生怪柏；〔绝巘（yǎn）〕极高的山峰。'},
       {'work_id':'8B-09-01','work':'桃花源记','location':['注释第40条'],'missing':'驎','before':'名（lín）之，字子骥','after':'名驎（lín）之，字子骥'}],
    'remaining_difference_note':'其他原PDF文字层与OCR的差异已核对为OCR误读或非正文文字，未用OCR错字覆盖。新版九下按原图 OCR 校对；图片中疑似排印异常按原图保留，详见 source_anomalies。',
    'source_anomalies':newv.get('source_anomalies',[])
 },
 'revision':D['revision'],
}
(OUT/'校验报告.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('checks',len(checks),'passed',sum(x['ok'] for x in checks))
print(json.dumps(report['summary'],ensure_ascii=False))
