// Ouverture : travelling dans l'entrepôt, image par image selon le défilement ; puis la scène Structuration.
(function () {
  'use strict';
  const root = document.documentElement, sec = document.getElementById('entrepot'), cv = document.getElementById('entrImage'), ctx = cv.getContext('2d'), st = document.getElementById('structuration'), deal = window.EGS_DEAL;
  const N = 97, reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cl = (v) => Math.min(1, Math.max(0, v)), doux = (t) => t * t * (3 - 2 * t), haut = () => innerWidth / innerHeight < 1.05;
  let W = 0, H = 0, im = [], format = '', gen = 0, P = 0, S = 0, vu = -1, pret = false;

  // Du plus grossier au plus fin : le travelling est jouable tout de suite, puis s'affine
  function charge(nom) {
    format = nom; const neuf = new Array(N), g = ++gen, file = [], deja = new Set();
    for (const s of [16, 8, 4, 2, 1]) for (let i = 0; i < N; i += s) if (!deja.has(i)) { deja.add(i); file.push(i); }
    let k = 0, ok = 0, ko = 0;
    const suite = () => {
      if (g !== gen || k >= file.length) return;
      const i = file[k++], x = new Image(); x.decoding = 'async';
      x.onload = () => { if (g !== gen) return; neuf[i] = x; vu = -1; if (++ok === 7) { im = neuf; pret = true; taille(); sec.classList.add('entr--pret'); } suite(); };
      x.onerror = () => { if (g !== gen) return; if (++ko > 90 && !ok) sec.classList.add('entr--sans', 'entr--fixe'); suite(); };
      x.src = 'scene/entrepot/' + nom + '/' + String(i).padStart(3, '0') + '.webp';
    };
    for (let c = 0; c < 8; c++) suite();
  }
  function taille() {
    W = cv.clientWidth; H = cv.clientHeight; if (!W) return;
    const d = Math.max(1, Math.min(devicePixelRatio || 1, 2.6, 2560 / Math.max(W, H))); cv.width = W * d; cv.height = H * d; ctx.setTransform(d, 0, 0, d, 0, 0); vu = -1;
    const f = haut() ? 'P' : 'L'; if (f !== format) charge(f);
  }
  function peins(f) {
    let i = -1; for (let d = 0; d < N && i < 0; d++) { if (im[f - d]) i = f - d; else if (im[f + d]) i = f + d; }
    if (i < 0 || i === vu) return; vu = i; const x = im[i], s = Math.max(W / x.width, H / x.height), w = x.width * s, h = x.height * s;
    ctx.drawImage(x, (W - w) / 2, (H - h) * 0.5, w, h);
  }
  const avance = (el) => { const r = el.getBoundingClientRect(); return cl(-r.top / Math.max(1, r.height - innerHeight)); };
  if (reduce) sec.classList.add('entr--fixe');
  charge(haut() ? 'P' : 'L'); new ResizeObserver(taille).observe(cv); P = reduce ? 0 : avance(sec); S = avance(st);
  let avant = performance.now();
  (function boucle(t) {
    const dt = Math.min(0.05, ((t || avant) - avant) / 1000); avant = t || avant;
    const r = sec.getBoundingClientRect(), q = st.getBoundingClientRect(), a = 1 - Math.exp(-dt * 9);
    if (!reduce) { const c = avance(sec); P += (c - P) * a; if (Math.abs(c - P) < 0.0004) P = c; }
    const jour = reduce ? 0 : doux(cl((P - 0.84) / 0.14));
    if (r.bottom > 0) {
      if (pret && W) peins(Math.round(cl(P / 0.97) * (N - 1)));
      sec.style.setProperty('--jour', jour); const x = 1 - doux(cl((P - 0.20) / 0.14)); sec.style.setProperty('--texte', x); sec.style.setProperty('--ombre', 0.25 + 0.75 * x);
      sec.querySelector('.entr__texte').style.visibility = x < 0.02 ? 'hidden' : '';
    }
    root.classList.toggle('sur-image', r.bottom > 70 && jour < 0.35);
    const vis = q.top < innerHeight && q.bottom > 0; deal.el.classList.toggle('on', vis);
    root.classList.toggle('in-struct', q.top < 40 && q.bottom > innerHeight * 0.9);
    if (vis) { const c = reduce ? 1 : avance(st); S += (c - S) * a; if (Math.abs(c - S) < 0.0004) S = c; deal.draw(0.075 + 0.925 * S); } else S = q.top > 0 ? 0 : 1;
    requestAnimationFrame(boucle);
  })();
})();
