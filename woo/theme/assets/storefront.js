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

  function saveList(key, values) {
    try {
      localStorage.setItem(namespace + key, JSON.stringify(values));
      volatile.delete(key);
    } catch {
      volatile.set(key, values);
    }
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

  function comparison(items) {
    const wrapper = node('div');
    wrapper.className = 'dialog-table';
    wrapper.tabIndex = 0;
    wrapper.setAttribute('role', 'region');
    wrapper.setAttribute('aria-labelledby', heading.id);
    const table = node('table');
    table.setAttribute('aria-labelledby', heading.id);
    const head = table.createTHead().insertRow();
    head.append(node('td'));
    for (const product of items) {
      const cell = node('th');
      cell.scope = 'col';
      cell.append(itemLink(product), removeButton(product));
      head.append(cell);
    }
    const body = table.createTBody();
    for (const [key, label] of Object.entries({price: dialog.dataset.comparePrice, category: dialog.dataset.compareCategory, availability: dialog.dataset.compareAvailability})) {
      const row = body.insertRow();
      const cell = node('th', label);
      cell.scope = 'row';
      row.append(cell);
      for (const product of items) row.append(node('td', typeof product[key] === 'string' ? product[key] || '—' : '—'));
    }
    wrapper.append(table);
    return wrapper;
  }

  function render() {
    const items = readList(currentList);
    let view = node('p', dialog.dataset.empty);
    if (items.length && currentList === 'compare') {
      view = comparison(items);
    } else if (items.length) {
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
  document.addEventListener('click', event => {
    const panel = event.target.closest('[data-store-panel]');
    const toggle = event.target.closest('[data-item-toggle]');
    const remove = event.target.closest('[data-remove-item]');
    const quick = event.target.closest('[data-quick-product]');
    const item = itemFrom(toggle || quick);
    if (panel) {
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
