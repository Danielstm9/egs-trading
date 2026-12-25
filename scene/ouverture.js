// Ouverture : trois images rendues sous Blender. On entre dans chaque univers par le O du mot précédent.
(function () {
  'use strict';
  const sec = document.getElementById('voyage'), cv = document.getElementById('voyageCanvas'), ctx = cv.getContext('2d'), root = document.documentElement;
  // o : centre du point d'intérêt, en fraction de la largeur depuis le centre de l'image (y vers le bas) ; k : zoom du gros plan ; r : rayon du O
  const S = [
    { id: 'A', o: [-0.214, 0.097], k: 3.6, r: 0.036 },
    { id: 'B', o: [0.318, 0.056], k: 3.6, r: 0.026, pk: 0.76 },
    { id: 'C', o: [-0.269, 0.075], k: 3, r: 0, pk: 0.76 },
  ];
  const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ss = (p, a, b) => { const t = cl((p - a) / (b - a)); return t * t * (3 - 2 * t); };
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let W = 0, H = 0, D = 1, portrait = false, p = 0, drawn = -1, mx = 0, my = 0, sx = 0, sy = 0;
  const load = (src) => new Promise((ok, ko) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ko; i.src = src; });
  const src = (n) => (window.EGS_IMG && window.EGS_IMG[n]) || 'scene/img/' + n + '.jpg';

  // Dessine une scène ; t = 0 : vue entière, t = 1 : gros plan centré sur o, au-delà : on traverse
  function scene(q, zoom, foc) {
    const f = portrait ? q.pk || 1 : 1, s = { ...q, o: [q.o[0] * f, q.o[1] * f], k: q.k / f, r: q.r * f }; // cadrage plus large en portrait
    const im = portrait ? s.tall : s.wide, ar = im.height / im.width;
    const w0 = Math.max(W, H / ar), w = w0 * zoom;
    // glissement du centre vers le point d'intérêt, borné aux bords de l'image
    let cx = W / 2 - s.o[0] * w * foc + sx * W * 0.012, cy = H / 2 - s.o[1] * w * foc + sy * W * 0.008;
    cx = cl(cx, W - w / 2, w / 2); cy = cl(cy, H - w * ar / 2, w * ar / 2);
    ctx.drawImage(im, cx - w / 2, cy - w * ar / 2, w, w * ar);
    const a = cl((zoom - 1.15) / 0.5);
    if (a > 0 && s.close) { // gros plan net, superposé exactement au même endroit
      const iw = w / s.k, ih = iw * s.close.height / s.close.width; ctx.globalAlpha = a;
      ctx.drawImage(s.close, cx + s.o[0] * w - iw / 2, cy + s.o[1] * w - ih / 2, iw, ih); ctx.globalAlpha = 1;
    }
    return { x: cx + s.o[0] * w, y: cy + s.o[1] * w, r: s.r * w };
  }
  const zoomIn = (t, m) => Math.exp(Math.log(m) * t);

  function draw() {
    ctx.setTransform(D, 0, 0, D, 0, 0); ctx.clearRect(0, 0, W, H);
    const m = portrait ? 2.4 : 1;
    const pass = (from, to, a, b) => { // on plonge dans le O de « from », qui s'ouvre sur « to »
      const t = ss(p, a, b), g = scene(from, zoomIn(t, 9 * m), Math.min(1, t * 2.2));
      const open = ss(p, a + (b - a) * 0.3, b);
      if (open > 0) {
        const R = g.r + open * open * Math.hypot(W, H) * 1.05;
        ctx.save(); ctx.beginPath(); ctx.arc(g.x, g.y, Math.max(1, open < 0.08 ? g.r * open / 0.08 : R), 0, 7); ctx.clip(); scene(to, 2.6, 1); ctx.restore();
      }
    };
    if (p < 0.24) { const t = 1 - ss(p, 0.02, 0.22); scene(S[0], zoomIn(t, 3.3 * (portrait ? 0.9 : 1)), Math.min(1, t * 1.6)); }
    else if (p < 0.34) scene(S[0], 1, 0);
    else if (p < 0.46) pass(S[0], S[1], 0.34, 0.46);
    else if (p < 0.58) { const t = 1 - ss(p, 0.46, 0.58); scene(S[1], zoomIn(t, 2.6), Math.min(1, t * 1.6)); }
    else if (p < 0.68) scene(S[1], 1, 0);
    else if (p < 0.80) pass(S[1], S[2], 0.68, 0.80);
    else { const t = 1 - ss(p, 0.80, 0.95); scene(S[2], zoomIn(t, 2.6), Math.min(1, t * 1.6)); }
  }
  const caps = [...sec.querySelectorAll('[data-from]')], dots = [...sec.querySelectorAll('[data-step]')], bar = sec.querySelector('.voyage__bar i');
  function ui() {
    caps.forEach((c) => c.classList.toggle('on', p >= +c.dataset.from && p < +c.dataset.to));
    const st = p < 0.42 ? 0 : p < 0.76 ? 1 : 2; dots.forEach((d, i) => d.classList.toggle('on', i === st)); bar.style.transform = `scaleX(${p})`;
    root.classList.toggle('voyage-day', p > 0.43 && p < 0.76);
  }
  function size() {
    const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return;
    W = w; H = h; D = Math.min(devicePixelRatio || 1, 2); cv.width = W * D; cv.height = H * D; portrait = W / H < 1; drawn = -1;
  }
  const inV = () => root.classList.toggle('in-voyage', sec.getBoundingClientRect().bottom > 80);
  const target = () => { const r = sec.getBoundingClientRect(); return cl(-r.top / Math.max(1, r.height - innerHeight)); };
  Promise.all(S.map(async (s) => { [s.wide, s.tall, s.close] = await Promise.all([load(src(s.id)), load(src(s.id + 'p')), load(src(s.id + 'i'))]); })).then(() => {
    size(); new ResizeObserver(size).observe(cv); inV(); addEventListener('scroll', inV, { passive: true });
    if (reduce) root.classList.add('voyage-static');
    else sec.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; mx = 0.5 - e.clientX / innerWidth; my = 0.5 - e.clientY / innerHeight; }, { passive: true });
    p = reduce ? 0.28 : target(); let last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!reduce) { p += (target() - p) * (1 - Math.exp(-dt * 7)); sx += (mx - sx) * dt * 3; sy += (my - sy) * dt * 3; }
      const key = p + sx * 0.1 + sy * 0.07; if (Math.abs(key - drawn) > 1e-5) { drawn = key; draw(); ui(); }
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop); sec.classList.add('voyage--ready');
  }).catch(() => sec.classList.add('voyage--fallback'));
})();
