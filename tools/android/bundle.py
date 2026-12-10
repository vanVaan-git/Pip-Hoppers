#!/usr/bin/env python3
"""src/ -> build/android-assets/index.html (JS + inlined SVG) for the APK."""
import os, json, base64, shutil, glob
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC, OUT = os.path.join(ROOT, 'src'), os.path.join(ROOT, 'build', 'android-assets')
def bundle():
    if os.path.isdir(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'gfx'))
    data = {}
    for f in sorted(glob.glob(os.path.join(SRC, 'gfx', '*.svg'))):
        data[os.path.basename(f)[:-4]] = 'data:image/svg+xml;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
        shutil.copy(f, os.path.join(OUT, 'gfx'))
    js = ['const GFX_DATA = ' + json.dumps(data) + ';']
    for f in sorted(glob.glob(os.path.join(SRC, 'js', '*.js'))):
        js.append('// ---- ' + os.path.basename(f) + '\n' + open(f, encoding='utf-8').read())
    body = '(function(){\n"use strict";\n' + '\n'.join(js) + '\n})();'
    html = open(os.path.join(SRC, 'index.template.html'), encoding='utf-8').read().replace('/*@@BUNDLE@@*/', body)
    open(os.path.join(OUT, 'index.html'), 'w', encoding='utf-8').write(html)
if __name__ == '__main__': bundle()
