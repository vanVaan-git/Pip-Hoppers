// ===================================================================== audio (all sounds synthesized, no files)
const AU = { ctx:null };
let appHidden = false;
function audioInit(){
  if(!AU.ctx){
    try {
      const C = window.AudioContext || window.webkitAudioContext;
      const a = AU.ctx = new C();
      AU.master = a.createGain(); AU.master.connect(a.destination);
      AU.mus = a.createGain(); AU.mus.connect(AU.master);
      AU.sfx = a.createGain(); AU.sfx.connect(AU.master);
      const len = a.sampleRate * 0.5, buf = a.createBuffer(1, len, a.sampleRate), d = buf.getChannelData(0);
      for(let i=0;i<len;i++) d[i] = Math.random()*2 - 1;
      AU.noise = buf;
      applyVolume(); startMusic();
    } catch(e){ AU.ctx = null; return; }
  }
  if(AU.ctx.state === 'suspended' && !appHidden) AU.ctx.resume();
}
function applyVolume(){
  if(!AU.ctx) return;
  const t = AU.ctx.currentTime;
  const duck = (state === 'pause' || state === 'settings') ? 0.55 : 1;
  AU.mus.gain.setTargetAtTime(S.musOn ? (S.musVol/100) * 0.35 * duck : 0, t, 0.05);
  AU.sfx.gain.setTargetAtTime(S.sfxOn ? (S.sfxVol/100) * 0.9 : 0, t, 0.02);
}
function tone(dest, type, f1, f2, t, dur, vol, att){
  const a = AU.ctx, o = a.createOscillator(), g = a.createGain();
  o.type = type; o.frequency.setValueAtTime(f1, t);
  if(f2 !== f1) o.frequency.exponentialRampToValueAtTime(f2, t + dur);
  g.gain.setValueAtTime(0.0001, t);
  g.gain.exponentialRampToValueAtTime(vol, t + (att || 0.005));
  g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g); g.connect(dest); o.start(t); o.stop(t + dur + 0.02);
}
function noise(dest, t, dur, vol, ftype, freq){
  const a = AU.ctx, s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain();
  s.buffer = AU.noise; f.type = ftype; f.frequency.value = freq;
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  s.connect(f); f.connect(g); g.connect(dest); s.start(t); s.stop(t + dur + 0.02);
}
const now = () => AU.ctx.currentTime;
const SFX = {
  jump:   () => tone(AU.sfx,'sine',380,760,now(),0.13,0.25),
  boing:  () => { tone(AU.sfx,'sine',300,900,now(),0.18,0.25); tone(AU.sfx,'triangle',600,400,now()+0.08,0.15,0.12); },
  spring: () => tone(AU.sfx,'triangle',300,1400,now(),0.28,0.3),
  crack:  () => noise(AU.sfx,now(),0.18,0.35,'lowpass',900),
  shoot:  () => tone(AU.sfx,'square',900,1500,now(),0.07,0.08),
  acorn:  () => { tone(AU.sfx,'triangle',700,350,now(),0.08,0.2); noise(AU.sfx,now(),0.04,0.15,'bandpass',2500); },
  laser:  () => { const t = now(); for(let i=0;i<3;i++) tone(AU.sfx,'sawtooth',1800,500,t+i*0.04,0.08,0.06); },
  spore:  () => tone(AU.sfx,'sine',260,520,now(),0.14,0.25),
  pearl:  () => tone(AU.sfx,'sine',1400,1900,now(),0.05,0.12),
  hit:    () => tone(AU.sfx,'square',300,200,now(),0.08,0.12),
  kill:   () => { tone(AU.sfx,'square',600,120,now(),0.22,0.14); noise(AU.sfx,now(),0.2,0.2,'bandpass',1200); },
  stomp:  () => tone(AU.sfx,'triangle',520,140,now(),0.2,0.3),
  rocket: () => noise(AU.sfx,now(),1.2,0.25,'bandpass',500),
  shield: () => { tone(AU.sfx,'sine',660,660,now(),0.12,0.2); tone(AU.sfx,'sine',990,990,now()+0.1,0.2,0.2); },
  coin:   () => { const t = now(); tone(AU.sfx,'square',988,988,t,0.08,0.12); tone(AU.sfx,'square',1319,1319,t+0.08,0.3,0.12); },
  unlock: () => { const t = now(); [523,659,784,1047].forEach((f,i) => tone(AU.sfx,'triangle',f,f,t+i*0.09,0.25,0.22)); },
  fanfare:() => { const t = now(); [392,523,659,784,659,784].forEach((f,i) => tone(AU.sfx,'square',f,f,t+i*0.11,0.2,0.1)); },
  pop:    () => tone(AU.sfx,'sine',900,300,now(),0.15,0.25),
  zap:    () => noise(AU.sfx,now(),0.25,0.2,'highpass',2500),
  lose:   () => { const t = now(); [523,392,311,233].forEach((f,i) => tone(AU.sfx,'triangle',f,f*0.97,t+i*0.16,0.3,0.25)); },
  click:  () => tone(AU.sfx,'sine',700,900,now(),0.06,0.15),
  deny:   () => tone(AU.sfx,'square',220,180,now(),0.15,0.1)
};
// ---- haptics (navigator.vibrate; needs the VIBRATE permission in the manifest)
const HAPTIC = { tap:8, hit:15, coin:20, stomp:25, kill:30, unlock:[20,50,20,50,60], die:[40,50,90] };
function haptic(kind){
  if(!S.vib || !navigator.vibrate) return;
  try { navigator.vibrate(HAPTIC[kind] || 10); } catch(e){}
}
function sfx(n){ if(AU.ctx && S.sfxOn && S.sfxVol > 0 && AU.ctx.state === 'running') try { SFX[n](); } catch(e){} }

// ---- music: original 8-bar chiptune loop on a 16th-note sequencer
const mid = m => 440 * Math.pow(2, (m - 69) / 12);
const CHORDS = [[48,[60,64,67]],[45,[57,60,64]],[41,[57,60,65]],[43,[55,59,62]],
                [48,[60,64,67]],[40,[55,59,64]],[41,[57,60,65]],[43,[55,59,62]]];
const MELODY = [
  76,79,84,79,76,79,81,79,  76,81,84,81,76,72,74,76,  77,81,84,81,79,77,76,77,  79,83,86,83,79,0,74,0,
  84,0,79,0,76,79,84,86,    83,0,79,0,76,79,83,84,    81,0,77,81,84,81,77,76,   74,77,79,83,86,0,0,0
];
const TEMPO = 132, STEP = 60 / TEMPO / 4;
let musStep = 0, musNext = 0, musTimer = null;
function startMusic(){ if(musTimer) return; musNext = AU.ctx.currentTime + 0.1; musTimer = setInterval(schedule, 30); }
function schedule(){
  const a = AU.ctx;
  if(!a || a.state !== 'running'){ if(a) musNext = a.currentTime + 0.1; return; }
  if(musNext < a.currentTime - 0.2) musNext = a.currentTime + 0.05;
  while(musNext < a.currentTime + 0.15){ playStep(musStep, musNext); musStep = (musStep + 1) % 128; musNext += STEP; }
}
function playStep(st, t){
  if(!S.musOn || S.musVol === 0) return;
  const bar = st >> 4, s = st & 15, [root, ch] = CHORDS[bar], M = AU.mus;
  if(s % 4 === 0){ const n = root + (s === 8 ? 12 : 0); tone(M, 'triangle', mid(n), mid(n), t, STEP*3.2, 0.5, 0.01); }
  if(s % 4 === 2) ch.forEach(n => tone(M, 'square', mid(n), mid(n), t, STEP*1.2, 0.035, 0.004));
  if(s % 2 === 0){ const n = MELODY[bar*8 + (s>>1)]; if(n) tone(M, 'square', mid(n), mid(n), t, STEP*1.8, 0.07, 0.006); }
  if(s === 0 || s === 8 || s === 10) tone(M, 'sine', 150, 45, t, 0.14, 0.7);
  if(s === 4 || s === 12) noise(M, t, 0.12, 0.25, 'bandpass', 1800);
  if(s % 2 === 1) noise(M, t, 0.03, 0.08, 'highpass', 7000);
}
