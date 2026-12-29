  // ================================================== Regie der Testversion: harte Schnitte, jede Einstellung = Zeit, Kamera, Ziel (Anfang und Ende), eigene Arme sichtbar?
  const E = [
    [0, [-.08, 1.50, -.14], [-.08, 1.42, -1.34], [-.08, 1.50, -.34], [-.08, 1.46, -1.34]],
    [1.92, [-.36, 1.24, -.42], [-.05, 1.08, .25], [-.28, 1.20, -.30], [-.05, 1.08, .25]],
    [3.50, [.30, 1.46, -.36], [.34, .95, -.80], [.33, 1.34, -.46], [.35, .95, -.78], 2],
    [6.52, [-.08, 1.66, -1.98], [-.06, 1.12, .25], [-.08, 1.60, -1.86], [-.05, 1.10, .25]],
    [8.32, [-.08, 1.24, -.16], [-.08, 1.50, -1.34], [-.08, 1.22, -.28], [-.08, 1.52, -1.34]],
    [9.50, [.36, 1.32, -.44], [.35, .95, -.74], [.35, 1.25, -.50], [.33, .95, -.76], 2],
    [11.44, [1.18, 1.52, -.55], [-.25, 1.20, -1.10], [1.02, 1.46, -.58], [-.25, 1.18, -1.10]],
    [12.95, [-.10, 1.22, -1.30], [-.08, 1.02, .25], [-.09, 1.15, -1.18], [-.06, 1.02, .25]],
    [14.72, [-.08, 1.42, .06], [-.08, 1.50, -1.34], [-.08, 1.44, -.10], [-.14, 1.56, -1.34]],
    [17.45, [-.44, 1.60, -.56], [-.50, 1.66, -1.34], [-.47, 1.62, -.78], [-.50, 1.68, -1.34]],
    [18.92, [.34, 1.34, -.42], [.36, .95, -.74], [.34, 1.30, -.46], [.38, .95, -.74], 2],
    [21.08, [.26, 1.54, -.52], [.34, 1.58, -1.34], [.28, 1.55, -.60], [.34, 1.60, -1.34], 2],
    [22.30, [-.08, 1.44, .16], [-.08, 1.36, -1.34], [-.08, 1.46, -.14], [-.08, 1.46, -1.34]],
    [25.0, [.30, 1.10, -.36], [-.04, 1.10, .25], [.22, 1.12, -.24], [-.05, 1.12, .25]],
    [26.80, [-.10, 1.52, .04], [-.06, 1.42, -1.34], [-.10, 1.52, -.06], [-.06, 1.44, -1.34], 1],
    [30.0, [-.08, 1.56, -.02], [-.08, 1.56, -1.34], [-.08, 1.58, -.24], [-.08, 1.62, -1.34]],
    [33.0, [-.08, 1.20, .12], [-.08, 1.42, -1.34], [-.08, 1.20, .02], [-.08, 1.42, -1.20]],
    [34.22, [1.02, 1.02, -.10], [-.05, 1.05, .25], [.90, 1.06, .0], [-.05, 1.02, .25]],
    [35.30, [-.75, .34, .34], [1.2, .75, .12], [-.62, .30, .34], [1.1, .50, .14]],
    [37.50, [0, 1.52, .9], [0, 1.25, 5.2], [0, 1.50, 3.9], [.05, 1.25, 5.2]],
    [39.30, [.10, 1.40, 4.48], [.34, 1.02, 5.15], [.14, 1.36, 4.54], [.34, 1.02, 5.15], 3],
    [41.30, [0, 1.42, 4.20], [0, .95, 1.8], [0, 1.44, 4.34], [0, 1.25, 2.2]],
    [42.92, [.55, 1.52, 4.30], [1.08, 1.50, 4.52], [.66, 1.52, 4.36], [1.08, 1.50, 4.53], 3],
    [44.10, [.12, 1.26, 4.62], [.38, .95, 5.16], [.16, 1.20, 4.68], [.38, .95, 5.16], 3],
    [45.05, [0, 1.50, 4.05], [0, 1.30, 8], [0, 1.52, 6.7], [.1, 1.15, 12]],
    [46.25, [0, 1.50, 6.75], [0, 1.30, 5.0], [0, 1.52, 6.15], [0, 1.52, 5.0], 2],
    [48.72, [-1.7, 2.0, 6.5], [1.0, .75, 11.6], [-1.5, 1.9, 6.8], [1.0, .8, 11.6]],
    [50.25, [.30, 1.42, 8.35], [.5, 1.30, 9.7], [.34, 1.44, 8.55], [.5, 1.34, 9.7]],
    [51.70, [-1.45, 1.0, 9.0], [.5, .98, 8.95], [-1.15, 1.02, 9.15], [.5, 1.08, 9.5]],
    [54.25, [.18, 1.34, 8.62], [.5, 1.30, 9.7], [.22, 1.34, 8.74], [.5, 1.34, 9.7]],
    [55.72, [.42, 1.34, 8.98], [.44, 1.25, 9.26], [.43, 1.31, 9.04], [.44, 1.25, 9.26]],
    [56.62, [.72, 1.12, 8.62], [1.0, 1.08, 9.22], [.78, 1.12, 8.74], [1.0, 1.10, 9.22]],
    [57.50, [.42, 1.50, 8.30], [.5, 1.42, 9.7], [.42, 1.50, 8.42], [.5, 1.44, 9.7], 2],
    [59.88, [.5, 1.52, 8.72], [.5, 1.50, 9.7], [.5, 1.54, 8.86], [.5, 1.56, 9.7]],
    [70, [.5, 1.54, 8.86], [.5, 1.56, 9.7], [.5, 1.54, 8.86], [.5, 1.56, 9.7]]];
  const hash = x => { const s = Math.sin(x * 127.1) * 43758.5; return s - Math.floor(s); }, wack = (t, f, s) => Math.sin(t * f + s) * .6 + Math.sin(t * f * 2.13 + s * 1.7) * .4, stoss = (t, a, k = 5) => t < a ? 0 : Math.exp(-(t - a) * k) * Math.sin((t - a) * 34), im = (t, a, b) => t >= a && t < b, wink = (c, g, d) => { const q = Math.atan2(c.x - g.x, c.z - g.z) - d; return Math.atan2(Math.sin(q), Math.cos(q)); }, fenster = (t, a, b, r = .3) => gl(a, a + r, t) * (1 - gl(b - r, b, t)), L3 = (a, b, u) => V(...a).lerp(V(...b), u);
  const haelt = (M, s, p, fi, fa, art, v = 1) => { const A = M.A[s > 0 ? 1 : 0], q = V(s * .215, .84, .07).lerp(p, v); A.set(V(s * .165, 1.345, -.005), q, V(0, -1, .12).lerp(fi, v), V(-s, 0, .2).lerp(fa, v), v > .4 ? art : 'locker', V(s * .7, -.8, -.4)); };
  const hm = (s, p, fi, fa, art, v = 1) => mia.A[s > 0 ? 1 : 0].set(V(s * .19, 1.37, 0), V(s * .235, .835, .05).lerp(p, v), V(0, -1, .15).lerp(fi, v), V(-s, 0, 0).lerp(fa, v), v > .4 ? art : 'locker', V(s * .5, -.6, -.6));
  const XA = -.50, XB = .34, ZK = -1.34, KU = V(-.08, .979, -.84);
  function setze(t) {
    const f = Math.min(Z.mund.k.length - 1, Math.round(t * FPS)), mu = Z.mund; let i = 0; while (i < E.length - 2 && t >= E[i + 1][0] - 1e-6) i++; const e = E[i], n = E[i + 1][0], u = kl((t - e[0]) / (n - e[0])), pan = i === 19 || i === 24 ? u : gl(0, 1, u);
    const cp = L3(e[1], e[3], pan), cz = L3(e[2], e[4], pan), D = V().subVectors(cz, cp), gier = Math.atan2(-D.x, -D.z), neig = Math.atan2(D.y, Math.hypot(D.x, D.z)); const lauf = (i === 19 ? 1 : 0) + (i === 24 ? .8 : 0), eile = im(t, 34, 48) ? 1 : .35;
    const st = [[0, .02], [16.0, .02], [17.05, .03], [21.42, .015], [22.55, .02], [23.3, .02], [36.35, .035], [36.72, .04], [47.22, .04], [55.75, .012]].reduce((a, [q, g]) => a + stoss(t, q, 6) * g, 0);
    cam.position.set(cp.x + .004 * wack(t, .9, 1) + lauf * .022 * Math.sin(t * 9.5), cp.y + .004 * Math.sin(t * 2.2) + lauf * .035 * Math.abs(Math.sin(t * 9.5)) + st * .5, cp.z); cam.rotation.set(neig + .006 * wack(t, .75, 2) + .006 * wack(t, 5.1, 3) * eile + st * .5, gier + .006 * wack(t, .62, 5) + .005 * wack(t, 4.3, 1) * eile, .008 * wack(t, .5, 7) + st * .4 + lauf * .012 * Math.sin(t * 9.5));
    const aussen = t > 45.05, off = gl(45.02, 45.4, t) * (1 - gl(46.72, 47.0, t));
    // Licht
    amb.intensity = aussen ? 1.55 : 1.5; sonne.intensity = t > 37.5 ? 1.9 : 0; spot.intensity = aussen ? 0 : 3.4; vorn.intensity = t < 37.5 ? .9 : .3; flurL.intensity = im(t, 35, 47.5) ? .55 : .2; vord.intensity = im(t, 37.5, 45.05) ? .8 : im(t, 45.05, 48.7) ? .12 : 0; aus.intensity = 0; schl2.intensity = im(t, 42.9, 44.1) ? .35 : 0; kLampe.intensity = 0; gesicht.intensity = 0; kameraL.intensity = 0;
    // Türen, Schlüssel, Auto
    tuer.rotation.y = 1.45 * off; griff.rotation.z = im(t, 39.55, 41.2) ? -.6 * Math.abs(Math.sin((t - 39.55) * 7)) : -.6 * fenster(t, 44.85, 45.35, .12); lam[0].rotation.y = lam[1].rotation.y = 0; schl[2].rotation.z = .05 * Math.sin(t * 2) + .3 * Math.exp(-Math.max(0, t - 43.55) * 3) * (t > 43.55 ? Math.sin(t * 16) : 0); schl[1].visible = t < 43.5; schl[1].rotation.z = .05 * Math.sin(t * 2.1);
    const an = gl(48.6, 49.75, t); auto.position.set(8.5 - 6.1 * (1 - (1 - an) ** 2), .03 * stoss(t, 49.7, 4), 12.05); auto.rotation.z = -.02 * stoss(t, 49.7, 3); raeder.forEach(w => { w.rotation.z = -auto.position.x / .3; });
    // ---------------- Mama A (links) und Mama B (rechts)
    const taucht = gl(22.42, 22.62, t) * (1 - gl(24.10, 24.38, t)), huepf = im(t, 24.1, 24.9) ? .06 * Math.sin(kl((t - 24.38) / .3) * PI) : 0;
    const hoch3 = gl(8.36, 8.52, t) * (1 - gl(9.4, 9.5, t)), zeigt = 1 - gl(1.80, 1.92, t), kippK = gl(31.15, 32.4, t) * (1 - gl(34.1, 34.2, t)), ernst = im(t, 29.2, 37), beug = gl(32.95, 33.45, t) * (1 - gl(34.2, 34.25, t));
    const fig = (M, w) => { // w: 0 = A, 1 = B
      let x = w ? XB : XA, y = -1.15 * taucht + huepf, z = ZK, r = 0, rx = 0, rz = 0, geh = 0, takt = 9; const s = w ? -1 : 1; let sichtbar = true;
      if (taucht > .5) { x += .10 * Math.sin(t * 17 + w); }
      z += .16 * beug; rx += .17 * beug;
      if (t >= 35.3 && t < 37.5) { const a = w ? 36.18 : 35.86, v = kl((t - 35.3) / (a - 35.3)), q = kl((t - a) / .50); r = -PI / 2; x = (w ? 2.0 - .62 * v : 1.95 - 1.05 * v) - .42 * gl(0, 1, q); z = w ? .62 : -.02; geh = q > 0 ? 0 : 1; takt = 13; rx = -1.52 * gl(0, 1, q); y = .34 * Math.sin(q * PI) + .15 * q + .05 * Math.max(0, stoss(t, a + .5, 6)); }
      if (t >= 37.5 && t < 45.05) { const auf = gl(41.55 + w * .0, 42.15, t), v = kl((t - 42.2) / .8); r = 0; x = w ? .30 : -.30; z = (w ? 1.75 : 1.95) + .75 * v; rx = -1.52 * (1 - auf); y = .15 * (1 - auf); geh = v > 0 && v < 1 ? .8 : 0; if (t > 42.92) z = w ? 2.9 : 3.1; }
      if (t >= 45.05 && t < 49.5) { const v = kl((t - 45.9) / 1.30); r = 0; x = w ? .165 : -.165; z = 2.0 + 2.90 * v; geh = v < 1 ? 1 : 0; takt = 13; rx = .13 * gl(47.10, 47.22, t); rz = s * -.05 * gl(47.1, 47.25, t); y = .0; }
      if (t >= 49.5) { const v = gl(60.35, 60.75, t); r = PI; x = .5 + s * .50 * v; z = 10.18; y = 0; geh = v > 0 && v < 1 ? .5 : 0; sichtbar = v > 0; }
      M.g.visible = sichtbar; M.g.position.set(x, y + geh * .025 * Math.abs(Math.sin(t * takt)), z); M.g.rotation.set(rx, r, rz + geh * .035 * Math.sin(t * takt), 'YXZ'); M.gang(t * takt + w * 1.2, geh * 1.2); { const q = geh * .20 * Math.sin(t * takt + w); M.ruh(-1, q); M.ruh(1, q); }
      // Blick: Anklage, Mia, Kuchen, Kamera
      const zuK = kl(wink(cam.position, M.g.position, r), -1.1, 1.1), zuA = s * 1.0; let gi = zuK, ne = 0, ro = 0, la = 1.1, so = 0, li = .18, by = .02; const mund = w ? Math.max(mu.d[f], mu.w[f]) : Math.max(mu.k[f], mu.w[f]);
      if (t < 1.92) { gi = zuK * .8 + s * .28 * Math.max(0, Math.sin(t * 5.2)); so = -1.5; la = 0; li = .10; ne = .02; ro = s * .06 * Math.sin(t * 13); }
      else if (t < 8.32) { gi = s * .15; ne = -.10; }
      else if (t < 9.5) { ne = -.10; la = 1.2; li = .06; gi = t > 9.12 ? s * .9 * gl(9.12, 9.3, t) : zuK; }
      else if (t < 14.72) { gi = w ? -.75 : .55; ne = -.22; la = w ? .3 : 1.3; so = w ? .7 : 0; }
      else if (t < 17.45) { if (w) { gi = -.55 * gl(15.0, 15.3, t); so = t < 16.2 ? 1.2 : .3; la = t > 17.1 ? 1.2 : 0; li = .04; } else { gi = .35; by = .30 * gl(16.05, 16.3, t) * (1 - gl(16.9, 17.05, t)); ne = .25 * gl(16.05, 16.3, t) * (1 - gl(16.95, 17.05, t)) - .12 * Math.max(0, stoss(t, 17.05, 7)); la = t < 16 ? 1.2 : 0; li = .04; } }
      else if (t < 18.92) { la = t > 18.75 ? 1.3 : 0; li = im(t, 17.62, 17.74) ? 1 : .24; ro = .16 * gl(17.8, 18.3, t); }
      else if (t < 22.3) { la = w ? 1.35 : 0; li = im(t, 21.40, 21.54) ? 1 : .10; if (!w) gi = .5; }
      else if (t < 29.2) { gi = im(t, 22.3, 22.45) ? s * .9 : zuK; la = t > 24.3 ? 1.35 : 0; li = im(t, 24.62, 24.74) ? 1 : .06; }
      else if (ernst) { la = t > 35.2 ? 0 : .0; li = .03; ro = .42 * kippK; ne = t > 35 ? .1 : -.04 + .26 * beug * -.4; so = t > 35.8 ? 1.3 : -.7 * gl(31, 32, t); if (t > 35.3) gi = 0; }
      else if (t < 45.05) { gi = 0; la = 1.35 * gl(42.1, 42.3, t); li = .02; so = -1; }
      else if (t < 49.5) { gi = 0; ne = .02; ro = s * .10 * gl(47.15, 47.3, t); la = t > 47.8 ? 1.3 : 0; so = t < 47.8 ? .9 : 0; li = im(t, 47.22, 47.45) ? .95 : .03; }
      else { gi = zuK * .7; la = 1.4; li = .02; ro = .42 * gl(60.75, 61.2, t); }
      M.k.set({ gier: gi, neig: ne + .012 * wack(t, .8, w * 3), roll: ro, by, lid: li, mund: kl(mund * 1.05), sorge: so, laech: la });
      // Arme
      if (t < 1.93) { const b = .035 * Math.max(0, Math.sin(t * 13 + w)); haelt(M, s, V(s * (.20 + b), w ? 1.30 : 1.47, .24), V(s, w ? .0 : .04, .10), V(0, -1, 0), 'zeig', zeigt); haelt(M, -s, V(-s * .24, 1.02, .16), V(s * .6, -.3, .1), V(s, 0, 0), 'greif'); }
      else if (t < 8.32) { for (const q of [-1, 1]) haelt(M, q, V(q * .17, 1.03, .34), V(-q * .3, -.1, 1), V(0, -1, 0), 'flach', w && im(t, 3.4, 6.52) ? 0 : 1); }
      else if (t < 9.5) { haelt(M, s, V(s * .24, 1.47, .22), V(0, 1, .1), V(0, 0, 1), 'zeig', hoch3); haelt(M, -s, V(-s * .17, 1.03, .34), V(s * .3, -.1, 1), V(0, -1, 0), 'flach'); }
      else if (!w && t < 14.72) { const v = gl(11.5, 12.25, t); for (const q of [-1, 1]) haelt(M, q, V(q * .22 + .42 * v, 1.17 - .13 * v, .34 + .06 * v), V(-q * .1, .1, 1), V(0, 1, .1), 'flach', 1 - gl(12.6, 12.9, t)); }
      else if (w && im(t, 14.72, 17.45)) { const v = gl(15.62, 15.95, t), a = gl(15.95, 16.12, t); haelt(M, -1, V(-.20, 1.20 - .16 * v, .36).lerp(V(-.42, 1.44, .40), a), V(-.4, .1, 1), V(0, a > .3 ? 1 : 1, 0), 'flach', gl(15.2, 15.6, t) * (1 - gl(16.9, 17.3, t))); }
      else if (!w && im(t, 15.9, 17.45)) for (const q of [-1, 1]) haelt(M, q, V(q * .30, 1.38, .25), V(q * .3, 1, .1), V(0, 0, 1), 'flach', gl(16.02, 16.25, t) * (1 - gl(17.1, 17.35, t)));
      else if (im(t, 24.0, 29.99)) haelt(M, -s, V(-s * .25, 1.42, .20), V(0, 1, .1), V(0, 0, 1), 'flach', gl(24.38, 24.6, t) * (1 - gl(26.9, 27.4, t)));
      else if (beug > 0) for (const q of [-1, 1]) haelt(M, q, V(q * .24, 1.12, .27), V(-q * .3, .1, 1), V(0, -1, .1), 'flach', beug);
      else if (im(t, 35.3, 37.5) && t > (w ? 36.18 : 35.86)) { const v = gl(0, .16, t - (w ? 36.18 : 35.86)), z2 = .10 * Math.sin(t * 24) * (1 - gl(36.8, 37.2, t)); for (const q of [-1, 1]) haelt(M, q, V(q * .42, 1.60 + z2 * q, .18), V(q * .4, 1, .1), V(0, 0, 1), 'flach', v); }
      else if (im(t, 42.2, 45.05) || im(t, 45.9, 49.5)) { const v = t < 45.05 ? gl(42.25, 42.6, t) : 1, g = gl(47.05, 47.22, t); for (const q of [-1, 1]) haelt(M, q, V(q * .15, 1.40, .48).lerp(V(q * (q === s ? .10 : .12), 1.30, .235), g), V(q * .15, 1, .35 - .35 * g), V(0, -.3 + .3 * g, 1), 'flach', q === s ? v * (1 - g) : v); }
      M.g.updateMatrixWorld(true);
    };
    fig(kM, 0); fig(dM, 1); zA.visible = t > 24; zB.visible = t > 21.42;
    // ---------------- Kuchen: wird hingestellt, fliegt, landet als Hut
    kuchen.visible = im(t, 11.44, 17.05); nuss.forEach(q => { q.visible = true; }); kuchen.rotation.set(0, 0, 0); if (t < 12.3) { kuchen.position.copy(kM.g.localToWorld(V(.38 * gl(11.5, 12.25, t), 1.185 - .13 * gl(11.5, 12.25, t), .43 + .07 * gl(11.5, 12.25, t)))); if (t > 12.25) kuchen.position.lerp(KU, 1); } else if (t < 15.95) kuchen.position.copy(KU); else { const q = kl((t - 15.95) / 1.10); kuchen.position.set(KU.x + (XA - KU.x) * q, KU.y + (1.79 - KU.y) * q + 3.0 * q * (1 - q) * .62, KU.z + (ZK - KU.z) * q); kuchen.rotation.set(0, 0, 0); kuchen.rotation.z = 3 * PI * q; kuchen.rotation.x = .5 * Math.sin(q * PI); }
    const hutAuf = (h, M, von, s) => { const q = kl((t - s) / .75); h.visible = im(t, von, 37.5); if (t < s) { h.position.copy(M.k.g.localToWorld(V(0, .175 + .03 * Math.max(0, stoss(t, 17.05, 5)), -.015))); M.k.g.getWorldQuaternion(h.quaternion); h.userData.p = null; } else { const x0 = M === kM ? .82 : 1.32, z0 = M === kM ? -.02 : .62; h.position.set(x0 - 1.0 * q, 1.75 * (1 - q * q) + .9 * q * (1 - q) + .06, z0 + .22 * q); h.rotation.set(4 * q, 0, 5.2 * q); if (q >= 1) h.rotation.set(0, 0, PI); } }; hutAuf(hA, kM, 17.05, 35.92); hutAuf(hB, dM, 24.0, 36.24);
    flug.forEach((g, k) => { const a = 22.62 + k * .125, q = (t - a) / .78; g.visible = q > 0 && q < 1; g.position.set(-.75 + 1.35 * hash(k + 3) + (hash(k + 9) - .5) * .5 * q, .85 + 4.0 * q * (1 - q) * (1.0 + .28 * hash(k)), -1.15 + .2 * hash(k + 5)); g.rotation.set(7 * q, k, 9 * q); });
    // ---------------- Tüte und Nüsse
    tuete.visible = t < 37.4; tuete.position.set(.74, .953, -.86); tuete.rotation.set(0, -.25, 0); nuesse.forEach((q, k) => { const a = 34.72 + .34 * hash(k + 40), d = .62, v = (t - a) / d; q.visible = t > a && t < 45; if (v < 0) return; const zx = -.1 + 1.75 * hash(k), zz = -.32 + 1.15 * hash(k + 77), x0 = .32, y0 = 1.28, z0 = .25; if (v < 1) q.position.set(x0 + (zx - x0) * v, y0 + (.024 - y0) * v * v + .12 * v * (1 - v), z0 + (zz - z0) * v); else { const w = 1 - Math.exp(-(v - 1) * 1.6); q.position.set(zx + .16 * (hash(k + 5) - .5) * w, .024 + .10 * Math.max(0, Math.sin(kl((v - 1) / .35) * PI)), zz + .16 * (hash(k + 6) - .5) * w); } });
    // ---------------- Mia
    let mx = -.05, my = 0, mz = .25, mr = PI, ml = 0, mg = null, mn = .10, lid = .12, so = 1, mro = 0; if (im(t, 34.22, 35.3)) mr = PI / 2; if (t >= 35.3) { mx = -.28; mz = 1.9 + 1.42 * Math.max(0, t - 37.5); mr = 0; ml = 1; } if (t > 39.3) { mx = -.72; mz = 4.75; ml = 0; mr = .4; } if (t > 45.05) { mx = .28; mz = 5.7 + 2.1 * (t - 45.05); mr = 0; ml = 1; } if (t > 46.25) { mx = .15; mz = 7.7; ml = 0; mr = PI + .1; } if (t > 48.72) mr = PI * (1 - gl(48.75, 49.2, t)) + .35; if (t > 51.7) { const v = kl((t - 51.75) / .85); mx = .5; mz = 7.55 + 1.86 * v; mr = 0; ml = v < 1 ? 1 : 0; } if (t > 54.25) { mx = 1.0; mz = 9.22; mr = -.80 - 1.15 * gl(56.85, 57.2, t) * (t < 57.5 ? 1 : 0); }
    mia.g.position.set(mx, ml * .04 * Math.abs(Math.sin(t * 12)), mz); mia.g.rotation.set(ml * .10, mr, 0, 'YXZ'); mia.gang(t * 12, ml); mg = ml ? 0 : kl(wink(cam.position, mia.g.position, mr), -1.1, 1.1);
    if (t < 3.5) { mg = (t < 2.3 ? .55 : t < 2.75 ? -.45 : .10) * 1; mg = .80 - .75 * gl(2.15, 2.40, t) + .75 * gl(2.65, 2.9, t) - .40 * gl(3.0, 3.2, t); mn = .12; lid = .03; } if (im(t, 6.5, 8.32)) { mg = .28 * Math.sin((t - 6.5) * 2.6); mn = .24; so = .1; lid = .22; } if (im(t, 12.95, 14.72)) { mg = 0; mn = -.02; lid = .02; } if (im(t, 25, 26.8)) { mg = mg * .7; mn = -.22 * gl(25.6, 26.2, t); lid = .12 + .45 * gl(25.5, 26.1, t); mro = .14 * gl(25.5, 26.1, t); } if (im(t, 34.2, 35.3)) { mg = .2; so = -1.4; mn = .06; lid = .1; } if (im(t, 52.5, 54.3)) { mn = .30; so = .3; lid = 1; } if (im(t, 54.25, 56.62)) { mg = -.1; mn = .25; so = .4; } if (im(t, 56.62, 57.5)) { const v = gl(56.85, 57.2, t); mg = mg * v + -.35 * (1 - v); mn = .12; lid = .02; so = 1.5; }
    mia.k.set({ gier: mg, neig: mn, roll: mro + .03 * wack(t, .7, 1), lid, mund: im(t, 56.9, 57.6) ? .35 : kl(mu.mia[f]), sorge: so, by: .04, laech: im(t, 51.7, 54.3) ? 1 : 0 }); { const w = ml * .24 * Math.sin(t * 12); mia.ruh(-1, w); mia.ruh(1, w); }
    if (t < 3.5) for (const q of [-1, 1]) hm(q, V(q * .10, 1.40, .20), V(-q * .3, 1, 0), V(0, 0, -1), 'greif'); if (im(t, 6.5, 8.32)) hm(1, V(.30, 1.42, .22), V(0, 1, .2), V(0, 0, 1), 'zeig', gl(6.55, 6.85, t)); if (im(t, 6.5, 8.32)) hm(-1, V(-.26, 1.05, .10), V(.6, -.3, .1), V(1, 0, 0), 'greif'); if (im(t, 12.95, 14.72)) hm(1, V(.16, 1.30 + .02 * Math.sin(t * 18), .46), V(-.2, -.12, 1), V(0, -1, 0), 'zeig', gl(12.95, 13.2, t)); if (im(t, 25, 26.8)) hm(-1, V(-.10, 1.58, .20), V(.5, 1, -.1), V(0, 0, -1), 'greif', gl(25.45, 25.8, t));
    if (im(t, 34.22, 35.3)) { const aus2 = gl(34.55, 34.78, t), p = V(0, 1.86, .05).lerp(V(0, 1.50, .52), aus2); for (const q of [-1, 1]) hm(q, p.clone().add(V(q * .10, 0, 0)), V(0, .6, .6), V(-q, 0, 0), 'greif'); mia.g.updateMatrixWorld(true); tuete.position.copy(mia.g.localToWorld(p.clone().add(V(0, -.02, .06)))); tuete.rotation.set(0, mr, 0, 'YXZ'); tuete.rotateX(2.3 * aus2); tuete.translateY(-.10); } else if (t > 35.3) tuete.visible = false;
    if (im(t, 51.7, 54.25)) { const v = gl(52.1, 52.55, t); for (const q of [-1, 1]) hm(q, V(q * .22, 1.36, .46), V(-q * .4, .2, 1), V(-q, 0, 0), 'flach', v); }
    // ---------------- Mama C am Auto
    cM.g.visible = t > 50; cM.g.position.set(.5, 0, 9.75); const cr2 = PI, druck = gl(52.3, 52.7, t) * (1 - gl(53.9, 54.2, t)); cM.g.rotation.set(.16 * druck, cr2, 0, 'YXZ'); cM.gang(0, 0); cM.ruh(-1); cM.ruh(1); const zc = kl(wink(cam.position, cM.g.position, cr2), -1, 1);
    cM.k.set({ gier: t < 51.7 ? zc * .7 : t < 54.25 ? .0 : t < 56.6 ? .35 : zc, neig: t < 51.7 ? 0 : t < 54.25 ? -.30 : t < 56.6 ? -.16 : 0, roll: t > 59.8 ? .42 * gl(60.75, 61.2, t) : t < 54.25 && t > 52.4 ? .14 : .03 * wack(t, .9, 2), lid: im(t, 51.45, 51.57) || im(t, 52.6, 54.1) ? 1 : t > 57.4 ? .03 : .22, mund: kl(mu.c[f]), sorge: t < 54 ? .4 : 0, laech: t > 59.88 ? 1.0 + .5 * gl(59.95, 60.6, t) : 1.15, by: .02 });
    if (t < 52.1) for (const q of [-1, 1]) haelt(cM, q, V(q * .50, 1.36, .24), V(q * .5, .3, .8), V(-q * .4, 0, 1), 'flach', gl(50.1, 50.5, t)); else if (t < 54.25) for (const q of [-1, 1]) haelt(cM, q, V(q * .46, 1.34, .26).lerp(V(q * .10, 1.06, .44), gl(52.1, 52.6, t)), V(-q * .7, .0, .5), V(0, -.1, -1), 'flach'); else haelt(cM, 1, V(.10, 1.17, .40), V(-.35, .55, .5), V(-.6, .1, .5), 'greif', t < 55.7 ? gl(54.2, 54.55, t) : 1);
    tafel.visible = t > 54.25; cM.g.updateMatrixWorld(true); tafel.position.copy(cM.g.localToWorld(V(.215, .84, .07).lerp(V(.06, 1.25, .49), t < 55.7 ? gl(54.2, 54.55, t) : 1))); tafel.rotation.set(0, PI, 0); tafel.rotateX(-.18); tafel.rotateZ(.05);
    // ---------------- Liste, Zettel, Handy, eigene Hände
    blatt.material.map = liste[t < 9.95 ? 0 : t < 18.92 ? 1 : 2]; blatt.visible = t < 22.8;
    const cr = V(1, 0, 0).applyQuaternion(cam.quaternion), cu = V(0, 1, 0).applyQuaternion(cam.quaternion), cv = V(0, 0, -1).applyQuaternion(cam.quaternion), pt = (a, b, c) => V().copy(cam.position).addScaledVector(cr, a).addScaledVector(cu, b).addScaledVector(cv, c); ich.visible = !!e[5];
    const hoch = fenster(t, 26.85, 30.4, .35) * (t < 30 ? 1 : 0) + (im(t, 57.5, 59.88) ? gl(57.3, 57.65, t) : 0), z0 = V(.30, -.62, .30).lerp(V(.105, -.115, .40), hoch); hy.visible = hoch > .01; hy.position.copy(pt(z0.x, z0.y, z0.z)); hy.quaternion.copy(cam.quaternion); hy.rotateX(-.16); hy.rotateZ(-.05 + .02 * Math.sin(t * 40) * (im(t, 26.9, 27.95) ? 1 : 0)); sm.map = t < 28.02 ? tR : tA; leiste.visible = false; hl.intensity = 0;
    const blattNah = im(t, 3.5, 6.52) || im(t, 9.5, 11.44) || im(t, 18.92, 21.08), ys = gier, rx = V(Math.cos(ys), 0, -Math.sin(ys)), vo = V(-Math.sin(ys), 0, -Math.cos(ys)), sb2 = (s, y, v) => V(cam.position.x, 0, cam.position.z).addScaledVector(rx, s).addScaledVector(vo, v).setY(cam.position.y - 1.56 + y), eigen = (s, hp, fi, fa, art) => iA[s > 0 ? 1 : 0].set(sb2(s * .19, 1.30, -.12), hp, fi, fa, art, V().copy(rx).multiplyScalar(s * (blattNah ? 1 : .8)).add(V(0, blattNah ? .12 : -.8, 0)));
    let R1 = [sb2(.27, .85, 0), V(0, -1, 0), V().copy(rx).negate(), 'locker'], R0 = [sb2(-.27, .85, 0), V(0, -1, -.1), V().copy(rx), 'locker']; zH.visible = false; schl3.visible = false; const weich = (R, p, fi, fa, art, v) => { R[0].lerp(p, v); R[1].lerp(fi, v); R[2].lerp(fa, v); if (v > .35) R[3] = art; };
    if (hy.visible) { R1 = [hy.position.clone().addScaledVector(cu, -.105).addScaledVector(cv, .030).addScaledVector(cr, .012), V().copy(cu).addScaledVector(cr, -.12), V().copy(cv).negate(), 'flach']; const tp = fenster(t, 27.55, 28.4, .28); if (tp > 0) { const zd = V().copy(cu).multiplyScalar(.45).addScaledVector(cr, .55).addScaledVector(cv, .55).normalize(); weich(R0, hy.position.clone().addScaledVector(cr, .028).addScaledVector(cu, -.064).addScaledVector(cv, -.022 - .02 * (1 - gl(27.85, 28.0, t))).addScaledVector(zd, -.182), zd, cv, 'zeig', tp); } }
    const tippe = (x, z, a, b) => { const v = fenster(t, a, b, .25), fi = V(-.25, -.62, -.74).normalize(), auf = .012 * Math.abs(Math.sin((t - a) * 6)); if (v > 0) weich(R1, V(x, .965 + auf, z).addScaledVector(fi, -.185), fi, V(-.2, -.7, .6), 'zeig', v); };
    if (im(t, 3.5, 6.52)) { tippe(.30 + .05 * gl(5.0, 5.6, t), -.73 + .02 * Math.sin(t * 5), 3.45, 6.9); } if (im(t, 9.5, 11.44)) tippe(.245 + .045 * Math.sin((t - 9.6) * 16), -.815, 9.3, 10.35);
    const note = (p, fi, fa, v) => { weich(R1, p, fi, fa, 'zeig', v); zH.visible = true; zH.position.copy(R1[0]).addScaledVector(V().copy(R1[1]).normalize(), .185).addScaledVector(V().copy(R1[2]).normalize(), .012); };
    if (im(t, 18.92, 21.08)) { const nimm = gl(19.55, 19.95, t), fi = V(-.15, -.55, -.80).normalize(), ziel = V(.50, .965, -.70).addScaledVector(fi, -.185).lerp(V(.40, 1.14, -.52), gl(20.0, 20.5, t)); weich(R1, ziel, fi, V(-.1, -.7, .6), 'zeig', gl(19.1, 19.55, t)); zH.visible = true; if (t < 20.0) { zH.position.set(.50, .960, -.72); zH.rotation.set(-PI / 2, 0, .05); } else { zH.position.copy(R1[0]).addScaledVector(fi, .16).addScaledVector(cv, -.03); zH.quaternion.copy(cam.quaternion); zH.rotateZ(.06); } }
    if (im(t, 21.08, 22.3)) { const v = gl(21.10, 21.40, t) * (1 - gl(21.62, 21.95, t)), kopf = dM.k.g.localToWorld(V(.02, .05, .150)), fi = V(-.35, 1, -.12).normalize(); weich(R1, kopf.clone().addScaledVector(fi, -.13).add(V(0, 0, .02)), fi, V(0, .1, -1), 'flach', Math.max(v, t < 21.4 ? .25 : 0)); if (t < 21.42) { zH.visible = true; zH.position.copy(R1[0]).addScaledVector(V().copy(R1[1]).normalize(), .15).addScaledVector(cv, .035); zH.quaternion.copy(cam.quaternion); } }
    if (im(t, 39.3, 41.3)) weich(R0, V(.355, 1.03 - .03 * Math.abs(Math.sin((t - 39.55) * 7)), 5.02).add(V(-.03, 0, -.02)), V(.5, .1, 1), V(0, -1, .2), 'greif', gl(39.3, 39.5, t)); if (im(t, 42.92, 44.1)) { const zug = gl(43.5, 43.85, t); weich(R0, V(.915, 1.50, 4.515).lerp(V(.78, 1.46, 4.42), zug), V(1, -.05, .1), V(0, 0, 1), 'greif', gl(43.0, 43.42, t)); schl3.visible = t > 43.5; schl3.position.copy(R0[0]).add(V(.05, -.09, .075)); schl3.rotation.set(0, -PI / 2, .15 * Math.sin(t * 14)); }
    if (im(t, 44.1, 45.05)) { const rein = gl(44.12, 44.4, t), dreh = gl(44.5, 44.72, t); schl3.visible = true; schl3.position.set(.395, .945, 5.08 + .035 * rein); schl3.rotation.set(0, PI, -1.4 * dreh, 'YXZ'); weich(R0, V(.36, .945, 4.93 + .035 * rein), V(.2, .05, 1), V(1, 0, 0).applyAxisAngle(V(0, 0, 1), -1.0 * dreh), 'greif', 1); }
    if (im(t, 46.25, 48.72)) { tuer.updateMatrixWorld(true); const g = tuer.localToWorld(V(.86, 1.05, .09)); weich(R0, g.add(V(0, 0, .10)), V(.2, .1, -1), V(0, -1, 0), 'greif', fenster(t, 46.3, 47.5, .25) * 0); weich(R1, tuer.localToWorld(V(.82, 1.05, .20)), V(-.2, .1, -1), V(0, -1, 0), 'greif', gl(46.3, 46.5, t) * (1 - gl(47.4, 47.7, t))); }
    iA[1].zeig(true); iA[0].zeig(true); eigen(1, ...R1); eigen(-1, ...R0); if (e[5] === 2) iA[0].zeig(false); if (blattNah && R1[3] === 'locker' || im(t, 22, 22.3)) iA[1].zeig(false); if (e[5] === 3) iA[1].zeig(false); messer.visible = false;
    post.uniforms.dunkel.value = .50 * gl(Z.karte - .05, Z.karte + .3, t); post.uniforms.zeit.value = f % 97;
  }
  return { bild(t) { setze(t); S.updateMatrixWorld(true); R.setRenderTarget(rt); R.render(S, cam); S.overrideMaterial = nm; const b = S.background; S.background = C(0x8080ff); R.shadowMap.autoUpdate = false; R.setRenderTarget(rn); R.render(S, cam); R.shadowMap.autoUpdate = true; S.overrideMaterial = null; S.background = b; R.setRenderTarget(null); R.render(ps, pc); return canvas.toDataURL('image/jpeg', .95).slice(23); }, ende: Z.ende };
}
