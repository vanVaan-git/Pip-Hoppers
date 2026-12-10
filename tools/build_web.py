#!/usr/bin/env python3
"""Builds the web version (GitHub Pages) from src/:
   index.html with all JS modules and SVG graphics inlined, plus PWA files (manifest, service worker, icons).
   Usage: python3 tools/build_web.py      (run from the repository root)"""
import os, json, base64, glob, shutil
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'src')
VERSION = '1.0.5'

PWA_HEAD = '''<link rel="manifest" href="manifest.webmanifest">
<meta name="theme-color" content="#5fb4ff">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Pip Hopper">
<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">
<link rel="icon" type="image/png" href="icons/icon-192.png">
'''
SW_REGISTER = '''<script>
if('serviceWorker' in navigator && location.protocol === 'https:'){
  window.addEventListener('load', () => navigator.serviceWorker.register('sw.js').catch(() => {}));
}
</script>
'''

def build():
    data = {}
    for f in sorted(glob.glob(os.path.join(SRC, 'gfx', '*.svg'))):
        data[os.path.basename(f)[:-4]] = 'data:image/svg+xml;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    js = ['const GFX_DATA = ' + json.dumps(data) + ';']
    for f in sorted(glob.glob(os.path.join(SRC, 'js', '*.js'))):
        js.append('// ---- ' + os.path.basename(f) + '\n' + open(f, encoding='utf-8').read())
    body = '(function(){\n"use strict";\n' + '\n'.join(js) + '\n})();'
    html = open(os.path.join(SRC, 'index.template.html'), encoding='utf-8').read().replace('/*@@BUNDLE@@*/', body)
    html = html.replace('<title>', PWA_HEAD + '<title>', 1).replace('</body>', SW_REGISTER + '</body>', 1)
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html)
    # graphics as individual files too (for reference / editing)
    os.makedirs(os.path.join(ROOT, 'gfx'), exist_ok=True)
    for f in glob.glob(os.path.join(SRC, 'gfx', '*.svg')): shutil.copy(f, os.path.join(ROOT, 'gfx'))
    manifest = {
        'name': 'Pip Hopper', 'short_name': 'Pip Hopper', 'lang': 'de',
        'description': 'Sprungspiel: Pip hüpft von Plattform zu Plattform, sammelt Münzen und schaltet Charaktere frei.',
        'start_url': './', 'scope': './', 'display': 'fullscreen', 'orientation': 'portrait',
        'background_color': '#5fb4ff', 'theme_color': '#5fb4ff',
        'icons': [{'src': 'icons/icon-192.png', 'sizes': '192x192', 'type': 'image/png'},
                  {'src': 'icons/icon-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'any'},
                  {'src': 'icons/icon-maskable-512.png', 'sizes': '512x512', 'type': 'image/png', 'purpose': 'maskable'}]}
    open(os.path.join(ROOT, 'manifest.webmanifest'), 'w', encoding='utf-8').write(json.dumps(manifest, ensure_ascii=False, indent=2))
    sw = '''// Offline cache for Pip Hopper. Bump VERSION on every release so players get the update.
const VERSION = 'pip-hopper-%s';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'icons/icon-192.png', 'icons/icon-512.png', 'icons/apple-touch-icon.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(VERSION).then(c => c.addAll(FILES))); self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k)))));
  self.clients.claim();
});
// network first (fresh version when online), cache as offline fallback
self.addEventListener('fetch', e => {
  if(e.request.method !== 'GET') return;
  e.respondWith(fetch(e.request).then(r => { const copy = r.clone(); caches.open(VERSION).then(c => c.put(e.request, copy)); return r; })
    .catch(() => caches.match(e.request).then(r => r || caches.match('index.html'))));
});
''' % VERSION
    open(os.path.join(ROOT, 'sw.js'), 'w', encoding='utf-8').write(sw)
    print('index.html', os.path.getsize(os.path.join(ROOT, 'index.html')), 'bytes')

if __name__ == '__main__': build()
