/* Countdown and offer pop-up. Small, defer-loaded and only enqueued while one of them is in use. */
(() => {
  'use strict';
  const pad = (n) => String(n).padStart(2, '0');
  const timers = [...document.querySelectorAll('[data-countdown]')];
  let interval = 0;
  const tick = () => {
    if (document.hidden && interval) return;
    const now = Date.now();
    let live = false;
    for (const el of timers) {
      const end = Date.parse(el.dataset.countdown);
      if (!end || el.hidden) continue;
      const left = end - now;
      if (left <= 0) {
        el.hidden = true;
        const slide = el.closest('.shop-campaign-slide');
        if (slide) slide.hidden = true;
        continue;
      }
      live = true;
      const s = Math.floor(left / 1000);
      const days = Math.floor(s / 86400);
      const text = el.querySelector('[data-countdown-text]');
      if (text) text.textContent = `${days ? `${days}d ` : ''}${pad(Math.floor((s % 86400) / 3600))}:${pad(Math.floor((s % 3600) / 60))}:${pad(s % 60)}`;
    }
    if (!live && interval) clearInterval(interval);
  };
  if (timers.length) {
    tick();
    interval = setInterval(tick, 1000);
    document.addEventListener('visibilitychange', () => { if (!document.hidden) tick(); });
  }

  const offer = document.querySelector('[data-offer]');
  if (offer && typeof offer.showModal === 'function') {
    let seen = false;
    try { seen = sessionStorage.getItem('solidmint-offer') === '1'; } catch (error) { /* private mode */ }
    if (!seen) {
      setTimeout(() => {
        try { if (!document.querySelector('dialog[open]')) { offer.showModal(); sessionStorage.setItem('solidmint-offer', '1'); } } catch (error) { /* ignore */ }
      }, 3500);
    }
    offer.querySelector('[data-offer-close]')?.addEventListener('click', () => offer.close());
    offer.addEventListener('click', (event) => { if (event.target === offer) offer.close(); });
    const copy = offer.querySelector('[data-offer-copy]');
    const code = offer.querySelector('[data-offer-code]');
    copy?.addEventListener('click', async () => {
      try { await navigator.clipboard.writeText(code.textContent.trim()); copy.textContent = copy.dataset.copied; } catch (error) { /* clipboard unavailable */ }
    });
  }
})();
