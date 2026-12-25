#!/usr/bin/env python3
"""python3 build.py  ->  dist/ (needs Node for esbuild, and: pip install pillow)"""
import math, re, shutil, subprocess, hashlib, pathlib
from PIL import Image
root=pathlib.Path(__file__).parent; out=root/'dist'
shutil.rmtree(out,ignore_errors=True)
shutil.copytree(root,out,ignore=shutil.ignore_patterns('dist','css','js','*.md','*.py','.gitignore','.htmlhintrc','.gitkeep','__pycache__'))
(out/'b').mkdir()
# max widths: about 3x the rendered size
for name,w in {'logo-lockup':900,'logo-lockup-reversed':600,'logo-mark':144,'logo-wordmark':600}.items():
    im=Image.open(out/f'assets/logo/{name}.png')
    step=im.width//math.gcd(im.width,im.height); w=-(-w//step)*step  # keep the exact aspect ratio
    if im.width>w: im=im.resize((w,im.height*w//im.width),Image.LANCZOS)
    im.save(out/f'assets/logo/{name}.webp',lossless=True,method=6)
for name in ('light-grain','light-grain-nav'):
    p=out/f'assets/textures/{name}.png'; Image.open(p).save(p.with_suffix('.webp'),lossless=True,method=6,exact=True)
def bundle(files,ext):
    src=(';\n' if ext=='js' else '\n').join((root/f.lstrip('/')).read_text(encoding='utf-8') for f in files)
    if ext=='css': src=re.sub(r'(light-grain(-nav)?)\.png',r'\1.webp',src)
    code=subprocess.run(['npx','--yes','esbuild@0.24.0','--minify',f'--loader={ext}','--charset=utf8'],input=src.encode(),capture_output=True,check=True).stdout
    name=f'b/app.{hashlib.sha256(code).hexdigest()[:8]}.min.{ext}'
    (out/name).write_bytes(code); return name
for page in root.glob('*.html'):
    html=page.read_text(encoding='utf-8')
    for ext,pat in (('css',r'[ \t]*<link rel="stylesheet" href="(/?css/[^"]+)">\n?'),('js',r'[ \t]*<script src="(/?js/[^"]+)" defer></script>\n?')):
        found=list(re.finditer(pat,html))
        if not found: continue
        files=[m[1] for m in found]; url=('/' if files[0].startswith('/') else '')+bundle(files,ext)
        tag=f'<link rel="stylesheet" href="{url}">\n' if ext=='css' else f'<script src="{url}" defer></script>\n'
        for m in reversed(found[1:]): html=html[:m.start()]+html[m.end():]
        html=html[:found[0].start()]+tag+html[found[0].end():]
    html=re.sub(r'(<img[^>]*src="/?assets/logo/logo-(?:lockup|lockup-reversed|mark|wordmark))\.png"',r'\1.webp"',html)
    (out/page.name).write_text(html,encoding='utf-8')
print('built',out)