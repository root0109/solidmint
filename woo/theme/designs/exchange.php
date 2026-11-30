<?php defined( 'ABSPATH' ) || exit; ?>
<section class="ex-register" data-storefront-experience="exchange-register" aria-labelledby="ExchangeTitle">
  <header class="ex-mast">
    <p>Solidmint <span aria-hidden="true">/</span> Object register</p>
    <h1 id="ExchangeTitle">The collector’s shortlist</h1>
    <div class="ex-deck"><p>Browse chess sets, scale models and sculptural pieces. Save the ones you want to revisit.</p><a class="shop-action" href="#Browse">Browse products</a></div>
  </header>
  <div class="ex-list-heading"><h2>Objects in focus</h2><span aria-hidden="true">Index / <?php echo esc_html( sprintf( '01–%02d', count( $products ) ) ); ?></span></div>
  <ol class="ex-list">
    <?php foreach ( array_slice( $products, 0, 3 ) as $index => $product ) : ?>
      <li class="ex-entry">
        <div class="ex-folio" aria-hidden="true"><small>Fig.</small><b><?php echo esc_html( sprintf( '%02d', $index + 1 ) ); ?></b></div>
        <div class="ex-object"><?php solidmint_home_feature( $products, $index ); ?></div>
        <div class="ex-note"><?php echo esc_html( solidmint_home_object_note( $product ) ); ?></div>
      </li>
    <?php endforeach; ?>
  </ol>
  <details class="ex-guide">
    <summary>Collector’s viewing notes</summary>
    <dl><div><dt>Scale</dt><dd>Check the dimensions against the shelf or game table you have in mind.</dd></div>
    <div><dt>Profile</dt><dd>Look at the silhouette and how much space the piece needs around it.</dd></div>
    <div><dt>Shortlist</dt><dd>Use Compare on a product to view pieces side by side. Saved keeps individual favourites.</dd></div></dl>
  </details>
</section>
