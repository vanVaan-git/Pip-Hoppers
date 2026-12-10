// ===================================================================== core
// Error overlay first, so that a broken build shows a message instead of a blank screen.
(function(){
  const box = () => document.getElementById('err');
  function report(msg){ const b = box(); if(!b) return; b.style.display = 'block'; b.textContent += msg + '\n'; }
  window.addEventListener('error', e => report('Fehler: ' + e.message + ' (Zeile ' + e.lineno + ')'));
  window.addEventListener('unhandledrejection', e => report('Fehler: ' + (e.reason && e.reason.message || e.reason)));
})();

const $ = id => document.getElementById(id);
const cv = $('c'), ctx = cv.getContext('2d');
const W = 400;                       // logical width; height follows the screen
let H = 700, scale = 1, dpr = 1;
let VW = 400, OX = 0;               // visible width and play-field offset (wide screens)
const MIN_H = 620;
function rnd(a, b){ return a + Math.random() * (b - a); }
function clamp(v, a, b){ return Math.max(a, Math.min(b, v)); }

// sprites: GFX_DATA (inlined by the build) -> Image -> pre-rasterized canvas
const SPR = {}, IMG = {};
function gfxUrl(n){ return (typeof GFX_DATA !== 'undefined' && GFX_DATA[n]) || ('gfx/' + n + '.svg'); }
function resize(){
  dpr = Math.min(window.devicePixelRatio || 1, 3);
  const cw = window.innerWidth, ch = window.innerHeight;
  scale = Math.min(cw / W, ch / MIN_H);           // phones: full width; tablets/foldables: keep enough height
  H = ch / scale; VW = cw / scale; OX = (VW - W) / 2;
  cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr);
  ctx.setTransform(dpr*scale, 0, 0, dpr*scale, dpr*scale*OX, 0);
  rasterize();
}
function rasterize(){
  const k = dpr * scale;
  for(const n in GFX){
    const im = IMG[n]; if(!im) continue;
    const [w, h] = GFX[n];
    try {
      const c = document.createElement('canvas');
      c.width = Math.max(1, Math.ceil(w*k)); c.height = Math.max(1, Math.ceil(h*k));
      c.getContext('2d').drawImage(im, 0, 0, c.width, c.height);
      SPR[n] = c;
    } catch(e){ /* keep going without this sprite */ }
  }
}
function spr(n, x, y, w, h){ const s = SPR[n]; if(s) ctx.drawImage(s, x, y, w || GFX[n][0], h || GFX[n][1]); }
function loadImages(){
  const all = Promise.all(Object.keys(GFX).map(n => new Promise(res => {
    const im = new Image();
    im.onload = () => { IMG[n] = im; res(); };
    im.onerror = () => res();
    im.src = gfxUrl(n);
  })));
  return Promise.race([all, new Promise(res => setTimeout(res, 4000))]);   // never hang on "Lädt …"
}
