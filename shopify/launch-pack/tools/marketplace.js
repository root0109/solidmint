(() => {
  const one = (selector, node = document) => node.querySelector(selector);
  const all = (selector, node = document) => [...node.querySelectorAll(selector)];
  const demo = document.body.hasAttribute('data-shop-demo');
  const params = new URLSearchParams(location.search);
  const previewTheme = params.get('theme');
  const knownThemes = ['bazaar','market','atlas','gridline','exchange','blockparty','gather','switchyard'];

  if (demo && knownThemes.includes(previewTheme) && document.body.hasAttribute('data-shop-detail')) {
    document.body.classList.add('shop-theme-' + previewTheme);
    all('[data-shop-home-link]').forEach(link => {
      link.href = '../preview/' + previewTheme + '.html' + (link.dataset.shopHomeLink || '');
    });
    all('[data-shop-detail-link]').forEach(link => {
      link.href += '?theme=' + previewTheme;
    });
    all('[data-shop-site-link]').forEach(link => {
      const url = new URL(link.href);
      url.searchParams.set('theme', previewTheme);
      link.href = url.href;
    });
    all('[data-shop-detail-search]').forEach(form => {
      form.action = '../preview/' + previewTheme + '.html';
    });
  }

  const prefix = demo ? 'form-field-preview:' : 'form-field-shop:';
  const cached = {};
  function read(key) {
    try {
      const value = localStorage.getItem(prefix + key);
      if (value) {
        const decoded = JSON.parse(value);
        if (Array.isArray(decoded)) cached[key] = decoded;
      }
    } catch {}
    return cached[key] || [];
  }
  function write(key, value) {
    cached[key] = value;
    try { localStorage.setItem(prefix + key, JSON.stringify(value)); } catch {}
  }
  function safeLink(value, image = false) {
    try {
      const url = new URL(value, location.href);
      if (url.protocol === 'file:' && demo && location.protocol === 'file:') return url.href;
      if (url.protocol !== 'https:' && url.protocol !== 'http:') return '';
      return image || url.origin === location.origin ? url.href : '';
    } catch { return ''; }
  }
  function product(node) {
    const data = node.dataset;
    const href = data.shopHref;
    return {
      id: data.shopId,
      title: data.shopTitle,
      url: href ? safeLink(demo && previewTheme && href.endsWith('.html') && knownThemes.includes(previewTheme) ? href + '?theme=' + previewTheme : href) : '',
      image: data.shopImage ? safeLink(data.shopImage, true) : '',
      imageAlt: data.shopImageAlt || data.shopTitle,
      detailImage: data.shopDetailImage ? safeLink(data.shopDetailImage, true) : '',
      detailAlt: data.shopDetailAlt || data.shopTitle,
      details: data.shopDetails || '',
      summary: data.shopSummary || '',
      price: data.shopPrice || ''
    };
  }
  function element(tag, content, className) {
    const item = document.createElement(tag);
    if (content) item.textContent = content;
    if (className) item.className = className;
    return item;
  }
  const status = one('[data-shop-status]');
  function announce(copy) { if (status) status.textContent = copy; }
  const labels = {saved: 'Saved products', compare: 'Compare products', recent: 'Recently viewed', cart: 'Preview bag'};
  const dialog = one('[data-shop-dialog]');
  const keys = ['saved','compare','recent','cart'];
  let activeDialog;
  function syncControls() {
    all('[data-shop-toggle]').forEach(button => {
      const id = button.closest('[data-shop-product]')?.dataset.shopId;
      const key = button.dataset.shopToggle;
      const active = read(key).some(item => item.id === id);
      button.setAttribute('aria-pressed', String(active));
      button.textContent = key === 'saved' ? (active ? 'Saved' : 'Save') : (active ? 'Comparing' : 'Compare');
    });
    const bagCount = one('[data-shop-bag-count]');
    if (bagCount) bagCount.textContent = read('cart').reduce((sum, item) => sum + (Number(item.quantity) || 0), 0);
  }
  function renderList(key) {
    const slot = one('[data-shop-dialog-list]', dialog);
    one('[data-shop-dialog-title]', dialog).textContent = labels[key];
    slot.replaceChildren();
    const items = read(key);
    if (!items.length) {
      const message = key === 'cart' ? 'Your preview bag is empty.' : key === 'recent' ? 'No recently viewed products.' : 'No products here yet.';
      slot.append(element('p', message));
      return;
    }
    if (key === 'recent') {
      const clear = element('button', 'Clear browsing history', 'shop-action shop-secondary');
      clear.type = 'button';
      clear.addEventListener('click', () => {
        write(key, []);
        renderList(key);
        one('[data-shop-dialog-close]', dialog)?.focus();
      });
      slot.append(clear);
    }
    if (key === 'cart') slot.append(element('p', 'This preview demonstrates the bag. Orders are placed through the live shop.'));
    if (key === 'compare' && items.length === 1) slot.append(element('p', 'Select up to three products to compare.'));
    const list = element('ul', '', 'shop-dialog-list' + (key === 'compare' ? ' shop-dialog-compare' : key === 'cart' ? ' shop-cart-draft' : ''));
    for (const item of items) {
      const li = element('li');
      const image = !demo && item.image ? safeLink(item.image, true) : '';
      if (item.image && image) {
        const img = element('img');
        img.alt = '';
        img.src = image;
        li.append(img);
      } else li.classList.add('shop-list-text');
      const url = safeLink(item.url);
      const name = element(url && item.url ? 'a' : 'strong', item.title);
      if (url && item.url) name.href = url;
      const summary = element('div');
      summary.append(name);
      if (key === 'compare' && item.details) summary.append(element('p', item.details));
      if (item.price) summary.append(element('p', item.price));
      li.append(summary);
      if (key === 'cart') {
        const quantity = element('input');
        quantity.type = 'number';
        quantity.min = '1';
        quantity.max = '99';
        quantity.value = item.quantity;
        quantity.setAttribute('aria-label', 'Quantity for ' + item.title);
        quantity.addEventListener('change', () => {
          const next = Math.max(1, Math.min(99, parseInt(quantity.value, 10) || 1));
          quantity.value = next;
          write(key, read(key).map(entry => entry.id === item.id ? {...entry, quantity: next} : entry));
          syncControls();
        });
        li.append(quantity);
      }
      const remove = element('button', 'Remove', 'shop-action shop-secondary');
      remove.type = 'button';
      remove.setAttribute('aria-label', 'Remove ' + item.title);
      remove.addEventListener('click', () => {
        write(key, read(key).filter(entry => entry.id !== item.id));
        renderList(key);
        syncControls();
        one('[data-shop-dialog-close]', dialog)?.focus();
      });
      li.append(remove);
      list.append(li);
    }
    slot.append(list);
  }
  function openList(key) {
    if (dialog && keys.includes(key)) {
      activeDialog = key;
      renderList(key);
      if (!dialog.open) dialog.showModal();
    }
  }
  function openProductLook(item) {
    activeDialog = undefined;
    one('[data-shop-dialog-title]', dialog).textContent = item.title;
    const content = element('div', '', item.image ? 'shop-look' : 'shop-look shop-look-text');
    if (item.image) {
      const media = element('div');
      const image = element('img');
      image.src = item.image;
      image.alt = item.imageAlt;
      media.append(image);
      if (item.detailImage) {
        const views = element('div', '', 'shop-look-views');
        views.setAttribute('role', 'group');
        views.setAttribute('aria-label', 'Product views');
        for (const [label, src, alt] of [
          ['Full view', item.image, item.imageAlt],
          ['Detail view', item.detailImage, item.detailAlt]
        ]) {
          const button = element('button', label);
          button.type = 'button';
          button.setAttribute('aria-pressed', String(src === item.image));
          button.addEventListener('click', () => {
            image.src = src;
            image.alt = alt;
            for (const other of views.children) other.setAttribute('aria-pressed', String(other === button));
          });
          views.append(button);
        }
        media.append(views);
      }
      content.append(media);
    }
    const copy = element('div');
    if (item.price) copy.append(element('strong', item.price));
    if (item.summary) copy.append(element('p', item.summary));
    if (item.details) copy.append(element('p', item.details));
    const next = element('a', 'View product', 'shop-action');
    next.href = item.url;
    copy.append(next);
    content.append(copy);
    one('[data-shop-dialog-list]', dialog).replaceChildren(content);
    if (!dialog.open) dialog.showModal();
  }
  async function shareProduct(item) {
    if (!item.url) return;
    const url = new URL(item.url);
    const variant = new URLSearchParams(location.search).get('variant');
    if (!demo && /^\d+$/.test(variant || '')) url.searchParams.set('variant', variant);
    try {
      if (!demo && navigator.share) {
        await navigator.share({title:item.title,url:url.href});
        return;
      }
    } catch (error) {
      if (error.name === 'AbortError') return;
    }
    try {
      await navigator.clipboard.writeText(url.href);
      announce('Product link copied.');
      return;
    } catch {}
    if (!dialog || typeof dialog.showModal !== 'function') return;
    activeDialog = undefined;
    one('[data-shop-dialog-title]', dialog).textContent = 'Product link';
    const label = element('label', 'Copy this link');
    const field = element('input');
    field.value = url.href;
    field.readOnly = true;
    label.append(field);
    one('[data-shop-dialog-list]', dialog).replaceChildren(label);
    dialog.showModal();
    field.select();
  }
  document.addEventListener('click', event => {
    const button = event.target.closest('[data-shop-toggle],[data-shop-open],[data-shop-dialog-close],[data-shop-look],[data-shop-share],[data-shop-focus-search]');
    if (!button) return;
    if (button.hasAttribute('data-shop-dialog-close')) return dialog?.close();
    if (button.hasAttribute('data-shop-open')) return openList(button.dataset.shopOpen);
    if (button.hasAttribute('data-shop-focus-search')) {
      const search = one('#ShopSearch');
      if (search) {
        event.preventDefault();
        search.focus();
        search.scrollIntoView({block:'nearest'});
      }
      return;
    }
    const key = button.dataset.shopToggle;
    const node = button.closest('[data-shop-product]');
    if (!node) return;
    const item = product(node);
    if (button.hasAttribute('data-shop-look')) {
      if (!dialog || !item.url || typeof dialog.showModal !== 'function' || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      return openProductLook(item);
    }
    if (button.hasAttribute('data-shop-share')) return shareProduct(item);
    if (!['saved','compare'].includes(key)) return;
    const items = read(key);
    const already = items.some(entry => entry.id === item.id);
    if (already) write(key, items.filter(entry => entry.id !== item.id));
    else if (key === 'compare' && items.length >= 3) {
      openList(key);
      announce('Choose up to three products. Remove one to add another.');
      return;
    } else write(key, [item, ...items].slice(0, 50));
    syncControls();
    announce(already ? item.title + ' removed.' : item.title + (key === 'saved' ? ' saved.' : ' added to comparison.'));
  });
  const recent = one('[data-shop-recent][data-shop-product]');
  if (recent) {
    const item = product(recent);
    write('recent', [item, ...read('recent').filter(entry => entry.id !== item.id)].slice(0, 12));
  }
  const demoForm = one('[data-shop-demo-cart]');
  demoForm?.addEventListener('submit', event => {
    event.preventDefault();
    if (!recent) return;
    const item = product(recent);
    const requested = Math.max(1, Math.min(99, parseInt(one('[name=quantity]', demoForm).value, 10) || 1));
    const subtotal = read('cart').find(entry => entry.id === item.id)?.quantity || 0;
    item.quantity = Math.min(99, subtotal + requested);
    write('cart', [item, ...read('cart').filter(entry => entry.id !== item.id)]);
    syncControls();
    openList('cart');
  });
  window.addEventListener('storage', () => {
    syncControls();
    if (dialog?.open && activeDialog) renderList(activeDialog);
  });
  document.addEventListener('shopify:section:load', syncControls);
  syncControls();

  const query = one('[data-preview-query]');
  const sort = one('[data-preview-sort]');
  const filter = one('[data-preview-filter]');
  const shelves = all('[data-preview-shelf]');
  const count = one('[data-preview-count]');
  if (!query || !sort || !filter || !shelves.length || !count) return;
  const empty = one('[data-preview-empty]');
  function update() {
    const terms = query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let shown = 0;
    for (const shelf of shelves) {
      const cards = all('[data-preview-card]', shelf);
      cards.sort((first, second) => {
        const titleDifference = first.dataset.name.localeCompare(second.dataset.name, 'en-IN');
        if (sort.value === 'ascending') return titleDifference;
        if (sort.value === 'descending') return -titleDifference;
        return Number(first.dataset.rank) - Number(second.dataset.rank);
      });
      let visible = 0;
      const list = one('.shop-grid', shelf);
      for (const card of cards) {
        list.append(card);
        const matchesFilter = filter.value === '*' || card.dataset.category === filter.value || (filter.value === 'devotional' && card.dataset.category.endsWith('devotional'));
        card.hidden = !matchesFilter || !terms.every(term => card.dataset.search.includes(term));
        if (!card.hidden) visible++;
      }
      shelf.hidden = visible === 0;
      shown += visible;
    }
    empty.hidden = shown > 0;
    count.textContent = shown + (shown === 1 ? ' product' : ' products');
  }
  query.addEventListener('input', update);
  query.form.addEventListener('submit', event => { event.preventDefault(); update(); one('#Browse').scrollIntoView(); });
  sort.addEventListener('change', update);
  filter.addEventListener('change', update);
  const requestedCategory = params.get('category');
  if ([...filter.options].some(option => option.value === requestedCategory)) filter.value = requestedCategory;
  if (params.has('q')) query.value = params.get('q');
  all('[data-shop-shelf-jump]').forEach(link => link.addEventListener('click', () => {
    query.value = '';
    filter.value = '*';
    update();
  }));
  all('[data-shop-department]').forEach(link => link.addEventListener('click', event => {
    const category = link.dataset.shopDepartment;
    if (![...filter.options].some(option => option.value === category)) return;
    event.preventDefault();
    filter.value = category;
    query.value = '';
    link.closest('details')?.removeAttribute('open');
    update();
    one('#Browse').scrollIntoView();
    one('#Browse').focus({preventScroll: true});
  }));
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    all('.shop-departments[open]').forEach(menu => { menu.open = false; one('summary', menu)?.focus(); });
  });
  update();
})();
