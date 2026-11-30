<?php
/** Search visibility for native storefront routes. */
defined( 'ABSPATH' ) || exit;

function solidmint_transaction_robots( $robots ) {
	if ( function_exists( 'is_cart' ) && ( is_cart() || is_checkout() || is_account_page() ) ) {
		$robots['noindex'] = true;
	}
	if ( function_exists( 'is_filtered' ) && solidmint_catalog_filter_view() && is_filtered() ) {
		$robots['noindex'] = true;
	}
	return $robots;
}
add_filter( 'wp_robots', 'solidmint_transaction_robots' );

function solidmint_sitemap_pages( $args, $post_type ) {
	if ( 'page' === $post_type && function_exists( 'wc_get_page_id' ) ) {
		$excluded = array_filter( array_map( 'wc_get_page_id', array( 'cart', 'checkout', 'myaccount' ) ), static function ( $id ) { return $id > 0; } );
		$args['post__not_in'] = array_values( array_unique( array_merge( $args['post__not_in'] ?? array(), $excluded ) ) );
		if ( ! empty( $args['post__in'] ) ) {
			$args['post__in'] = array_values( array_diff( $args['post__in'], $excluded ) ) ?: array( 0 );
		}
	}
	return $args;
}
add_filter( 'wp_sitemaps_posts_query_args', 'solidmint_sitemap_pages', 10, 2 );

function solidmint_archive_canonical() {
	if ( ! function_exists( 'is_shop' ) || is_search() || is_singular() || ( ! is_shop() && ! is_product_taxonomy() ) ) {
		return;
	}
	$managed = defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) || defined( 'SEOPRESS_VERSION' ) ||
		defined( 'AIOSEO_VERSION' ) || defined( 'THE_SEO_FRAMEWORK_VERSION' );
	if ( ! apply_filters( 'solidmint_archive_canonical_enabled', ! $managed ) ) {
		return;
	}
	$term = is_product_taxonomy() ? get_queried_object() : null;
	$url = $term instanceof WP_Term ? get_term_link( $term ) : solidmint_shop_url();
	if ( ! is_wp_error( $url ) && get_query_var( 'paged' ) > 1 ) {
		$url = get_pagenum_link( (int) get_query_var( 'paged' ), false );
		$preserved = array( 'paged', 'page_id', 'post_type', 'taxonomy', 'term' );
		if ( $term instanceof WP_Term ) {
			$preserved[] = $term->taxonomy;
		}
		wp_parse_str( (string) wp_parse_url( $url, PHP_URL_QUERY ), $query );
		$url = remove_query_arg( array_diff( array_keys( $query ), $preserved ), $url );
	}
	if ( ! is_wp_error( $url ) && $url ) {
		printf( '<link rel="canonical" href="%s">' . "\n", esc_url( $url ) );
	}
}
add_action( 'wp_head', 'solidmint_archive_canonical' );
