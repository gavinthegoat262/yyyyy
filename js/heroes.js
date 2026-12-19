// FORGE: hero definitions. Hero x,y = top-left, w40 h70; ground y=460.
(function () {
  const P = (s, o) => { const p = Object.assign({ owner: 'hero', w: 20, h: 20, vx: 0, vy: 0, dmg: 0, life: 1, kind: 'spark', pierce: false, gravity: 0 }, o); s.projectiles.push(p); return p; };
  const cx = h => h.x + h.w / 2, cy = h => h.y + h.h / 2;
  const sfx = n => G.sfx && G.sfx(n);
  const fx = (s, x, y, c, n) => G.spawnParticles && G.spawnParticles(s, x, y, c, n);
  // distance-based direct hit on boss (specials); boss.x,y = top-left
  const bossNear = (s, h, range) => {
    const b = s.boss; if (!b || b.hp <= 0) return false;
    return Math.abs((b.x + b.w / 2) - cx(h)) < range + b.w / 2;
  };
  const clearOrbs = (s, h, r) => {
    for (let i = s.projectiles.length - 1; i >= 0; i--) {
      const p = s.projectiles[i];
      if (p.owner === 'boss' && p.kind === 'orb' && Math.abs(p.x - cx(h)) < r) { fx(s, p.x, p.y, '#b46cff', 6); s.projectiles.splice(i, 1); }
    }
  };

  G.HEROES = [
    {
      id: 'bulwark', name: 'Bulwark', title: 'The Aegis Guardian', color: '#4aa3ff',
      maxHp: 170, speed: 230, jump: 640, cdA: 0.4, cdS: 8,
      // fast shield throw: flies out piercing, then returns piercing
      attack(s, h) {
        const d = h.facing, y = h.y + 20;
        P(s, { kind: 'shield', x: cx(h) + d * 20 - 14, y, w: 28, h: 28, vx: d * 620, dmg: 10, life: 0.38, pierce: true });
        P(s, { kind: 'shield', x: cx(h) + d * 240 - 14, y, w: 28, h: 28, vx: -d * 620, dmg: 8, life: 0.38, pierce: true });
        sfx('shoot');
      },
      // shield wall: taunt burst, deletes orbs nearby, damages close boss
      special(s, h) {
        const b = s.boss;
        P(s, { kind: 'wall', x: cx(h) - 90, y: 360, w: 180, h: 100, dmg: 0, life: 0.5, pierce: true });
        clearOrbs(s, h, 240);
        if (b) {
          b.taunt = { t: 4, target: h };
          if (bossNear(s, h, 140) && G.damageBoss) G.damageBoss(35);
        }
        h.guard = 2; // Nova may read h.guard to halve incoming damage (optional)
        if (s) s.shake = Math.max(s.shake || 0, 6);
        fx(s, cx(h), cy(h), '#4aa3ff', 24); sfx('smash');
      }
    },
    {
      id: 'voltra', name: 'Voltra', title: 'Stormcaller', color: '#ffe14a',
      maxHp: 110, speed: 250, jump: 660, cdA: 0.45, cdS: 9,
      attack(s, h) {
        const d = h.facing;
        P(s, { kind: 'bolt', x: cx(h) + d * 24 - 16, y: h.y + 22, w: 32, h: 12, vx: d * 780, dmg: 13, life: 0.9 });
        sfx('bolt');
      },
      // chain lightning: wide blast, hits boss within 420px, crackles on orbs
      special(s, h) {
        const d = h.facing;
        P(s, { kind: 'spark', x: d > 0 ? cx(h) : cx(h) - 420, y: h.y - 40, w: 420, h: 150, dmg: 0, life: 0.3, pierce: true });
        clearOrbs(s, h, 420);
        if (bossNear(s, h, 420) && G.damageBoss) { G.damageBoss(45); setTimeout(() => G.damageBoss && s.scene === 'play' && G.damageBoss(25), 150); }
        s.shake = Math.max(s.shake || 0, 8);
        fx(s, cx(h) + d * 150, cy(h), '#ffe14a', 30); sfx('boom');
      }
    },
    {
      id: 'titanfist', name: 'Titanfist', title: 'The Ground Breaker', color: '#ff7a3a',
      maxHp: 140, speed: 200, jump: 600, cdA: 0.6, cdS: 10,
      attack(s, h) {
        const d = h.facing;
        P(s, { kind: 'punch', x: d > 0 ? h.x + h.w : h.x - 70, y: h.y + 10, w: 70, h: 50, dmg: 26, life: 0.12 });
        sfx('hit');
      },
      // ground smash: shockwaves both ways along the floor + direct hit if close
      special(s, h) {
        for (const d of [-1, 1]) P(s, { kind: 'smash', x: cx(h) - 20, y: 420, w: 40, h: 40, vx: d * 520, dmg: 55, life: 0.9, pierce: true });
        if (bossNear(s, h, 110) && G.damageBoss) G.damageBoss(40);
        s.shake = Math.max(s.shake || 0, 14);
        fx(s, cx(h), 460, '#ff7a3a', 36); sfx('smash');
      }
    }
  ];
})();
