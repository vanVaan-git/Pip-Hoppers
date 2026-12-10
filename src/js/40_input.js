// ===================================================================== input
// Tilt: the app pushes accelerometer x (m/s²) via window.onTilt(ax).
// Browser fallbacks: deviceorientation, devicemotion; keyboard for desktop tests.
let nativeTilt = null;
window.onTilt = ax => { nativeTilt = +ax || 0; };
let orientTilt = null, motionTilt = null;
window.addEventListener('deviceorientation', e => { if(e.gamma != null) orientTilt = clamp(e.gamma / 25, -1, 1); });
window.addEventListener('devicemotion', e => {
  const g = e.accelerationIncludingGravity;
  if(g && g.x != null) motionTilt = clamp(-g.x / 4.2, -1, 1);
});
let keyL = false, keyR = false;
function sensorStatus(){
  if(nativeTilt !== null) return 'Bewegungssensor: aktiv';
  if(orientTilt !== null || motionTilt !== null) return 'Bewegungssensor: aktiv (WebView)';
  return 'Bewegungssensor: noch keine Daten – Handy kurz bewegen';
}
// ---- control mode: tilt when a sensor delivers data, otherwise touch steering + fire button
// (in a browser frame, e.g. a shared web link on iPhone, motion sensors are usually blocked)
let touchSteer = new Map();
function hasSensorData(){ return nativeTilt !== null || orientTilt !== null || motionTilt !== null; }
function controlMode(){ return S.ctrl === 'auto' ? (hasSensorData() ? 'tilt' : 'touch') : S.ctrl; }
let sensorAsked = false;
function askSensorPermission(){            // iOS 13+: must be requested from a user gesture
  if(sensorAsked) return; sensorAsked = true;
  try {
    for(const E of [window.DeviceOrientationEvent, window.DeviceMotionEvent])
      if(E && typeof E.requestPermission === 'function') E.requestPermission().catch(() => {});
  } catch(e){}
}
function readTilt(){
  let t = 0;
  if(controlMode() === 'touch'){
    let d = 0; touchSteer.forEach(x => { d += x < W/2 ? -1 : 1; });
    t = clamp(d, -1, 1);
  } else {
    if(nativeTilt !== null) t = -nativeTilt / 4.2;      // right side down -> negative x
    else if(orientTilt !== null) t = orientTilt;
    else if(motionTilt !== null) t = motionTilt;
    t *= S.sens / 100;
    if(S.inv) t = -t;
  }
  if(keyL) t = -1; if(keyR) t = 1;
  if(Math.abs(t) < 0.05) t = 0;
  return clamp(t, -1, 1);
}
// auto-aim for the fire button: nearest shootable enemy above the player, else straight up
function autoAim(){
  const g = Game, P = g.P; let best = null, bd = 1e9;
  for(const m of g.mobs){
    if(m.dead || !ENEMIES[m.kind].shootable) continue;
    const dy = P.y - m.y; if(dy < 20 || dy > H * 0.9) continue;
    const d = Math.hypot(m.x - P.x, dy); if(d < bd){ bd = d; best = m; }
  }
  return best ? { x: best.x, y: g.mobY(best) - g.camY } : { x: P.x, y: P.y - g.camY - 300 };
}
// tap-to-shoot: above the bird -> exactly toward the tap; at/below the bird -> angle from the
// horizontal tap position relative to screen centre (centre = straight up), independent of bird position
function tapShoot(px, py){
  const P = Game.P; if(!P) return;
  const sy = P.y - Game.camY - 18;
  if(py < sy - 10){ Game.shoot(px, py); return; }
  const a = clamp((px - W/2) / (W/2), -1, 1) * 1.2;
  Game.shoot(P.x + Math.sin(a) * 100, sy - Math.cos(a) * 100);
}
function canvasPoint(cx, cy){ return { x: cx / scale - OX, y: cy / scale }; }
cv.addEventListener('touchstart', e => {
  e.preventDefault(); audioInit();
  askSensorPermission();
  if(state !== 'play') return;
  for(const t of e.changedTouches){
    const p = canvasPoint(t.clientX, t.clientY);
    if(controlMode() === 'touch') touchSteer.set(t.identifier, p.x); else tapShoot(p.x, p.y);
  }
}, {passive:false});
cv.addEventListener('touchmove', e => { e.preventDefault();
  for(const t of e.changedTouches) if(touchSteer.has(t.identifier)) touchSteer.set(t.identifier, canvasPoint(t.clientX, t.clientY).x);
}, {passive:false});
const endSteer = e => { e.preventDefault(); audioInit(); askSensorPermission(); for(const t of e.changedTouches) touchSteer.delete(t.identifier); };
cv.addEventListener('touchend', endSteer, {passive:false});
cv.addEventListener('touchcancel', endSteer, {passive:false});
const sb = $('shootBtn');
const fire = e => { e.preventDefault(); e.stopPropagation(); audioInit(); if(state === 'play'){ const a = autoAim(); Game.shoot(a.x, a.y); }
  sb.classList.add('down'); setTimeout(() => sb.classList.remove('down'), 90); };
sb.addEventListener('touchstart', fire, {passive:false});
sb.addEventListener('mousedown', fire);
cv.addEventListener('mousedown', e => { audioInit(); if(state === 'play'){ const p = canvasPoint(e.clientX, e.clientY); tapShoot(p.x, p.y); } });
window.addEventListener('keydown', e => {
  if(e.key === 'ArrowLeft' || e.key === 'a') keyL = true;
  if(e.key === 'ArrowRight' || e.key === 'd') keyR = true;
  if(e.key === ' ' && state === 'play'){ audioInit(); Game.shoot(Game.P.x, Game.P.y - Game.camY - 200); }
  if(e.key === 'Escape' || e.key === 'p') onBack();
});
window.addEventListener('keyup', e => {
  if(e.key === 'ArrowLeft' || e.key === 'a') keyL = false;
  if(e.key === 'ArrowRight' || e.key === 'd') keyR = false;
});
