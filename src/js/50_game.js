// ===================================================================== game simulation
const GRAV = 0.42, JUMP = -13.2, SPRING = -21, ROCKET_V = -17, MAXVX = 7.4;
const COIN_EVERY_M = 500;          // regular runs: one coin at 500 m, 1000 m, 1500 m ...
const TEST_LIMIT_M = 2000;         // test runs end here
const M_PER_PX = 0.5;              // height in metres = pixels climbed / 2

// Game holds the whole run state. Enemy behaviours receive it as `g`.
const Game = {
  mode:'normal',                   // 'normal' | 'test'
  charId:'pip_orange',
  P:null, plats:[], mobs:[], items:[], shots:[], bolts:[], parts:[], texts:[], clouds:[],
  camY:0, score:0, bonus:0, maxH:0, lastPlatY:0, lastMobY:0, shieldT:0, rocketT:0, shake:0, shootCD:0,
  nextCoinM:COIN_EVERY_M, runCoins:0, finished:false,

  get char(){ return charById(this.charId); },
  get phys(){ return Object.assign({}, PHYS_DEFAULT, this.char.physics || {}); },
  get proj(){ return PROJECTILES[this.char.projectile] || PROJECTILES.samen; },
  get heightM(){ return this.maxH; },

  start(mode, charId){
    this.mode = mode; this.charId = charId; this.finished = false;
    this.P = { x: W/2, y: 0, vx: 0, vy: JUMP, r: 20, face: 1, squash: 0, wob: 0, dead: false, spin: 0, shootT: 0 };
    this.plats = []; this.mobs = []; this.items = []; this.shots = []; this.bolts = []; this.parts = []; this.texts = [];
    this.camY = -H*0.6; this.score = 0; this.bonus = 0; this.maxH = 0; this.rocketT = 0; this.shieldT = 0; this.shake = 0; this.shootCD = 0;
    this.lastPlatY = 40; this.lastMobY = -900; this.nextCoinM = COIN_EVERY_M; this.runCoins = 0;
    this.plats.push(this.mkPlat(W/2 - 35, 40, 'normal'));
    while(this.lastPlatY > this.camY - 200) this.genNext();
    UI.hud();
  },
  mkClouds(){ this.clouds = []; for(let i=0;i<7;i++) this.clouds.push({ x: rnd(-60, W), y: rnd(0,1), s: rnd(0.6,1.3), p: rnd(0.15,0.45) }); },
  mkPlat(x, y, type){
    return { x, y, w:70, h:14, type, vx: type === 'move' ? (Math.random() < .5 ? -1 : 1) * rnd(1, 2.2 + this.score/5000) : 0,
             broken:false, fall:0, gone:false, spring:null };
  },
  diff(){ return Math.min(1, this.score / 10000); },

  // ---- level generation (called while the camera climbs)
  genNext(){
    const d = this.diff();
    const y = this.lastPlatY - rnd(38 + d*40, Math.min(80 + d*80, 150));
    const x = rnd(5, W - 75);
    const r = Math.random();
    const atM = Math.round(-y * M_PER_PX);
    let type = 'normal';
    if(this.score > 400 && r < 0.12 + d*0.25) type = 'move';
    else if(this.score > 1200 && r < 0.20 + d*0.30) type = 'vanish';
    // coin milestone: only regular runs, placed on a safe (normal) platform
    const coinHere = this.mode === 'normal' && atM >= this.nextCoinM;
    if(coinHere) type = 'normal';
    const p = this.mkPlat(x, y, type);
    this.plats.push(p);
    if(coinHere){
      this.items.push({ type:'coin', plat:p, x:0, y:p.y - 40, t:0 });
      this.nextCoinM += COIN_EVERY_M;
    }
    if(this.score > 600 && Math.random() < 0.18 + d*0.2){
      let bx = rnd(5, W - 75); if(Math.abs(bx - x) < 80) bx = (bx + 160) % (W - 80);
      this.plats.push(this.mkPlat(bx, y + rnd(15, 35), 'break'));
    }
    if(type !== 'vanish' && !coinHere){
      const q = Math.random();
      if(q < 0.07) p.spring = { off: rnd(8, 44), t: 0 };
      else if(q < 0.082 && this.score > 800) this.items.push({ type:'rocket', plat:p, x:0, y:p.y - 40 });
      else if(q < 0.094 && this.score > 1500) this.items.push({ type:'shield', plat:p, x:0, y:p.y - 36 });
    }
    // enemies: picked from the registry by height
    if(this.maxH > 650 && y < this.lastMobY - 520 && Math.random() < 0.06 + d*0.08 && !coinHere){
      const pool = Object.keys(ENEMIES).filter(k => ENEMIES[k].minHeight <= atM);
      if(pool.length){ this.spawnMob(pool[Math.floor(Math.random() * pool.length)], p, y); this.lastMobY = y; }
    }
    this.lastPlatY = y;
  },
  spawnMob(kind, plat, y){
    let def = ENEMIES[kind];
    if(def.onPlatform && plat.type !== 'normal'){ kind = 'stachi'; def = ENEMIES.stachi; }
    const m = { kind, hp: def.hp, r: def.r, t: rnd(0, 6), dead: false, fall: 0, flash: 0, face: 1, stun: 0,
                x: rnd(40, W - 40), y: y - rnd(70, 110), vx: 0 };
    def.init(m, plat, this);
    this.mobs.push(m);
    return m;
  },

  // ---- shooting with the current character's projectile
  shoot(tx, ty){
    const P = this.P;
    if(!P || P.dead || this.shootCD > 0) return;
    const pr = this.proj, sx = P.x, sy = P.y - 18;
    const dx = tx - sx; let dy = (ty + this.camY) - sy;
    if(dy > -20) dy = -20;                         // always upwards
    const a = clamp(Math.atan2(dx, -dy), -1.4, 1.4);
    const n = pr.count || 1;
    for(let i=0;i<n;i++){
      const ang = a + (n > 1 ? (i - (n-1)/2) * pr.spread : 0) + (pr.jitter ? rnd(-pr.jitter, pr.jitter) : 0);
      this.shots.push({ x: sx, y: sy, vx: Math.sin(ang) * pr.speed, vy: -Math.cos(ang) * pr.speed, life: 80, ang });
    }
    this.shootCD = pr.cooldown; P.shootT = 10; sfx(pr.sound || 'shoot');
  },
  // projectile effects (used by PROJECTILES[].onHit)
  boostPlayer(v){ if(!this.P.dead && this.P.vy > -v){ this.P.vy = -v; this.burst(this.P.x, this.P.y + 18, '#d1913f', 6); } },
  knockUp(m){
    const def = ENEMIES[m.kind];
    if(!def.onPlatform) m.y -= 32;
    m.stun = 45; this.burst(m.x, m.y, '#c8ff6a', 8);
  },

  burst(x, y, c, n){ for(let i=0;i<n;i++) this.parts.push({ x, y, vx: rnd(-3,3), vy: rnd(-4,1), life: rnd(20,40), c }); },
  floatText(x, y, s, c){ this.texts.push({ x, y, s, c: c || '#ffe14a', life: 55 }); },
  killMob(m, how){
    const def = ENEMIES[m.kind];
    m.dead = true; m.fall = -3;
    this.bonus += def.pts; this.floatText(m.x, m.y - 20, '+' + def.pts);
    this.burst(m.x, m.y, def.color, 18);
    sfx(how === 'stomp' ? 'stomp' : 'kill'); haptic(how === 'stomp' ? 'stomp' : 'kill'); this.shake = 7; UI.popScore();
  },
  die(){
    const P = this.P; if(P.dead) return;
    P.dead = true; P.vy = -7; P.vx = 0; this.rocketT = 0; this.shieldT = 0; sfx('lose'); haptic('die'); UI.flash(); this.shake = 10;
  },
  collectCoin(it){
    it.taken = true;
    Save.addCoins(1); this.runCoins++;
    sfx('coin'); haptic('coin'); this.burst(it.x, it.y, '#ffd23a', 20); this.burst(it.x, it.y, '#ffffff', 8);
    this.floatText(it.x, it.y - 24, '+1 Münze', '#ffe27a');
    UI.hud(true);
  },
  finish(reason){                     // reason: 'fall' | 'limit'
    if(this.finished) return; this.finished = true;
    if(this.mode === 'test'){ if(reason === 'limit') sfx('fanfare'); UI.showTestEnd(reason === 'limit'); }
    else { const isNew = Save.submitBest(this.score); UI.showOver(isNew); }
  },

  // ---- one fixed 60 Hz step
  update(){
    const P = this.P, ph = this.phys;
    if(this.shootCD > 0) this.shootCD--;
    if(P.shootT > 0) P.shootT--;
    if(P.wob > 0) P.wob = Math.max(0, P.wob - 0.03);

    // player
    if(!P.dead){
      const t = readTilt();
      P.vx += (t * MAXVX - P.vx) * 0.22;
      if(Math.abs(P.vx) > 0.4) P.face = P.vx > 0 ? 1 : -1;
    } else P.spin += 0.25;
    P.x += P.vx;
    if(P.x < -P.r) P.x += W + P.r*2;
    if(P.x > W + P.r) P.x -= W + P.r*2;
    if(this.rocketT > 0){
      this.rocketT--; P.vy = ROCKET_V;
      if(this.rocketT % 2 === 0) this.parts.push({ x: P.x - P.face*14 + rnd(-4,4), y: P.y + 26, vx: rnd(-1,1), vy: rnd(2,4), life: 25, c: Math.random() < .5 ? '#ffb03b' : '#ff5a36' });
    } else P.vy += GRAV;
    if(this.shieldT > 0){ this.shieldT--; if(this.shieldT === 0) sfx('pop'); }
    const prevY = P.y;
    P.y += P.vy;
    P.squash *= 0.85;

    // platforms
    if(!P.dead && P.vy > 0 && this.rocketT === 0){
      for(const p of this.plats){
        if(p.gone || p.broken) continue;
        const feet = P.y + P.r, prevFeet = prevY + P.r;
        if(prevFeet <= p.y + 2 && feet >= p.y && P.x + P.r*0.7 > p.x && P.x - P.r*0.7 < p.x + p.w){
          if(p.type === 'break'){ p.broken = true; sfx('crack'); this.burst(p.x + p.w/2, p.y, '#9b6a3c', 10); continue; }
          if(p.spring && P.x > p.x + p.spring.off - 8 && P.x < p.x + p.spring.off + 26){ P.vy = SPRING * ph.jump; p.spring.t = 14; sfx('spring'); }
          else { P.vy = JUMP * ph.jump; sfx(ph.wobble ? 'boing' : 'jump'); }
          P.y = p.y - P.r; P.squash = 1; if(ph.wobble) P.wob = 1;
          if(p.type === 'vanish'){ p.gone = true; this.burst(p.x + p.w/2, p.y, '#ffffff', 12); }
          break;
        }
      }
    }
    for(const p of this.plats){
      if(p.type === 'move'){ p.x += p.vx; if(p.x < 0 || p.x + p.w > W) p.vx *= -1; }
      if(p.broken){ p.fall += 0.6; p.y += p.fall; }
      if(p.spring && p.spring.t > 0) p.spring.t--;
    }

    // items
    for(const it of this.items){
      if(it.taken) continue;
      if(it.plat){ it.x = it.plat.x + 35; it.y = it.plat.y - (it.type === 'rocket' ? 22 : it.type === 'coin' ? 40 : 18); }
      if(it.type === 'coin') it.t = (it.t || 0) + 1;
      const reach = it.type === 'coin' ? 32 : 28;
      if(!P.dead && Math.abs(P.x - it.x) < reach && Math.abs(P.y - it.y) < 36){
        if(it.type === 'coin'){ this.collectCoin(it); continue; }
        it.taken = true;
        if(it.type === 'rocket'){ this.rocketT = 140; sfx('rocket'); }
        else { this.shieldT = 540; sfx('shield'); }
      }
    }

    // projectiles
    const pr = this.proj;
    for(const s of this.shots){
      s.x += s.vx; s.y += s.vy; s.life--;
      for(const m of this.mobs){
        if(m.dead || s.life <= 0) continue;
        const def = ENEMIES[m.kind];
        if(!def.shootable) continue;            // e.g. Wirbel: shots pass through
        if(Math.hypot(s.x - m.x, s.y - this.mobY(m)) < m.r + pr.hitR){
          s.life = 0; m.hp--; m.flash = 8;
          if(pr.onHit) pr.onHit(this, m);
          if(m.hp <= 0) this.killMob(m, 'shot'); else { sfx('hit'); haptic('hit'); this.burst(s.x, s.y, '#ffffff', 5); }
        }
      }
    }
    this.shots = this.shots.filter(s => s.life > 0 && s.y > this.camY - 60);

    // enemies
    const prot = this.shieldT > 0 || this.rocketT > 0;
    for(const m of this.mobs){
      const def = ENEMIES[m.kind];
      if(m.flash > 0) m.flash--;
      if(m.dead){ m.fall += 0.5; m.y += m.fall; continue; }
      m.t += 0.05;
      if(m.stun > 0) m.stun--; else def.update(m, this);
      if(P.dead) continue;
      const dx = P.x - m.x, dy = P.y - this.mobY(m);
      if(Math.hypot(dx, dy) < P.r + m.r - 4){
        if(!def.shootable && !def.stomp){ if(!prot) this.die(); continue; }
        if(def.stomp && P.vy > 0 && dy < -6){ this.killMob(m, 'stomp'); P.vy = JUMP * 1.1 * ph.jump; P.squash = 1; }
        else if(prot) this.killMob(m, 'shot');
        else this.die();
      }
    }
    for(const b of this.bolts){
      b.y += b.vy;
      if(!P.dead && Math.abs(b.x - P.x) < 14 && Math.abs(b.y - P.y) < 30){
        if(prot){ b.y = 1e9; this.burst(P.x, P.y - 20, '#ffe14a', 8); } else this.die();
      }
    }
    this.bolts = this.bolts.filter(b => b.y < this.camY + H + 50);

    // camera, height, score
    if(!P.dead){
      const target = P.y - H*0.42;
      if(target < this.camY) this.camY = target;
      const h = Math.max(0, Math.round(-P.y * M_PER_PX));
      if(h > this.maxH) this.maxH = h;
    }
    if(this.mode === 'test') this.maxH = Math.min(this.maxH, TEST_LIMIT_M);
    const ns = this.maxH + this.bonus;
    if(ns !== this.score){ this.score = ns; UI.hud(); }

    if(this.mode === 'test' && this.maxH >= TEST_LIMIT_M && !P.dead){ this.finish('limit'); return; }

    while(this.lastPlatY > this.camY - 120) this.genNext();
    const bottom = this.camY + H;
    this.plats = this.plats.filter(p => p.y < bottom + 120);
    this.mobs  = this.mobs.filter(m => m.y < bottom + 200);
    this.items = this.items.filter(i => !i.taken && i.y < bottom + 100);
    for(const q of this.parts){ q.x += q.vx; q.y += q.vy; q.vy += 0.15; q.life--; }
    this.parts = this.parts.filter(q => q.life > 0);
    for(const t of this.texts){ t.y -= 1; t.life--; }
    this.texts = this.texts.filter(t => t.life > 0);
    if(this.shake > 0) this.shake *= 0.85;

    if(P.y - P.r > bottom){
      if(!P.dead){ P.dead = true; sfx('lose'); haptic('die'); }
      this.finish('fall');
    }
  },
  mobY(m){ return ENEMIES[m.kind].hover ? m.y + Math.sin(m.t) * 6 : m.y; }
};
