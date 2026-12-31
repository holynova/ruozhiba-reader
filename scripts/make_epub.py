#!/usr/bin/env python3
"""Build an EPUB 3 reader from the local curated cards. Standard library only."""
from pathlib import Path
from html import escape
from urllib.parse import urlparse, urlunparse
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED, ZIP_STORED
import hashlib
import json

root=Path(__file__).resolve().parent.parent
data=(root/'data/entries.json').read_bytes()
entries=json.loads(data)
assert isinstance(entries,list) and entries, 'Empty data'
ids=[str(e['id']) for e in entries]
assert len(ids)==len(set(ids)), 'Duplicate IDs'
assert all(isinstance(e.get('text'),str) and e['text'].strip() for e in entries)
uid='urn:sha256:'+hashlib.sha256(data).hexdigest()
title='荒谬小册：弱智吧文化阅读索引'
intro='收录语录摘自标注来源的整理数据；来源索引为简述及外链。整理数据的开源许可证不代表全部贴吧原作者的单独授权，不保证已经核实每一条原帖。'
def text(v): return escape(str(v))
def xhtml(name,body): return '<?xml version="1.0" encoding="utf-8"?>\n<html xmlns="http://www.w3.org/1999/xhtml" lang="zh-CN" xml:lang="zh-CN"><head><title>'+text(name)+'</title><link rel="stylesheet" href="book.css"/></head><body>'+body+'</body></html>'
def source_links(e):
    lst=[]
    for src in e.get('sources',[]):
        url=str(src.get('url',''))
        if urlparse(url).scheme in ('http','https'):
            lst.append(f'<a href="{text(url)}">{text(src.get("name","来源"))}</a>')
    return ' · '.join(lst)
def source_index():
    # Individual citations appear at every entry. Group repository file links
    # into one concise source index rather than duplicating every row.
    groups={}
    for entry in entries:
        for src in entry.get('sources',[]):
            url=str(src.get('url','')); p=urlparse(url)
            if p.scheme not in ('https','http'): continue
            segments=p.path.strip('/').split('/')
            if p.hostname in ('github.com','www.github.com','raw.githubusercontent.com') and len(segments)>=2:
                owner,repo=segments[:2]
                base=f'https://github.com/{owner}/{repo}'
                name=f'{owner}/{repo}'
            elif p.hostname=='huggingface.co' and len(segments)>=3 and segments[0] in ('datasets','spaces'):
                base='https://huggingface.co/'+'/'.join(segments[:3])
                name='/'.join(segments[1:3])
            else:
                base=urlunparse((p.scheme,p.netloc,p.path,p.params,p.query,''))
                name=str(src.get('name') or p.netloc)
            g=groups.setdefault(base,{'name':name,'url':base,'references':0})
            g['references']+=1
    return sorted(groups.values(),key=lambda x:(-x['references'],x['name']))
def license_notices():
    directory=root/'licenses'
    return [{'name':p.relative_to(root).as_posix(),'text':p.read_text(encoding='utf-8',errors='strict')} for p in sorted(directory.rglob('*')) if p.is_file() and not p.name.startswith('.')]
sources_index=source_index()
notices=license_notices()
provenance=(root/'SOURCES.md').read_text(encoding='utf-8') if (root/'SOURCES.md').is_file() else ''
(root/'data/licenses.json').write_text(json.dumps({'sources':sources_index,'notices':notices,'provenance':provenance},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
chapters=[]
for ix in range(0,len(entries),80):
    subset=entries[ix:ix+80]
    heading=f'第 {ix+1}–{ix+len(subset)} 条'
    body=f'<h1>{heading}</h1>'
    for i,e in enumerate(subset,ix+1):
        typ='来源索引' if e.get('kind')=='reference' else '收录语录'
        lines=text(e['text']).replace('\n','<br/>')
        body+=f'<section><p class="num">{i:04d} · {typ} · {text(e.get("category","阅读"))}</p><p class="quote">{lines}</p><p class="source">{source_links(e)}</p></section>'
    chapters.append((f'part-{ix//80+1}.xhtml',heading,body))

def write(z,name,value,compression=ZIP_DEFLATED):
    if isinstance(value,str): value=value.encode('utf-8')
    info=ZipInfo(name,(2020,1,1,0,0,0));info.compress_type=compression;z.writestr(info,value)
book=root/'books/ruozhiba-reader.epub'
book.parent.mkdir(exist_ok=True)
with ZipFile(book,'w') as z:
    write(z,'mimetype','application/epub+zip',ZIP_STORED)
    write(z,'META-INF/container.xml','<?xml version="1.0" encoding="utf-8"?><container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="EPUB/package.opf" media-type="application/oebps-package+xml"/></rootfiles></container>')
    write(z,'EPUB/book.css','body{font-family:serif;line-height:1.7;margin:5%;}h1{font-size:1.5em;font-weight:bold;margin:1.8em 0 .6em;}section{padding:1em 0;border-bottom:1px solid #aaa;break-inside:avoid;page-break-inside:avoid}.num,.source{font-size:.8em;opacity:.75}.quote{font-size:1.15em;font-weight:500;}a{color:inherit;}li{margin:.5em 0;}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:.8em;line-height:1.5;}')
    sources=''.join(f'<li><a href="{text(src["url"])}">{text(src["name"])}</a> · {src["references"]} 次引用</li>' for src in sources_index)
    write(z,'EPUB/intro.xhtml',xhtml(title,f'<h1>{title}</h1><p>ABSURD READER · {len(entries)} 条</p><p>{intro}</p><h2>来源索引</h2><p>下表按资料项目归并；每张阅读卡仍附其具体出处。</p><ul>{sources}</ul><p><a href="licenses.xhtml">完整许可文本及资料说明</a></p>'))
    license_body='<h1>许可与资料说明</h1><p>'+text(intro)+'</p>'
    if provenance: license_body+='<h2>来源说明 / SOURCES.md</h2><pre>'+text(provenance)+'</pre>'
    for notice in notices:
        license_body+='<h2>'+text(notice['name'])+'</h2><pre>'+text(notice['text'])+'</pre>'
    if not notices: license_body+='<p>尚未提供附加许可文件。</p>'
    write(z,'EPUB/licenses.xhtml',xhtml('许可与资料说明',license_body))
    nav='<h1>目录</h1><nav xmlns:epub="http://www.idpf.org/2007/ops" epub:type="toc"><ol><li><a href="intro.xhtml">编者说明与来源</a></li>'+''.join(f'<li><a href="{name}">{text(heading)}</a></li>' for name,heading,_ in chapters)+'<li><a href="licenses.xhtml">完整许可与资料说明</a></li></ol></nav>'
    write(z,'EPUB/nav.xhtml',xhtml('目录',nav))
    manifest='<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="intro" href="intro.xhtml" media-type="application/xhtml+xml"/><item id="licenses" href="licenses.xhtml" media-type="application/xhtml+xml"/><item id="css" href="book.css" media-type="text/css"/>'
    spine='<itemref idref="intro"/>'
    for i,(name,heading,body) in enumerate(chapters,1):
        write(z,'EPUB/'+name,xhtml(heading,body))
        manifest+=f'<item id="c{i}" href="{name}" media-type="application/xhtml+xml"/>'
        spine+=f'<itemref idref="c{i}"/>'
    spine+='<itemref idref="licenses"/>'
    opf=f'<?xml version="1.0" encoding="utf-8"?><package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="book-id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="book-id">{uid}</dc:identifier><dc:title>{title}</dc:title><dc:language>zh-CN</dc:language><meta property="dcterms:modified">2026-12-31T00:00:00Z</meta><dc:description>{intro}</dc:description></metadata><manifest>{manifest}</manifest><spine>{spine}</spine></package>'
    write(z,'EPUB/package.opf',opf)
print(f'{book}: {len(entries)} entries, {book.stat().st_size:,} bytes')
