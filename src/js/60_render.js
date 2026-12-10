// ===================================================================== rendering
function lerpC(a, b, t){
  const pa = parseInt(a.slice(1),16), pb = parseInt(b.slice(1),16), f = s => ((pa>>s)&255)*(1-t) + ((pb>>s)&255)*t;
  return 'rgb(' + (f(16)|0) + ',' + (f(8)|0) + ',' + (f(0)|0) + ')';
}
const R = {
  menuT: 0,
  sky(g){
    const t = Math.min(1, (g.score || 0) / 14000), cy = g.camY || 0;
    const gr = ctx.createLinearGradient(0, 0, 0, H);
    gr.addColorStop(0, lerpC('#5fb4ff', '#120a3a', t)); gr.addColorStop(1, lerpC('#d8f1ff', '#3b2a7a', t));
    ctx.fillStyle = gr; ctx.fillRect(-OX - 2, 0, VW + 4, H);
    if(t > 0.4){
      ctx.fillStyle = 'rgba(255,255,255,' + ((t - 0.4) * 1.4).toFixed(2) + ')';
      for(let i=0;i<40;i++){ const sx = (i*97.3) % VW - OX, sy = ((i*151.7 - cy*0.05) % H + H) % H; ctx.fillRect(sx, sy, 2, 2); }
    }
    ctx.globalAlpha = 0.8 - t*0.6;
    for(const c of g.clouds){
      const span = H + 160, y = (((c.y*span) - cy*c.p) % span + span) % span - 80;
      spr('wolke', c.x * VW / W - OX, y, 120*c.s, 60*c.s);
    }
    ctx.globalAlpha = 1;
  },
  plat(g, p){
    const y = p.y - g.camY, n = 'plat_' + p.type;
    if(p.broken){
      const s = SPR[n]; if(!s) return;
      ctx.save(); ctx.globalAlpha = Math.max(0, 1 - p.fall/14);
      ctx.save(); ctx.translate(p.x + 17, y); ctx.rotate(0.2); ctx.drawImage(s, 0, 0, s.width/2, s.height, -17, 0, 35, 18); ctx.restore();
      ctx.save(); ctx.translate(p.x + 52, y); ctx.rotate(-0.2); ctx.drawImage(s, s.width/2, 0, s.width/2, s.height, -17, 0, 35, 18); ctx.restore();
      ctx.restore(); return;
    }
    if(p.spring){ const sx = p.x + p.spring.off; if(p.spring.t > 0) spr('spring_open', sx, y - 27); else spr('spring', sx, y - 15); }
    spr(n, p.x, y);
  },
  // character sprite with squash/stretch and optional jelly wobble
  character(g, sprite, x, y, P, ph){
    ctx.save(); ctx.translate(x, y);
    if(P.dead) ctx.rotate(P.spin);
    let sx = 1 + P.squash * ph.squash, sy = 1 - P.squash * ph.squash;
    if(ph.wobble && P.wob > 0){ const w = Math.sin(P.wob * 28) * 0.14 * P.wob; sx += w; sy -= w; }
    ctx.translate(0, 26); ctx.scale(P.face * sx, sy); ctx.translate(0, -26);   // squash around the feet
    if(g.rocketT > 0) spr('rocket', -34, -10, 21, 30);
    if(P.shootT > 0) ctx.rotate(-0.3);
    spr(sprite, -30, -34, 60, 60);
    ctx.restore();
    if(g.shieldT > 0 && (g.shieldT > 120 || (g.shieldT >> 3) % 2)) spr('shield', x - 36, y - 38, 72, 72);
  },
  mob(g, m){
    const def = ENEMIES[m.kind], y = g.mobY(m) - g.camY, x = m.x, [w, h] = GFX[def.sprite];
    ctx.save(); ctx.translate(x, y);
    if(m.dead) ctx.rotate(m.fall * 0.08);
    if(def.sway) ctx.rotate(Math.sin(m.t * 3) * 0.08);
    if(m.flash > 0) ctx.globalAlpha = 0.5;
    if(m.face < 0) ctx.scale(-1, 1);
    if(def.spin) ctx.rotate(m.t * def.spin);
    if(m.stun > 0) ctx.rotate(Math.sin(m.stun) * 0.25);
    spr(def.sprite, -w/2, -h/2, w, h);
    ctx.restore();
    if(m.stun > 0 && !m.dead){ ctx.fillStyle = '#c8ff6a'; for(let i=0;i<3;i++){ const a = m.t*4 + i*2.1; ctx.fillRect(x + Math.cos(a)*16 - 2, y - h/2 - 6 + Math.sin(a)*4, 4, 4); } }
    if(!m.dead && def.hp > 1){
      for(let i=0;i<def.hp;i++){ ctx.fillStyle = i < m.hp ? '#ff5050' : 'rgba(0,0,0,.25)'; ctx.fillRect(x - 13 + i*10, y - h/2 - 9, 8, 4); }
    }
  },
  coin(g, it){
    const x = it.x, y = it.y - g.camY + Math.sin(it.t / 12) * 3, k = Math.abs(Math.cos(it.t / 14));
    ctx.save(); ctx.translate(x, y);
    ctx.globalAlpha = 0.35 + 0.25 * Math.sin(it.t / 8);
    ctx.fillStyle = '#fff3a0'; ctx.beginPath(); ctx.arc(0, 0, 20, 0, 7); ctx.fill();
    ctx.globalAlpha = 1; ctx.scale(Math.max(0.15, k), 1);
    spr('coin', -13, -13, 26, 26);
    ctx.restore();
  },
  text(s, x, y, size, color){
    ctx.font = '900 ' + size + 'px system-ui,Roboto,sans-serif'; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    ctx.lineWidth = 4; ctx.strokeStyle = 'rgba(10,20,50,.55)'; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y);
    ctx.fillStyle = color; ctx.fillText(s, x, y);
  },
  menu(g){
    this.menuT++;
    const st = $('stage').getBoundingClientRect();
    const sh = st.height ? st.height / scale : 150;
    const by = st.height ? st.bottom / scale - 18 : H * 0.45;
    const amp = clamp(sh * 0.62, 85, 300), b = Math.abs(Math.sin(this.menuT / (22 + amp / 20))) * amp;
    spr('plat_normal', W/2 - 35, by);
    const c = charById(Save.d.selected);
    ctx.save(); ctx.translate(W/2, by - 20 - b); const sq = b < 5 ? 0.15 : 0; ctx.scale(1 + sq, 1 - sq);
    spr(c.sprite, -30, -34, 60, 60); ctx.restore();
    spr('enemy_stachi', 36 + Math.sin(this.menuT/50)*14, by - Math.max(120, sh * 0.7), 44, 44);
    spr('enemy_hornisse', W - 96 + Math.cos(this.menuT/40)*16, by - Math.max(50, sh * 0.32), 50, 38);
    if(sh > 260) spr('coin', 70 + Math.sin(this.menuT/30)*6, by - sh * 0.25, 26, 26);
  },
  world(g){
    ctx.save();
    if(OX > 1){                                   // wide screens: mark the play field edges
      ctx.fillStyle = 'rgba(255,255,255,.07)'; ctx.fillRect(-OX, 0, OX, H); ctx.fillRect(W, 0, OX, H);
      ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.fillRect(-2, 0, 2, H); ctx.fillRect(W, 0, 2, H);
      ctx.beginPath(); ctx.rect(0, -10, W, H + 20); ctx.clip();
    }
    if(g.shake > 0.5) ctx.translate(rnd(-g.shake, g.shake), rnd(-g.shake, g.shake));
    for(const p of g.plats) if(!p.gone) this.plat(g, p);
    const bob = Math.sin(Date.now() / 220) * 2;
    for(const it of g.items){
      if(it.type === 'coin') this.coin(g, it);
      else if(it.type === 'rocket') spr('rocket', it.x - 14, it.y - g.camY - 20 + bob);
      else spr('shield_item', it.x - 16, it.y - g.camY - 16 + bob);
    }
    for(const m of g.mobs) this.mob(g, m);
    for(const b of g.bolts) spr('enemy_blitz', b.x - 9, b.y - g.camY - 18);
    const pr = g.proj, [pw, ph_] = GFX[pr.sprite];
    for(const s of g.shots){
      if(pr.rotate){ ctx.save(); ctx.translate(s.x, s.y - g.camY); ctx.rotate(s.ang + (pr.sprite === 'proj_laserknochen' ? -Math.PI/2 : 0)); spr(pr.sprite, -pw/2, -ph_/2); ctx.restore(); }
      else spr(pr.sprite, s.x - pw/2, s.y - g.camY - ph_/2);
    }
    for(const q of g.parts){ ctx.globalAlpha = Math.max(0, q.life / 40); ctx.fillStyle = q.c; ctx.fillRect(q.x - 2, q.y - g.camY - 2, 4, 4); }
    ctx.globalAlpha = 1;
    const P = g.P, py = P.y - g.camY, c = g.char, ph = g.phys;
    this.character(g, c.sprite, P.x, py, P, ph);
    if(P.x < P.r) this.character(g, c.sprite, P.x + W, py, P, ph);
    if(P.x > W - P.r) this.character(g, c.sprite, P.x - W, py, P, ph);
    for(const t of g.texts){ ctx.globalAlpha = Math.min(1, t.life / 20); this.text(t.s, t.x, t.y - g.camY, 20, t.c); }
    ctx.globalAlpha = 1;
    ctx.restore();
  },
  draw(g){
    this.sky(g);
    const inMenu = state === 'menu' || state === 'chars' || (state === 'settings' && settingsFrom === 'menu');
    if(inMenu) this.menu(g); else this.world(g);
  }
};
