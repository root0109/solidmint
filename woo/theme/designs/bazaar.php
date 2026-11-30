<?php defined( 'ABSPATH' ) || exit; ?>
<section class="bz-market" data-storefront-experience="bazaar-aisles" aria-labelledby="BazaarTitle">
  <div class="bz-street">
    <div class="bz-sign">
      <p class="bz-sign-label">The Bazaar</p>
      <h1 id="BazaarTitle">Find something worth keeping</h1>
      <p class="bz-story">Shop by aisle for devotional pieces, games, home objects and gifts.</p>
      <a class="shop-action" href="#Browse">Browse products</a>
    </div>
    <div class="bz-gateway"><?php solidmint_home_feature( $products, 0 ); ?></div>
    <div class="bz-shopfront">
      <div class="bz-awning" aria-hidden="true"></div>
      <div class="bz-counter"><?php solidmint_home_feature( $products, 1 ); ?><?php solidmint_home_feature( $products, 2 ); ?></div>
    </div>
  </div>
  <nav class="bz-aisles" aria-label="Shop by aisle">
    <h2>Shop by aisle</h2>
    <ol><?php foreach ( array_values( array_column( $shelves, 'term' ) ) as $index => $category ) : ?><li><span aria-hidden="true"><?php echo esc_html( sprintf( '%02d', $index + 1 ) ); ?></span><?php solidmint_home_categories( array( $category ) ); ?></li><?php endforeach; ?></ol>
  </nav>
</section>
