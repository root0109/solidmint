<?php defined( 'ABSPATH' ) || exit; ?>
<section class="party-stage" data-storefront-experience="activity-chooser">
  <div class="party-intro">
    <h1>Make room for play</h1>
    <p>Start with a game night, give a memorable gift or bring a shelf to life.</p>
    <a class="shop-action" href="#Browse">Browse products</a>
  </div>
  <nav class="party-paths" aria-label="Shop by activity">
    <h2>Pick what to explore</h2>
    <div><?php solidmint_home_routes( $shelves, array( 'play', 'space', 'sacred', 'interior' ) ); ?></div>
  </nav>
  <div class="party-game"><?php solidmint_home_feature( $products, 0 ); ?></div>
</section>
<section class="party-lineup" aria-label="More featured products">
  <div class="party-collector"><?php solidmint_home_feature( $products, 2 ); ?></div>
  <div class="party-devotional"><?php solidmint_home_feature( $products, 1 ); ?></div>
</section>
<details class="party-departments">
  <summary>See all departments</summary>
  <div class="party-department-links"><?php solidmint_home_categories( $directory ); ?></div>
</details>
