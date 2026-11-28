(() => {
  class ShopGallery extends HTMLElement {
    connectedCallback() {
      this.panels = Array.from(this.querySelectorAll('[data-gallery-panel]'));
      this.links = Array.from(this.querySelectorAll('[data-gallery-target]'));
      const first = this.querySelector('[data-primary]') || this.panels[0];
      if (!first) return;
      this.show(first.id);
      this.addEventListener('click', this.select);
    }

    disconnectedCallback() {
      this.removeEventListener('click', this.select);
    }

    select = (event) => {
      const link = event.target.closest('[data-gallery-target]');
      if (!link || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      this.show(link.hash.slice(1));
    };

    show(id) {
      for (const panel of this.panels) {
        if (!panel.hidden && panel.id !== id) {
          panel.querySelectorAll('video, model-viewer').forEach((media) => media.pause?.());
          const frame = panel.querySelector('iframe');
          if (frame && frame.dataset.playable) frame.src = frame.src;
        }
        panel.hidden = panel.id !== id;
        if (!panel.hidden) {
          const frame = panel.querySelector('iframe');
          if (frame) frame.dataset.playable = 'true';
        }
      }
      for (const link of this.links) {
        if (link.hash.slice(1) === id) link.setAttribute('aria-current', 'true');
        else link.removeAttribute('aria-current');
      }
    }
  }

  class ShopSearch extends HTMLElement {
    connectedCallback() {
      this.input = this.querySelector('input[type="search"]');
      this.list = this.querySelector('[role="listbox"]');
      this.status = this.querySelector('[data-search-status]');
      if (!this.input || !this.list) return;
      this.input.setAttribute('role', 'combobox');
      this.input.setAttribute('aria-autocomplete', 'list');
      this.input.setAttribute('aria-controls', this.list.id);
      this.input.setAttribute('aria-expanded', 'false');
      this.input.addEventListener('input', this.schedule);
      this.input.addEventListener('focus', this.schedule);
      this.input.addEventListener('keydown', this.navigate);
      this.addEventListener('focusout', this.onBlur);
    }

    disconnectedCallback() {
      this.close();
      this.input?.removeEventListener('input', this.schedule);
      this.input?.removeEventListener('focus', this.schedule);
      this.input?.removeEventListener('keydown', this.navigate);
      this.removeEventListener('focusout', this.onBlur);
    }

    onBlur = (event) => {
      if (!this.contains(event.relatedTarget)) this.close();
    };

    close() {
      clearTimeout(this.timer);
      this.timer = null;
      this.request?.abort();
      this.request = null;
      if (!this.input || !this.list) return;
      this.input.removeAttribute('aria-activedescendant');
      this.input.setAttribute('aria-expanded', 'false');
      this.list.hidden = true;
      this.status.textContent = '';
      this.index = -1;
    }

    schedule = () => {
      this.close();
      const term = this.input.value.trim();
      if (term.length < 2) return;
      this.timer = setTimeout(() => this.load(term), 180);
    };

    async load(term) {
      this.timer = null;
      const request = new AbortController();
      this.request = request;
      const url = new URL(this.dataset.endpoint, location.origin);
      url.searchParams.set('section_id', 'predictive-search');
      url.searchParams.set('q', term);
      url.searchParams.set('resources[limit]', '3');
      url.searchParams.set('resources[limit_scope]', 'each');
      try {
        const response = await fetch(url, { signal: request.signal });
        if (!response.ok) return;
        const page = new DOMParser().parseFromString(await response.text(), 'text/html');
        if (request.signal.aborted || this.input.value.trim() !== term || document.activeElement !== this.input) return;
        const content = page.querySelector('[data-suggestion-content]');
        if (!content) return;
        const choices = Array.from(content.querySelectorAll('[role="option"]'));
        this.status.textContent = content.dataset.summary;
        if (!choices.length) return;
        choices.forEach((choice, index) => { choice.id = this.list.id + '-' + index; });
        this.list.replaceChildren(...choices);
        this.list.hidden = false;
        this.input.setAttribute('aria-expanded', 'true');
      } catch {
        // The GET form remains usable if suggestions are unsupported or offline.
      } finally {
        if (this.request === request) this.request = null;
      }
    }

    navigate = (event) => {
      if (event.isComposing) return;
      if (event.key === 'Escape') {
        if (this.list.hidden && !this.timer && !this.request) return;
        event.preventDefault();
        event.stopPropagation();
        this.close();
        return;
      }
      if (this.list.hidden) return;
      const choices = Array.from(this.list.children);
      if (event.key === 'Enter' && this.index >= 0) {
        event.preventDefault();
        choices[this.index].click();
        return;
      }
      if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return;
      event.preventDefault();
      const step = event.key === 'ArrowDown' ? 1 : -1;
      this.index = this.index < 0 && step < 0 ? choices.length - 1 : (this.index + step + choices.length) % choices.length;
      choices.forEach((choice, index) => choice.setAttribute('aria-selected', String(index === this.index)));
      this.input.setAttribute('aria-activedescendant', choices[this.index].id);
      choices[this.index].scrollIntoView({ block: 'nearest' });
    };
  }

  class ShopRecommendations extends HTMLElement {
    async connectedCallback() {
      if (this.querySelector('[data-recommended-products]')) return;
      const url = new URL(this.dataset.endpoint, location.origin);
      url.searchParams.set('section_id', this.dataset.section);
      url.searchParams.set('product_id', this.dataset.product);
      url.searchParams.set('limit', this.dataset.limit);
      url.searchParams.set('intent', this.dataset.intent === 'complementary' ? 'complementary' : 'related');
      const request = new AbortController();
      this.request = request;
      try {
        const response = await fetch(url, { signal: request.signal });
        if (!response.ok) return;
        const page = new DOMParser().parseFromString(await response.text(), 'text/html');
        const shelf = page.querySelector('[data-recommended-products]');
        if (shelf && !request.signal.aborted) this.replaceChildren(shelf);
      } catch {
        // The shelf is optional and is shown only with actual recommendations.
      }
    }

    disconnectedCallback() {
      this.request?.abort();
    }
  }

  customElements.define('shop-gallery', ShopGallery);
  customElements.define('shop-search', ShopSearch);
  customElements.define('shop-recommendations', ShopRecommendations);

  function compactFilters(root) {
    if (!window.matchMedia('(max-width: 700px)').matches) return;
    root.querySelectorAll('.commerce-filter-panel').forEach((panel) => { panel.open = false; });
  }
  compactFilters(document);
  document.addEventListener('shopify:section:load', (event) => compactFilters(event.target));
})();
