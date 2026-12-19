// FORGE: Korvax, the Void Tyrant. x,y = top-left (w150,h220), standing on ground y=460.
G.makeBoss = function () {
  const GROUND = 460;
  const b = {
    name: 'Korvax, the Void Tyrant', x: 740, y: GROUND - 220, w: 150, h: 220,
    hp: 1500, maxHp: 1500, phase: 1, facing: -1, hurt: 0,
    tell: '', tellT: 0, tellMax: 0, rifts: [], taunt: null,
    state: 'walk', timer: 1.5, pending: '', melee: 0, lastHp: 1500
  };
  const push = (s, o) => s.projectiles.push(Object.assign({ owner: 'boss', w: 20, h: 20, vx: 0, vy: 0, dmg: 10, life: 3, kind: 'orb', pierce: false, gravity: 0 }, o));
  const alive = s => s.heroes.filter(h => !h.ko);
  function target(s) {
    if (b.taunt && b.taunt.t > 0 && !b.taunt.target.ko) return b.taunt.target;
    return s.heroes[s.active] && !s.heroes[s.active].ko ? s.heroes[s.active] : alive(s)[0];
  }
  const cxB = () => b.x + b.w / 2;
  function startTell(name, t) { b.state = 'tell'; b.pending = name; b.tell = name; b.tellMax = b.tellT = t; }
  function chooseAttack(s, tg) {
    const far = tg ? Math.abs(tg.x - cxB()) : 300;
    const pool = ['shockwave', 'orbs'];
    if (b.phase >= 2) pool.push('shockwave', 'orbs');
    if (b.phase >= 3) pool.push('rift', 'rift');
    if (far < 160) pool.push('shockwave');
    const a = pool[Math.floor(Math.random() * pool.length)];
    startTell(a, a === 'rift' ? 1.3 : a === 'orbs' ? 1.0 : 0.9);
    if (a === 'rift') { // mark spots under heroes now so Pixel can draw warnings
      b.rifts = [];
      const xs = alive(s).map(h => h.x + h.w / 2);
      if (tg) xs.push(tg.x + tg.w / 2 + (Math.random() < 0.5 ? -90 : 90));
      for (const x of xs.slice(0, 3)) b.rifts.push({ x, t: 1.3 });
    }
  }
  function fire(s, tg) {
    const dir = b.facing, cy = b.y + 90;
    if (b.pending === 'shockwave') {
      const dirs = b.phase >= 2 ? [-1, 1] : [b.facing];
      const sp = 290 + 40 * b.phase;
      for (const d of dirs) push(s, { kind: 'wave', x: cxB() - 20, y: GROUND - 36, w: 40, h: 36, vx: d * sp, dmg: 15 + b.phase * 2, life: 3, pierce: true });
      s.shake = Math.max(s.shake || 0, 12);
      G.sfx && G.sfx('boom');
    } else if (b.pending === 'orbs') {
      const n = b.phase === 1 ? 2 : b.phase === 2 ? 3 : 4;
      for (let i = 0; i < n; i++) {
        const a = (-0.5 + i / Math.max(1, n - 1)) * 0.9, sp = 130;
        push(s, { kind: 'orb', x: cxB() + dir * 60 - 13, y: cy - 13 + i * 6, w: 26, h: 26, vx: dir * Math.cos(a) * sp, vy: Math.sin(a) * sp - 60, dmg: 11, life: 6, home: 2.2 + 0.3 * b.phase });
      }
      G.sfx && G.sfx('shoot');
    }
    // rift handled by countdown of b.rifts
  }
  b.update = function (s, dt) {
    if (b.hp <= 0) return;
    if (b.hurt > 0) b.hurt = Math.max(0, b.hurt - dt);
    // phases
    const r = b.hp / b.maxHp, ph = r < 0.3 ? 3 : r < 0.6 ? 2 : 1;
    if (ph !== b.phase) {
      b.phase = ph; s.shake = Math.max(s.shake || 0, 18);
      G.spawnParticles && G.spawnParticles(s, cxB(), b.y + 100, '#b46cff', 40);
      G.sfx && G.sfx('boom');
      b.state = 'walk'; b.timer = 1.2; b.tell = ''; b.tellT = 0;
    }
    if (b.taunt) { b.taunt.t -= dt; if (b.taunt.t <= 0) b.taunt = null; }
    const tg = target(s);
    if (tg) b.facing = tg.x + tg.w / 2 < cxB() ? -1 : 1;
    // steer homing orbs (limited turn, slow)
    for (const p of s.projectiles) {
      if (p.owner === 'boss' && p.kind === 'orb' && p.home > 0 && tg) {
        p.home -= dt;
        const dx = tg.x + tg.w / 2 - p.x, dy = tg.y + tg.h / 2 - p.y, d = Math.hypot(dx, dy) || 1;
        p.vx += dx / d * 160 * dt; p.vy += dy / d * 160 * dt;
        const sp = Math.hypot(p.vx, p.vy), mx = 170 + 15 * b.phase;
        if (sp > mx) { p.vx *= mx / sp; p.vy *= mx / sp; }
      }
    }
    // pending rift beams
    for (let i = b.rifts.length - 1; i >= 0; i--) {
      const rf = b.rifts[i]; rf.t -= dt;
      if (rf.t <= 0) {
        push(s, { kind: 'rift', x: rf.x - 35, y: 0, w: 70, h: GROUND, dmg: 18, life: 0.3, pierce: true });
        s.shake = Math.max(s.shake || 0, 8); G.sfx && G.sfx('boom');
        b.rifts.splice(i, 1);
      }
    }
    if (b.state === 'walk') {
      const spd = (55 + 20 * b.phase) * (tg ? 1 : 0);
      const dist = tg ? (tg.x + tg.w / 2) - cxB() : 0;
      if (Math.abs(dist) > 120) b.x += Math.sign(dist) * spd * dt;
      b.x = Math.max(20, Math.min(960 - b.w - 20, b.x));
      // melee swipe when hero hugs the boss
      b.melee -= dt;
      if (tg && b.melee <= 0 && Math.abs(dist) < 130 && tg.y + tg.h > b.y + 80) {
        b.melee = 1.8; if (G.damageHero) G.damageHero(tg, 12); s.shake = Math.max(s.shake || 0, 5);
      }
      b.timer -= dt;
      if (b.timer <= 0) chooseAttack(s, tg);
    } else if (b.state === 'tell') {
      b.tellT -= dt;
      if (b.tellT <= 0) {
        fire(s, tg);
        b.tell = ''; b.tellT = 0; b.state = 'walk';
        b.timer = (b.pending === 'rift' ? 2.2 : 2.0) - 0.25 * b.phase; b.pending = '';
      }
    }
  };
  return b;
};
