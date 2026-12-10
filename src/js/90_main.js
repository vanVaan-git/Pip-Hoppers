// ===================================================================== main loop
const Loop = {
  last: performance.now(), acc: 0, STEP_MS: 1000 / 60,
  frame(now){
    Loop.acc += Math.min(100, now - Loop.last); Loop.last = now;
    while(Loop.acc >= Loop.STEP_MS){ if(state === 'play') Game.update(); Loop.acc -= Loop.STEP_MS; }
    R.draw(Game);
    if((Loop.f = (Loop.f || 0) + 1) % 30 === 0) UI.controls();
    requestAnimationFrame(Loop.frame);
  }
};
window.addEventListener('resize', resize);
loadImages().then(() => {
  resize(); Game.mkClouds(); Game.start('normal', Save.d.selected); show('menu');
  $('loading').style.display = 'none';
  requestAnimationFrame(Loop.frame);
});
// hook for automated tests (harmless in the app)
window.SH = { Game, Save, ENEMIES, CHARACTERS, get state(){ return state; },
  spawn(k){ const g = Game; const p = g.plats.find(q => q.type === 'normal' && q.y < g.P.y - 150) || g.plats[0]; return g.spawnMob(k, p, g.P.y - 60); },
  item(t){ Game.items.push({ type:t, x:Game.P.x, y:Game.P.y, t:0 }); } };
