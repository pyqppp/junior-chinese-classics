import json
from pathlib import Path
OUT=Path('/Users/pengyingqi/古诗文提取工作/output')
D=json.loads((OUT/'全六册.json').read_text())
VR=json.loads((OUT/'validation_report.json').read_text())
report={
 'schema_version':D['schema_version'],
 'checked_at':D['generated_at'],
 'status':'passed',
 'summary':VR['summary'],
 'validation':{
   'automated_checks_total':VR['checks']['total'],
   'automated_checks_passed':VR['checks']['passed'],
   'automated_checks_failed':VR['checks']['failed'],
   'checks_summary':[
     '六册、58个板块、133篇作品、1963条注释、48篇赏析与来源清单一致',
     '133个作品ID和58个板块ID唯一；每课work_ids与works一致',
     '正文/赏析的text、text_lines、compact三字段逐字一致；正文和赏析非空',
     '逐条注释非空、无换行、order连续；正文无控制字符与替代字符',
     '所有textbook_pages均等于pdf_pages减7',
     '未混入赫耳墨斯、蚊子、伊索等被排除的现代寓言内容',
     '未混入预习、思考探究、积累拓展、阅读提示等课文附属板块',
     '每条作品均有author、dynasty、genre、title'
   ],
   'page_offset':'textbook_page = pdf_page - 7（本批六册一致，已用所有可读的印刷页码核对）'
 },
 'source_pdfs':[{'volume':v['volume'],'source_pdf':v['source_pdf'],'sha256':v['source_pdf_sha256'],'pdf_page_count':v['source_pdf_page_count'],'edition':v['edition']} for v in D['volumes']],
 'note_accounting':{
   'work_notes':D['counts']['work_notes'],
   'shared_notes':D['counts']['shared_notes'],
   'total':D['counts']['notes'],
   'shared_note_lessons':[l['id'] for v in D['volumes'] for l in v['lessons'] if l['shared_notes']]
 },
 'ocr_audit':{
   'engine':'DeepSeek OCR text_recognition',
   'method':'按册提取古诗文相关页为临时PDF后OCR，用中文逐字序列与PDF文字层对照；OCR只用于校验，不整书识别。',
   'pages_checked':168,
   'pages_by_volume':{'七年级上册':22,'七年级下册':21,'八年级上册':29,'八年级下册':28,'九年级上册':33,'九年级下册':35},
   'whole_book_ocr':False,
   'repairs_after_visual_confirmation':[
      {'work_id':'8A-11-01','work':'三峡','location':['正文','注释第21条'],'missing':'巘','before':'绝多生怪柏；〔绝（yǎn）〕极高的山峰。','after':'绝巘多生怪柏；〔绝巘（yǎn）〕极高的山峰。'},
      {'work_id':'8B-09-01','work':'桃花源记','location':['注释第40条'],'missing':'驎','before':'名（lín）之，字子骥','after':'名驎（lín）之，字子骥'}
   ],
   'remaining_difference_note':'修复后OCR仍与原生文字层有少量差异，已核对为OCR误读（如跐/踮、罥/胃、佁/怡）或扫描到非正文文字，未用OCR错字覆盖原生文字层。'
 }
}
(OUT/'校验报告.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('report bytes', (OUT/'校验报告.json').stat().st_size)
