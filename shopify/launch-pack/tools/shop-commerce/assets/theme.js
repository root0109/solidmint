const productRequests = new WeakMap();

function syncOneTimeWidgets(section) {
  const plan = section.querySelector('select[name="selling_plan"]')?.value;
  const blocked = section.getAttribute('aria-busy') === 'true' || Boolean(plan);
  for (const widget of section.querySelectorAll('[data-one-time-widget]')) {
    widget.hidden = blocked;
    widget.inert = blocked;
  }
}

function updatePlanAmounts(section) {
  syncOneTimeWidgets(section);
  const variation = section.querySelector('select[name="selling_plan"]')?.selectedOptions[0];
  const price = section.querySelector('[data-plan-price]');
  if (!variation?.dataset.planAmount || !price) return;
  price.textContent = variation.dataset.planAmount;
  const fields = [
    ['[data-plan-compare]', '[data-plan-compare-value]', variation.dataset.planReference],
    ['[data-plan-due]', '[data-plan-due-value]', variation.dataset.planDue],
    ['[data-plan-delivery]', '[data-plan-delivery-value]', variation.dataset.planDelivery],
    ['[data-plan-unit]', '[data-plan-unit]', variation.dataset.planUnit],
  ];
  for (const [containerSelector, outputSelector, amount] of fields) {
    const container = section.querySelector(containerSelector);
    const output = section.querySelector(outputSelector);
    if (!container || !output) continue;
    output.textContent = amount || '';
    container.hidden = !amount;
  }
  for (const terms of section.querySelectorAll('[data-plan-terms]')) terms.hidden = terms.dataset.planTerms !== variation.value;
}

function setPlanParameter(url, section) {
  const plan = section.querySelector('select[name="selling_plan"]')?.value;
  if (plan) url.searchParams.set('selling_plan', plan);
  else url.searchParams.delete('selling_plan');
}

function syncSwatches(scope) {
  for (const group of scope.querySelectorAll('[data-swatch-controls]')) group.hidden = false;
  for (const choice of scope.querySelectorAll('[data-option-swatch]')) {
    const select = document.getElementById(choice.dataset.swatchTarget);
    if (select) choice.setAttribute('aria-pressed', String(select.value === choice.dataset.optionSwatch));
  }
}

function restoreVariantChoices(section) {
  for (const select of section.querySelectorAll('[data-variant-option]')) {
    const original = Array.from(select.options).find(option => option.defaultSelected);
    select.value = original?.value ?? select.options[0]?.value ?? '';
  }
  syncSwatches(section);
}

document.addEventListener('click', (event) => {
  const swatch = event.target.closest('[data-option-swatch]');
  if (!swatch) return;
  const select = document.getElementById(swatch.dataset.swatchTarget);
  if (!select || select.value === swatch.dataset.optionSwatch) return;
  select.value = swatch.dataset.optionSwatch;
  // The dropdown and the swatches use the same Shopify variant update.
  select.focus();
  select.dispatchEvent(new Event('change', {bubbles: true}));
});
document.addEventListener('shopify:section:load', event => syncSwatches(event.target));
syncSwatches(document);

const navPanels = 'details[data-shop-mega], details.shop-departments';
const openNavPanels = 'details[data-shop-mega][open], details.shop-departments[open]';
document.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const menu = event.target.closest('details[open][data-close-on-escape]') ||
    event.target.closest('.shop-nav')?.querySelector(openNavPanels);
  if (!menu) return;
  event.preventDefault();
  menu.open = false;
  menu.querySelector('summary').focus();
});

document.addEventListener('submit', (event) => {
  if (event.target.closest('[data-product-section][aria-busy="true"]')) event.preventDefault();
});

// Navigation panels: keep one open at a time and close on outside clicks.
document.addEventListener('toggle', (event) => {
  const panel = event.target;
  if (!(panel instanceof HTMLDetailsElement) || !panel.open || !panel.matches(navPanels)) return;
  const nav = panel.closest('.shop-nav');
  if (!nav) return;
  for (const other of nav.querySelectorAll(openNavPanels)) {
    if (other !== panel) other.open = false;
  }
}, true);
document.addEventListener('click', (event) => {
  for (const panel of document.querySelectorAll(openNavPanels)) {
    if (!panel.contains(event.target)) panel.open = false;
  }
});
document.addEventListener('focusout', (event) => {
  const nav = event.target.closest('.shop-nav');
  if (!nav || !event.relatedTarget || nav.contains(event.relatedTarget)) return;
  for (const panel of nav.querySelectorAll(openNavPanels)) panel.open = false;
});

document.addEventListener('change', async (event) => {
  if (event.target.matches('select[name="selling_plan"]')) {
    const section = event.target.closest('[data-product-section]');
    if (!section) return;
    updatePlanAmounts(section);
    const url = new URL(window.location.href);
    setPlanParameter(url, section);
    window.history.replaceState(window.history.state, '', url);
    return;
  }
  const select = event.target.closest('[data-variant-option]');
  if (!select) return;
  const section = select.closest('[data-product-section]');
  const selected = select.selectedOptions[0];
  if (!selected) return;
  syncSwatches(section);
  const options = Array.from(section.querySelectorAll('[data-variant-option]'), (option) => option.value);
  const baseUrl = new URL(section.dataset.productUrl, window.location.origin);
  if (selected.dataset.productUrl) {
    const alternateUrl = new URL(selected.dataset.productUrl, window.location.origin);
    if (alternateUrl.origin !== baseUrl.origin) return;
    if (alternateUrl.pathname !== baseUrl.pathname) {
      const previous = productRequests.get(section);
      previous?.controller.abort();
      productRequests.delete(section);
      const addButton = section.querySelector('.buy-button');
      const disabled = previous?.disabled ?? addButton.disabled;
      section.setAttribute('aria-busy', 'true');
      addButton.disabled = true;
      syncOneTimeWidgets(section);
      window.addEventListener('pageshow', (event) => {
        if (!event.persisted) return;
        restoreVariantChoices(section);
        addButton.disabled = disabled;
        section.removeAttribute('aria-busy');
        syncOneTimeWidgets(section);
      }, {once: true});
      alternateUrl.searchParams.delete('variant');
      alternateUrl.searchParams.set('option_values', options.join(','));
      window.location.assign(alternateUrl);
      return;
    }
  }

  const previous = productRequests.get(section);
  previous?.controller.abort();
  const request = {
    controller: new AbortController(),
    disabled: previous?.disabled ?? section.querySelector('.buy-button').disabled,
  };
  productRequests.set(section, request);
  section.setAttribute('aria-busy', 'true');
  const errorMessage = section.querySelector('[data-variant-error]');
  errorMessage.hidden = true;
  const addButton = section.querySelector('.buy-button');
  addButton.disabled = true;
  syncOneTimeWidgets(section);
  const url = new URL(window.location.href);
  url.searchParams.delete('variant');
  url.searchParams.set('option_values', options.join(','));
  const fragmentUrl = new URL(baseUrl);
  fragmentUrl.searchParams.set('option_values', options.join(','));
  fragmentUrl.searchParams.set('section_id', section.dataset.productSection);
  setPlanParameter(fragmentUrl, section);

  try {
    const response = await fetch(fragmentUrl, { signal: request.controller.signal });
    if (!response.ok) throw new Error('Section request failed');
    const markup = await response.text();
    if (productRequests.get(section) !== request) return;
    const fragment = new DOMParser().parseFromString(markup, 'text/html');
    const updated = fragment.querySelector('[data-product-section]');
    if (updated?.dataset.productSection !== section.dataset.productSection) throw new Error('Section response is incomplete');
    const areas = ['.product-gallery', '.product-price', '.variant-selects', '.buy-form', '.variant-facts'];
    // Product blocks are optional, so an area absent from both versions is skipped.
    const replacements = areas.map((area) => [section.querySelector(area), updated.querySelector(area)])
      .filter(([original, replacement]) => original || replacement);
    if (replacements.some(([original, replacement]) => !original || !replacement)) throw new Error('Section response is incomplete');

    const oldQuantity = section.querySelector('input[name="quantity"]');
    const newQuantity = updated.querySelector('input[name="quantity"]');
    if (oldQuantity && newQuantity) {
      const defaultQuantity = newQuantity.value;
      newQuantity.value = oldQuantity.value;
      if (!newQuantity.validity.valid) newQuantity.value = defaultQuantity;
    }
    const oldPlan = section.querySelector('select[name="selling_plan"]');
    const newPlan = updated.querySelector('select[name="selling_plan"]');
    if (oldPlan && newPlan && Array.from(newPlan.options).some(option => option.value === oldPlan.value)) {
      newPlan.value = oldPlan.value;
    }
    const focusId = section.contains(document.activeElement) ? document.activeElement.id : '';
    const oldGiftFields = section.querySelector('gift-card-recipient');
    const newGiftFields = updated.querySelector('gift-card-recipient');
    if (oldGiftFields && newGiftFields) newGiftFields.replaceWith(oldGiftFields);
    for (const [original, replacement] of replacements) original.replaceWith(replacement);
    syncSwatches(section);
    if (focusId) document.getElementById(focusId)?.focus({ preventScroll: true });
    section.dataset.variantId = updated.dataset.variantId;
    if (updated.dataset.variantId) {
      url.searchParams.delete('option_values');
      url.searchParams.set('variant', updated.dataset.variantId);
    }
    updatePlanAmounts(section);
    setPlanParameter(url, section);
    window.history.replaceState(window.history.state, '', url);
  } catch (error) {
    if (error.name === 'AbortError' || productRequests.get(section) !== request) return;
    restoreVariantChoices(section);
    addButton.disabled = request.disabled;
    errorMessage.hidden = false;
  } finally {
    if (productRequests.get(section) === request) {
      productRequests.delete(section);
      section.removeAttribute('aria-busy');
      syncOneTimeWidgets(section);
    }
  }
});
