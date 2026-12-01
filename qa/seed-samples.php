<?php
// Run via WP-CLI in the disposable QA store: loads content/samples (28 SAMPLE products with images). Safe to re-run.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
	throw new RuntimeException( 'Run only in the disposable local store.' );
}
update_option( 'woocommerce_coming_soon', 'no' ); // WooCommerce 11 ships stores in Coming Soon mode, which hides the shop from visitors.
update_option( 'woocommerce_store_pages_only', 'no' );
require_once ABSPATH . 'wp-admin/includes/file.php';
require_once ABSPATH . 'wp-admin/includes/media.php';
require_once ABSPATH . 'wp-admin/includes/image.php';
$dir = '/samples';
$fh  = fopen( $dir . '/products-sample.csv', 'r' );
$head = fgetcsv( $fh );
$made = 0;

/** Sideload every listed image: the first is the main image, the rest fill the gallery. */
function solidmint_qa_attach_images( $id, $row, $dir ) {
	$ids = array();
	foreach ( array_map( 'trim', explode( ',', $row['Images'] ) ) as $url ) {
		$file = $dir . '/images/' . basename( parse_url( $url, PHP_URL_PATH ) );
		if ( ! is_readable( $file ) ) { continue; }
		$tmp = wp_tempnam( basename( $file ) );
		copy( $file, $tmp );
		$att = media_handle_sideload( array( 'name' => basename( $file ), 'tmp_name' => $tmp ), $id, $row['Name'] );
		if ( is_wp_error( $att ) ) { @unlink( $tmp ); WP_CLI::warning( $att->get_error_message() ); continue; }
		$ids[] = $att;
	}
	if ( ! $ids ) { return; }
	$product = wc_get_product( $id );
	$product->set_image_id( array_shift( $ids ) );
	$product->set_gallery_image_ids( $ids );
	$product->save();
}
while ( ( $r = fgetcsv( $fh ) ) !== false ) {
	$row = array_combine( $head, $r );
	$existing = wc_get_product_id_by_sku( $row['SKU'] );
	if ( $existing ) {
		// Products seeded before galleries existed get their extra views once.
		$old = wc_get_product( $existing );
		if ( $old && ! $old->get_gallery_image_ids() ) { solidmint_qa_attach_images( $existing, $row, $dir ); ++$made; }
		continue;
	}
	$p = new WC_Product_Simple();
	$p->set_name( $row['Name'] );
	$p->set_sku( $row['SKU'] );
	$p->set_status( 'publish' );
	$p->set_featured( '1' === $row['Is featured?'] );
	$p->set_short_description( $row['Short description'] );
	$p->set_description( $row['Description'] );
	$p->set_regular_price( $row['Regular price'] );
	if ( '' !== $row['Sale price'] ) { $p->set_sale_price( $row['Sale price'] ); }
	$p->set_manage_stock( true );
	$p->set_stock_quantity( (int) $row['Stock'] );
	$p->set_stock_status( '1' === $row['In stock?'] && (int) $row['Stock'] > 0 ? 'instock' : 'outofstock' );
	$p->set_weight( $row['Weight (kg)'] );
	$cats = array();
	foreach ( array_map( 'trim', explode( ',', $row['Categories'] ) ) as $name ) {
		if ( '' === $name ) { continue; }
		$t = term_exists( $name, 'product_cat' ) ?: wp_insert_term( $name, 'product_cat' );
		if ( ! is_wp_error( $t ) ) { $cats[] = (int) $t['term_id']; }
	}
	$p->set_category_ids( $cats );
	$id = $p->save();
	wp_set_object_terms( $id, array( 'sample-data' ), 'product_tag' );
	solidmint_qa_attach_images( $id, $row, $dir );
	$made++;
}
fclose( $fh );
// A staging video (the Blender Foundation short film, CC BY) on a few products so the player can be reviewed.
foreach ( array( 'Diya Stand', 'Chess Pawn', 'Bookend Pair' ) as $needle ) {
	foreach ( get_posts( array( 'post_type' => 'product', 'numberposts' => 1, 's' => $needle, 'fields' => 'ids' ) ) as $video_id ) {
		update_post_meta( $video_id, '_solidmint_video_url', 'https://www.youtube.com/watch?v=YE7VzlLtp-4' );
	}
}
WP_CLI::success( "Sample products created: $made" );
