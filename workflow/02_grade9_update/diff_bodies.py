import json,re,difflib
from pathlib import Path
B=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
j=json.loads((B/'ocr_relevant.json').read_text()); ocr={p:pg['text'] for p,pg in zip(j['pages'],j['response']['pages'])}
old=json.loads(Path('/Users/pengyingqi/古诗文提取工作/output/九年级下册.json').read_text()); oldw={w['title']:w for l in old['lessons'] for w in l['works']}
def strip(s): return re.sub(r'\\\(\s*\^\{[^}]+\}\s*\\\)', '', s)
def norm(s): return re.sub(r'\s+','',s)
# Hand-defined page chunks, start/end cuts. We'll verify.
c={
'鱼我所欲也':('鱼，我所欲也', '此之谓失其本心。'),
'唐雎不辱使命':('秦王', '徒以有先生也。”'),
'送东阳马生序':('余幼时即嗜学。', '岂知予者哉？'),
'渔家傲·秋思':('塞下', '将军白发征夫'),
'江城子·密州出猎':('老夫', '射天狼'),
'破阵子·为陈同甫赋壮词以寄之':('醉里挑灯', '可怜白发生！'),
'满江红':('小住京华', '青衫湿'),
'定风波':('三月七日', '也无风雨也无晴。'),
'临江仙·夜登小阁，忆洛中旧游':('忆昔午桥', '渔唱起三更'),
'太常引·建康中秋夜为吕叔潜赋':('一轮秋影', '清光更多。'),
'浣溪沙':('身向云山', '几时平。'),
'南安军':('梅花南北路', '梦中行采薇'),
'别云间':('三年羁旅客', '灵旗  空际看。'),
'山坡羊·骊山怀古':('骊山四顾', '都变做了土。'),
'朝天子·咏喇叭':('喇叭，唢呐', '水尽鹅飞罢'),
}
pmap={'鱼我所欲也':[52,53],'唐雎不辱使命':[55,56],'送东阳马生序':[58,59,60],'渔家傲·秋思':[61],'江城子·密州出猎':[62],'破阵子·为陈同甫赋壮词以寄之':[63],'满江红':[64],'定风波':[75],'临江仙·夜登小阁，忆洛中旧游':[75],'太常引·建康中秋夜为吕叔潜赋':[76],'浣溪沙':[76],'南安军':[165],'别云间':[165],'山坡羊·骊山怀古':[166],'朝天子·咏喇叭':[166]}
texts={
'鱼我所欲也':[53], '唐雎不辱使命':[56], '送东阳马生序':[58,59,60], '渔家傲·秋思':[61], '江城子·密州出猎':[62], '破阵子·为陈同甫赋壮词以寄之':[63], '满江红':[64], '定风波':[75], '临江仙·夜登小阁，忆洛中旧游':[75], '太常引·建康中秋夜为吕叔潜赋':[76], '浣溪沙':[76], '南安军':[165], '别云间':[165], '山坡羊·骊山怀古':[166], '朝天子·咏喇叭':[166]}
for t,w in oldw.items():
 if t not in c: continue
 start,end=c[t]
 pages=pmap[t]
 s='' 
 for p in pages:
  txt=ocr[p]
  if p==pages[0]:
   if t=='鱼我所欲也': txt=txt.split('看孟子是如何看待这一问题的。',1)[1]
   elif t=='唐雎不辱使命': txt=txt.split('唐雎为什么能让秦王屈服？',1)[1]
   elif t=='送东阳马生序': txt=txt.split('从中获得有益的启示。',1)[1]
   elif t=='渔家傲·秋思': txt=txt.split('并注意体会各首词中蕴含的情感。',1)[1]
   elif t=='江城子·密州出猎': txt=txt.split('\n',1)[1] # remove title line
   elif t=='破阵子·为陈同甫赋壮词以寄之': txt=txt.split('\n',1)[1]
   elif t=='满江红': txt=txt.split('\n',1)[1]
   elif t=='定风波': txt=txt.split('定风波',1)[1].split('\n',1)[1] if False else txt[txt.find('三月七日'):]
   elif t=='临江仙·夜登小阁，忆洛中旧游': txt=txt[txt.find('忆昔午桥'):]
   elif t=='太常引·建康中秋夜为吕叔潜赋': txt=txt[txt.find('一轮秋影'):]
   elif t=='浣溪沙': txt=txt[txt.find('身向云山'):]
   elif t=='南安军': txt=txt[txt.find('梅花南北路'):]
   elif t=='别云间': txt=txt[txt.find('三年羁旅客'):]
   elif t=='山坡羊·骊山怀古': txt=txt[txt.find('骊山四顾'):]
   elif t=='朝天子·咏喇叭': txt=txt[txt.find('喇叭，唢呐'):]
  else:
   if t=='鱼我所欲也' and p==53: txt=txt.split('思考·探究·积累',1)[0]
   elif t=='唐雎不辱使命' and p==56: txt=txt.split('①〔布衣〕',1)[0] # page 56 has body then notes
   elif t=='送东阳马生序' and p==59: txt=txt.split('①〔俯身倾耳以请〕',1)[0]
   elif t=='送东阳马生序' and p==60: txt=txt.split('思考·探究·积累',1)[0]
   elif t=='满江红': pass
  s+=txt+'\n'
 # cut from start (for first pages start tokens can find)
 i=s.find(start); j=s.find(end,i)
 if i>=0 and j>=0: s=s[i:j+len(end)]
 ns=norm(strip(s)); no=norm(w['text_compact'])
 print('\n###',t,'oldlen',len(no),'newlen',len(ns),'equal',ns==no)
 sm=difflib.SequenceMatcher(None,no,ns,autojunk=False)
 for tag,a,b,c1,d in sm.get_opcodes():
  if tag!='equal': print(tag,repr(no[a:b]),'=>',repr(ns[c1:d]))
