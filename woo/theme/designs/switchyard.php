<?php defined( 'ABSPATH' ) || exit; ?>
<section class="switchboard" data-storefront-experience="switchyard-switchboard" aria-label="Discover the shop">
  <div class="switchboard-heading"><div><p class="switchboard-kicker">PICK A DIRECTION <span>↗</span></p><h1>Pick a department</h1><p>Browse devotional pieces, games, display models and home collections in one shop.</p><a class="shop-action" href="#Browse">Browse products</a></div><div class="switchboard-stamp" aria-hidden="true">THE<br>GOOD<br>STUFF<span>↘</span></div></div>
  <div class="switchboard-body"><nav class="switchboard-directory" aria-label="All departments"><div class="switchboard-title"><h2>Where to?</h2><span>ALL DEPARTMENTS ↘</span></div><div class="switchboard-links"><?php solidmint_home_categories( $directory ); ?></div></nav>
  <div class="switchboard-products"><div class="switchboard-title"><h2>Take a look</h2><span>FEATURED OBJECTS</span></div><div class="switchboard-product-main"><?php solidmint_home_feature( $products, 0 ); ?></div><div class="switchboard-product-pair"><?php solidmint_home_feature( $products, 1 ); ?><?php solidmint_home_feature( $products, 2 ); ?></div></div></div>
  <div class="switchboard-paths"><span>QUICK ROUTES ↗</span><?php solidmint_home_routes( $shelves, array( 'play', 'sacred', 'interior', 'space' ) ); ?></div>
</section>
