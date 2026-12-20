from PIL import Image
import subprocess, os, json
from pathlib import Path
b=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
boxes={
52:[(94,477,863,661),(138,668,859,690)],
53:[(137,86,901,189)],
55:[(134,450,907,525),(134,532,907,633),(135,639,907,689)],
56:[(94,97,861,228),(94,234,854,283)],
58:[(93,478,863,609)],
59:[(135,111,899,158),(135,162,906,343),(180,348,902,370)],
60:[(92,92,860,194),(93,201,863,304)],
61:[(136,545,602,650)],
62:[(94,193,550,328)],
63:[(137,195,595,326)],
64:[(94,196,548,384)],
75:[(137,153,622,198),(135,203,637,295),(135,613,633,705)],
76:[(95,143,595,213),(94,563,593,632)],
165:[(184,168,462,190),(185,197,443,216),(185,224,443,243),(185,250,462,271),(135,307,634,491),(183,586,439,606),(183,615,424,633),(183,642,441,663),(183,670,462,690),(137,726,634,887)],
166:[(95,186,591,263),(92,559,591,663)],
}
env=os.environ|{'TESSDATA_PREFIX':str(b/'tessdata')}
out={}
for pg,bxs in boxes.items():
 im=Image.open(b/'images'/f'{pg:03d}.jpg'); W,H=im.size
 lines=[]
 for bi,box in enumerate(bxs):
  c=im.crop((box[0]*W//1000,box[1]*H//1000,box[2]*W//1000,box[3]*H//1000))
  p=b/'crops'/f'{pg:03d}_body_{bi}.png'; c.save(p)
  r=subprocess.run(['/opt/homebrew/bin/tesseract',str(p),'stdout','-l','chi_sim','--psm','6'],capture_output=True,text=True,env=env)
  ls=[x for x in r.stdout.splitlines() if x.strip()]
  lines.extend(ls)
  print(pg,bi,len(ls)); [print(' ',x) for x in ls]
 out[pg]=lines
(b/'ocr_body_lines_tess_psm6.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
