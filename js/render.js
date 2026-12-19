// PIXEL: all drawing, particles, sfx. Shapes only.
var G = window.G = window.G || {};
(function () {
  var W = 960, H = 540, GY = 460;
  var stars = [];
  for (var i = 0; i < 90; i++) stars.push({ x: Math.random() * W, y: Math.random() * 300, r: Math.random() * 1.6 + 0.3, d: Math.random() * 0.6 + 0.2 });
  var ruins = [];
  for (i = 0; i < 16; i++) ruins.push({ x: i * 80 + (i * 37) % 30, w: 40 + (i * 53) % 40, h: 60 + (i * 71) % 140 });
  var frame = 0;

  function rect(c, col, x, y, w, h) { c.fillStyle = col; c.fillRect(x | 0, y | 0, w | 0, h | 0); }
  function glow(c, col, b) { c.shadowColor = col; c.shadowBlur = b; }
  function noglow(c) { c.shadowBlur = 0; }

  // ---------- audio ----------
  var ac = null;
  G.sfx = function (name) {
    try {
      if (!ac) ac = new (window.AudioContext || window.webkitAudioContext)();
      if (ac.state === 'suspended') ac.resume();
      var t = ac.currentTime;
      var P = { hit: [220, 80, 0.1, 'square', 0.15], shoot: [600, 900, 0.1, 'triangle', 0.12], smash: [120, 40, 0.3, 'sawtooth', 0.25, 1],
        bolt: [1200, 200, 0.18, 'sawtooth', 0.12], boom: [90, 30, 0.6, 'sawtooth', 0.3, 1], swap: [400, 800, 0.12, 'sine', 0.15],
        ko: [300, 60, 0.5, 'square', 0.2], win: [440, 880, 0.8, 'triangle', 0.2], lose: [200, 40, 1, 'sawtooth', 0.2] }[name];
      if (!P) return;
      var o = ac.createOscillator(), g = ac.createGain();
      o.type = P[3]; o.frequency.setValueAtTime(P[0], t); o.frequency.exponentialRampToValueAtTime(Math.max(P[1], 1), t + P[2]);
      g.gain.setValueAtTime(P[4], t); g.gain.exponentialRampToValueAtTime(0.001, t + P[2]);
      o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + P[2]);
      if (P[5]) {
        var n = Math.floor(ac.sampleRate * P[2]), b = ac.createBuffer(1, n, ac.sampleRate), d = b.getChannelData(0);
        for (var k = 0; k < n; k++) d[k] = (Math.random() * 2 - 1) * (1 - k / n);
        var s = ac.createBufferSource(), g2 = ac.createGain(); s.buffer = b; g2.gain.value = 0.25;
        s.connect(g2); g2.connect(ac.destination); s.start(t);
      }
    } catch (e) {}
  };

  // ---------- particles ----------
  G.spawnParticles = function (s, x, y, color, n) {
    s.particles = s.particles || [];
    for (var i = 0; i < (n || 8); i++) {
      var a = Math.random() * 6.283, v = 60 + Math.random() * 220;
      s.particles.push({ x: x, y: y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 60, life: 0.4 + Math.random() * 0.4, max: 0.8, col: color || '#fff', r: 2 + Math.random() * 3 });
    }
    if (s.particles.length > 400) s.particles.splice(0, s.particles.length - 400);
  };
  function drawParticles(c, s) {
    var ps = s.particles; if (!ps) return;
    var dt = 1 / 60;
    for (var i = ps.length - 1; i >= 0; i--) {
      var p = ps[i]; p.life -= dt; if (p.life <= 0) { ps.splice(i, 1); continue; }
      p.x += p.vx * dt; p.y += p.vy * dt; p.vy += 500 * dt;
      c.globalAlpha = Math.min(1, p.life * 2.5); c.fillStyle = p.col; c.fillRect(p.x, p.y, p.r, p.r);
    }
    c.globalAlpha = 1;
  }

  // ---------- background ----------
  function bg(c, t) {
    var g = c.createLinearGradient(0, 0, 0, GY);
    g.addColorStop(0, '#07041a'); g.addColorStop(0.6, '#1c0d3d'); g.addColorStop(1, '#3a1459');
    c.fillStyle = g; c.fillRect(0, 0, W, H);
    stars.forEach(function (st) {
      c.globalAlpha = 0.5 + 0.5 * Math.sin(t * 2 + st.x);
      c.fillStyle = '#fff'; var x = (st.x - t * 6 * st.d + W * 4) % W; c.fillRect(x, st.y, st.r, st.r);
    });
    c.globalAlpha = 1;
    // void moon
    glow(c, '#9b3bff', 40); c.fillStyle = '#2a0f55'; c.beginPath(); c.arc(760, 110, 52, 0, 6.283); c.fill(); noglow(c);
    c.fillStyle = '#12082b'; c.beginPath(); c.arc(775, 100, 48, 0, 6.283); c.fill();
    // ruined city, two parallax layers
    for (var L = 0; L < 2; L++) {
      var off = (t * (4 + L * 8)) % 80;
      c.fillStyle = L ? '#150a2e' : '#0e0720';
      ruins.forEach(function (r, i) {
        var x = r.x - off * (L + 1) * 0.5 + (L ? 40 : 0), h = r.h * (L ? 0.7 : 1);
        c.fillRect(x, GY - h, r.w, h);
        c.fillRect(x + 6, GY - h - 14, 8, 14);
        if ((i + L) % 3 === 0) { c.fillStyle = '#7a3fd0'; c.fillRect(x + 8, GY - h + 12, 4, 5); c.fillStyle = L ? '#150a2e' : '#0e0720'; }
      });
    }
    var gg = c.createLinearGradient(0, GY, 0, H); gg.addColorStop(0, '#2b1a47'); gg.addColorStop(1, '#0a0516');
    c.fillStyle = gg; c.fillRect(0, GY, W, H - GY);
    rect(c, '#7a4fd0', 0, GY, W, 3);
    c.fillStyle = '#ffffff10'; for (var x2 = 0; x2 < W; x2 += 60) c.fillRect(x2, GY + 20, 30, 2);
  }

  // ---------- heroes ----------
  function hero(c, h, active, t) {
    var id = h.def && h.def.id, x = h.x, y = h.y, w = h.w || 40, ht = h.h || 70, f = h.facing || 1;
    var flash = h.hurt > 0 && Math.floor(t * 30) % 2;
    c.save(); c.translate(x + w / 2, y + ht); c.scale(f, 1);
    if (h.ko) { c.rotate(-1.5); c.globalAlpha = 0.5; c.translate(0, -8); }
    var bob = h.onGround && Math.abs(h.vx || 0) > 10 ? Math.sin(t * 18) * 3 : 0;
    var main = id === 'bulwark' ? '#2f6bff' : id === 'voltra' ? '#f4d41f' : '#e0402a';
    var sec = id === 'bulwark' ? '#f2f6ff' : id === 'voltra' ? '#7a2fd0' : '#ff9a2e';
    if (flash) { main = '#fff'; sec = '#fff'; }
    if (active && !h.ko) glow(c, main, 14);
    // legs
    rect(c, '#222', -12, -22, 9, 22 - bob); rect(c, '#222', 3, -22, 9, 22 + bob);
    // torso
    var tw = id === 'titanfist' ? 44 : 34; rect(c, main, -tw / 2, -52, tw, 32);
    rect(c, sec, -tw / 2, -34, tw, 5);
    // head
    rect(c, id === 'voltra' ? '#e8d0ff' : '#e6b99a', -9, -67, 18, 16);
    if (id === 'bulwark') { rect(c, main, -11, -70, 22, 8); rect(c, sec, -2, -72, 4, 10); rect(c, '#102a7a', 2, -62, 7, 3);
      c.fillStyle = sec; c.beginPath(); c.arc(16, -38, 17, 0, 6.283); c.fill(); c.fillStyle = main; c.beginPath(); c.arc(16, -38, 12, 0, 6.283); c.fill();
      c.fillStyle = sec; c.beginPath(); c.moveTo(16, -48); c.lineTo(20, -38); c.lineTo(16, -28); c.lineTo(12, -38); c.fill(); }
    else if (id === 'voltra') { c.fillStyle = sec; c.beginPath(); c.moveTo(-10, -66); c.lineTo(-4, -80); c.lineTo(0, -68); c.lineTo(6, -82); c.lineTo(10, -66); c.fill();
      rect(c, '#fff', 2, -62, 6, 3);
      glow(c, '#ffe84a', 12); c.strokeStyle = '#ffe84a'; c.lineWidth = 3; c.beginPath(); c.moveTo(14, -46); c.lineTo(22, -38); c.lineTo(15, -36); c.lineTo(24, -26); c.stroke(); noglow(c); }
    else { rect(c, '#802010', -9, -64, 18, 6); rect(c, '#1a0a0a', 2, -62, 7, 3);
      c.fillStyle = sec; c.beginPath(); c.arc(24, -34, 15, 0, 6.283); c.fill(); c.fillStyle = main; c.beginPath(); c.arc(24, -34, 10, 0, 6.283); c.fill();
      c.fillStyle = sec; c.beginPath(); c.arc(-26, -30, 13, 0, 6.283); c.fill(); }
    noglow(c); c.restore();
    if (active && !h.ko) { c.fillStyle = main; c.beginPath(); c.moveTo(x + w / 2, y - 22 + Math.sin(t * 6) * 3); c.lineTo(x + w / 2 - 7, y - 32); c.lineTo(x + w / 2 + 7, y - 32); c.fill(); }
  }

  // ---------- boss ----------
  function boss(c, b, t) {
    var w = b.w || 150, cx = b.x + w / 2, top = b.y, h = b.h || 220, f = b.facing || -1;
    var flash = b.hurt > 0 && Math.floor(t * 30) % 2;
    var A = flash ? '#fff' : '#3a1a6e', B = flash ? '#fff' : '#22103f', Cc = flash ? '#fff' : '#5a2aa8';
    var ph = b.phase || 1, pulse = 0.6 + 0.4 * Math.sin(t * 4);
    // telegraph
    if (b.tell && b.tellT > 0) {
      var a = 0.25 + 0.25 * Math.sin(t * 30);
      c.globalAlpha = a;
      if (b.tell === 'shockwave') { c.fillStyle = '#ff3a3a'; c.fillRect(cx - 320, GY - 20, 640, 20); }
      else if (b.tell === 'rift') { c.fillStyle = '#b84aff'; c.beginPath(); c.ellipse(cx + f * 180, GY - 40, 50, 80, 0, 0, 6.283); c.fill(); }
      else { c.fillStyle = '#a060ff'; c.beginPath(); c.arc(cx, top + 30, 90 + (1 - Math.min(1, b.tellT)) * 20, 0, 6.283); c.fill(); }
      c.globalAlpha = 1;
      c.fillStyle = '#ff4a4a'; c.font = 'bold 28px sans-serif'; c.textAlign = 'center'; c.fillText('!', cx, top - 40);
    }
    c.save(); c.translate(cx, top);
    // aura
    var ag = c.createRadialGradient(0, h / 2, 20, 0, h / 2, 190); ag.addColorStop(0, 'rgba(150,50,255,' + 0.35 * pulse + ')'); ag.addColorStop(1, 'rgba(150,50,255,0)');
    c.fillStyle = ag; c.fillRect(-200, -60, 400, 360);
    // legs
    rect(c, B, -50, h - 70, 36, 70); rect(c, B, 14, h - 70, 36, 70);
    rect(c, Cc, -56, h - 14, 46, 14); rect(c, Cc, 10, h - 14, 46, 14);
    // body
    rect(c, A, -w / 2 + 6, 60, w - 12, h - 120);
    rect(c, Cc, -w / 2 + 6, 60, w - 12, 10); rect(c, B, -30, 100, 60, 10);
    // pauldrons (spiked)
    [-1, 1].forEach(function (s) {
      c.fillStyle = Cc; c.beginPath(); c.moveTo(s * 40, 54); c.lineTo(s * 95, 70); c.lineTo(s * 105, 20); c.lineTo(s * 75, 50); c.lineTo(s * 60, 0); c.lineTo(s * 40, 50); c.fill();
      rect(c, A, s > 0 ? 70 : -100, 70, 30, 85);
      c.fillStyle = B; c.beginPath(); c.arc(s * 85, 160 + Math.sin(t * 3) * 3, 20, 0, 6.283); c.fill();
    });
    // core
    glow(c, '#c45cff', 25 * pulse); c.fillStyle = '#e0a8ff'; c.beginPath(); c.arc(0, 90, 12, 0, 6.283); c.fill(); noglow(c);
    // head
    rect(c, B, -26, 8, 52, 50); rect(c, A, -22, 12, 44, 40);
    glow(c, '#ff3cf0', 12); rect(c, '#ff3cf0', -18, 28, 14, 6 + (ph - 1) * 2); rect(c, '#ff3cf0', 4, 28, 14, 6 + (ph - 1) * 2); noglow(c);
    // void crown
    glow(c, '#b84aff', 30 * pulse); c.fillStyle = '#7a2fd0';
    c.beginPath(); c.moveTo(-30, 12); c.lineTo(-34, -22); c.lineTo(-17, -2); c.lineTo(-8, -34); c.lineTo(0, -4); c.lineTo(8, -34); c.lineTo(17, -2); c.lineTo(34, -22); c.lineTo(30, 12); c.fill();
    c.fillStyle = '#f0c8ff'; c.beginPath(); c.arc(0, -10, 6, 0, 6.283); c.fill(); noglow(c);
    c.restore();
  }

  // ---------- projectiles ----------
  function proj(c, p, t) {
    var k = p.kind, cx = p.x + p.w / 2, cy = p.y + p.h / 2, col, r = Math.max(p.w, p.h) / 2;
    if (k === 'shield') { glow(c, '#6aa0ff', 10); c.fillStyle = '#f2f6ff'; c.beginPath(); c.arc(cx, cy, r, 0, 6.283); c.fill(); c.fillStyle = '#2f6bff'; c.beginPath(); c.arc(cx, cy, r * 0.65, 0, 6.283); c.fill(); }
    else if (k === 'bolt' || k === 'chain' || k === 'spark') { glow(c, '#ffe84a', 14); c.strokeStyle = '#fff6a0'; c.lineWidth = 3; c.beginPath(); c.moveTo(p.x, cy);
      var n = 5; for (var i = 1; i <= n; i++) c.lineTo(p.x + p.w * i / n, cy + (i % 2 ? -1 : 1) * Math.min(10, p.h + 4)); c.stroke(); }
    else if (k === 'punch' || k === 'smash') { glow(c, '#ff7a2e', 14); c.fillStyle = '#ff9a2e'; c.beginPath(); c.arc(cx, cy, r, 0, 6.283); c.fill(); c.fillStyle = '#e0402a'; c.beginPath(); c.arc(cx, cy, r * 0.6, 0, 6.283); c.fill(); }
    else if (k === 'wall') { glow(c, '#6aa0ff', 10); c.fillStyle = 'rgba(120,170,255,0.7)'; c.fillRect(p.x, p.y, p.w, p.h); }
    else if (k === 'orb') { glow(c, '#c45cff', 18); c.fillStyle = '#e0a8ff'; c.beginPath(); c.arc(cx, cy, r, 0, 6.283); c.fill(); c.fillStyle = '#6a1fb8'; c.beginPath(); c.arc(cx, cy, r * 0.55, 0, 6.283); c.fill(); }
    else if (k === 'wave') { glow(c, '#ff3cf0', 14); c.fillStyle = '#ff5cf4'; c.beginPath(); c.moveTo(p.x, p.y + p.h); c.lineTo(cx, p.y); c.lineTo(p.x + p.w, p.y + p.h); c.fill(); }
    else if (k === 'rift') { glow(c, '#b84aff', 16); c.fillStyle = '#12002a'; c.beginPath(); c.ellipse(cx, cy, p.w / 2, p.h / 2, 0, 0, 6.283); c.fill(); c.strokeStyle = '#d28aff'; c.lineWidth = 2; c.stroke(); }
    else { col = p.owner === 'boss' ? '#ff5cf4' : '#7fe0ff'; glow(c, col, 12); c.fillStyle = col; c.fillRect(p.x, p.y, p.w, p.h); }
    noglow(c);
  }

  // ---------- HUD ----------
  function bar(c, x, y, w, h, frac, col) {
    rect(c, '#000a', x - 2, y - 2, w + 4, h + 4); rect(c, '#2a1a3a', x, y, w, h); rect(c, col, x, y, Math.max(0, w * Math.max(0, Math.min(1, frac))), h);
  }
  function hud(c, s) {
    var b = s.boss;
    if (b) {
      bar(c, 180, 18, 600, 18, b.hp / b.maxHp, b.phase >= 3 ? '#ff3a3a' : b.phase === 2 ? '#e060ff' : '#9a50ff');
      c.fillStyle = '#fff'; c.font = 'bold 14px sans-serif'; c.textAlign = 'center';
      c.fillText((b.name || 'KORVAX, THE VOID TYRANT') + '  -  PHASE ' + (b.phase || 1), 480, 52);
    }
    (s.heroes || []).forEach(function (h, i) {
      var x = 14 + i * 150, y = 460 + 0, act = i === s.active;
      y = 478;
      rect(c, act ? '#ffffff30' : '#00000060', x - 4, y - 4, 144, 56);
      if (act) { c.strokeStyle = '#ffd24a'; c.lineWidth = 2; c.strokeRect(x - 4, y - 4, 144, 56); }
      var col = h.def.id === 'bulwark' ? '#2f6bff' : h.def.id === 'voltra' ? '#f4d41f' : '#e0402a';
      rect(c, h.ko ? '#444' : col, x, y, 34, 34);
      c.fillStyle = '#fff'; c.font = 'bold 13px sans-serif'; c.textAlign = 'left'; c.fillText((i + 1) + '', x + 3, y + 13);
      c.font = '12px sans-serif'; c.fillText(h.def.name + (h.ko ? ' KO' : ''), x + 40, y + 12);
      bar(c, x + 40, y + 18, 94, 8, h.hp / h.maxHp, '#4adf6a');
      [['cdA', 'cdA', '#7fe0ff'], ['cdS', 'cdS', '#ff9a2e']].forEach(function (k, j) {
        var mx = h.def[k[1]] || 1, rdy = !(h[k[0]] > 0);
        rect(c, rdy ? k[2] : '#443', x + 40 + j * 20, y + 32, 16, 6);
        if (!rdy) rect(c, k[2], x + 40 + j * 20, y + 32, 16 * (1 - Math.min(1, h[k[0]] / mx)), 6);
      });
      c.fillStyle = '#ccc'; c.font = '10px sans-serif'; c.fillText('J  K', x + 84, y + 40);
    });
  }

  function title(c, t, big, sub, col, lines) {
    c.fillStyle = 'rgba(5,2,15,0.72)'; c.fillRect(0, 0, W, H);
    c.textAlign = 'center'; glow(c, col, 30); c.fillStyle = col; c.font = 'bold ' + big + 'px sans-serif'; c.fillText(big > 70 ? 'VOID CROWN' : sub, 480, 200); noglow(c);
    c.fillStyle = '#d8ccff'; c.font = '20px sans-serif';
    lines.forEach(function (l, i) { c.fillText(l, 480, 255 + i * 30); });
    c.globalAlpha = 0.5 + 0.5 * Math.sin(t * 5); c.fillStyle = '#ffd24a'; c.font = 'bold 24px sans-serif'; c.fillText('Press ENTER', 480, 440); c.globalAlpha = 1;
  }

  // HUD-only overlay for 3D mode (transparent canvas)
  G.renderHud = function (c, s) {
    c.clearRect(0, 0, W, H);
    var t = s.t || 0;
    if (s.scene === 'title') { title(c, t, 90, '', '#c58bff', ['Korvax, the Void Tyrant, wears the Void Crown.', 'Swap between Bulwark, Voltra and Titanfist to take him down.', 'Touch: stick + buttons   Keys: A/D W J K 1/2/3']); return; }
    hud(c, s);
    if (s.scene === 'win') title(c, t, 60, 'VICTORY', '#ffd24a', ['The Void Crown shatters. The Vanguard stands.']);
    else if (s.scene === 'lose') title(c, t, 60, 'DEFEATED', '#ff4a4a', ['Korvax rules the void...', 'Rise again, Vanguard.']);
  };

  // ---------- main ----------
  G.render = function (c, s) {
    frame++;
    var t = s.t || frame / 60;
    c.save();
    c.clearRect(0, 0, W, H);
    if (s.shake > 0) c.translate((Math.random() - 0.5) * s.shake * 2, (Math.random() - 0.5) * s.shake * 2);
    bg(c, t);
    if (s.scene === 'title') {
      c.restore(); c.save();
      title(c, t, 90, '', '#c58bff', ['Korvax, the Void Tyrant, wears the Void Crown.', 'Swap between Bulwark, Voltra and Titanfist to take him down.', 'A/D move  W jump  J attack  K special  1/2/3 swap']);
      c.restore(); return;
    }
    if (s.boss) boss(c, s.boss, t);
    (s.heroes || []).forEach(function (h, i) { if (i !== s.active) hero(c, h, false, t); });
    if (s.heroes && s.heroes[s.active]) hero(c, s.heroes[s.active], true, t);
    (s.projectiles || []).forEach(function (p) { proj(c, p, t); });
    drawParticles(c, s);
    c.restore();
    hud(c, s);
    if (s.scene === 'win') title(c, t, 60, 'VICTORY', '#ffd24a', ['The Void Crown shatters. The Vanguard stands.']);
    else if (s.scene === 'lose') title(c, t, 60, 'DEFEATED', '#ff4a4a', ['Korvax rules the void...', 'Rise again, Vanguard.']);
  };
})();
