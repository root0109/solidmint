(() => {
  'use strict';

  const homeLink = document.querySelector('.footer-brand a');
  if (!homeLink) return;
  const home = new URL(homeLink.href);

  const delivery = document.querySelector('[data-delivery-check]');
  if (delivery) {
    const endpoint = new URL(delivery.dataset.deliveryCheck, home);
    if (endpoint.origin === home.origin) {
      const result = delivery.querySelector('[role="status"]');
      const submit = delivery.querySelector('button[type="submit"]');
      let pending;
      delivery.hidden = false;
      delivery.addEventListener('input', () => {
        pending?.abort();
        result.textContent = '';
        submit.disabled = false;
      });
      delivery.addEventListener('submit', async event => {
        event.preventDefault();
        pending?.abort();
        pending = new AbortController();
        const {signal} = pending;
        const url = new URL(endpoint);
        for (const [name, value] of new FormData(delivery)) url.searchParams.set(name, value);
        submit.disabled = true;
        result.textContent = '';
        try {
          const response = await fetch(url, {signal, headers: {Accept: 'application/json'}});
          const data = response.ok ? await response.json() : null;
          if (!signal.aborted) {
            result.dataset.available = String(data?.configured === true);
            result.textContent = data?.message || delivery.dataset.error;
          }
        } catch {
          if (!signal.aborted) result.textContent = delivery.dataset.error;
        } finally {
          if (!signal.aborted) submit.disabled = false;
        }
      });
    }
  }

  const mobileBuy = document.querySelector('[data-mobile-buy]');
  const purchaseForm = document.querySelector('.shop-product-layout form.cart');
  if (mobileBuy && purchaseForm && typeof IntersectionObserver !== 'undefined') {
    const purchase = purchaseForm.querySelector('.single_add_to_cart_button');
    if (purchase) {
      const mobile = matchMedia('(max-width: 720px)');
      const refresh = () => {
        mobileBuy.hidden = !mobile.matches || purchaseForm.getBoundingClientRect().bottom >= 0;
      };
      const watcher = new IntersectionObserver(refresh);
      watcher.observe(purchaseForm);
      mobile.addEventListener('change', refresh);
      mobileBuy.querySelector('button').addEventListener('click', () => {
        const firstOption = purchaseForm.querySelector('select[name^="attribute_"]');
        if (firstOption || purchase.disabled || purchase.classList.contains('disabled')) {
          purchaseForm.scrollIntoView({block: 'center'});
          (firstOption || purchase).focus({preventScroll: true});
        } else {
          purchase.click();
        }
      });
      refresh();
    }
  }

  for (const form of document.querySelectorAll('[data-product-suggestions]')) {
    const endpoint = new URL(form.dataset.productSuggestions, home);
    if (endpoint.origin !== home.origin) continue;
    const input = form.querySelector('input[type="search"]');
    const list = form.querySelector('.shop-search-suggestions');
    let timer;
    let pending;
    const hide = () => {
      clearTimeout(timer);
      pending?.abort();
      list.hidden = true;
      list.replaceChildren();
    };
    async function suggest(search) {
      pending = new AbortController();
      const {signal} = pending;
      const url = new URL(endpoint);
      url.searchParams.set('search', search);
      url.searchParams.set('catalog_visibility', 'search');
      url.searchParams.set('per_page', '5');
      url.searchParams.set('_fields', 'name,permalink');
      try {
        const response = await fetch(url, {signal, headers: {Accept: 'application/json'}});
        if (!response.ok) return;
        const products = await response.json();
        if (!Array.isArray(products) || signal.aborted) return;
        for (const product of products) {
          if (typeof product.name !== 'string' || typeof product.permalink !== 'string') continue;
          const target = new URL(product.permalink, home);
          if (target.origin !== home.origin || !/^https?:$/.test(target.protocol)) continue;
          const link = document.createElement('a');
          link.href = target.href;
          link.textContent = product.name;
          const row = document.createElement('li');
          row.append(link);
          list.append(row);
        }
        list.hidden = !list.children.length;
      } catch { /* The regular product search remains available. */ }
    }
    input.addEventListener('input', () => {
      hide();
      const query = input.value.trim();
      if (query.length >= 2) timer = setTimeout(() => suggest(query), 220);
    });
    form.addEventListener('focusout', event => { if (event.relatedTarget && !form.contains(event.relatedTarget)) hide(); });
    form.addEventListener('keydown', event => {
      if (event.key !== 'Escape' || list.hidden) return;
      event.stopPropagation();
      event.preventDefault();
      input.focus();
      hide();
    });
    document.addEventListener('click', event => { if (!form.contains(event.target)) hide(); });
  }

  const disclosures = 'details[data-dismiss-details]';
  document.addEventListener('toggle', event => {
    const opened = event.target;
    if (!opened.matches?.(`${disclosures}[open][name]`)) return;
    const peers = opened.closest('nav')?.querySelectorAll(`${disclosures}[open]`) || [];
    for (const peer of peers) {
      if (peer !== opened && peer.getAttribute('name') === opened.getAttribute('name')) peer.open = false;
    }
  }, true);
  document.addEventListener('click', event => {
    for (const opened of document.querySelectorAll(`${disclosures}[open]`)) {
      if (!opened.contains(event.target)) opened.open = false;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const menu = event.target.closest?.(`${disclosures}[open]`) ||
      event.target.closest?.('.store-navigation, .store-tools')?.querySelector(`${disclosures}[open]`);
    if (!menu) return;
    event.preventDefault();
    menu.open = false;
    menu.querySelector('summary').focus();
  });

  const announcement = document.querySelector('[data-announcement-dismiss]');
  if (announcement) {
    const banner = announcement.closest('.shop-announcement');
    const message = banner.querySelector('span').textContent;
    const dismissKey = `solidmint.announcement:${home.pathname}`;
    try { if (sessionStorage.getItem(dismissKey) === message) banner.hidden = true; } catch { /* Session storage can be disabled. */ }
    announcement.hidden = false;
    announcement.addEventListener('click', () => {
      banner.hidden = true;
      document.querySelector('.site-brand a')?.focus();
      try { sessionStorage.setItem(dismissKey, message); } catch { /* The current view is already dismissed. */ }
    });
  }

  const dialog = document.querySelector('#solidmint-buyer-tools');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const heading = dialog.querySelector('h2');
  const content = dialog.querySelector('[data-panel-content]');
  const clear = dialog.querySelector('[data-clear-items]');
  const namespace = `solidmint.v1.${home.pathname}`;
  const limits = {saved: 40, recent: 24, compare: 4};
  const volatile = new Map();
  let currentList;
  let opener;

  function validItem(item) {
    if (!item || !/^\d+$/.test(item.id) || typeof item.title !== 'string' || typeof item.url !== 'string') return false;
    try {
      const url = new URL(item.url, home);
      return url.origin === home.origin && /^https?:$/.test(url.protocol);
    } catch { return false; }
  }

  function readList(key) {
    let values = volatile.get(key);
    if (!volatile.has(key)) {
      try { values = JSON.parse(localStorage.getItem(namespace + key) || '[]'); } catch { /* Storage might be unavailable. */ }
    }
    return Array.isArray(values) ? values.filter(validItem).slice(0, limits[key]) : [];
  }

  const savedApi = dialog.dataset.savedApi;
  function pushSaved(values) {
    if (!savedApi) return Promise.resolve();
    return fetch(savedApi, {
      method: 'POST',
      credentials: 'same-origin',
      headers: {'Content-Type': 'application/json', 'X-WP-Nonce': dialog.dataset.savedNonce},
      body: JSON.stringify({ids: values.map(product => Number(product.id))}),
    }).then(response => (response.ok ? response.json() : null)).catch(() => null);
  }

  function saveList(key, values) {
    try {
      localStorage.setItem(namespace + key, JSON.stringify(values));
      volatile.delete(key);
    } catch {
      volatile.set(key, values);
    }
    if (key === 'saved') pushSaved(values);
  }

  function itemFrom(element) {
    const data = element?.closest('[data-store-item]')?.dataset;
    return validItem(data) ? {...data} : null;
  }

  const currentProduct = itemFrom(document.querySelector('[data-current-item]'));
  if (currentProduct) {
    saveList('recent', [currentProduct, ...readList('recent').filter(other => other.id !== currentProduct.id)].slice(0, limits.recent));
  }

  function node(tag, value = '') {
    const element = document.createElement(tag);
    element.textContent = value;
    return element;
  }

  function itemLink(product) {
    const link = node('a', product.title);
    link.href = new URL(product.url, home).href;
    return link;
  }

  function removeButton(product) {
    const button = node('button', dialog.dataset.remove);
    button.type = 'button';
    button.dataset.removeItem = product.id;
    button.setAttribute('aria-label', `${dialog.dataset.remove} ${product.title}`);
    return button;
  }

  function render() {
    const items = readList(currentList);
    let view = node('p', dialog.dataset.empty);
    if (items.length) {
      view = node('ul');
      view.className = 'dialog-list';
      for (const product of items) {
        const row = node('li');
        row.append(itemLink(product), removeButton(product));
        view.append(row);
      }
    }
    content.replaceChildren(view);
    clear.hidden = !items.length;
  }

  function syncButtons() {
    const selectedIds = {
      saved: new Set(readList('saved').map(product => product.id)),
      compare: new Set(readList('compare').map(product => product.id)),
    };
    for (const button of document.querySelectorAll('[data-item-toggle]')) {
      const id = button.closest('[data-store-item]')?.dataset.id;
      const selected = selectedIds[button.dataset.itemToggle]?.has(id) || false;
      button.setAttribute('aria-pressed', String(selected));
    }
    syncTray();
  }

  const compareUrl = dialog.dataset.compareUrl;
  const tray = document.querySelector('[data-compare-tray]');
  function compareHref(ids) {
    return compareUrl + (compareUrl.includes('?') ? '&' : '?') + 'ids=' + ids.join(',');
  }
  function syncTray() {
    if (!tray) return;
    const ids = readList('compare').map(product => product.id);
    const onComparePage = document.querySelector('[data-compare-page]');
    tray.hidden = !ids.length || !!onComparePage;
    tray.querySelector('[data-compare-count]').textContent = ids.length === 1 ? '1 product selected. Pick one more.' : `${ids.length} products selected`;
    const go = tray.querySelector('[data-compare-go]');
    go.href = compareHref(ids);
    go.setAttribute('aria-disabled', String(ids.length < 2));
    go.classList.toggle('is-disabled', ids.length < 2);
  }
  tray?.addEventListener('click', event => {
    if (event.target.closest('[data-compare-go]')?.getAttribute('aria-disabled') === 'true') event.preventDefault();
    if (event.target.closest('[data-compare-clear]')) { saveList('compare', []); syncButtons(); }
  });

  // On the comparison page the list in this browser follows the address, so the tray and buttons stay accurate.
  const comparePage = document.querySelector('[data-compare-page]');
  if (comparePage) {
    const shown = [...comparePage.querySelectorAll('[data-compare-item]')].map(th => ({id: th.dataset.id, title: th.dataset.title, url: th.dataset.url})).filter(validItem);
    if (!shown.length && comparePage.dataset.explicit !== '1' && readList('compare').length) {
      location.replace(compareHref(readList('compare').map(product => product.id)));
    } else {
      saveList('compare', shown);
    }
  }

  function openQuickLook(link, item) {
    currentList = null;
    opener = link;
    heading.textContent = item.title;
    const preview = node('div');
    preview.className = 'dialog-quick-look';
    const media = link.closest('li.product')?.querySelector('.shop-tile-media img');
    if (media?.currentSrc) {
      const image = node('img');
      image.src = media.currentSrc;
      image.alt = media.alt;
      preview.append(image);
    }
    const copy = node('div');
    for (const value of [item.category, item.price, item.availability, item.description]) {
      if (value) copy.append(node('p', value));
    }
    const destination = itemLink(item);
    destination.className = 'shop-quick-destination';
    destination.textContent = link.dataset.openLabel;
    copy.append(destination);
    preview.append(copy);
    content.replaceChildren(preview);
    clear.hidden = true;
    dialog.showModal();
  }

  for (const button of document.querySelectorAll('[data-store-panel], [data-store-item] [data-store-enhanced]')) button.hidden = false;
  for (const button of document.querySelectorAll('[data-store-panel]')) {
    button.setAttribute('aria-controls', dialog.id);
    button.setAttribute('aria-haspopup', 'dialog');
  }
  syncButtons();
  if (savedApi) {
    // Merge anything saved as a guest on this browser into the account list, then mirror the account list here.
    fetch(savedApi, {credentials: 'same-origin', headers: {'X-WP-Nonce': dialog.dataset.savedNonce}})
      .then(response => (response.ok ? response.json() : null))
      .then(data => {
        if (!data) return null;
        const local = readList('saved');
        const known = new Set(data.items.map(product => product.id));
        const extra = local.filter(product => !known.has(product.id));
        return extra.length ? pushSaved([...data.items, ...extra].slice(0, limits.saved)) : data;
      })
      .then(data => {
        if (!data) return;
        try { localStorage.setItem(namespace + 'saved', JSON.stringify(data.items.filter(validItem))); volatile.delete('saved'); } catch { volatile.set('saved', data.items.filter(validItem)); }
        syncButtons();
        if (dialog.open && currentList === 'saved') render();
      });
  }
  document.addEventListener('click', event => {
    const panel = event.target.closest('[data-store-panel]');
    const toggle = event.target.closest('[data-item-toggle]');
    const remove = event.target.closest('[data-remove-item]');
    const quick = event.target.closest('[data-quick-product]');
    const item = itemFrom(toggle || quick);
    if (panel?.dataset.storePanel === 'compare') {
      // Comparing happens on its own page, not in a popup.
      location.assign(compareHref(readList('compare').map(product => product.id)));
    } else if (panel) {
      opener = panel;
      currentList = panel.dataset.storePanel;
      heading.textContent = panel.getAttribute('aria-label') || panel.textContent.trim();
      render();
      if (!dialog.open) dialog.showModal();
    } else if (quick && item && !event.ctrlKey && !event.metaKey && !event.shiftKey && !event.altKey) {
      event.preventDefault();
      openQuickLook(quick, item);
    } else if (toggle && item) {
      const key = toggle.dataset.itemToggle;
      const items = readList(key);
      const live = toggle.closest('[data-store-item]').querySelector('[data-store-status]');
      if (items.some(product => product.id === item.id)) {
        saveList(key, items.filter(product => product.id !== item.id));
      } else if (key === 'compare' && items.length >= limits.compare) {
        if (live) live.textContent = dialog.dataset.compareLimit;
        return;
      } else {
        saveList(key, [item, ...items].slice(0, limits[key]));
        if (key === 'saved' && dialog.dataset.loginUrl) {
          // Guests keep the item locally, then are sent to sign in and returned to this page.
          location.assign(dialog.dataset.loginUrl);
          return;
        }
      }
      if (live) live.textContent = '';
      syncButtons();
    } else if (dialog.open && (remove || event.target === clear)) {
      saveList(currentList, remove ? readList(currentList).filter(product => product.id !== remove.dataset.removeItem) : []);
      render();
      syncButtons();
      (content.querySelector('[data-remove-item]') || dialog.querySelector('[autofocus]')).focus();
    }
  });
  dialog.addEventListener('close', () => opener?.focus());
  window.addEventListener('storage', event => {
    if (event.key && !event.key.startsWith(namespace)) return;
    syncButtons();
    if (dialog.open && currentList) render();
  });
})();

/* Cart quantity changes apply on their own, so shoppers never hunt for "Update cart". */
(() => {
  const form = document.querySelector('.woocommerce-cart-form');
  if (!form) return;
  let timer;
  form.addEventListener('change', event => {
    if (!event.target.matches('input.qty')) return;
    clearTimeout(timer);
    timer = setTimeout(() => {
      const update = form.querySelector('[name="update_cart"]');
      if (update) { update.disabled = false; update.removeAttribute('aria-disabled'); update.click(); }
    }, 700);
  });
})();

/* Catalogue filters: open on desktop, collapsed on phones until used; live category finder. */
(() => {
	const facets = document.querySelector('.shop-facets');
	if (facets) {
		const wide = matchMedia('(min-width: 981px)');
		const sync = () => { facets.open = wide.matches || !!facets.querySelector('.shop-facets-count'); };
		sync();
		wide.addEventListener('change', sync);
		facets.addEventListener('toggle', () => { if (wide.matches && !facets.open) facets.open = true; });
	}
	document.addEventListener('input', (event) => {
		const box = event.target.closest?.('input[data-filter-list]');
		if (!box) return;
		const needle = box.value.trim().toLowerCase();
		document.querySelectorAll(box.dataset.filterList + ' > li').forEach((li) => { li.hidden = needle !== '' && !li.textContent.toLowerCase().includes(needle); });
	});
})();

/* Several views per product: card hover loads the second view once; gallery thumbnails switch on hover (desktop) like Amazon. */
(() => {
	document.addEventListener('pointerover', (event) => {
		if (event.pointerType === 'touch') return;
		const card = event.target.closest?.('li.product');
		const alt = card?.querySelector('.shop-tile-alt:not([src])');
		if (alt) alt.src = alt.dataset.src;
		const thumb = event.target.closest?.('.flex-control-thumbs img');
		if (thumb && !thumb.classList.contains('flex-active')) thumb.click();
	});
	document.addEventListener('focusin', (event) => {
		const alt = event.target.closest?.('li.product')?.querySelector('.shop-tile-alt:not([src])');
		if (alt) alt.src = alt.dataset.src;
	});
})();

/* Product video lightbox: the iframe is created on click and removed on close, so nothing loads until it is wanted. */
(() => {
	const dialog = document.querySelector('[data-video-dialog]');
	if (!dialog || typeof dialog.showModal !== 'function') return;
	const frame = dialog.querySelector('[data-video-frame]');
	document.addEventListener('click', (event) => {
		if (!event.target.closest('[data-video-open]')) return;
		const iframe = document.createElement('iframe');
		iframe.src = dialog.dataset.embed;
		iframe.title = dialog.getAttribute('aria-label');
		iframe.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
		iframe.referrerPolicy = 'strict-origin-when-cross-origin';
		iframe.allowFullscreen = true;
		frame.replaceChildren(iframe);
		dialog.showModal();
	});
	dialog.addEventListener('close', () => frame.replaceChildren());
	dialog.addEventListener('click', (event) => { if (event.target === dialog) dialog.close(); });
})();
