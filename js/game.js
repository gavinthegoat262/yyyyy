// Engine: loop, input, scenes, physics, collisions. Convention: x,y = top-left for heroes/boss/projectiles.
window.G = window.G || {};
(function () {
  const W = 960, H = 540, GROUND = 460, GRAV = 1800;
  const call = (fn, ...a) => { try { if (typeof fn === 'function') return fn(...a); } catch (e) { console.error(e); } };
  const S = G.state = { scene: 'title', t: 0, heroes: [], active: 0, boss: null, projectiles: [], particles: [], shake: 0, keys: {} };
  G.keys = S.keys;
  const sfx = n => call(G.sfx, n);
  const parts = (x, y, c, n) => call(G.spawnParticles, S, x, y, c, n);

  G.makeHero = def => ({ def, x: 150, y: GROUND - 70, w: 40, h: 70, vx: 0, vy: 0, facing: 1, hp: def.maxHp, maxHp: def.maxHp,
    onGround: true, cdA: 0, cdS: 0, hurt: 0, inv: 0, ko: false });
  G.activeHero = () => S.heroes[S.active];

  G.damageBoss = (dmg) => {
    const b = S.boss; if (!b || b.hp <= 0 || S.scene !== 'play') return;
    b.hp = Math.max(0, b.hp - dmg); b.hurt = 0.15; S.shake = Math.max(S.shake, 4);
    sfx('hit'); parts(b.x + b.w / 2, b.y + b.h / 2, '#c9a0ff', 6);
    if (b.hp <= 0) { S.scene = 'win'; S.t = 0; S.projectiles.length = 0; sfx('win'); parts(b.x + b.w / 2, b.y + b.h / 2, '#ffffff', 40); }
  };

  G.damageHero = (h, dmg) => {
    if (!h || h.ko || h.inv > 0 || S.scene !== 'play') return;
    if (h.guard > 0) dmg = Math.ceil(dmg / 2);
    h.hp = Math.max(0, h.hp - dmg); h.hurt = 0.3; h.inv = 0.4; S.shake = Math.max(S.shake, 6);
    sfx('hit'); parts(h.x + h.w / 2, h.y + h.h / 2, '#ff5050', 8);
    if (h.hp <= 0) {
      h.ko = true; sfx('ko'); parts(h.x + h.w / 2, h.y + h.h / 2, '#888', 20);
      if (S.heroes.every(x => x.ko)) { S.scene = 'lose'; S.t = 0; sfx('lose'); }
      else if (S.heroes[S.active] === h) swap(S.heroes.findIndex(x => !x.ko));
    }
  };

  function swap(i) {
    const n = S.heroes[i]; if (!n || n.ko || i === S.active) return;
    const o = S.heroes[S.active]; n.x = o.x; n.y = o.y; n.vx = n.vy = 0; n.facing = o.facing; n.onGround = o.onGround;
    S.active = i; sfx('swap'); parts(n.x + 20, n.y + 35, n.def.color || '#fff', 10);
  }

  function start() {
    S.scene = 'play'; S.t = 0; S.active = 0; S.projectiles.length = 0; S.particles.length = 0; S.shake = 0;
    S.heroes = (G.HEROES || []).map(G.makeHero);
    S.heroes.forEach((h, i) => { h.x = 150 + i * 10; });
    S.boss = call(G.makeBoss) || { x: 740, y: 240, w: 150, h: 220, hp: 1000, maxHp: 1000, phase: 1, facing: -1, hurt: 0, name: 'Boss' };
    if (!S.heroes.length) S.scene = 'title';
  }

  const hit = (a, b) => a.x < b.x + b.w && a.x + a.w > b.x && a.y < b.y + b.h && a.y + a.h > b.y;

  function updateHero(h, dt, isActive) {
    const k = S.keys, d = h.def;
    h.cdA = Math.max(0, h.cdA - dt); h.cdS = Math.max(0, h.cdS - dt);
    h.hurt = Math.max(0, h.hurt - dt); if (h.guard > 0) h.guard -= dt; h.inv = Math.max(0, h.inv - dt);
    if (h.ko) return;
    const L = k.KeyA || k.ArrowLeft, R = k.KeyD || k.ArrowRight;
    if (isActive) {
      const dir = (R ? 1 : 0) - (L ? 1 : 0);
      h.vx = dir * (d.speed || 260);
      if (dir) h.facing = dir;
      if ((k.KeyW || k.ArrowUp || k.Space) && h.onGround) { h.vy = -(d.jump || 700); h.onGround = false; }
      if (k.KeyJ && h.cdA <= 0) { h.cdA = d.cdA || 0.4; call(d.attack, S, h); }
      if (k.KeyK && h.cdS <= 0) { h.cdS = d.cdS || 3; call(d.special, S, h); }
    } else h.vx = 0;
    h.vy += GRAV * dt; h.x += h.vx * dt; h.y += h.vy * dt;
    if (h.y + h.h >= GROUND) { h.y = GROUND - h.h; h.vy = 0; h.onGround = true; }
    h.x = Math.max(0, Math.min(W - h.w, h.x));
  }

  function updateProjectiles(dt) {
    const b = S.boss, a = G.activeHero();
    for (const p of S.projectiles) {
      p.life -= dt; if (p.gravity) p.vy += p.gravity * dt;
      p.x += p.vx * dt; p.y += p.vy * dt;
      if (p.y + p.h >= GROUND && p.gravity) { p.y = GROUND - p.h; p.vy = 0; p.vx *= 0.9; }
      if (p.x < -100 || p.x > W + 100 || p.y > H + 100 || p.y < -200) p.life = 0;
      if (p.life <= 0 || S.scene !== 'play') continue;
      if (p.owner === 'hero') {
        p.hitSet = p.hitSet || new Set();
        if (b && !p.hitSet.has(b) && hit(p, b)) {
          G.damageBoss(p.dmg);
          if (p.pierce) p.hitSet.add(b); else p.life = 0;
        }
      } else if (a && !a.ko && hit(p, a)) {
        G.damageHero(a, p.dmg);
        if (a.inv > 0 && !p.pierce) p.life = 0;
      }
    }
    S.projectiles = S.projectiles.filter(p => p.life > 0);
  }

  function update(dt) {
    S.t += dt; S.shake = Math.max(0, S.shake - 30 * dt);
    if (S.scene === 'title' || S.scene === 'win' || S.scene === 'lose') {
      return;
    }
    S.heroes.forEach((h, i) => updateHero(h, dt, i === S.active));
    const b = S.boss; if (b) { b.hurt = Math.max(0, (b.hurt || 0) - dt); call(b.update, S, dt); }
    updateProjectiles(dt);
    // boss body contact
    const a = G.activeHero();
    if (a && b && S.scene === 'play' && hit(a, b)) G.damageHero(a, 10);
  }

  addEventListener('keydown', e => {
    if (['Space', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.code)) e.preventDefault();
    S.keys[e.code] = true;
    if (e.code === 'Enter' && S.scene !== 'play' && S.t > 0.3) start();
    if (S.scene === 'play' && /^Digit[123]$/.test(e.code)) swap(+e.code[5] - 1);
  });
  addEventListener('keyup', e => { S.keys[e.code] = false; });
  addEventListener('blur', () => { for (const k in S.keys) S.keys[k] = false; });

  let last = 0;
  function frame(ts) {
    const dt = Math.min(0.033, (ts - last) / 1000 || 0.016); last = ts;
    update(dt);
    const c = document.getElementById('game'), ctx = (c && !G.render3d) ? c.getContext('2d') : null;
    if (typeof G.render3d === 'function') call(G.render3d, S); else if (ctx) call(G.render, ctx, S);
    requestAnimationFrame(frame);
  }
  function fit() {
    const c = document.getElementById('game'); if (!c) return;
    const k = Math.min(innerWidth / W, innerHeight / H);
    c.style.width = Math.floor(W * k) + 'px'; c.style.height = Math.floor(H * k) + 'px';
  }
  addEventListener('resize', fit); addEventListener('orientationchange', fit);
  window.addEventListener('load', () => {
    const c = document.getElementById('game'); if (c) { if (!c.width || c.width === 300) { c.width = W; c.height = H; }
      c.style.touchAction = 'none';
      }
    document.addEventListener('pointerdown', () => { if (S.scene !== 'play' && S.t > 0.3) start(); });
    fit();
    requestAnimationFrame(frame);
  });
})();
