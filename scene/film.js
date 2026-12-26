// Film d'ouverture : images calculées sous Blender, déroulées par le défilement de la page.
// Sept plans : chargement, départ, autoroute, documents, autoroute, arrivée à quai, déchargement.
(function () {
  'use strict';
  const sec = document.getElementById('voyage'), cv = document.getElementById('voyageCanvas'), ctx = cv.getContext('2d'), root = document.documentElement;
  const DEAL = 3;                           // plan joué dans la page (documents), sans images
  const N = [52, 45, 40, 74, 40, 58, 68];       // durée des plans
  const CUT = ['fondu', 'fondu', 'cercle', 'cercle', 'fondu', 'fondu']; // passage vers le plan suivant
  const LAP = 8;                            // images de recouvrement pendant un passage
  const STEP = +sec.dataset.step || 1;      // 2 : seule une image sur deux est fournie
  const first = [], start = []; let n = 0, t0 = 0;
  N.forEach((k, i) => { first.push(n); start.push(t0); if (i !== DEAL) n += k; t0 += k - LAP; });
  const TOTAL = n, END = t0 + LAP - 1;
  const deal = window.EGS_DEAL;
  const cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = (t) => t * t * (3 - 2 * t);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const tall = () => sec.dataset.sets !== 'L' && innerWidth / innerHeight < 0.8; // data-sets="L" : pas de version portrait
  let W = 0, H = 0, D = 1, set = '', im = [], T = 0, drawn = '', gen = 0;

  // Chargement du plus grossier au plus fin : le film est jouable tout de suite, puis s'affine
  function fetchSet(name) {
    set = name; im = new Array(TOTAL); const g = ++gen, todo = [], seen = new Set();
    for (const s of [16, 8, 4, 2, 1]) if (s >= STEP) N.forEach((k, j) => { if (j !== DEAL) for (let i = first[j]; i < first[j] + k; i += s) if (!seen.has(i)) { seen.add(i); todo.push(i); } });
    let k = 0, ok = 0, bad = 0; const need = Math.ceil(TOTAL / 16);
    return new Promise((ready, fail) => {
      const next = () => {
        if (g !== gen || k >= todo.length) return;
        const i = todo[k++], x = new Image(); x.decoding = 'async';
        x.onload = () => { if (g !== gen) return; im[i] = x; drawn = ''; if (++ok === need) ready(); next(); };
        x.onerror = () => { if (g !== gen) return; if (++bad > 8 && ok < need) fail(); next(); };
        x.src = 'scene/film/' + name + '/' + String(i).padStart(3, '0') + '.webp';
      };
      for (let c = 0; c < 8; c++) next();
    });
  }
  // Image chargée la plus proche, sans jamais sortir du plan
  function frame(shot, f) {
    const a = first[shot], b = a + N[shot] - 1, c = cl(Math.round(a + f), a, b);
    for (let d = 0; d < N[shot]; d++) { if (c - d >= a && im[c - d]) return c - d; if (c + d <= b && im[c + d]) return c + d; }
    return -1;
  }
  function paint(i) {
    if (i < 0) return; const x = im[i], s = Math.max(W / x.width, H / x.height), w = x.width * s, h = x.height * s;
    ctx.drawImage(x, (W - w) / 2, (H - h) / 2, w, h);
  }
  function draw() {
    let s = 0; while (s < N.length - 1 && T >= start[s + 1]) s++;
    const q = s ? cl((T - start[s]) / LAP) : 1, inDeal = s === DEAL || (s === DEAL + 1 && q < 1);
    deal.el.classList.toggle('on', inDeal); root.classList.toggle('in-deal', inDeal);
    const hole = inDeal ? deal.draw(cl((T - start[DEAL]) / (N[DEAL] - LAP))) : null;
    cv.style.zIndex = s === DEAL + 1 && q < 1 ? 2 : ''; // la route s'ouvre par-dessus, à travers le O
    deal.el.style.clipPath = s === DEAL && q < 1 ? `circle(${q * q * Math.hypot(W, H) * 0.52}px at 50% 50%)` : '';
    if (s === DEAL && q >= 1) { drawn = ''; return; }
    const cur = s === DEAL ? -1 : frame(s, T - start[s]), prev = q < 1 && s - 1 !== DEAL ? frame(s - 1, T - start[s - 1]) : -1;
    const key = cur + '|' + prev + '|' + q.toFixed(3) + '|' + W + 'x' + H; if (key === drawn) return; drawn = key;
    ctx.setTransform(D, 0, 0, D, 0, 0); ctx.globalAlpha = 1;
    if (q >= 1) return paint(cur);
    if (s === DEAL) return paint(prev);
    if (s === DEAL + 1) { ctx.clearRect(0, 0, W, H); ctx.save(); ctx.beginPath(); ctx.arc(hole.x, hole.y, hole.r * cl(q * 5) + q * q * Math.hypot(W, H) * 1.05, 0, 7); ctx.clip(); paint(cur); ctx.restore(); return; }
    paint(prev);
    if (CUT[s - 1] === 'fondu') { ctx.globalAlpha = ease(q); paint(cur); ctx.globalAlpha = 1; return; }
    ctx.save(); ctx.beginPath(); ctx.arc(W / 2, H / 2, Math.max(0.5, q * q * Math.hypot(W, H) * 0.52), 0, 7); ctx.clip(); paint(cur); ctx.restore();
  }
  const caps = [...sec.querySelectorAll('[data-from]')], dots = [...sec.querySelectorAll('[data-step]')], bar = sec.querySelector('.voyage__bar i');
  const marks = [start[2] + 4, start[3] + 4, start[4] + 4, start[5] + 4];
  function ui() {
    caps.forEach((c) => c.classList.toggle('on', T >= +c.dataset.from && T < +c.dataset.to));
    const k = marks.filter((m) => T >= m).length; dots.forEach((d, i) => d.classList.toggle('on', i === k)); bar.style.transform = `scaleX(${T / END})`;
  }
  function size() {
    const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return;
    W = w; H = h; D = Math.min(devicePixelRatio || 1, 2, 1920 / Math.max(w, h)); D = Math.max(D, 1); cv.width = W * D; cv.height = H * D; drawn = '';
    const want = tall() ? 'P' : 'L'; if (set && want !== set) fetchSet(want).catch(() => {});
  }
  const inV = () => root.classList.toggle('in-voyage', sec.getBoundingClientRect().bottom > 80);
  const target = () => { const r = sec.getBoundingClientRect(); return cl(-r.top / Math.max(1, r.height - innerHeight)) * END; };
  fetchSet(tall() ? 'P' : 'L').then(() => {
    size(); new ResizeObserver(size).observe(cv); inV(); addEventListener('scroll', inV, { passive: true });
    if (reduce) root.classList.add('voyage-static');
    T = reduce ? 30 : target(); let last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (!reduce) { const g = target(); T += (g - T) * (1 - Math.exp(-dt * 8)); if (Math.abs(g - T) < 0.02) T = g; }
      if (W) { draw(); ui(); } requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop); sec.classList.add('voyage--ready');
  }).catch(() => sec.classList.add('voyage--fallback'));
})();
