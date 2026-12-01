<?php
/** Verify the draft CSV through WooCommerce's actual importer in the disposable QA store. */
defined( 'ABSPATH' ) || exit;

if ( 'http://localhost:18080' !== untrailingslashit( home_url() ) || ! defined( 'WP_CLI' ) || ! WP_CLI ) {
	throw new RuntimeException( 'Run this importer check only in the disposable local store.' );
}

require_once WC_ABSPATH . 'includes/import/abstract-wc-product-importer.php';
require_once WC_ABSPATH . 'includes/import/class-wc-product-csv-importer.php';
require_once WC_ABSPATH . 'includes/admin/importers/class-wc-product-csv-importer-controller.php';

$mapping = array(
	'Type' => 'type', 'SKU' => 'sku', 'Name' => 'name', 'Published' => 'published',
	'Visibility in catalog' => 'catalog_visibility', 'Description' => 'description',
	'In stock?' => 'stock_status', 'Stock' => 'stock_quantity', 'Backorders allowed?' => 'backorders',
	'Regular price' => 'regular_price', 'Weight (kg)' => 'weight', 'Categories' => 'category_ids', 'Tags' => 'tag_ids',
);

global $wpdb;
if ( false === $wpdb->query( 'START TRANSACTION' ) ) {
	throw new RuntimeException( 'Could not isolate the disposable catalogue import.' );
}
try {
	$importer = new WC_Product_CSV_Importer( '/input.csv', array( 'mapping' => $mapping, 'parse' => true, 'prevent_timeouts' => false ) );
	$results = $importer->import();
	if ( count( $results['imported'] ) !== 37 || $results['failed'] || $results['updated'] || $results['skipped'] ) {
		throw new RuntimeException( 'Expected 37 imports and no failed, updated or skipped rows. ' . wp_json_encode( array_map( 'count', $results ) ) );
	}
	$category_names = array();
	foreach ( $results['imported'] as $id ) {
		$product = wc_get_product( $id );
		if ( ! $product || 'draft' !== $product->get_status() || $product->is_virtual() || '' !== $product->get_price() ||
			'' !== $product->get_weight() || $product->is_in_stock() || 0 !== $product->get_stock_quantity() || $product->backorders_allowed() ) {
			throw new RuntimeException( 'Imported product did not preserve its physical draft state, blank economics, or stock settings.' );
		}
		foreach ( $product->get_category_ids() as $term_id ) {
			$term = get_term( $term_id, 'product_cat' );
			if ( $term instanceof WP_Term ) {
				$category_names[ html_entity_decode( $term->name ) ] = true;
			}
		}
	}
	$curated = array( 'Devotional and heritage', 'Games and collectibles', 'For the home', 'For the desk and shelf' );
	if ( count( $category_names ) !== 10 || ! isset( $category_names['Home, lighting & interior systems'] ) || array_diff( $curated, array_keys( $category_names ) ) ) {
		throw new RuntimeException( 'Category import diverged from the six departments and four shelves. ' . wp_json_encode( array_keys( $category_names ) ) );
	}
	WP_CLI::success( 'Native import preserved 37 physical drafts, six departments and four merchandising shelves. All drafts were unpriced, unstocked and free of backorders.' );
} finally {
	$wpdb->query( 'ROLLBACK' );
}
