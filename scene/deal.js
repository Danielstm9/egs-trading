// Structuration : devis, purchase order, facture proforma puis contrat arrivent en grand ; signature ; le mot se valide.
// draw(t) : t de 0 à 1. Renvoie le centre du O pour ouvrir la scène suivante.
window.EGS_DEAL = (function () {
  'use strict';
  const el = document.getElementById('deal'), docs = [...el.querySelectorAll('.doc')], word = el.querySelector('.deal__word'), o = el.querySelector('.deal__o'), chk = o.querySelector('path');
  const sig = el.querySelector('.doc__sign path'), done = el.querySelector('.doc__btn b'), len = sig.getTotalLength(); sig.style.strokeDasharray = len;
  const rows = docs.map((d) => [...d.querySelectorAll('.doc__rows div')]);
  const cl = (v) => Math.min(1, Math.max(0, v)), seg = (t, a, b) => cl((t - a) / (b - a)), out = (x) => 1 - Math.pow(1 - x, 4), io = (x) => x * x * (3 - 2 * x);
  const IN = [0.0, 0.17, 0.33, 0.49], D = 0.075, TURN = [-7, 6, -5, 0], PARK = [[-1.5, 1], [-0.5, 1], [0.5, 1], [1.5, 1]];
  return {
    el,
    draw(t) {
      const w = el.clientWidth, h = el.clientHeight, tall = w / h < 0.8, dw = docs[0].offsetWidth, dh = docs[0].offsetHeight;
      const g = io(seg(t, 0.76, 0.87)); // les quatre documents se rangent, le mot apparaît
      docs.forEach((d, i) => {
        const e = out(seg(t, IN[i], IN[i] + D)), back = docs.slice(i + 1).reduce((s, _, k) => s + out(seg(t, IN[i + 1 + k], IN[i + 1 + k] + D)), 0);
        // arrive en très grand depuis l'avant, puis recule sous le document suivant
        let s = 1 + (1 - e) * 2.1, x = 0, y = (1 - e) * h * 0.25 - back * dh * (tall ? 0.045 : 0.05), r = TURN[i] * (1 - e); s *= 1 - back * 0.05;
        const kt = tall ? Math.min(1, (0.33 * h) / (0.64 * dh)) : 1, ps = tall ? 0.40 * kt : 0.235, px = tall ? (i % 2 ? 0.5 : -0.5) * dw * 0.44 * kt : PARK[i][0] * dw * 0.255, py = tall ? h * 0.12 + (i > 1 ? 1 : 0) * dh * 0.44 * kt : h * 0.225;
        x += (px - x) * g; y += (py - y) * g; s += (ps - s) * g;
        d.style.opacity = i === 0 && t <= 0 ? 1 : cl(e * 4); d.style.transform = `translate(${x}px,${y}px) rotate(${r}deg) scale(${s})`;
        rows[i].forEach((c, k) => { c.style.clipPath = `inset(0 ${100 * (1 - out(seg(t, IN[i] + 0.035 + k * 0.014, IN[i] + 0.085 + k * 0.014)))}% 0 0)`; });
      });
      sig.style.strokeDashoffset = len * (1 - seg(t, 0.57, 0.67)); done.style.clipPath = `circle(${120 * out(seg(t, 0.68, 0.73))}% at 50% 50%)`;
      const m = out(seg(t, 0.79, 0.88)); word.style.opacity = cl(m * 3); word.style.transform = `translateY(calc(-50% - ${(tall ? 0.16 : 0.13) * h}px + ${(1 - m) * 0.3 * h}px))`;
      chk.style.strokeDashoffset = 80 * (1 - seg(t, 0.88, 0.93));
      const b = o.getBoundingClientRect(), p = el.getBoundingClientRect(); return { x: b.left - p.left + b.width / 2, y: b.top - p.top + b.height / 2, r: b.width / 2 };
    },
  };
})();
