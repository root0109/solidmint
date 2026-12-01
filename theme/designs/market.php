<?php defined( 'ABSPATH' ) || exit; ?>
<section class="market-stage" data-storefront-experience="product-spotlight">
  <div class="market-intro">
    <p class="market-kicker">Featured objects</p>
    <h1>Play, display, collect.</h1>
    <p class="market-copy">From a classic chess night to a carefully placed collectible.</p>
    <a class="shop-action" href="#Browse">Browse products</a>
  </div>
  <fieldset class="market-selection">
    <legend class="sr-only">Select a featured product</legend>
    <div class="market-controls">
      <?php foreach ( array_slice( $products, 0, 3 ) as $index => $product ) : ?>
        <label class="market-control">
          <input type="radio" name="MarketSpotlight" value="<?php echo esc_attr( $index + 1 ); ?>" <?php checked( 0, $index ); ?>>
          <span class="market-control-title"><span aria-hidden="true"><?php echo esc_html( sprintf( '%02d', $index + 1 ) ); ?></span><?php echo esc_html( $product->get_name() ); ?></span>
        </label>
      <?php endforeach; ?>
    </div>
    <div class="market-panels">
      <?php foreach ( array_slice( $products, 0, 3 ) as $index => $product ) : ?>
        <div class="market-panel"><?php solidmint_home_feature( $products, $index ); ?></div>
      <?php endforeach; ?>
    </div>
  </fieldset>
</section>
<nav class="market-shelves" aria-label="Featured collections"><?php solidmint_home_routes( $shelves, array( 'play', 'sacred', 'space', 'interior' ) ); ?></nav>
<details class="market-departments">
  <summary>Browse every department</summary>
  <div class="market-department-links"><?php solidmint_home_categories( $directory ); ?></div>
</details>
