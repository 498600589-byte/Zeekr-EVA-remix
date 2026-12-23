'use strict';

(() => {
  const TAU = Math.PI * 2;
  const emblem = new Path2D(
    'M0 37 C-12 17 -23 22 -34 28 C-44 10 -57 10 -67 14 ' +
    'C-69 1 -79 -3 -91 -5 C-85 -20 -69 -31 -52 -35 ' +
    'C-54 -23 -46 -16 -33 -18 L-15 -21 L-9 -33 L-5 -23 ' +
    'Q0 -25 5 -23 L9 -33 L15 -21 L33 -18 C46 -16 54 -23 52 -35 ' +
    'C69 -31 85 -20 91 -5 C79 -3 69 1 67 14 C57 10 44 10 34 28 ' +
    'C23 22 12 17 0 37 Z'
  );

  function drawEmblem(ctx, {x = 224, y = 192, scale = 1, opacity = 1} = {}) {
    if (opacity <= 0 || scale <= 0) return;
    ctx.save();
    ctx.translate(x, y);
    ctx.scale(scale, scale);
    ctx.globalAlpha *= Math.min(1, opacity);

    const halo = ctx.createRadialGradient(0, 0, 45, 0, 0, 153);
    halo.addColorStop(0, 'rgba(225, 150, 38, .2)');
    halo.addColorStop(.62, 'rgba(225, 150, 38, .055)');
    halo.addColorStop(1, 'rgba(225, 150, 38, 0)');
    ctx.fillStyle = halo;
    ctx.fillRect(-153, -153, 306, 306);

    const gold = ctx.createLinearGradient(0, -56, 0, 56);
    gold.addColorStop(0, '#ffda80');
    gold.addColorStop(.53, '#f9c35e');
    gold.addColorStop(1, '#c78730');
    ctx.beginPath();
    ctx.ellipse(0, 0, 103, 53, 0, 0, TAU);
    ctx.fillStyle = gold;
    ctx.fill();
    ctx.strokeStyle = '#ffd98a';
    ctx.lineWidth = 1.8;
    ctx.stroke();

    ctx.beginPath();
    ctx.ellipse(0, 0, 97, 47, 0, 0, TAU);
    ctx.strokeStyle = '#17110d';
    ctx.lineWidth = 3;
    ctx.stroke();
    ctx.fillStyle = '#090b10';
    ctx.fill(emblem);
    ctx.restore();
  }

  const routes = [
    // The closer passes sweep through the upper-left and lower-right corners.
    {points:[[-40,104],[61,94],[85,75],[166,-40]], period:4.5, offset:.27, size:1.49, flap:2.75},
    {points:[[481,263],[409,300],[377,349],[294,424]], period:5.15, offset:.43, size:1.43, flap:3.0},
    {points:[[486,95],[376,115],[347,39],[284,-36]], period:5.9, offset:.70, size:1.20, flap:3.35},
    {points:[[-34,292],[58,282],[127,357],[205,423]], period:5.6, offset:.07, size:1.20, flap:3.55},
    {points:[[137,-37],[218,75],[323,67],[481,21]], period:6.5, offset:.22, size:.98, flap:3.45},
    {points:[[338,418],[285,320],[132,312],[-34,354]], period:6.9, offset:.39, size:1.04, flap:3.65},
  ];
  const cycle = value => ((value % 1) + 1) % 1;
  const limit = value => Math.max(0, Math.min(1, value));
  const ease = value => { const t = limit(value); return t * t * (3 - 2 * t); };

  function position(route, t) {
    const [a, b, c, d] = route.points;
    const u = 1 - t;
    return [0, 1].map(i => u ** 3 * a[i] + 3 * u ** 2 * t * b[i] + 3 * u * t ** 2 * c[i] + t ** 3 * d[i]);
  }

  function flightSilhouette(ctx, x, y, angle, size, flap, opacity, intro, ink = 0) {
    // Broad downstroke and a narrower upstroke, with two scallops on each wing.
    const span = 17.8 + 2.7 * flap;
    const tip = -3.8 - flap * 8.8;
    const knuckle = -2.7 - flap * 4.1;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(angle);
    ctx.scale(size, size);
    ctx.globalAlpha *= opacity;
    ctx.lineJoin = 'round';
    ctx.beginPath();
    ctx.moveTo(0, 7.3);
    ctx.quadraticCurveTo(-3.5, 2.6, -6.5, 5.0);
    ctx.quadraticCurveTo(-7.4, .6 + tip * .18, -11.6, 2.5 + tip * .24);
    ctx.quadraticCurveTo(-12.1, -2.0 + tip * .45, -span, tip);
    ctx.quadraticCurveTo(-span * .63, tip - 4.7, -10.3, knuckle);
    ctx.quadraticCurveTo(-7.1, knuckle - .2, -3.5, -1.8);
    ctx.lineTo(-2.45, -6.0);
    ctx.lineTo(-.95, -3.6);
    ctx.quadraticCurveTo(0, -4.0, .95, -3.6);
    ctx.lineTo(2.45, -6.0);
    ctx.lineTo(3.5, -1.8);
    ctx.quadraticCurveTo(7.1, knuckle - .2, 10.3, knuckle);
    ctx.quadraticCurveTo(span * .63, tip - 4.7, span, tip);
    ctx.quadraticCurveTo(12.1, -2.0 + tip * .45, 11.6, 2.5 + tip * .24);
    ctx.quadraticCurveTo(7.4, .6 + tip * .18, 6.5, 5.0);
    ctx.quadraticCurveTo(3.5, 2.6, 0, 7.3);
    ctx.closePath();
    ctx.fillStyle = ink ? `rgb(${14-5*ink},${12-ink},${18-2*ink})` : '#0e0c12';
    ctx.strokeStyle = ink ? `rgba(${255-177*ink},${204-147*ink},${67-31*ink},${1-.38*ink})` : '#ffcc43';
    ctx.lineWidth = 1.28 - .30 * ink;
    ctx.shadowColor = `rgba(255,187,51,${.55*(1-ink)})`;
    ctx.shadowBlur = (intro ? 6 : 4) * (1 - ink);
    ctx.fill();
    ctx.stroke();

    ctx.shadowBlur = 0;
    ctx.lineCap = 'round';
    ctx.strokeStyle = `rgba(255,224,132,${.43-.38*ink})`;
    ctx.lineWidth = .52;
    for(const side of [-1, 1]) {
      ctx.beginPath();
      ctx.moveTo(side * 3.7, -.8);
      ctx.quadraticCurveTo(side * 9.5, knuckle - 1.4, side * 12.9, tip - 1.1);
      ctx.moveTo(side * 8.7, knuckle);
      ctx.quadraticCurveTo(side * 9.4, knuckle + 1.5, side * 10.3, 1.35 + tip * .20);
      ctx.stroke();
    }
    ctx.restore();
  }

  function drawFlyer(ctx, {x=224, y=192, size=1, angle=0, flap=0, opacity=1, ink=0} = {}) {
    if (![x, y, size, angle, flap, opacity, ink].every(Number.isFinite) || size <= 0 || opacity <= 0) return;
    flightSilhouette(ctx, x, y, angle, size, Math.max(-1, Math.min(1, flap)), limit(opacity), false, limit(ink));
  }

  function spread(index, base) {
    let fraction = 1;
    let result = 0;
    while(index > 0) {
      fraction /= base;
      result += fraction * (index % base);
      index = Math.floor(index / base);
    }
    return result;
  }

  const roostCache = new Map();

  /** Sample the existing black emblem at identity scale, centered on 0,0. */
  function roost(count) {
    if (!Number.isSafeInteger(count) || count < 1) return [];
    if (!roostCache.has(count)) {
      const ctx = document.createElement('canvas').getContext('2d');
      const candidates = [];
      for (let i = 1; candidates.length < count * 12; i++) {
        const x = -91 + 182 * spread(i, 2);
        const y = -35 + 72 * spread(i, 3);
        if (ctx.isPointInPath(emblem, x, y)) candidates.push({x, y, distance:x*x+y*y});
      }

      // Pick the point farthest from every location already taken. This gives
      // both wings an even spread without random changes on replay.
      const points = [[0, 0]];
      while (points.length < count) {
        let farthest = candidates[0];
        for (const point of candidates) {
          if (point.distance > farthest.distance) farthest = point;
        }
        points.push([farthest.x, farthest.y]);
        for (const point of candidates) {
          const dx = point.x - farthest.x, dy = point.y - farthest.y;
          point.distance = Math.min(point.distance, dx*dx+dy*dy);
        }
      }
      roostCache.set(count, points);
    }
    return roostCache.get(count).map(([x,y]) => [x,y]);
  }

  function trail(ctx, route, phase, opacity, visible) {
    const start=Math.max(0, phase - .15);
    if (start === phase) return;
    ctx.save();
    const inheritedAlpha = ctx.globalAlpha;
    ctx.lineCap = 'round';
    ctx.strokeStyle = '#ffbd45';
    let previous = position(route, start);
    for(let i=1; i<=6; i++) {
      const progress = i / 6;
      const current = position(route, start + (phase - start) * progress);
      const alpha = Math.min(visible(...previous, 4), visible(...current, 4));
      if (alpha > 0) {
        ctx.globalAlpha = inheritedAlpha * opacity * alpha * progress ** 1.7 * .40;
        ctx.lineWidth = .55 + progress * 1.0;
        ctx.beginPath();
        ctx.moveTo(...previous);
        ctx.lineTo(...current);
        ctx.stroke();
      }
      previous = current;
    }
    ctx.restore();
  }

  /** Time is in seconds. occlusion returns the visible share at a center/radius. */
  function drawBats(ctx, time, {intro = false, strength = 1, occlusion = null} = {}) {
    if (!Number.isFinite(time) || strength <= 0) return;
    const visibility = Math.min(1, strength);
    const visible = typeof occlusion === 'function' ? (x,y,r) => {
      const value=occlusion(x,y,r);
      return Number.isFinite(value) ? limit(value) : 1;
    } : () => 1;
    const foreground = [];
    for (const route of routes) {
      const phase = cycle(time / (route.period * (intro ? .82 : 1)) + route.offset);
      const [x, y] = position(route, phase);
      const [nextX, nextY] = position(route, Math.min(1, phase + .015));
      const angle = Math.atan2(nextY - y, Math.abs(nextX - x) + 3) * .34;
      const flap = Math.sin(TAU * (time * route.flap + route.offset));
      const size = route.size * (intro ? 1.10 : 1) * (.91 + .12 * Math.sin(Math.PI * phase));
      const edge = Math.min(x-16*size,448-x-16*size,y-8*size,384-y-8*size);
      const opacity = ease(phase / .19) * ease((1 - phase) / .23) * ease((edge+15)/28) * visibility * (.64 + .24 * route.size);
      if (opacity <= .006) continue;
      let clipped = opacity * visible(x, y, 23 * size);
      // Dim a farther bat before its outline merges with a nearer one.
      for(const [cx,cy,r,a] of foreground) {
        const gap = Math.hypot(x-cx, (y-cy)*1.5) - (size+r)*17;
        clipped *= 1 - ease(a/.6) * (1-ease(gap/24));
      }
      foreground.push([x,y,size,clipped]);
      trail(ctx, route, phase, clipped, visible);
      if (clipped > .006) flightSilhouette(ctx, x, y, angle, size, flap, clipped, intro);
    }
  }

  window.evaBatEffects = {drawBats, drawEmblem, drawFlyer, roost};
})();
