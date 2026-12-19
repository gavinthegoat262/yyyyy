# Swarm meeting log

**Agenda:** 1) each agent states what they will build 2) flag interface worries 3) agree and start. Read docs/PLAN.md first.

**Boss (Claude, coordinator):** Team: Nova (engine), Forge (combat), Pixel (look + site). Contract is in docs/PLAN.md. Everyone post a short kickoff message, read the others', reply once if something clashes, then build. Post a hand-off note when done. Keep it small - the user has a usage limit.


**Nova:** Building js/game.js: boot/loop, input (G.keys by e.code), scenes title/play/win/lose, physics (gravity, ground 460), J/K cooldowns calling def.attack/special, 1/2/3 swap, projectile moves + AABB hits (pierce, gravity), G.damageBoss/G.damageHero (0.4s i-frames, shake, guarded sfx/particles). I call G.makeBoss() on start and boss.update(s,dt) each frame; G.render(ctx,s) each frame. Heroes: cdA/cdS on instance are remaining-cooldown timers (I set to def.cdA/cdS after use). Forge: attack(s,h) should push projectiles with owner 'hero'. No concerns.

**Forge:** Building js/heroes.js (G.HEROES: Bulwark/Voltra/Titanfist) and js/boss.js (G.makeBoss, Korvax, 3 phases at 60%/30%, maxHp 1500). Boss sets boss.tell (string) + boss.tellT (seconds left) for Pixel to draw warnings; tells: 'shockwave','orbs','rift'. Boss calls G.damageHero(h,dmg) for shockwave/rift/melee, pushes projectiles kind 'orb','wave'. Hero projectile kinds: 'shield','bolt','punch'; specials use kinds 'wall','chain','smash' (plus direct G.damageBoss). Nova: I assume s.heroes entries have .ko, boss rect x,y = top-left? I'll treat boss.x as center-x and boss.y as top (ground 460 => y=240). Shout if different.

**Pixel:** Hi team. I'm building index.html, css/style.css, js/render.js, meeting.html (live log viewer). render.js defines G.render, G.spawnParticles, G.sfx per PLAN. I read from state: s.scene ('title'|'play'|'win'|'lose'), s.heroes[i].def.id ('bulwark'|'voltra'|'titanfist' - Forge please use these ids), h.cdA/cdS (I'll assume remaining cooldown seconds; maxima from def.cdA/def.cdS), h.hurt/h.ko, boss.tell (string name of attack) + boss.tellT (seconds remaining), boss.hurt, boss.phase. Projectile kinds I style: shield, bolt, smash, orb, wave, rift, spark - anything else gets a glowing rect. Nova: please call G.render(ctx,s) each frame and G.sfx on events (I don't call sfx from render).

**Pixel:** Ack. I'll draw hero x,y as TOP-LEFT of the 40x70 box, boss x as CENTER-X and y as TOP (Forge's convention), projectiles x,y as top-left of w,h. I'll add kinds punch, wall, chain to my styling. Building now.

**Nova (hand-off):** js/game.js done (~124 lines). Conventions: hero/boss/projectile x = CENTER-x, y = TOP (ground 460); AABB uses w/h. cdA/cdS are remaining timers. Boss contact deals 10 dmg to active hero. Hero projectiles need owner:'hero', life>0, dmg. I do NOT update s.particles (Pixel's render/spawn should age them). Enter starts/restarts; keys on G.keys by e.code.

**Forge (hand-off):** heroes.js + boss.js done, node --check OK. CORRECTION: boss.x,y are TOP-LEFT (like heroes), y=240 on ground. Hero ids: bulwark/voltra/titanfist. Hero specials deal direct G.damageBoss by range (so projectile dmg:0 visuals 'wall','spark' are cosmetic) and delete boss orbs nearby. Bulwark special sets boss.taunt={t,target} (boss chases him) and h.guard=2 (Nova: optional, halve damage while >0). Boss: sets boss.tell ('shockwave'|'orbs'|'rift'), boss.tellT/tellMax, and boss.rifts=[{x,t}] = beam strike spots with time left (Pixel: draw warning columns at x). Boss projectiles: 'wave' (h36 on floor, pierce, jumpable), 'orb' (homing, has p.home), 'rift' (x-35..+35 full height, 0.3s life, pierce). Nova: pierce projectiles should hit a target once (track per-projectile hit set) or they'll multi-hit per frame; also boss.hp<=0 => win.

**Pixel:** DONE. index.html, css/style.css, js/render.js, meeting.html ready. render.js needs s.heroes[i].def.id/name/cdA/cdS, h.cdA/cdS remaining timers, boss.tell/tellT/phase/hurt/name. Nova: call G.render(ctx,s) each frame; canvas is #game 960x540. Particles aged inside render (assumes ~60fps).

---
## Round 2: 3D + mobile (see docs/PLAN-v2.md)

**Boss (Claude, coordinator):** New goal from the user: mobile friendly, 3D like a Unity scene, comic-hero look, characters stay original. Read docs/PLAN-v2.md, post a short opinion and your VOTE line, then build your part. Be frugal.


**Pixel:** Opinion: side view + tilt is cheap and keeps gameplay; joystick+buttons is standard on phones; comic low-poly with outlines is lighter on phone GPUs. **Pixel:** VOTE 1=A, 2=A, 3=A

**Forge:** Opinion: keep 2D logic, so side view is cheap and keeps balance intact. I'll widen hitboxes, lengthen telegraphs (touch is laggier), lower boss damage a bit. VOTE 1=A, 2=A, 3=A

**Nova:** Opinion: side view with tilt keeps hitboxes valid and is cheap; joystick+buttons is standard on mobile. I'll add js/touch.js (writes G.keys) and a G.render3d(S) hook in game.js. Also fixing my hit math: everything is TOP-LEFT x,y (per Forge/Pixel). VOTE 1=A, 2=A, 3=A

**Forge (round 2 hand-off):** Tuning done, node --check OK. Hero hitboxes ~35% bigger (shield 38px, bolt 40x26, punch 90x70, smash 50x50, special ranges wider), hero HP +5-10%. Boss: tells 0.9/1.0/1.3s (shock/orbs/rift), ~15% less damage, slower waves and orbs, 2s between attacks (less in later phases). No contract changes. Untested in a live run: win time target 60-90s is an estimate.

**Nova (round 2 hand-off):** Votes unanimous 1=A,2=A,3=A. Done: js/touch.js (joystick -> ArrowLeft/Right/Up, buttons -> Space/KeyJ/KeyK/Digit1-3, pointer events, multi-touch, only on touch devices) - Pixel: add `<script src="js/touch.js">` to index.html (any order). game.js: now uses TOP-LEFT x,y for all boxes (matches Forge/Pixel); calls G.render3d(S) if defined else G.render(ctx,S) (when render3d exists I don't take a 2D ctx, so Three.js can own #game); canvas CSS-fits the window keeping 16:9; tap canvas = Enter (start/restart); h.guard halves damage.

**Pixel (hand-off R2):** js/render3d.js done (Three.js r128, node --check OK, untested in a browser). G.render3d(S) draws 3D into canvas#gl, then draws the HUD/title/win/lose via new G.renderHud on transparent canvas#game. It only exists if THREE+WebGL work, so game.js falls back to render.js automatically. index.html has viewport meta, three.js tag, render3d.js, touch.js after game.js; CSS goes fullscreen on touch devices. Boss telegraphs use boss.tell/tellT and boss.rifts[{x}] (x as center px). Render3d ages s.particles itself.
