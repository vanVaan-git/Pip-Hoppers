// ===================================================================== screens / UI
let state = 'menu', settingsFrom = 'menu';
const SCREENS = ['menu','chars','pause','over','testend','settings'];
function show(st){
  state = st;
  SCREENS.forEach(s => $(s).classList.toggle('on', s === st));
  const inRun = st === 'play' || st === 'pause';
  $('hud').classList.toggle('on', inRun);
  $('testBadge').classList.toggle('on', inRun && Game.mode === 'test');
  UI.controls();
  UI.coins();
  if(st === 'pause') UI.quick();
  if(st !== 'menu') $('exitAsk').classList.remove('on');
  $('menuBest').textContent = Save.d.best > 0 ? 'Rekord: ' + Save.d.best : '';
  applyVolume();
}
function startRun(mode, charId){ Game.start(mode, charId); show('play'); }

const UI = {
  toastT: null,
  controls(){
    const touch = controlMode() === 'touch';
    $('shootBtn').classList.toggle('on', state === 'play' && touch);
    $('menuHint').textContent = touch ? 'Links/rechts gedrückt halten zum Lenken · Feuerknopf zum Schießen'
                                      : 'Handy neigen zum Lenken · Tippen zum Schießen';
  },
  popScore(){ const e = $('score'); e.classList.remove('pop'); void e.offsetWidth; e.classList.add('pop'); },
  flash(){ const f = $('flash'); f.style.transition = 'none'; f.style.opacity = '.45'; void f.offsetWidth; f.style.transition = ''; f.style.opacity = '0'; },
  // generic confirmation dialog (used before spending coins)
  confirm(title, text, yesLabel, onYes){
    $('cfTitle').textContent = title; $('cfText').textContent = text; $('cfYes').textContent = yesLabel;
    $('cfYes').onclick = () => { this.closeConfirm(); onYes(); };
    $('cfNo').onclick = () => { sfx('click'); this.closeConfirm(); };
    $('confirm').classList.add('on');
  },
  closeConfirm(){ $('confirm').classList.remove('on'); },
  isConfirmOpen(){ return $('confirm').classList.contains('on'); },
  askUnlock(id){
    const c = charById(id);
    if(!Save.canUnlock(id)){ sfx('deny'); this.toast('Du brauchst ' + c.price + ' Münzen (du hast ' + Save.coins + ').'); return; }
    this.confirm('Freischalten?', c.name + ' für ' + c.price + ' Münzen freischalten? Danach hast du noch ' + (Save.coins - c.price) + ' Münzen.',
                 'Freischalten', () => this.unlock(id));
  },
  quick(){
    for(const [id, key] of [['qMus','musOn'],['qSfx','sfxOn']]){
      const b = $(id); b.classList.toggle('on', S[key]);
      b.querySelector('span').textContent = (key === 'musOn' ? 'Musik ' : 'Effekte ') + (S[key] ? 'an' : 'aus');
      b.onclick = () => { S[key] = !S[key]; Save.write(); applyVolume(); audioInit(); sfx('click'); haptic('tap'); this.quick(); };
    }
  },
  toast(msg){ const t = $('toast'); t.textContent = msg; t.classList.add('on'); clearTimeout(this.toastT); this.toastT = setTimeout(() => t.classList.remove('on'), 1800); },
  coins(bump){
    for(const id of ['hudCoins','menuCoins','charsCoins','teCoins']){
      const el = $(id); el.querySelector('span').textContent = Save.coins;
      if(bump){ el.classList.remove('bump'); void el.offsetWidth; el.classList.add('bump'); }
    }
  },
  hud(bump){
    const g = Game;
    $('score').textContent = g.score;
    $('height').textContent = g.maxH + ' m';
    $('hudBest').textContent = g.mode === 'test' ? '' : 'Rekord ' + Math.max(Save.d.best, g.score);
    if(g.mode === 'test'){
      $('testName').textContent = 'TESTLAUF · ' + g.char.name;
      $('testTxt').textContent = g.maxH + ' / ' + TEST_LIMIT_M + ' m';
      $('testBar').firstElementChild.style.width = Math.min(100, g.maxH / TEST_LIMIT_M * 100) + '%';
    }
    this.coins(bump);
  },
  showOver(isNew){
    const g = Game;
    $('overScore').textContent = g.score;
    $('overHeight').textContent = 'Höhe: ' + g.maxH + ' m';
    $('overBest').textContent = 'Rekord: ' + Save.d.best;
    $('overNew').style.display = isNew && g.score > 0 ? 'block' : 'none';
    $('overCoins').querySelector('span').textContent = '+' + g.runCoins + ' (gesamt ' + Save.coins + ')';
    show('over');
  },
  showTestEnd(reached){
    const g = Game, c = g.char;
    $('teTitle').textContent = reached ? 'Testlimit von ' + TEST_LIMIT_M + ' m erreicht!' : 'Testlauf beendet';
    $('teImg').src = gfxUrl(c.sprite);
    $('teName').textContent = c.name;
    $('teHeight').textContent = 'Erreicht: ' + g.maxH + ' / ' + TEST_LIMIT_M + ' m';
    this.teUnlockBtn();
    show('testend');
  },
  teUnlockBtn(){
    const c = Game.char, b = $('teUnlock');
    if(Save.isUnlocked(c.id)){ b.textContent = 'Auswählen & spielen'; b.dataset.act = 'teplay'; b.disabled = false; b.className = 'btn green'; }
    else {
      b.dataset.act = 'teunlock'; b.className = 'btn';
      b.disabled = !Save.canUnlock(c.id);
      b.textContent = b.disabled ? 'Freischalten (' + Save.coins + ' / ' + c.price + ' Münzen)' : 'Mit ' + c.price + ' Münzen freischalten';
    }
  },
  // ---- character selection
  buildChars(){
    const list = $('charList'); list.innerHTML = '';
    for(const c of CHARACTERS){
      const pr = PROJECTILES[c.projectile];
      const sel = Save.d.selected === c.id, un = Save.isUnlocked(c.id);
      const el = document.createElement('div');
      el.className = 'ch' + (sel ? ' sel' : '') + (un ? '' : ' locked');
      const status = sel ? '<span class="st s">Ausgewählt</span>'
                   : un ? '<span class="st u">Freigeschaltet</span>'
                   : '<span class="st l">Gesperrt (' + Math.min(Save.coins, c.price) + ' / ' + c.price + ' Münzen)</span>';
      el.innerHTML =
        '<div class="pv"><img src="' + gfxUrl(c.sprite) + '" alt="">' + (un ? '' : '<span class="lock">🔒</span>') + '</div>' +
        '<div class="ci"><b>' + c.name + '</b>' +
        '<div class="pj"><img src="' + gfxUrl(pr.sprite) + '" alt="">' + pr.name + (pr.count > 1 ? ' ×' + pr.count : '') + '</div>' +
        '<div class="ds">' + c.desc + ' ' + pr.desc + '.</div>' + status + '<div class="bt"></div></div>';
      const bt = el.querySelector('.bt');
      const btn = (label, cls, fn, disabled) => { const b = document.createElement('button'); b.textContent = label; b.className = cls || '';
        b.disabled = !!disabled; b.onclick = e => { e.stopPropagation(); audioInit(); fn(); }; bt.appendChild(b); };
      if(un && !sel) btn('Auswählen', '', () => { Save.select(c.id); sfx('click'); this.buildChars(); });
      if(!un){
        btn('Freischalten', 'o', () => this.askUnlock(c.id), !Save.canUnlock(c.id));
        btn('Testen', 'p', () => { sfx('click'); startRun('test', c.id); });
      }
      list.appendChild(el);
    }
    this.coins();
  },
  unlock(id){
    if(Save.unlock(id)){ sfx('unlock'); haptic('unlock'); this.toast(charById(id).name + ' freigeschaltet!'); this.coins(true); }
    else { sfx('deny'); this.toast('Du brauchst ' + Save.priceOf(id) + ' Münzen.'); }
    if(state === 'chars') this.buildChars();
    if(state === 'testend') this.teUnlockBtn();
  },
  // ---- settings
  buildSettings(){
    const tog = (id, key) => { const b = $(id); b.className = 'tog' + (S[key] ? ' on' : ''); b.textContent = S[key] ? 'An' : 'Aus';
      b.onclick = () => { S[key] = !S[key]; Save.write(); applyVolume(); audioInit(); sfx('click'); this.buildSettings(); }; };
    tog('musOn', 'musOn'); tog('sfxOn', 'sfxOn'); tog('vibOn', 'vib'); tog('inv', 'inv');
    const rng = (id, key, valId, fmt) => { const r = $(id); r.value = S[key]; $(valId).textContent = fmt(S[key]);
      r.oninput = () => { S[key] = +r.value; $(valId).textContent = fmt(S[key]); applyVolume(); };
      r.onchange = () => { Save.write(); audioInit(); if(key === 'sfxVol') sfx('jump'); }; };
    rng('musVol', 'musVol', 'musVal', v => v + '%');
    rng('sfxVol', 'sfxVol', 'sfxVal', v => v + '%');
    rng('sens', 'sens', 'sensVal', v => (v/100).toFixed(1) + '×');
    $('sensorInfo').textContent = sensorStatus();
    document.querySelectorAll('#ctrlSeg button').forEach(b => {
      b.classList.toggle('on', S.ctrl === b.dataset.c);
      b.onclick = () => { S.ctrl = b.dataset.c; Save.write(); sfx('click'); haptic('tap'); askSensorPermission(); this.buildSettings(); };
    });
  }
};

document.addEventListener('click', e => {
  const b = e.target.closest('[data-act]'); if(!b || b.disabled) return;
  audioInit(); askSensorPermission(); sfx('click'); haptic('tap');
  const a = b.dataset.act;
  if(a === 'play') startRun('normal', Save.d.selected);
  else if(a === 'restart') startRun(Game.mode, Game.charId);
  else if(a === 'resume') show('play');
  else if(a === 'teunlock'){ UI.askUnlock(Game.charId); return; }
  else if(a === 'menu') show('menu');
  else if(a === 'chars'){ UI.buildChars(); show('chars'); }
  else if(a === 'settings'){ settingsFrom = state; UI.buildSettings(); show('settings'); }
  else if(a === 'back') show(state === 'settings' ? settingsFrom : 'menu');
  else if(a === 'retest') startRun('test', Game.charId);
  else if(a === 'teplay'){ Save.select(Game.charId); startRun('normal', Game.charId); }
});
$('pauseBtn').addEventListener('touchstart', e => e.stopPropagation(), {passive:true});
$('pauseBtn').addEventListener('click', e => { e.stopPropagation(); audioInit(); sfx('click'); if(state === 'play') show('pause'); });
document.querySelectorAll('.coinimg').forEach(im => im.src = gfxUrl('coin'));

// Android back button / app lifecycle (called from native code)
let exitArmedUntil = 0;
$('exitStay').onclick = () => { sfx('click'); exitArmedUntil = 0; $('exitAsk').classList.remove('on'); };
function onBack(){
  if(UI.isConfirmOpen()){ UI.closeConfirm(); return ''; }
  if(state === 'menu'){
    if(Date.now() < exitArmedUntil) return 'exit';      // second Back within 2.5 s closes the app
    exitArmedUntil = Date.now() + 2500; $('exitAsk').classList.add('on');
    setTimeout(() => { if(Date.now() >= exitArmedUntil) $('exitAsk').classList.remove('on'); }, 2600);
    return '';
  }
  if(state === 'play') show('pause');
  else if(state === 'pause') show('play');
  else if(state === 'settings') show(settingsFrom);
  else if(state === 'chars' || state === 'over' || state === 'testend') show('menu');
  return '';
}
function onAppPause(){ appHidden = true; if(state === 'play') show('pause'); if(AU.ctx && AU.ctx.state === 'running') AU.ctx.suspend(); }
function onAppResume(){ appHidden = false; if(AU.ctx) AU.ctx.resume(); Loop.last = performance.now(); }
window.onBack = onBack; window.onAppPause = onAppPause; window.onAppResume = onAppResume;
document.addEventListener('visibilitychange', () => { if(document.hidden) onAppPause(); else onAppResume(); });
