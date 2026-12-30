/* Retour depuis une page annexe (lien ou bouton Retour du navigateur) : on arrive sur l'introduction, sans rejouer le film */
(() => {
  const intro = document.getElementById('introduction'), nav = performance.getEntriesByType('navigation')[0];
  if (!intro) return;
  const aller = () => intro.scrollIntoView({ behavior: 'instant', block: 'start' });
  const retour = nav && nav.type === 'back_forward';
  if (retour) history.scrollRestoration = 'manual';
  if (retour || location.hash === '#introduction') { aller(); addEventListener('load', aller, { once: true }); }
  addEventListener('pageshow', (e) => { if (e.persisted) aller(); });
})();
