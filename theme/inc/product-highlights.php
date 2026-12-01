<?php
/** "Product highlights" card under the gallery: real facts from the product record, so the column never sits half empty. */
defined( 'ABSPATH' ) || exit;

add_action( 'woocommerce_before_single_product_summary', static function () {
	global $product;
	if ( ! $product instanceof WC_Product ) {
		return;
	}
	$facts = array();
	$stock_labels = wc_get_product_stock_status_options();
	$facts[ __( 'Availability', 'solidmint' ) ] = esc_html( $stock_labels[ $product->get_stock_status() ] ?? '' );
	$days = get_post_meta( $product->get_id(), '_solidmint_dispatch_days', true );
	if ( $days ) {
		/* translators: %s: days or a range such as 3-5. */
		$facts[ __( 'Dispatch', 'solidmint' ) ] = esc_html( sprintf( __( 'Within %s days', 'solidmint' ), str_replace( '-', '–', $days ) ) );
	}
	if ( $product->has_dimensions() ) {
		$facts[ __( 'Dimensions', 'solidmint' ) ] = esc_html( wc_format_dimensions( $product->get_dimensions( false ) ) );
	}
	if ( $product->has_weight() ) {
		$facts[ __( 'Weight', 'solidmint' ) ] = esc_html( wc_format_weight( $product->get_weight() ) );
	}
	foreach ( array_slice( array_filter( $product->get_attributes(), static fn( $attribute ) => $attribute->get_visible() ), 0, 4 ) as $attribute ) {
		$facts[ wc_attribute_label( $attribute->get_name(), $product ) ] = esc_html( wp_strip_all_tags( $product->get_attribute( $attribute->get_name() ) ) );
	}
	if ( $product->get_sku() ) {
		$facts[ __( 'Item code', 'solidmint' ) ] = esc_html( $product->get_sku() );
	}
	$categories = wc_get_product_category_list( $product->get_id(), ', ' );
	if ( $categories ) {
		$facts[ __( 'Category', 'solidmint' ) ] = wp_kses_post( $categories );
	}
	$facts = array_filter( $facts, static fn( $value ) => '' !== trim( (string) $value ) );
	if ( ! $facts ) {
		return;
	}
	?>
	<section class="shop-gallery-extras" aria-labelledby="shop-highlights-title">
		<h2 id="shop-highlights-title"><?php esc_html_e( 'Product highlights', 'solidmint' ); ?></h2>
		<dl>
			<?php foreach ( $facts as $label => $value ) : ?>
				<div><dt><?php echo esc_html( $label ); ?></dt><dd><?php echo $value; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped when built above. ?></dd></div>
			<?php endforeach; ?>
		</dl>
		<p class="shop-gallery-origin"><?php esc_html_e( 'Ships from Lucknow, India', 'solidmint' ); ?></p>
	</section>
	<?php
}, 25 );
