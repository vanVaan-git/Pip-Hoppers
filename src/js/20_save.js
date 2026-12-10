// ===================================================================== save system
// One JSON record in localStorage. Old v1/v2 keys are migrated once.
const SAVE_KEY = 'skyhopper_save_v3';
const Save = {
  d: null,
  defaults(){
    return { v:3, coins:0, unlocked:['pip_orange'], selected:'pip_orange', best:0,
             settings:{ musOn:true, musVol:60, sfxOn:true, sfxVol:80, vib:true, ctrl:'auto', sens:100, inv:false } };
  },
  load(){
    let d = null;
    try { d = JSON.parse(localStorage.getItem(SAVE_KEY) || 'null'); } catch(e){}
    if(!d){
      d = this.defaults();
      try {                                   // migration from v1/v2
        const best = +localStorage.getItem('skyhopper_best') || 0;
        const old = JSON.parse(localStorage.getItem('skyhopper_settings') || 'null');
        d.best = best;
        if(old){
          for(const k of ['musOn','musVol','sfxOn','sfxVol','sens','inv']) if(k in old) d.settings[k] = old[k];
          const id = 'pip_' + (old.skin || 'orange');
          if(CHARACTERS.some(c => c.id === id)){ if(!d.unlocked.includes(id)) d.unlocked.push(id); d.selected = id; }
        }
      } catch(e){}
    }
    const def = this.defaults();
    d.settings = Object.assign(def.settings, d.settings || {});
    if(!Array.isArray(d.unlocked)) d.unlocked = def.unlocked;
    if(!d.unlocked.includes('pip_orange')) d.unlocked.push('pip_orange');
    if(!d.unlocked.includes(d.selected)) d.selected = 'pip_orange';
    d.coins = Math.max(0, d.coins | 0); d.best = Math.max(0, d.best | 0);
    this.d = d; this.write();
  },
  write(){ try { localStorage.setItem(SAVE_KEY, JSON.stringify(this.d)); } catch(e){} },
  get coins(){ return this.d.coins; },
  get settings(){ return this.d.settings; },
  addCoins(n){ this.d.coins += n; this.write(); },
  isUnlocked(id){ return this.d.unlocked.includes(id); },
  priceOf(id){ return charById(id).price; },
  canUnlock(id){ return !this.isUnlocked(id) && this.d.coins >= this.priceOf(id); },
  unlock(id){
    if(!this.canUnlock(id)) return false;
    this.d.coins -= this.priceOf(id); this.d.unlocked.push(id); this.write(); return true;
  },
  select(id){ if(this.isUnlocked(id)){ this.d.selected = id; this.write(); } },
  submitBest(score){ if(score > this.d.best){ this.d.best = score; this.write(); return true; } return false; }
};
Save.load();
const S = Save.settings;   // live settings object used by audio/input/ui
