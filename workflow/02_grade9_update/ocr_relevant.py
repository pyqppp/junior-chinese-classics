from pathlib import Path
from PIL import Image
import subprocess, requests, json, time, sys
BASE=Path('/Users/pengyingqi/古诗文提取工作/新版九下')
pages=[4,5]+list(range(52,65))+[75,76,165,166]
imgs=[Image.open(BASE/'images'/f'{p:03d}.jpg').convert('RGB') for p in pages]
# assemble only selected relevant pages for OCR
inp=BASE/'ocr_input_relevant.pdf'
imgs[0].save(inp,'PDF',save_all=True,append_images=imgs[1:],resolution=150.0,quality=95)
(BASE/'ocr_pages.json').write_text(json.dumps(pages))
key=subprocess.check_output(['security','find-generic-password','-s','dsh-deepseek-tools','-w'],text=True).strip()
for attempt in range(4):
    with inp.open('rb') as fh:
        r=requests.post('https://api.deepseek.com/v1/tools/ocr',headers={'Authorization':'Bearer '+key},data={'purpose':'text_recognition'},files={'file':(inp.name,fh,'application/pdf')},timeout=600)
    print('http',r.status_code,'bytes',len(r.content),flush=True)
    if r.status_code==200:
        j=r.json()
        if 'error' in j:
            print('api error',j['error'],flush=True)
        else:
            out=BASE/'ocr_relevant.json'; out.write_text(json.dumps({'pages':pages,'response':j},ensure_ascii=False,indent=2))
            print('saved',out,'page_count',j.get('page_count'),'finish',sorted(set(x.get('finish_reason') for x in j['pages'])))
            break
    elif r.status_code in (429,500,503,504):
        time.sleep(3*(attempt+1)); continue
    else:
        print(r.text[:1000]); raise SystemExit(1)
else: raise SystemExit('failed')
