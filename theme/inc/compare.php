<?php
/** Dedicated, shareable comparison page: /compare/?ids=12,15,18 (up to four products). */
defined( 'ABSPATH' ) || exit;

const SOLIDMINT_COMPARE_MAX = 4;
const SOLIDMINT_COMPARE_REWRITE_REV = '1';

function solidmint_compare_register() {
	add_rewrite_rule( '^compare/?$', 'index.php?solidmint_compare=1', 'top' );
	if ( get_option( 'solidmint_compare_rewrite' ) !== SOLIDMINT_COMPARE_REWRITE_REV ) {
		flush_rewrite_rules( false );
		update_option( 'solidmint_compare_rewrite', SOLIDMINT_COMPARE_REWRITE_REV, true );
	}
}
add_action( 'init', 'solidmint_compare_register' );

add_filter( 'query_vars', static function ( $vars ) {
	$vars[] = 'solidmint_compare';
	return $vars;
} );

function solidmint_is_compare_page() {
	return (bool) get_query_var( 'solidmint_compare' );
}

function solidmint_compare_url( array $ids = array() ) {
	$base = '' === get_option( 'permalink_structure' ) ? add_query_arg( 'solidmint_compare', 1, home_url( '/' ) ) : home_url( '/compare/' );
	return $ids ? add_query_arg( 'ids', implode( ',', $ids ), $base ) : $base;
}

add_action( 'template_redirect', static function () {
	if ( solidmint_is_compare_page() ) {
		global $wp_query;
		$wp_query->is_404 = false;
		status_header( 200 );
		nocache_headers();
	}
} );
add_filter( 'template_include', static function ( $template ) {
	return solidmint_is_compare_page() && function_exists( 'wc_get_product' ) ? get_template_directory() . '/compare.php' : $template;
} );
add_filter( 'pre_get_document_title', static function ( $title ) {
	return solidmint_is_compare_page() ? sprintf( '%s – %s', __( 'Compare products', 'solidmint' ), get_bloginfo( 'name' ) ) : $title;
} );
add_filter( 'wp_robots', static function ( $robots ) {
	return solidmint_is_compare_page() ? array_merge( $robots, array( 'noindex' => true, 'follow' => true ) ) : $robots;
} );

/** Products to show: ids from the address, visible only, at most four, in the order given. */
function solidmint_compare_products() {
	$raw = isset( $_GET['ids'] ) && is_string( $_GET['ids'] ) ? wp_unslash( $_GET['ids'] ) : ''; // phpcs:ignore WordPress.Security.NonceVerification -- read-only page.
	$products = array();
	foreach ( array_slice( array_unique( array_filter( array_map( 'absint', explode( ',', $raw ) ) ) ), 0, SOLIDMINT_COMPARE_MAX ) as $id ) {
		$product = wc_get_product( $id );
		if ( $product && $product->is_visible() ) {
			$products[ $id ] = $product;
		}
	}
	return $products;
}

function solidmint_compare_text( $value ) {
	$value = trim( preg_replace( '/\s+/', ' ', wp_strip_all_tags( (string) $value ) ) );
	return '' === $value ? '—' : $value;
}

/** Rows grouped for display. Each cell keeps its markup and a plain key used to spot differences. */
function solidmint_compare_rows( array $products ) {
	$rows = array();
	$put = static function ( $group, $label, $id, $html, $key = null ) use ( &$rows ) {
		$key = null === $key ? solidmint_compare_text( $html ) : $key;
		$rows[ $group ][ $label ][ $id ] = array( 'html' => '' === trim( (string) $html ) ? '—' : $html, 'key' => $key );
	};
	$stock_labels = wc_get_product_stock_status_options();
	$discounts = function_exists( 'solidmint_discount_map' ) ? solidmint_discount_map() : array();
	$overview = __( 'Overview', 'solidmint' );
	$delivery = __( 'Delivery', 'solidmint' );
	$size = __( 'Size and weight', 'solidmint' );
	$specs = __( 'Specifications', 'solidmint' );
	foreach ( $products as $id => $p ) {
		$put( $overview, __( 'Price', 'solidmint' ), $id, $p->get_price_html() );
		$put( $overview, __( 'Discount', 'solidmint' ), $id, isset( $discounts[ $id ] ) ? sprintf( /* translators: %d: percent. */ __( '%d%% off', 'solidmint' ), $discounts[ $id ] ) : '—' );
		if ( wc_review_ratings_enabled() ) {
			$count = $p->get_review_count();
			$put( $overview, __( 'Customer rating', 'solidmint' ), $id, $count ? wc_get_rating_html( $p->get_average_rating() ) . ' <span>' . esc_html( sprintf( /* translators: %s: review count. */ _n( '%s review', '%s reviews', $count, 'solidmint' ), number_format_i18n( $count ) ) ) . '</span>' : __( 'No reviews yet', 'solidmint' ), $count ? $p->get_average_rating() . '/' . $count : '' );
		}
		$put( $overview, __( 'Category', 'solidmint' ), $id, wc_get_product_category_list( $id, ', ' ) );
		$put( $overview, __( 'Item code', 'solidmint' ), $id, esc_html( $p->get_sku() ) );
		$put( $overview, __( 'Summary', 'solidmint' ), $id, esc_html( wp_trim_words( wp_strip_all_tags( $p->get_short_description() ?: $p->get_description() ), 24 ) ) );

		$stock = $stock_labels[ $p->get_stock_status() ] ?? '';
		if ( $p->managing_stock() && $p->is_in_stock() && $p->get_stock_quantity() > 0 && $p->get_stock_quantity() <= 5 ) {
			/* translators: %d: units left. */
			$stock = sprintf( __( 'Only %d left', 'solidmint' ), $p->get_stock_quantity() );
		}
		$put( $delivery, __( 'Availability', 'solidmint' ), $id, esc_html( $stock ) );
		$days = get_post_meta( $id, '_solidmint_dispatch_days', true );
		$put( $delivery, __( 'Dispatch from Lucknow', 'solidmint' ), $id, $days ? esc_html( sprintf( /* translators: %s: days. */ __( 'Within %s days', 'solidmint' ), str_replace( '-', '–', $days ) ) ) : '' );
		$class = $p->get_shipping_class_id() ? get_term( $p->get_shipping_class_id(), 'product_shipping_class' ) : null;
		$put( $delivery, __( 'Shipping class', 'solidmint' ), $id, $class instanceof WP_Term ? esc_html( $class->name ) : '' );

		$put( $size, __( 'Dimensions', 'solidmint' ), $id, $p->has_dimensions() ? esc_html( wc_format_dimensions( $p->get_dimensions( false ) ) ) : '' );
		$put( $size, __( 'Weight', 'solidmint' ), $id, $p->has_weight() ? esc_html( wc_format_weight( $p->get_weight() ) ) : '' );

		foreach ( $p->get_attributes() as $attribute ) {
			if ( ! $attribute->get_visible() ) {
				continue;
			}
			$put( $specs, wc_attribute_label( $attribute->get_name(), $p ), $id, esc_html( solidmint_compare_text( $p->get_attribute( $attribute->get_name() ) ) ) );
		}
	}
	// Drop rows where nobody has a value; mark rows where every product agrees.
	$out = array();
	foreach ( $rows as $group => $group_rows ) {
		foreach ( $group_rows as $label => $cells ) {
			$keys = array();
			foreach ( $products as $id => $unused ) {
				$cell = $cells[ $id ] ?? array( 'html' => '—', 'key' => '—' );
				$cells[ $id ] = $cell;
				$keys[] = $cell['key'];
			}
			if ( ! array_diff( $keys, array( '—', '' ) ) ) {
				continue;
			}
			$out[ $group ][ $label ] = array( 'cells' => $cells, 'same' => 1 === count( array_unique( $keys ) ) );
		}
	}
	return $out;
}
