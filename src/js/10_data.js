// ===================================================================== data registries
// Everything that defines content lives here. New characters, projectiles or enemies
// are added by appending an entry; the game code reads only these tables.

// Sprite sizes in game units (file: gfx/<name>.svg)
const GFX = {
  plat_normal:[70,18], plat_move:[70,18], plat_break:[70,18], plat_vanish:[70,18],
  spring:[20,16], spring_open:[20,28], rocket:[28,40], shield:[80,80], shield_item:[32,32], coin:[26,26],
  shot:[14,14], proj_eichel:[16,20], proj_laserknochen:[24,12], proj_spore:[20,20], proj_zuckerperle:[12,12],
  enemy_stachi:[56,56], enemy_hornisse:[60,45], enemy_gewitterwolke:[90,60], enemy_blitz:[18,36],
  enemy_panzerkaefer:[56,40], enemy_wirbel:[64,80], wolke:[120,60],
  pip_orange:[60,60], pip_blau:[60,60], pip_gruen:[60,60], pip_pink:[60,60], pip_lila:[60,60], pip_gold:[60,60], pip_schnee:[60,60],
  char_eichhoernchen:[60,60], char_robohund:[60,60], char_pilzmagier:[60,60],
  char_gummibaer_kirsche:[60,60], char_gummibaer_apfel:[60,60]
};

// ---- projectiles
// speed px/frame · cooldown frames · count = shots per tap · spread rad between salvo shots
// jitter = random spread · hitR collision radius · rotate = sprite follows flight direction
// onHit(game, enemy) optional special effect
const PROJECTILES = {
  samen:        { name:'Samen', sprite:'shot', speed:15, cooldown:9, count:1, spread:0, jitter:0, hitR:7, rotate:false, sound:'shoot',
                  desc:'Solider Allround-Schuss' },
  eichel:       { name:'Eicheln', sprite:'proj_eichel', speed:14, cooldown:10, count:1, spread:0, jitter:0, hitR:8, rotate:true, sound:'acorn',
                  desc:'Treffer geben dir einen kleinen Schub nach oben',
                  onHit: g => g.boostPlayer(8) },
  laserknochen: { name:'Laser-Knochen', sprite:'proj_laserknochen', speed:18, cooldown:24, count:3, spread:0.17, jitter:0, hitR:8, rotate:true, sound:'laser',
                  desc:'Funken-Salve aus 3 Knochen' },
  spore:        { name:'Sporen-Kugeln', sprite:'proj_spore', speed:10, cooldown:14, count:1, spread:0, jitter:0, hitR:11, rotate:false, sound:'spore',
                  desc:'Schleudert Gegner nach oben und lähmt sie kurz',
                  onHit: (g, m) => g.knockUp(m) },
  zuckerperle:  { name:'Zuckerperlen', sprite:'proj_zuckerperle', speed:16, cooldown:5, count:1, spread:0, jitter:0.09, hitR:6, rotate:false, sound:'pearl',
                  desc:'Sehr hohe Feuerrate, leicht gestreut' }
};

// ---- playable characters
// physics: jump = jump strength factor · squash = landing squash · wobble = jelly wobble
const UNLOCK_PRICE = 10;
const CHARACTERS = [
  { id:'pip_orange', name:'Pip „Sonne“',    sprite:'pip_orange', projectile:'samen', price:0,  desc:'Der Klassiker mit Fliegerbrille.' },
  { id:'pip_blau',   name:'Pip „Ozean“',    sprite:'pip_blau',   projectile:'samen', price:UNLOCK_PRICE, desc:'Kühl wie das Meer.' },
  { id:'pip_gruen',  name:'Pip „Kiwi“',     sprite:'pip_gruen',  projectile:'samen', price:UNLOCK_PRICE, desc:'Frisch und flink.' },
  { id:'pip_pink',   name:'Pip „Flamingo“', sprite:'pip_pink',   projectile:'samen', price:UNLOCK_PRICE, desc:'Auffällig elegant.' },
  { id:'pip_lila',   name:'Pip „Nacht“',    sprite:'pip_lila',   projectile:'samen', price:UNLOCK_PRICE, desc:'Mit Sternen im Gefieder.' },
  { id:'pip_gold',   name:'Pip „König“',    sprite:'pip_gold',   projectile:'samen', price:UNLOCK_PRICE, desc:'Trägt die Krone der Lüfte.' },
  { id:'pip_schnee', name:'Pip „Schnee“',   sprite:'pip_schnee', projectile:'samen', price:UNLOCK_PRICE, desc:'Mit warmem Schal.' },
  { id:'eichhoernchen', name:'Eichhörnchen-Schütze', sprite:'char_eichhoernchen', projectile:'eichel', price:UNLOCK_PRICE,
    desc:'Flauschig, mit Rucksack, Stirnband und buschigem Schwanz.' },
  { id:'robohund', name:'Roboter-Hund', sprite:'char_robohund', projectile:'laserknochen', price:UNLOCK_PRICE,
    desc:'Weiß-blauer Metallhund mit LED-Augen und Antenne.' },
  { id:'pilzmagier', name:'Pilz-Magier', sprite:'char_pilzmagier', projectile:'spore', price:UNLOCK_PRICE,
    desc:'Roter Fliegenpilz mit leuchtenden Punkten und Holzstab.' },
  { id:'gummibaer_kirsche', name:'Gummibärchen-Held (Kirsche)', sprite:'char_gummibaer_kirsche', projectile:'zuckerperle', price:UNLOCK_PRICE,
    desc:'Glänzend kirschrot, mit elastischem Sprunggefühl.', physics:{ jump:1.05, squash:0.5, wobble:true } },
  { id:'gummibaer_apfel', name:'Gummibärchen-Held (Apfel)', sprite:'char_gummibaer_apfel', projectile:'zuckerperle', price:UNLOCK_PRICE,
    desc:'Glänzend apfelgrün, mit elastischem Sprunggefühl.', physics:{ jump:1.05, squash:0.5, wobble:true } }
];
const PHYS_DEFAULT = { jump:1, squash:0.22, wobble:false };
function charById(id){ return CHARACTERS.find(c => c.id === id) || CHARACTERS[0]; }

// ---- enemies
// minHeight in m · stomp = can be killed by landing on it · shootable = projectiles hit it
// deadly-only enemies (hp 0, not shootable) must be avoided
// onPlatform enemies are attached to a normal platform (fallback: stachi)
// init(m, plat, g) / update(m, g) define the behaviour
const ENEMIES = {
  stachi: { name:'Stachi', sprite:'enemy_stachi', hp:1, r:22, pts:100, stomp:true, shootable:true, minHeight:700,
    hover:true, spin:0.4, color:'#7a3cff',
    init(m){ m.vx = rnd(-1.2, 1.2); },
    update(m){ m.x += m.vx; if(m.x < 25 || m.x > W - 25) m.vx *= -1; } },
  panzerkaefer: { name:'Panzerkäfer', sprite:'enemy_panzerkaefer', hp:3, r:20, pts:200, stomp:true, shootable:true, minHeight:1800,
    onPlatform:true, hover:false, color:'#1f8a8a',
    init(m, plat){ m.plat = plat; m.off = 10; m.vx = 0.6; plat.spring = null; },
    update(m){
      m.off += m.vx; if(m.off < 8 || m.off > m.plat.w - 8) m.vx *= -1;
      m.x = m.plat.x + m.off; m.y = m.plat.y - 16; m.face = m.vx > 0 ? 1 : -1;
      if(m.plat.broken || m.plat.gone) m.dead = true;
    } },
  hornisse: { name:'Hornisse', sprite:'enemy_hornisse', hp:1, r:20, pts:150, stomp:true, shootable:true, minHeight:2600,
    hover:true, color:'#ffc21a',
    init(m){ m.vx = (Math.random() < .5 ? -1 : 1) * 2.2; },
    update(m, g){
      m.x += m.vx; if(m.x < 30 || m.x > W - 30) m.vx *= -1;
      if(!g.P.dead && Math.abs(g.P.y - m.y) < 260) m.vx += Math.sign(g.P.x - m.x) * 0.04;
      m.vx = clamp(m.vx, -3, 3); m.face = m.vx > 0 ? 1 : -1;
    } },
  gewitterwolke: { name:'Gewitterwolke', sprite:'enemy_gewitterwolke', hp:3, r:30, pts:300, stomp:false, shootable:true, minHeight:4000,
    hover:true, color:'#5d6577',
    init(m){ m.vx = rnd(-0.6, 0.6); m.cd = rnd(60, 120); },
    update(m, g){
      m.x += m.vx; if(m.x < 50 || m.x > W - 50) m.vx *= -1;
      const onScreen = m.y > g.camY + 20 && m.y < g.camY + H - 80;
      if(onScreen && !g.P.dead && --m.cd <= 0){ g.bolts.push({ x: m.x + rnd(-10, 10), y: m.y + 26, vy: 5.5 }); m.cd = 120; sfx('zap'); }
    } },
  wirbel: { name:'Wirbel', sprite:'enemy_wirbel', hp:0, r:26, pts:0, stomp:false, shootable:false, minHeight:6000,
    hover:true, sway:true, color:'#7184a8',
    init(m){ m.vx = 0; },
    update(m, g){
      m.x += Math.sin(m.t * 0.7) * 0.8;
      const dy = Math.abs(g.P.y - m.y);
      if(!g.P.dead && dy < 220) g.P.vx += Math.sign(m.x - g.P.x) * 0.32 * (1 - dy / 220);
    } }
};
