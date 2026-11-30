<?php defined( 'ABSPATH' ) || exit; ?>
<section class="atlas-index" data-storefront-experience="atlas-index" aria-label="Discover the shop">
  <div class="atlas-spine"><span>SOLIDMINT</span><span>OBJECT INDEX / <?php echo esc_html( count( $directory ) ); ?></span></div>
  <div class="atlas-introduction"><p class="atlas-kicker">A collection for curious spaces</p><h1>An index of objects</h1><p>Browse by department, from devotional pieces to scale models.</p><a class="shop-action" href="#Browse">Browse products</a></div>
  <?php if ( isset( $products[0] ) ) : ?><div class="atlas-object"><div class="atlas-object-label"><span>IN THE COLLECTION</span><span>01 / <?php echo esc_html( sprintf( '%02d', count( $products ) ) ); ?></span></div><?php solidmint_home_feature( $products, 0 ); ?></div><?php endif; ?>
  <nav class="atlas-contents" aria-label="Shop departments"><div class="atlas-contents-head"><span>THE INDEX</span><span><?php echo esc_html( count( $directory ) ); ?></span></div><h2>Find your<br>way in.</h2><div class="atlas-links"><?php solidmint_home_categories( $directory ); ?></div></nav>
  <?php if ( isset( $products[1] ) ) : ?><div class="atlas-object atlas-object-small"><div class="atlas-object-label"><span>MORE TO DISCOVER</span><span>02 / <?php echo esc_html( sprintf( '%02d', count( $products ) ) ); ?></span></div><?php solidmint_home_feature( $products, 1 ); ?></div><?php endif; ?>
  <?php if ( isset( $products[2] ) ) : ?><div class="atlas-object atlas-object-small"><div class="atlas-object-label"><span>MORE TO DISCOVER</span><span>03 / <?php echo esc_html( sprintf( '%02d', count( $products ) ) ); ?></span></div><?php solidmint_home_feature( $products, 2 ); ?></div><?php endif; ?>
  <div class="atlas-paths"><span>EXPLORE BY INTEREST</span><?php solidmint_home_routes( $shelves, array( 'play', 'sacred', 'interior', 'space' ) ); ?></div>
</section>
