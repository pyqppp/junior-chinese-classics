from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
b=Path('/Users/pengyingqi/古诗文提取工作/复习电子书')
W,H=1600,2400
im=Image.new('RGB',(W,H),'#f3eedf'); d=ImageDraw.Draw(im)
# deep green bands
DARK='#173a32'; GOLD='#c6a15b'; CREAM='#f3eedf'
d.rectangle([0,0,W,300],fill=DARK)
d.rectangle([0,H-300,W,H],fill=DARK)
# thin rules
for y in (300,332,H-332,H-300):
 d.rectangle([120,y-2,W-120,y+2],fill=GOLD)
# circle / seal motif
d.ellipse([1070,430,1470,830],fill='#e4dcc7',outline=GOLD,width=5)
d.ellipse([1110,470,1430,790],outline=GOLD,width=2)
# large character motif
f_char=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',260,index=0)
bb=d.textbbox((0,0),'诗',font=f_char)
d.text((1150, 470),'诗',font=f_char,fill='#998b6e')
# header small
f_small=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',42,index=2)
f_kicker=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',34,index=2)
d.text((130,120),'统编版初中语文',font=f_small,fill=CREAM)
d.text((W-130,122),'复习用书',font=f_kicker,fill=GOLD,anchor='ra')
# main title
f_title=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',220,index=0)
d.text((130,700),'古诗文',font=f_title,fill=DARK)
d.text((130,1030),'复习',font=f_title,fill=DARK)
# decorative gold line beside title
d.rectangle([130,951,960,958],fill=GOLD)
# subtitle
f_sub=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',56,index=2)
d.text((136,1340),'全六册 · 原文 · 注释 · 赏析',font=f_sub,fill=DARK)
# metadata block
f_meta=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',42,index=2)
d.text((136,1500),'七年级上册 — 九年级下册',font=f_meta,fill='#4c5e56')
d.text((136,1575),'点击注码可跳转到对应注释，注释可返回正文',font=f_meta,fill='#4c5e56')
# footer
f_foot=ImageFont.truetype('/System/Library/Fonts/Hiragino Sans GB.ttc',38,index=2)
d.text((130,H-190),'教材原文整理',font=f_foot,fill=CREAM)
d.text((W-130,H-190),'2026-12-20',font=f_foot,fill=GOLD,anchor='ra')
# bottom rule inside footer
d.rectangle([130,H-240,W-130,H-237],fill=GOLD)
im.save(b/'source'/'封面.jpg','JPEG',quality=95,subsampling=0,optimize=True)
print(b/'source'/'封面.jpg')
