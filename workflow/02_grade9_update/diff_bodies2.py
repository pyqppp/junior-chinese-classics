import json,re,difflib
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text()); ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}
old=json.loads(Path('/Users/pengyingqi/古诗文提取工作/output/九年级下册.json').read_text()); oldw={w['title']:w for l in old['lessons'] for w in l['works']}
def strip(s): return re.sub(r'\\\(\s*\^\{[^}]+\}\s*\\\)', '', s)
def norm(s): return re.sub(r'\s+','',s)
# each is list of segments to append; None means whole page
parts={
'鱼我所欲也':[('52','after:看孟子是如何看待这一问题的。','before:\n\n① 选自'),('53','all','before:\n\n思考·探究·积累')],
'唐雎不辱使命':[('55','after:唐雎为什么能让秦王屈服？','before:\n\n① 选自'),('56','all','before:\n\n①〔布衣〕')],
'送东阳马生序':[('58','after:从中获得有益的启示。','before:\n\n① 选自'),('59','all','before:\n\n①〔俯身倾耳以请〕'),('60','all','before:\n\n思考·探究·积累')],
'渔家傲·秋思':[('61','after:并注意体会各首词中蕴含的情感。','all')],
'江城子·密州出猎':[('62','after:江城子·密州出猎①','before:\n\n① 选自')],
'破阵子·为陈同甫赋壮词以寄之':[('63','after:破阵子·为陈同甫赋壮词以寄之①','before:\n\n① 选自')],
'满江红':[('64','after:满江红①','before:\n\n① 选自')],
'定风波':[('75','after:定风波 \\( ^{①} \\)  苏轼','before:\n\n词人出游遇雨')],
'临江仙·夜登小阁，忆洛中旧游':[('75','after:临江仙·夜登小阁，忆洛中旧游 \\( ^{⑨} \\)  陈与义','before:\n\n从黄昏到夜阑')],
'太常引·建康中秋夜为吕叔潜赋':[('76','after:太常引·建康中秋夜为吕叔潜赋 \\( ^{①} \\)  辛弃疾','before:\n\n这是一首即席寄兴之作')],
'浣溪沙':[('76','after:浣溪沙 \\( ^{④} \\)  纳兰性德','before:\n\n极目远眺')],
'南安军':[('165','after:南安军 \\( ^{①} \\)  文天祥','before:\n\n数年坚持')],
'别云间':[('165','after:别云间 \\( ^{④} \\)  夏完淳','before:\n\n面对国家民族的危亡')],
'山坡羊·骊山怀古':[('166','after:山坡羊·骊山怀古 \\( ^{①} \\)  张养浩','before:\n\n作者登上骊山')],
'朝天子·咏喇叭':[('166','after:朝天子·咏喇叭 \\( ^{⑤} \\)  王磐','before:\n\n“喇叭”和“唢呐”')],
}
def slicep(txt,start,end):
    if start.startswith('after:'):
      q=start[6:]; i=txt.find(q); assert i>=0,(start,txt[:80]); txt=txt[i+len(q):]
    if end.startswith('before:'):
      q=end[7:]; i=txt.find(q); assert i>=0,(end,txt[-100:]); txt=txt[:i]
    return txt
for title,w in oldw.items():
 if title not in parts: continue
 seg=''.join(slicep(ocr[int(p)],s,e) for p,s,e in parts[title])
 ns=norm(strip(seg)); no=norm(w['text_compact'])
 # trim body only
 print('\n###',title,'oldlen',len(no),'newlen',len(ns),'equal',ns==no)
 if ns!=no:
  sm=difflib.SequenceMatcher(None,no,ns,autojunk=False)
  for tag,a,b,c1,d in sm.get_opcodes():
   if tag!='equal': print(' ',tag,repr(no[a:b]),'=>',repr(ns[c1:d]),'ctx',no[max(0,a-10):b+10])
