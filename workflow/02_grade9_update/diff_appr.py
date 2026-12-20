import json,re,difflib
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text()); ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}
old=json.loads(Path('/Users/pengyingqi/古诗文提取工作/output/九年级下册.json').read_text()); oldw={w['title']:w for l in old['lessons'] for w in l['works']}
def strip(s): return re.sub(r'\\\(\s*\^\{[^}]+\}\s*\\\)', '', s)
def norm(s): return re.sub(r'\s+','',s)
spans={
'定风波':(75,'词人出游遇雨','临江仙·夜登小阁'),
'临江仙·夜登小阁，忆洛中旧游':(75,'从黄昏到夜阑','⑨ 选自《陈与义集'),
'太常引·建康中秋夜为吕叔潜赋':(76,'这是一首即席寄兴之作','浣溪沙'),
'浣溪沙':(76,'极目远眺','① 选自《纳兰词笺注'),
'南安军':(165,'数年坚持','别云间'),
'别云间':(165,'面对国家民族的危亡','① 选自《文天祥'),
'山坡羊·骊山怀古':(166,'作者登上骊山','朝天子'),
'朝天子·咏喇叭':(166,'“喇叭”和“唢呐”','⑤ 选自《王西楼乐府'),
}
for t,(p,a,b) in spans.items():
    txt=ocr[p]; i=txt.find(a); j2=txt.find(b,i)
    seg=txt[i:j2]
    ns=norm(strip(seg)); no=norm(oldw[t]['appreciation_compact'])
    print('\n###',t,'old',len(no),'new',len(ns),'equal',ns==no)
    sm=difflib.SequenceMatcher(None,no,ns,autojunk=False)
    for tag,i1,i2,j1,j2 in sm.get_opcodes():
      if tag!='equal': print(' ',tag,repr(no[i1:i2]),'=>',repr(ns[j1:j2]),'ctx',no[max(0,i1-18):i2+18])
