const productRequests = new WeakMap();

document.addEventListener('keydown', (event) => {
  if (event.key !== 'Escape') return;
  const menu = event.target.closest('details[open][data-close-on-escape]');
  if (!menu) return;
  event.preventDefault();
  menu.open = false;
  menu.querySelector('summary').focus();
});

document.addEventListener('submit', (event) => {
  if (event.target.closest('[data-product-section][aria-busy="true"]')) event.preventDefault();
});

document.addEventListener('change', async (event) => {
  const select = event.target.closest('[data-variant-option]');
  if (!select) return;
  const section = select.closest('[data-product-section]');
  const selected = select.selectedOptions[0];
  const baseUrl = new URL(section.dataset.productUrl, window.location.origin);
  if (selected.dataset.productUrl) {
    const alternateUrl = new URL(selected.dataset.productUrl, window.location.origin);
    if (alternateUrl.origin !== baseUrl.origin) return;
    if (alternateUrl.pathname !== baseUrl.pathname) {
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
  const options = Array.from(section.querySelectorAll('[data-variant-option]'), (option) => option.value);
  const url = new URL(window.location.href);
  url.searchParams.delete('variant');
  url.searchParams.set('option_values', options.join(','));
  const fragmentUrl = new URL(baseUrl);
  fragmentUrl.searchParams.set('option_values', options.join(','));
  fragmentUrl.searchParams.set('section_id', section.dataset.productSection);

  try {
    const response = await fetch(fragmentUrl, { signal: request.controller.signal });
    if (!response.ok) throw new Error('Section request failed');
    const markup = await response.text();
    if (productRequests.get(section) !== request) return;
    const fragment = new DOMParser().parseFromString(markup, 'text/html');
    const updated = fragment.querySelector('[data-product-section]');
    if (updated?.dataset.productSection !== section.dataset.productSection) throw new Error('Section response is incomplete');
    const areas = ['.product-gallery', '.product-price', '.variant-selects', '.buy-form'];
    const replacements = areas.map((area) => [section.querySelector(area), updated.querySelector(area)]);
    if (replacements.some(([original, replacement]) => !original || !replacement)) throw new Error('Section response is incomplete');

    const oldQuantity = section.querySelector('input[name="quantity"]');
    const newQuantity = updated.querySelector('input[name="quantity"]');
    if (oldQuantity && newQuantity) {
      const defaultQuantity = newQuantity.value;
      newQuantity.value = oldQuantity.value;
      if (!newQuantity.validity.valid) newQuantity.value = defaultQuantity;
    }
    const needsFocus = section.contains(document.activeElement) && document.activeElement.matches('[data-variant-option]');
    const focusId = needsFocus ? document.activeElement.id : '';
    for (const [original, replacement] of replacements) original.replaceWith(replacement);
    if (focusId) document.getElementById(focusId)?.focus({ preventScroll: true });
    section.dataset.variantId = updated.dataset.variantId;
    if (updated.dataset.variantId) {
      url.searchParams.delete('option_values');
      url.searchParams.set('variant', updated.dataset.variantId);
    }
    window.history.replaceState(window.history.state, '', url);
  } catch (error) {
    if (error.name === 'AbortError' || productRequests.get(section) !== request) return;
    for (const option of section.querySelectorAll('[data-variant-option]')) {
      const original = Array.from(option.options).find((value) => value.defaultSelected);
      option.value = original?.value ?? option.options[0].value;
    }
    addButton.disabled = request.disabled;
    errorMessage.hidden = false;
  } finally {
    if (productRequests.get(section) === request) {
      productRequests.delete(section);
      section.removeAttribute('aria-busy');
    }
  }
});
