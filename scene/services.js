/* Services du site en ligne : assistant et envoi du formulaire (clé publique, déjà visible sur egs-trading.fr) */
(() => {
  const BASE = 'https://elxenluujlpdjrcdsvyv.supabase.co/functions/v1/', CLE = 'yJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...';
  const tetes = { 'Content-Type': 'application/json', apikey: CLE, Authorization: 'Bearer ' + CLE };
  window.EGS_ENVOI = fd => {
    const v = k => String(fd.get(k) || ''), u = { name: v('nom'), company: v('societe'), email: v('email'), message: v('message') };
    return fetch(BASE + 'send-transactional-email', { method: 'POST', headers: tetes, body: JSON.stringify({ templateName: 'contact-notification', idempotencyKey: 'contact-' + Date.now() + '-' + u.email, templateData: u }) }).then(r => ({ success: r.ok }));
  };

  // Assistant : même service et même format que le site en ligne
  addEventListener('DOMContentLoaded', () => {
    const $ = i => document.getElementById(i), pan = $('ia'), fil = $('iaFil'), txt = $('iaTexte'), go = $('iaEnvoi'), bt = $('iaOuvrir');
    const msgs = []; let occupe = false;
    const ouvrir = o => { pan.classList.toggle('on', o); pan.inert = !o; bt.hidden = o; bt.setAttribute('aria-expanded', o); o ? txt.focus({ preventScroll: true }) : bt.focus({ preventScroll: true }); };
    bt.onclick = () => ouvrir(true); $('iaFermer').onclick = () => ouvrir(false);
    addEventListener('keydown', e => { if (e.key === 'Escape' && pan.classList.contains('on')) ouvrir(false); });
    // mise en forme minimale, sans jamais insérer de HTML reçu
    const inline = (el, s) => s.split(/(\*\*[^*]+\*\*|\[[^\]]+\]\((?:https?:|mailto:)[^)\s]+\))/).forEach(p => {
      let m; if ((m = /^\*\*(.+)\*\*$/.exec(p))) el.appendChild(document.createElement('strong')).textContent = m[1];
      else if ((m = /^\[(.+)\]\((.+)\)$/.exec(p))) { const a = el.appendChild(document.createElement('a')); a.href = m[2]; a.rel = 'noopener'; a.target = '_blank'; a.textContent = m[1]; }
      else el.append(p); });
    const rendre = (el, s) => { el.textContent = ''; let ul = null; s.split('\n').forEach(l => { const m = /^\s*(?:[-*]|\d+\.)\s+(.*)/.exec(l); if (m) { ul = ul || el.appendChild(document.createElement('ul')); inline(ul.appendChild(document.createElement('li')), m[1]); } else { ul = null; if (l.trim()) inline(el.appendChild(document.createElement('p')), l.replace(/^#+\s*/, '')); } }); };
    const bulle = r => { const d = document.createElement('div'); d.className = 'ia__msg ia__msg--' + r; fil.append(d); return d; };
    const bas = () => { fil.scrollTop = fil.scrollHeight; };
    txt.oninput = () => { go.disabled = occupe || !txt.value.trim(); txt.style.height = 'auto'; txt.style.height = Math.min(txt.scrollHeight, 100) + 'px'; };
    txt.onkeydown = e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('iaForm').requestSubmit(); } };
    $('iaForm').onsubmit = async e => {
      e.preventDefault(); const q = txt.value.trim(); if (!q || occupe) return;
      fil.querySelector('.ia__vide')?.remove(); msgs.push({ role: 'user', content: q }); bulle('user').textContent = q;
      txt.value = ''; occupe = true; txt.oninput(); const rep = bulle('assistant'); rep.innerHTML = '<div class="ia__points"><span></span><span></span><span></span></div>'; bas();
      let plein = '';
      try {
        const r = await fetch(BASE + 'ai-chat', { method: 'POST', headers: { 'Content-Type': tetes['Content-Type'], Authorization: tetes.Authorization }, body: JSON.stringify({ messages: msgs, lang: document.documentElement.lang === 'en' ? 'en' : 'fr' }) });
        if (!r.ok || !r.body) throw 0;
        const lec = r.body.getReader(), dec = new TextDecoder(); let tampon = '';
        for (;;) { const { done, value } = await lec.read(); if (done) break; tampon += dec.decode(value, { stream: true }); let i;
          while ((i = tampon.indexOf('\n')) !== -1) { const l = tampon.slice(0, i).replace(/\r$/, ''); tampon = tampon.slice(i + 1); if (!l.startsWith('data: ')) continue; const d = l.slice(6).trim(); if (d === '[DONE]') continue;
            try { const c = JSON.parse(d).choices?.[0]?.delta?.content; if (c) { plein += c; rendre(rep, plein); bas(); } } catch {} } }
        if (!plein) throw 0; msgs.push({ role: 'assistant', content: plein });
      } catch { if (plein) msgs.push({ role: 'assistant', content: plein }); else { msgs.pop(); rep.textContent = document.documentElement.lang === 'en' ? 'An error occurred.' : 'Une erreur est survenue.'; } }
      occupe = false; txt.oninput(); bas();
    };

    // Marques : on peut les faire glisser au doigt ou à la souris
    document.querySelectorAll('.defile').forEach(z => { const u = z.firstElementChild; let x = null;
      z.onpointerdown = e => { const a = u.getAnimations()[0]; if (!a) return; x = e.clientX; a.pause(); z.setPointerCapture(e.pointerId); z.classList.add('tire'); };
      z.onpointermove = e => { const a = u.getAnimations()[0]; if (x === null || !a) return; const D = a.effect.getTiming().duration, d = (e.clientX - x) / (u.offsetWidth / 2) * D * (z.classList.contains('defile--inv') ? 1 : -1); x = e.clientX; a.currentTime = ((a.currentTime + d) % D + D) % D; };
      z.onpointerup = z.onpointercancel = () => { if (x === null) return; x = null; u.getAnimations()[0]?.play(); z.classList.remove('tire'); }; });
  });
})();
