"""Render README.md into GitHub-like light and dark local review pages."""
from pathlib import Path
import re
from markdown_it import MarkdownIt
ROOT=Path(__file__).resolve().parents[1]
PREVIEW=ROOT/'preview'
source=(ROOT/'README.md').read_text()
fragment=MarkdownIt('commonmark',{'html':True,'breaks':True}).render(source)
fragment=re.sub(r'(?<=src=")assets/', '../assets/', fragment)
fragment=re.sub(r'(?<=srcset=")assets/', '../assets/', fragment)
# The same README-derived fragment is used in both themes.
STYLE='''
*{box-sizing:border-box}body{margin:0;background:var(--canvas);color:var(--text);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.top{height:68px;background:var(--top);border-bottom:1px solid var(--border);color:#fff;display:flex;align-items:center;padding:0 24px;font-weight:600}
.layout{max-width:1280px;margin:24px auto;padding:0 24px;display:grid;grid-template-columns:296px minmax(0,1fr);gap:24px}
.sidebar{padding:10px 0;color:var(--muted)}.sidebar .avatar{width:86px;height:86px;border-radius:50%;background:var(--surface);border:1px solid var(--border);margin-bottom:12px}.sidebar strong{display:block;color:var(--text);font-size:20px}.sidebar span{display:block;font-size:17px}
.readme{border:1px solid var(--border);border-radius:6px;padding:24px;min-width:0;background:var(--surface)}.filename{font:12px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace;margin-bottom:18px;color:var(--muted)}
.markdown-body p{margin-top:0;margin-bottom:16px}.markdown-body img{max-width:100%;height:auto;border-style:none}.markdown-body a{color:var(--link)}.markdown-body details{margin-top:16px}.markdown-body summary{cursor:pointer}.markdown-body code{font:12px ui-monospace,SFMono-Regular,Consolas,monospace;background:var(--code);padding:.2em .4em;border-radius:6px}
.markdown-body strong{font-weight:600}.markdown-body blockquote{padding:0 1em;margin:0 0 16px;color:var(--muted);border-left:.25em solid var(--border)}
@media(max-width:760px){.top{height:54px;padding:0 16px}.layout{display:block;margin:16px auto;padding:0 16px}.sidebar{padding:0 0 18px}.sidebar .avatar{display:none}.readme{padding:24px;margin-top:16px}}
'''
for theme,colors in {
 'light':{'canvas':'#ffffff','surface':'#ffffff','top':'#010409','text':'#1f2328','muted':'#59636e','border':'#d1d9e0','link':'#0969da','code':'#eff1f3'},
 'dark':{'canvas':'#0d1117','surface':'#0d1117','top':'#010409','text':'#f0f6fc','muted':'#9198a1','border':'#3d444d','link':'#4493f8','code':'#262c36'},
}.items():
 css=':root{'+''.join(f'--{k}:{v};' for k,v in colors.items())+'}'+STYLE
 page=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>GitHub-like README preview — {theme}</title><style>{css}</style></head><body><div class="top">GitHub-like local preview · {theme} theme</div><main class="layout"><aside class="sidebar"><div class="avatar"></div><strong>Siddharth B</strong><span>Siddharth-Balakrishnan</span></aside><section class="readme"><div class="filename">Siddharth-Balakrishnan / README.md</div><article class="markdown-body">{fragment}</article></section></main></body></html>'''
 (PREVIEW/('index.html' if theme=='light' else 'dark.html')).write_text(page)
print('Built light and dark previews from README.md')
