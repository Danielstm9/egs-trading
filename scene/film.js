// Ouverture en quatre écrans : vue d'ensemble, usine, documents, clients.
// Un geste (ou le bouton) passe à l'écran suivant ; entre deux gestes, la maquette vit toute seule.
(function () {
  'use strict';
  const sec = document.getElementById('voyage'), cv = document.getElementById('voyageCanvas'), ctx = cv.getContext('2d'), root = document.documentElement;
  // Suites d'images : o vue d'ensemble, t approche de l'usine, f usine, g plongée sur le toit d'EGS, b clients
  const N = { o: 80, t: 28, f: 40, g: 30, b: 80 }, A = {}; let TOTAL = 0; for (const k in N) { A[k] = TOTAL; TOTAL += N[k]; }
  const FPS = 16, TFPS = 22, DEAL_S = 11, OUVRE = 0.9, BLEND = 0.22; // vitesses et durées
  const deal = window.EGS_DEAL, cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), ease = (t) => t * t * (3 - 2 * t);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, tall = () => innerWidth / innerHeight < 1.05;
  let W = 0, H = 0, D = 1, set = '', im = [], gen = 0, drawn = '';

  // Chargement du plus grossier au plus fin, la vue d'ensemble d'abord
  function fetchSet(name) {
    set = name; im = new Array(TOTAL); const g = ++gen, todo = [], seen = new Set();
    const add = (k, s) => { for (let i = 0; i < N[k]; i += s) if (!seen.has(A[k] + i)) { seen.add(A[k] + i); todo.push(A[k] + i); } };
    for (const s of [16, 4, 1]) add('o', s); for (const s of [8, 4, 2, 1]) for (const k in N) add(k, s);
    let k = 0, ok = 0, bad = 0; const need = 5;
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
  const near = (k, f) => { const a = A[k], n = N[k], c = cl(Math.floor(f), 0, n - 1); for (let d = 0; d < n; d++) { if (c - d >= 0 && im[a + c - d]) return a + c - d; if (c + d < n && im[a + c + d]) return a + c + d; } return -1; };
  function paint(i) {
    if (i < 0) return; const x = im[i], s = Math.max(W / x.width, H / x.height), w = x.width * s, h = x.height * s;
    ctx.drawImage(x, (W - w) / 2, (H - h) * (set === 'P' ? 1 : 0.5), w, h);
  }

  // État : ce qui joue (k), depuis quand (t), dans quel sens, et l'image quittée pour le fondu
  let but = 0, pose = 0, jeu = { k: 'o', t: 0, sens: 1 }, avant = null, dt_ = 0, dealT = 0;
  const VUE = ['o', 'f', 'deal', 'b'];
  const index = () => jeu.k === 'deal' ? -1 : near(jeu.k, jeu.sens > 0 ? (jeu.boucle ? (jeu.t * FPS) % N[jeu.k] : jeu.t * TFPS) : N[jeu.k] - 1 - jeu.t * TFPS);
  function lance(k, o) { avant = { i: index(), deal: jeu.k === 'deal' }; dt_ = 0; jeu = Object.assign({ k, t: 0, sens: 1 }, o); }
  function arrive(p) {
    const k = VUE[p]; pose = p;
    if (k === 'deal') return lance('deal', { entree: 'fondu' });
    lance(k, { boucle: true, t: jeu.k === 't' && k === 'f' ? N.t / FPS : 0, entree: jeu.k === 'deal' && k === 'b' ? 'cercle' : 'fondu' });
  }
  function vers(p) {
    if (jeu.passage !== undefined) { if (jeu.passage === p) return; }
    const d = pose; if (p === d && jeu.passage === undefined) return;
    if (d === 0 && p === 1) lance('t', { passage: 1 }); else if (d === 1 && p === 0) lance('t', { passage: 0, sens: -1 });
    else if (d === 1 && p === 2) { dealT = 0; lance('g', { passage: 2 }); } else if (d === 2 && p === 1) lance('g', { passage: 1, sens: -1 });
    else { if (p === 2) dealT = d === 3 ? 1 : 0; arrive(p); }
  }
  function draw(dt) {
    jeu.t += dt; dt_ += dt;
    if (jeu.passage !== undefined && jeu.t * TFPS >= N[jeu.k]) arrive(jeu.passage);
    const cercle = jeu.entree === 'cercle' && dt_ < OUVRE, inDeal = jeu.k === 'deal' || cercle, q = cl(dt_ / BLEND);
    if (jeu.k === 'deal') dealT = Math.min(1, dealT + dt / DEAL_S);
    deal.el.classList.toggle('on', inDeal || (avant && avant.deal && q < 1)); root.classList.toggle('in-deal', inDeal);
    const hole = inDeal ? deal.draw(cercle ? 1 : dealT) : null; if (cercle) dealT = 1;
    cv.style.zIndex = cercle ? 2 : ''; deal.el.style.opacity = jeu.k === 'deal' && q < 1 && !(avant && avant.deal) ? ease(q) : (!inDeal && avant && avant.deal && q < 1 ? 1 - ease(q) : '');
    ctx.setTransform(D, 0, 0, D, 0, 0); ctx.globalAlpha = 1;
    if (jeu.k === 'deal') { if (q < 1 && avant) paint(avant.i); drawn = ''; return; }
    const i = index();
    if (cercle) { const c = dt_ / OUVRE; ctx.clearRect(0, 0, W, H); ctx.save(); ctx.beginPath(); ctx.arc(hole.x, hole.y, hole.r * cl(c * 5) + c * c * Math.hypot(W, H) * 1.05, 0, 7); ctx.clip(); paint(i); ctx.restore(); drawn = ''; return; }
    if (q < 1 && avant && avant.i >= 0) { paint(avant.i); ctx.globalAlpha = ease(q); paint(i); ctx.globalAlpha = 1; drawn = ''; return; }
    const key = i + '|' + W + 'x' + H + set; if (key !== drawn) { drawn = key; paint(i); }
  }

  const pas = [...sec.querySelectorAll('.pas')], crans = [...sec.querySelectorAll('.cran')];
  const lit = () => { const r = sec.getBoundingClientRect(); root.classList.toggle('in-voyage', r.bottom > 80); return cl(Math.round(-r.top / innerHeight), 0, 3); };
  sec.querySelectorAll('[data-suite]').forEach((b) => b.addEventListener('click', () => crans[Math.min(3, but + 1)].scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' })));
  function size() {
    const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return;
    W = w; H = h; D = Math.max(1, Math.min(devicePixelRatio || 1, 2, 1920 / Math.max(w, h))); cv.width = W * D; cv.height = H * D; drawn = '';
    const want = tall() ? 'P' : 'L'; if (set && want !== set) fetchSet(want).catch(() => {});
  }
  fetchSet(tall() ? 'P' : 'L').then(() => {
    size(); new ResizeObserver(size).observe(cv); pose = but = lit(); jeu = { k: VUE[pose], t: 0, sens: 1, boucle: VUE[pose] !== 'deal' };
    let last = performance.now();
    const loop = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000); last = now; but = lit();
      if (reduce) { if (but !== pose) { pose = but; jeu = { k: VUE[pose], t: 0, sens: 1, boucle: true }; dealT = 1; avant = null; } }
      else vers(but);
      const visible = sec.getBoundingClientRect().bottom > 0; if (W && visible) draw(reduce ? 0 : dt);
      const la = jeu.passage === undefined ? pose : -1; pas.forEach((p) => p.classList.toggle('on', +p.dataset.pas === la)); root.classList.toggle('in-dive', jeu.k === 'g' || (root.classList.contains('in-deal') && jeu.k !== 'b'));
      requestAnimationFrame(loop);
    };
    requestAnimationFrame(loop); sec.classList.add('voyage--ready');
  }).catch(() => sec.classList.add('voyage--fallback'));
})();
