from __future__ import annotations
import json, copy, hashlib
from pathlib import Path

BASE=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
OUT=Path('/Users/pengyingqi/古诗文提取工作/output')
PDF_NAME='语文九年级下册（2027年春季统编修订版，公众号分享图片）.pdf'
PDF_PATH=BASE/PDF_NAME
NEW_SOURCE_DIR='/Volumes/ArmorATD/学校学习文件/1-电子课本/初中/语文/统编版/古诗文机器可读'
ARTICLE_URL='https://mp.weixin.qq.com/s/0gNspadGuTL3_K6WDOt82g'
KEEP={'9B-09','9B-10','9B-11','9B-12','9B-EX1','9B-EX2'}
KEEP_WORKS={'9B-09-01','9B-10-01','9B-11-01','9B-12-01','9B-12-02','9B-12-03','9B-12-04','9B-EX1-01','9B-EX1-02','9B-EX1-03','9B-EX1-04','9B-EX2-01','9B-EX2-02','9B-EX2-03','9B-EX2-04'}

old=json.loads((BASE.parent/'output_backup_before_new_9b'/'九年级下册.json').read_text())
oldw={w['id']:w for l in old['lessons'] for w in l['works']}

# ---------- body text and text_lines (use prior line boundaries where text is unchanged) ----------
new_bodies={}
for wid,w in oldw.items():
    if wid not in KEEP_WORKS: continue
    s=w['text_compact']; lines=list(w['text_lines'])
    if wid=='9B-12-04':
        s=s.replace('因人常热','不因人热')
        lines=[x.replace('因人常热','不因人热') for x in lines]
    elif wid=='9B-EX1-04':
        s=s.replace('北风吹断马嘶声，深秋远塞若为情！','北风吹断马嘶声。深秋远塞若为情。').replace('古今幽恨几时平！','古今幽恨几时平。')
        lines=[x.replace('北风吹断马嘶声，深秋远塞若','北风吹断马嘶声。深秋远塞若').replace('为情！','为情。').replace('古今幽恨几时平！','古今幽恨几时平。') for x in lines]
    elif wid=='9B-EX2-02':
        s=s.replace('无限山河泪','无限河山泪')
        lines=[x.replace('无限山河泪','无限河山泪') for x in lines]
    elif wid=='9B-EX2-04':
        s=s.replace('哪里去辨','那里去辨')
        lines=[x.replace('哪','那') for x in lines]
    assert ''.join(lines)==s, (wid,'line join mismatch',repr(''.join(lines)[:100]),repr(s[:100]))
    new_bodies[wid]=(s,lines)

# ---------- notes ----------
# Helpers: take old note text (without changing its source copy), patch only verified changes.
def txt(wid,i): return oldw[wid]['notes'][i-1]['text']
def noteobjs(wid,texts,pages):
    out=[]
    assert len(texts)==len(pages)
    for k,t in enumerate(texts,1):
        out.append({'text':t,'pdf_page':pages[k-1],'textbook_page':pages[k-1],
                    'marker':str(k),'is_source_note':k==1,'order':k})
    return out

new_notes={}
# 9B-09: old 1-10, new 11 (old 12 reshaped), old 13-22 except old 11 (羹) is removed; old 22 modified
fish=[txt('9B-09-01',i) for i in range(1,11)]
fish.append('〔呼尔而与之〕意思是没有礼貌地吆喝着给他。尔，相当于“然”，表示“……的样子”。')
fish += [txt('9B-09-01',i) for i in [13]+list(range(15,22))]
fish.append('〔本心〕本性。这里指人的羞恶（wù）之心。')
assert len(fish)==20
new_notes['9B-09-01']=noteobjs('9B-09-01',fish,[52]*11+[53]*9)

# 9B-10: 28 notes; old 1/8/15/19 modified, old 17 uses fullwidth bracket style
tang=[txt('9B-10-01',i) for i in range(1,29)]
tang[0]=tang[0].replace('唐雎，战国末期人。不辱使命','唐雎，战国末期人。一作“唐且（jū）”。不辱使命')
tang[7]=tang[7].replace('广，增广、扩充。','广，增广、扩大。')
tang[14]=tang[14].replace('〔抢（qiāng）〕碰，撞。','〔抢（qiāng）〕冲，撞。')
tang[18]='〔要（yāo）离之刺庆忌也，仓鹰击于殿上〕要离刺杀庆忌时，苍鹰扑到宫殿上。庆忌是吴王僚的儿子，在僚被杀后，逃到卫国，吴王阖闾派要离去把他杀了。仓，同“苍”。'
tang[16]=tang[16].replace('［hélú］','[hélú]')
new_notes['9B-10-01']=noteobjs('9B-10-01',tang,[55]*12+[56]*16)

# 9B-11: 60 notes. Apply small confirmed changes and insert the new 获 note after old 20.
song=[txt('9B-11-01',i) for i in range(1,60)]
song[3]=song[3].replace('不放松抄录书','不放松抄书')
song[7]='〔既加冠（guān）〕加冠之后，指已成年。古时男子二十岁举行加冠（束发戴帽）仪式，表示已经成人。后人常用“冠”或“加冠”表示年已二十。'
song.insert(20,'〔获〕能够。')
assert len(song)==60
new_notes['9B-11-01']=noteobjs('9B-11-01',song,[58]*15+[59]*34+[60]*11)

# 9B-12-01
cj1=[txt('9B-12-01',i) for i in range(1,7)]
cj1[0]=cj1[0].replace('（凤凰出版社2004年版）','（中华书局2020年版）')
new_notes['9B-12-01']=noteobjs('9B-12-01',cj1,[61]*6)

# 9B-12-02
cj2=[txt('9B-12-02',i) for i in range(1,14)]
cj2[9]='〔持节云中，何日遣冯唐〕朝廷什么时候派遣冯唐到云中来赦免魏尚呢？云中，古郡名，治所在今内蒙古托克托东北。《史记·张释之冯唐列传》载：汉文帝时，云中郡守魏尚抵御匈奴有功，却因为上报战功时多报了六颗首级而获罪削职。冯唐为之向文帝辩白此事，文帝即派冯唐持节去赦免魏尚，复为云中郡守。这里作者以魏尚自比，希望朝廷能够重用自己。'
new_notes['9B-12-02']=noteobjs('9B-12-02',cj2,[62]*13)

# 9B-12-03: drop old notes 2-3 (梦回/连营); adjust old 4/7/8 and add the new Sui Shu quotation.
cj3=[txt('9B-12-03',i) for i in [1,4,5,6,7,8,9,10]]
cj3[1]='〔八百里分麾（huī）下炙（zhì）〕意思是，把酒食分给部下享用。八百里，指牛，这里泛指酒食。《世说新语·汰侈》载：晋王恺（kǎi）有牛名“八百里驳”王济与之比射，以此牛为赌物，恺输，杀牛作炙。麾下，军旗下面，指部下。炙，烤熟的肉食。'
cj3[4]=cj3[4].replace('助他脱险','且他脱险')
cj3[5]='〔霹雳〕响雷，震雷。这里喻指射箭时弓弦的响声。《隋书·长孙晟传》载长孙晟善射，“闻其弓声，谓为霹雳”。'
new_notes['9B-12-03']=noteobjs('9B-12-03',cj3,[63]*8)

# 9B-12-04
cj4=[txt('9B-12-04',i) for i in range(1,13)]
cj4[0]='选自《秋瑾集》（浙江古籍出版社2018年版）。满江红，词牌名。秋瑾（1875—1907），字璿（xuán）卿，号竞雄，别署鉴湖女侠，山阴（今浙江绍兴）人，中国民主革命烈士。本词作于清光绪二十九年（1903），时作者与丈夫寓居北京。秋瑾目睹民族危机的深重和清政府的腐败，决心寻求救国之道，后于1904年东渡日本留学。'
cj4[3]=cj4[3].replace('至写这首词时，恰为八年。','至写这首词时恰为八年。')
cj4[8]=cj4[8]+'意思是不甘心作女子。'
cj4[9]='〔列〕'
cj4.insert(10,'〔不因人热〕不依靠别人烧饭的余热。比喻自力更生，不依赖别人。《东观汉记·梁鸿传》载：东汉名士梁鸿为人孤傲，邻居做完饭后让他趁着锅还热接着做饭，他说自己是“不因人热者”，于是灭了灶重新生火。一作“因人常热”。')
assert len(cj4)==13
new_notes['9B-12-04']=noteobjs('9B-12-04',cj4,[64]*13)

# 9B-EX1-01
new_notes['9B-EX1-01']=noteobjs('9B-EX1-01',[txt('9B-EX1-01',i) for i in range(1,9)],[75]*8)
# 9B-EX1-02
new_notes['9B-EX1-02']=noteobjs('9B-EX1-02',[txt('9B-EX1-02',i) for i in range(1,4)],[75]*3)
# 9B-EX1-03
ex13=[txt('9B-EX1-03',i) for i in range(1,4)]
ex13[2]='〔斫（zhuó）去桂婆婆，人道是，清光更多〕传说月中有桂树。杜甫《一百五日夜对月》诗：“斫却月中桂，清光应更多。”斫，砍。'
new_notes['9B-EX1-03']=noteobjs('9B-EX1-03',ex13,[76]*3)
# 9B-EX1-04
new_notes['9B-EX1-04']=noteobjs('9B-EX1-04',[txt('9B-EX1-04',i) for i in range(1,5)],[76]*4)
# 9B-EX2-01
ex21=[txt('9B-EX2-01',i) for i in range(1,4)]
ex21[1]='〔梅花南北路〕指经过梅岭。'
new_notes['9B-EX2-01']=noteobjs('9B-EX2-01',ex21,[165]*3)
# 9B-EX2-02
ex22=[txt('9B-EX2-02',i) for i in range(1,6)]
ex22[0]='选自《夏完淳集校笺》（上海古籍出版社2016年版）。云间，松江的古称。夏完淳（1631—1647），字存古，号小隐，松江华亭（今上海松江）人，明末抗清英雄。14岁随父亲夏允彝（yí）和老师陈子龙起兵抗清。失败后只身流离于湘、鄂一带，后返乡。清顺治四年（1647）被捕后就义于南京。'
new_notes['9B-EX2-02']=noteobjs('9B-EX2-02',ex22,[165]*5)
# 9B-EX2-03
ex23=[txt('9B-EX2-03',i) for i in range(1,5)]
new_notes['9B-EX2-03']=noteobjs('9B-EX2-03',ex23,[166]*4)
# 9B-EX2-04
ex24=[txt('9B-EX2-04',i) for i in range(1,6)]
new_notes['9B-EX2-04']=noteobjs('9B-EX2-04',ex24,[166]*5)

# ---------- appreciation ----------
new_appr={}
# 9B-EX1-01 through 04 except 太常引 unchanged
for wid in ['9B-EX1-01','9B-EX1-02','9B-EX1-04','9B-EX2-02','9B-EX2-03','9B-EX2-04']:
    new_appr[wid]=oldw[wid]['appreciation_lines']
# 太常引: 5 verified changes. Apply to the compact text, then reuse the prior line lengths.
def from_fixed_appr(wid, replacements):
    s=oldw[wid]['appreciation_compact']
    for a,b in replacements: s=s.replace(a,b)
    lines=[]; pos=0
    for oldline in oldw[wid]['appreciation_lines']:
        lines.append(s[pos:pos+len(oldline)]); pos+=len(oldline)
    if pos<len(s): lines[-1]+=s[pos:]
    assert ''.join(lines)==s
    return lines
new_appr['9B-EX1-03']=from_fixed_appr('9B-EX1-03',[('铜镜','明镜'),('白发不请自来，','白发不请自来。'),('良辰美景','良展美景'),('婀娜婆娑','婀娜婆婆'),('要是砍掉它，人间','要是砍掉它。人间')])
new_appr['9B-EX2-01']=from_fixed_appr('9B-EX2-01',[('数年坚持抗元斗争，最终无力回天','数年坚持抗元斗争，终于无力回天'),('只剩下元军的脚步','羁押途中')])

# move a leading closing punctuation mark back to the previous line (shortened text shifted it)
for _wid,_lines in list(new_appr.items()):
    for _i in range(1,len(_lines)):
        while _lines[_i] and _lines[_i][0] in '，。；：！？、）》」”':
            _lines[_i-1]+=_lines[_i][0]; _lines[_i]=_lines[_i][1:]

# ---------- assemble works and lessons ----------
lessonmeta={
'9B-09':('第三单元',9,'鱼我所欲也','9 鱼我所欲也','课内古诗文',[52,53],[52,53]),
'9B-10':('第三单元',10,'唐雎不辱使命','10 唐雎不辱使命','课内古诗文',[55,56],[55,56]),
'9B-11':('第三单元',11,'送东阳马生序','11 送东阳马生序','课内古诗文',[58,59,60],[58,59,60]),
'9B-12':('第三单元',12,'词四首','12 词四首','课内古诗文',[61,62,63,64],[61,62,63,64]),
'9B-EX1':('第三单元',None,'课外古诗词诵读','课外古诗词诵读','课外古诗词诵读',[75,76],[75,76]),
'9B-EX2':('第六单元',None,'课外古诗词诵读','课外古诗词诵读','课外古诗词诵读',[165,166],[165,166]),
}

new_lessons=[]
for lid,(unit,lno,ltitle,lesson,section,pg,tb) in lessonmeta.items():
    ol=next(l for l in old['lessons'] if l['id']==lid)
    ws=[]
    for ow in ol['works']:
        w=copy.deepcopy(ow)
        wid=w['id']; w['unit']=unit; w['lesson_no']=lno; w['lesson_title']=ltitle; w['lesson']=lesson; w['section']=section
        s,lines=new_bodies[wid]; w['text_compact']=s; w['text_lines']=lines; w['text']='\n'.join(lines)
        w['notes']=new_notes[wid]
        if wid in new_appr:
            w['appreciation_lines']=new_appr[wid]; w['appreciation']='\n'.join(new_appr[wid]); w['appreciation_compact']=''.join(new_appr[wid])
        w['pdf_pages']=[p for p in sorted(set(n['pdf_page'] for n in w['notes']))]
        # union body pages: derive from expected textbook work page mapping (set below)
        if wid.startswith('9B-12-0'):
            bpmap={'9B-12-01':61,'9B-12-02':62,'9B-12-03':63,'9B-12-04':64}[wid]
            w['pdf_pages']=[bpmap]
        elif wid=='9B-09-01': w['pdf_pages']=[52,53]
        elif wid=='9B-10-01': w['pdf_pages']=[55,56]
        elif wid=='9B-11-01': w['pdf_pages']=[58,59,60]
        elif wid=='9B-EX1-01': w['pdf_pages']=[75]
        elif wid=='9B-EX1-02': w['pdf_pages']=[75]
        elif wid=='9B-EX1-03': w['pdf_pages']=[76]
        elif wid=='9B-EX1-04': w['pdf_pages']=[76]
        elif wid=='9B-EX2-01': w['pdf_pages']=[165]
        elif wid=='9B-EX2-02': w['pdf_pages']=[165]
        elif wid=='9B-EX2-03': w['pdf_pages']=[166]
        elif wid=='9B-EX2-04': w['pdf_pages']=[166]
        w['textbook_pages']=list(w['pdf_pages'])
        w['source_pdf']=PDF_NAME
        w['source_directory']=NEW_SOURCE_DIR
        w['extraction']='公众号图片版；DeepSeek OCR text_recognition识别相关页并对照原图校订；版面行次辅助核对'
        ws.append(w)
    lesson_obj={
       'id':lid,'volume':'九年级下册','volume_code':'九下','unit':unit,'lesson_no':lno,
       'lesson_title':ltitle,'lesson':lesson,'section':section,'pdf_pages':pg,'textbook_pages':tb,
       'shared_notes':[],'work_ids':[w['id'] for w in ws],'works':ws,
    }
    new_lessons.append(lesson_obj)

newvol=copy.deepcopy(old)
newvol['lessons']=new_lessons
newvol['edition']='统编版（2027年春季修订版，公众号分享图片）'
newvol['source_pdf']=PDF_NAME
newvol['source_pdf_sha256']=hashlib.sha256(PDF_PATH.read_bytes()).hexdigest()
newvol['source_pdf_page_count']=166
newvol['extraction_method']='公众号文章图片按顺序封装为PDF；DeepSeek OCR仅识别19个相关页并对照原图校订；不识别整本书'
# extra provenance for this revision
newvol['source_url']=ARTICLE_URL
newvol['source_image_count']=166
newvol['source_pdf_sha256']=hashlib.sha256(PDF_PATH.read_bytes()).hexdigest()
newvol['source_image_directory']='新版九年级下册原图'

newvol['source_anomalies']=[
 {'page':76,'work_id':'9B-EX1-03','location':'赏析','text_as_printed':'良展美景','note':'图片原文作“展”，未按通行写法改为“辰”。'},
 {'page':76,'work_id':'9B-EX1-03','location':'赏析','text_as_printed':'婀娜婆婆','note':'图片原文如此，未改为“婆娑”。'},
 {'page':63,'work_id':'9B-12-03','location':'注释第5条','text_as_printed':'且他脱险','note':'图片原文作“且”，未按通行语义改为“助”。'},
 {'page':63,'work_id':'9B-12-03','location':'注释第2条','text_as_printed':'“八百里驳”王济','note':'图片原文在引号后无标点，未代为增补。'},
 {'page':64,'work_id':'9B-12-04','location':'注释第10条','text_as_printed':'〔列〕','note':'图片该条只有词头，未见释义；未借旧版补写。'},
 {'page':76,'work_id':'9B-EX1-03','location':'注释第3条','text_as_printed':'去桂婆婆','note':'图片注释的词头如此，正文相应处作“桂婆娑”。'},
]
(BASE/'新九年级下册.draft.json').write_text(json.dumps(newvol,ensure_ascii=False,indent=2)+'\n')
print('wrote',BASE/'新九年级下册.draft.json')
print('lessons',len(new_lessons),'works',sum(len(l['works']) for l in new_lessons),'notes',sum(len(w['notes']) for l in new_lessons for w in l['works']))
for l in new_lessons: print(l['id'],l['pdf_pages'],len(l['works']),[len(w['notes']) for w in l['works']])
