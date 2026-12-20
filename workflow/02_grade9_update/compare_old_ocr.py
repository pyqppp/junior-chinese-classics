import json,re,difflib
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text())
ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}
old=json.loads(Path('/Users/pengyingqi/古诗文提取工作/output/九年级下册.json').read_text())
oldw={w['title']:w for l in old['lessons'] for w in l['works']}

def strip_marks(s):
    s=re.sub(r'\\\(\s*\^\{[^}]+\}\s*\\\)', '', s)
    return s

def cjk(s): return ''.join(c for c in s if '\u4e00'<=c<='\u9fff')
# Manual slices (start phrase, end phrase) from OCR corpus in page sequence
specs={
'鱼我所欲也':('人生常常要面临取舍。面对生与义，应该如何取舍呢？阅读课文，看看孟子是如何看待这一问题的。','思考·探究·积累'),
'唐雎不辱使命':('唐雎为什么能让秦王屈服？','思考·探究·积累'),
'送东阳马生序':('从中获得有益的启示。','思考·探究·积累'),
'渔家傲·秋思':('并注意体会各首词中蕴含的情感。','江城子·密州出猎①'),
'江城子·密州出猎':('江城子·密州出猎①','破阵子·为陈同甫赋壮词以寄之①'),
'破阵子·为陈同甫赋壮词以寄之':('破阵子·为陈同甫赋壮词以寄之①','满江红①'),
'满江红':('满江红①','12 词四首\n\n阅读\n\n64'),
'定风波':('三月七日','临江仙·夜登小阁'),
'太常引·建康中秋夜为吕叔潜赋':('一轮秋影转金波','浣溪沙'),
'临江仙·夜登小阁，忆洛中旧游':('忆昔午桥','① 选自《陈与义集'),
'浣溪沙':('身向云山那畔行','极目远眺'),
'南安军':('梅花南北路','别云间'),
'别云间':('三年羁旅客','面对国家民族的危亡'),
'山坡羊·骊山怀古':('骊山四顾','① 选自《全元散曲》'),
'朝天子·咏喇叭':('喇叭，唢呐','⑤ 选自《王西楼乐府》'),
}
texts={}
for t,w in oldw.items():
    if t in specs: texts[t]=w
for title,w in texts.items():
    start,end=specs[title]
    alltxt=strip_marks('\n'.join(ocr.values()))
    i=alltxt.find(start); j2=alltxt.find(end,i+len(start))
    seg=alltxt[i+len(start):j2] if title not in ('江城子·密州出猎','破阵子·为陈同甫赋壮词以寄之','满江红','定风波','太常引·建康中秋夜为吕叔潜赋','浣溪沙','南安军','别云间','山坡羊·骊山怀古','朝天子·咏喇叭') else alltxt[i:j2]
    # Remove title line for those starting at title
    if seg.strip().startswith(title):
      seg=seg.split('\n',1)[1] if '\n' in seg else seg
    # for poetry body ends before appreciation/notes via first blankish phrase? use manual stop tokens usually start phrase later; for above spec included only up to next title => includes appreciation for some.
    print('\n###',title,'old textlen',len(w['text_compact']),'seg len',len(seg),'span',i,j2)
    print('seg start',repr(seg[:80].replace('\n',' | ')))
    print('seg end',repr(seg[-100:].replace('\n',' | ')))
