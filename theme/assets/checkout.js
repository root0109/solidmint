/* Checkout: saved-address picking, live step summaries, and opening the address step when WooCommerce reports an error. */
(() => {
  const $ = window.jQuery;
  const step = document.querySelector('.shop-address-step');
  if (!step || !$) return;
  const book = step.querySelector('.shop-address-book');
  const summary = step.querySelector('[data-address-summary]');
  const field = key => document.getElementById('billing_' + key);

  function describe() {
    const name = [field('first_name')?.value, field('last_name')?.value].filter(Boolean).join(' ');
    const place = [field('city')?.value, field('postcode')?.value].filter(Boolean).join(' ');
    const chosen = book?.querySelector('input:checked');
    const label = chosen && chosen.value !== 'new' ? chosen.parentElement.querySelector('.shop-address-name').textContent : '';
    summary.textContent = [label, name, place].filter(Boolean).join(' · ');
  }

  function fill(values) {
    for (const key of ['first_name', 'last_name', 'address_1', 'address_2', 'city', 'postcode', 'phone']) {
      const el = field(key);
      if (el) el.value = values[key] || '';
    }
    const country = field('country');
    if (country && values.country) $(country).val(values.country).trigger('change');
    // The state list can reload after a country change, so set it a moment later.
    setTimeout(() => { const state = field('state'); if (state && values.state) $(state).val(values.state).trigger('change'); describe(); $(document.body).trigger('update_checkout'); }, 250);
    describe();
  }

  if (book) {
    book.addEventListener('change', event => {
      const radio = event.target.closest('input[type="radio"]');
      if (!radio) return;
      if (radio.value === 'new') { fill({country: field('country')?.value}); step.open = true; } else { fill(JSON.parse(radio.dataset.fill)); }
    });
    book.addEventListener('click', event => {
      const remove = event.target.closest('[data-remove-address]');
      if (!remove) return;
      const chip = remove.closest('.shop-address-chip');
      fetch(book.dataset.api + '/' + remove.dataset.removeAddress, {method: 'DELETE', credentials: 'same-origin', headers: {'X-WP-Nonce': book.dataset.nonce}})
        .then(response => {
          if (!response.ok) return;
          const wasChosen = chip.querySelector('input').checked;
          chip.remove();
          if (wasChosen) { const next = book.querySelector('input'); next.checked = true; next.dispatchEvent(new Event('change', {bubbles: true})); }
        });
    });
    const first = book.querySelector('input:checked');
    if (first && first.value !== 'new' && !field('address_1')?.value) fill(JSON.parse(first.dataset.fill));
  }

  step.addEventListener('input', describe);
  describe();

  // Sequential steps: Cart, then Delivery address, then Payment. Without script every step simply stays open.
  const grid = document.querySelector('.shop-checkout-grid');
  const cartStep = document.querySelector('.shop-cart-step');
  if (!grid || !cartStep) return;
  const order = ['cart', 'address', 'payment'];
  const error = step.querySelector('.shop-step-error');
  grid.classList.add('js-steps');

  // The order summary carries the main action for the current step, so it is always in view beside the steps.
  const ctaLabels = {cart: 'Continue to delivery', address: 'Continue to payment', payment: 'Place order'};
  function renderCta() {
    const foot = grid.querySelector('.woocommerce-checkout-review-order-table tfoot');
    if (!foot) return;
    let row = foot.querySelector('.shop-summary-cta');
    if (!row) {
      row = document.createElement('tr');
      row.className = 'shop-summary-cta';
      row.innerHTML = '<td colspan="2"><button type="button" class="button shop-summary-next"></button></td>';
      foot.append(row);
    }
    row.querySelector('button').textContent = ctaLabels[grid.dataset.step] || ctaLabels.cart;
  }

  grid.addEventListener('click', event => {
    if (!event.target.closest('.shop-summary-next')) return;
    event.preventDefault();
    const stage = grid.dataset.step;
    if (stage === 'payment') { document.getElementById('place_order')?.click(); return; }
    grid.querySelector(`.shop-step-next[data-next="${stage === 'cart' ? 'address' : 'payment'}"]`)?.click();
  });
  $(document.body).on('updated_checkout', renderCta);

  function setStep(name, scroll) {
    grid.dataset.step = name;
    renderCta();
    cartStep.open = name === 'cart';
    step.open = name === 'address';
    describe();
    if (scroll) (name === 'payment' ? grid.querySelector('.shop-payment-title') : name === 'address' ? step : cartStep).scrollIntoView({block: 'start', behavior: 'smooth'});
  }

  function addressValid() {
    const rows = [...step.querySelectorAll('.form-row.validate-required')].filter(row => row.offsetParent !== null);
    const empty = rows.filter(row => { const input = row.querySelector('input, select, textarea'); return input && !String(input.value || '').trim(); });
    rows.forEach(row => row.classList.toggle('woocommerce-invalid', empty.includes(row)));
    error.hidden = !empty.length;
    if (empty.length) {
      error.textContent = 'Please fill in the highlighted details to continue.';
      empty[0].querySelector('input, select, textarea').focus();
    }
    return !empty.length;
  }

  grid.addEventListener('click', event => {
    const next = event.target.closest('.shop-step-next');
    if (next) {
      event.preventDefault();
      if (next.dataset.next === 'payment' && !addressValid()) return;
      setStep(next.dataset.next, true);
      return;
    }
    const summaryEl = event.target.closest('.shop-step > summary');
    if (!summaryEl) return;
    event.preventDefault();
    const target = summaryEl.parentElement === cartStep ? 'cart' : 'address';
    // Earlier steps can be reopened; later ones unlock with Continue.
    if (order.indexOf(target) <= order.indexOf(grid.dataset.step)) setStep(target, false);
  });

  $(document.body).on('checkout_error', () => setStep(step.querySelector('.woocommerce-invalid') ? 'address' : 'payment', true));
  setStep('cart', false);
})();
