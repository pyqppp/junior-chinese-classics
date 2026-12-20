from pathlib import Path
import json,re
from markdown_it import MarkdownIt
b=Path('/Users/pengyingqi/古诗文提取工作/复习电子书'); src=b/'source'
md=(src/'统编版初中语文古诗文复习.md').read_text()
body=md.split('\n---\n',1)[1] if md.startswith('---\n') else md
# cut the front matter exactly at its closing delimiter
m=re.match(r'^---\n.*?\n---\n',md,re.S); body=md[m.end():]
mdi=MarkdownIt('commonmark',{'html':True,'linkify':False,'breaks':True,'typographer':False}).enable('table').enable('strikethrough')
htmlbody=mdi.render(body)
css=(src/'review.css').read_text()
doc='''<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops" lang="zh-CN" xml:lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>统编版初中语文古诗文复习</title>
<meta name="author" content="教材原文整理"/>
<meta name="description" content="六册古诗文原文、教材注释与赏析；注释内有可跳转链接。"/>
<style>
'''+css+'''
</style>
</head>
<body>
'''+htmlbody+'''
</body>
</html>
'''
(src/'统编版初中语文古诗文复习.html').write_text(doc,encoding='utf-8')
print('html chars',len(doc))
from lxml import html as LH
tree=LH.fromstring(doc)
aids=tree.xpath('//*[@id]/@id'); hrefs=tree.xpath('//a/@href')
from collections import Counter
print('ids',len(aids),'dupes',[k for k,v in Counter(aids).items() if v>1][:10]); print('hrefs',len(hrefs),'fragment hrefs',sum(x.startswith('#') for x in hrefs));print('missing targets',len(set(x[1:] for x in hrefs if x.startswith('#'))-set(aids)))
print('note refs',len(tree.xpath('//sup[contains(@class,"fnref")]/a')),'note targets',len(tree.xpath('//li[starts-with(@id,"fn-")]')))
