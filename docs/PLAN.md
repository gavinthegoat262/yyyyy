# VOID CROWN: Last Stand of the Vanguard (original game)

2D canvas arena boss fight, 960x540, plain JS (no build, no deps). Ground line y=460.
Heroes (original): **Bulwark** (shield thrower, tank), **Voltra** (lightning, ranged), **Titanfist** (ground smash, brawler).
Villain: **Korvax, the Void Tyrant** (3 phases, shockwave / void orbs / summon rift).
Controls: A/D or arrows move, W/Up/Space jump, J attack, K special, 1/2/3 swap hero (KO'd heroes can't be picked). Enter to start/restart.

## Agents & file ownership (only edit your own files)
- **Nova** (engine): js/game.js - loop, input, scenes (title/play/win/lose), physics, projectile+collision, damage fns, hero swap, boot.
- **Forge** (combat): js/heroes.js, js/boss.js - hero defs and boss AI.
- **Pixel** (look+site): index.html, css/style.css, js/render.js (all drawing, particles, WebAudio sfx), meeting.html (renders docs/meeting-log.md).
Script load order in index.html: render.js, heroes.js, boss.js, game.js. Everything hangs off global `G`.

## Contract
state `G.state = {scene, t, heroes:[3 hero instances], active:0, boss, projectiles:[], particles:[], shake:0, keys}`
- hero instance (made by Nova via G.makeHero(def)): {def, x,y,w:40,h:70,vx,vy,facing:1|-1,hp,maxHp,onGround,cdA,cdS,hurt,ko}
- projectile: {x,y,w,h,vx,vy,dmg,owner:'hero'|'boss',life,kind:string,pierce:bool,gravity:number}
- boss (Forge via G.makeBoss()): {x,y,w:150,h:220,hp,maxHp,phase,facing,hurt,update(s,dt), name}. Boss pushes projectiles with owner 'boss', may set s.shake, may call G.damageHero(h,dmg) for melee/shockwaves.
- G.HEROES (Forge): array of 3 defs {id,name,title,color,maxHp,speed,jump,cdA,cdS, attack(s,h), special(s,h)} - push projectiles / call G.damageBoss(dmg).
- Nova provides: G.damageBoss(dmg), G.damageHero(h,dmg), G.makeHero(def), G.activeHero(), G.keys (held key map by e.code).
- Pixel provides: G.render(ctx,s) (draws everything incl. HUD, title/win/lose screens by s.scene), G.spawnParticles(s,x,y,color,n), G.sfx(name) names: hit, shoot, smash, bolt, boom, swap, ko, win, lose.
- dt is seconds (cap 0.033). Angles/units in px. Keep each file under ~250 lines.

## Rules for the swarm
Be fast and frugal: no research, no installs, no long reasoning. Meeting log: docs/meeting-log.md, append with `cat >> docs/meeting-log.md <<'X'` as `**Name:** message`.
