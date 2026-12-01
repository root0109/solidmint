<?php
defined( 'ABSPATH' ) || exit;

$gift_groups = array();
foreach ( $shelves as $key => $shelf ) {
	$term = $shelf['term'];
	if ( in_array( $key, array( 'sacred', 'interior' ), true ) || preg_match( '/home|interior|decor|devotional|garden|architectur/i', $term->slug ) ) {
		$gift_groups['For a new home'][] = $term;
	} else {
		$gift_groups['For a host or a colleague'][] = $term;
	}
}
$gift_groups = array_merge( array( 'For a new home' => array(), 'For a host or a colleague' => array() ), $gift_groups );
$first_group = true;
?>
<section class="gather-front" data-storefront-experience="gift-occasion-finder">
  <div class="gather-cover"><?php solidmint_home_feature( $products, 0 ); ?></div>
  <div class="gather-note">
    <h1>Give something personal</h1>
    <p>Considered pieces for milestones, quiet corners and the people you shop for.</p>
    <div class="gather-choices">
      <?php foreach ( array_filter( $gift_groups ) as $occasion => $gift_categories ) : ?>
        <details <?php if ( $first_group ) { echo 'open'; } ?>>
          <summary><?php echo esc_html( $occasion ); ?></summary>
          <div><?php solidmint_home_categories( $gift_categories ); ?></div>
        </details>
        <?php $first_group = false; ?>
      <?php endforeach; ?>
    </div>
  </div>
  <div class="gather-margins">
    <?php solidmint_home_feature( $products, 1 ); ?>
    <?php solidmint_home_feature( $products, 2 ); ?>
  </div>
</section>
