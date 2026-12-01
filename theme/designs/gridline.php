<?php defined( 'ABSPATH' ) || exit; ?>
<section class="finder-front" data-storefront-experience="specification-finder">
  <div class="finder-command">
    <h1>Find your next piece.</h1>
    <p>Search by name or head straight to games, devotional pieces, home and workspace.</p>
    <a class="finder-search-button" href="#ShopSearch">Find a product</a>
    <nav class="finder-scopes" aria-label="Popular departments"><?php solidmint_home_routes( $shelves, array( 'play', 'sacred', 'interior', 'space' ) ); ?></nav>
  </div>
  <div class="finder-display">
    <div class="finder-primary"><?php solidmint_home_feature( $products, 0 ); ?></div>
    <div class="finder-secondary"><?php solidmint_home_feature( $products, 1 ); ?><?php solidmint_home_feature( $products, 2 ); ?></div>
  </div>
</section>
