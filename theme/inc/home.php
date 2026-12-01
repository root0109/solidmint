<?php
/** Live department shelves and editorial spotlights for the storefront. */
defined( 'ABSPATH' ) || exit;

function solidmint_home_categories( $categories ) {
	foreach ( $categories as $category ) {
		$link = get_term_link( $category );
		if ( ! is_wp_error( $link ) ) {
			printf( '<a href="%s">%s</a>', esc_url( $link ), esc_html( $category->name ) );
		}
	}
	if ( count( $categories ) >= 8 && function_exists( 'wc_get_page_permalink' ) ) {
		printf( '<a href="%s">%s</a>', esc_url( wc_get_page_permalink( 'shop' ) ), esc_html__( 'All categories', 'solidmint' ) );
	}
}

function solidmint_home_feature( $products, $index ) {
	if ( ! isset( $products[ $index ] ) ) {
		return;
	}
	$product = $products[ $index ];
	// Imageless products use the default image, so every feature keeps the same frame.
	echo '<a class="shop-feature" href="' . esc_url( $product->get_permalink() ) . '">';
	solidmint_render_image( $product, 'woocommerce_single', 0 === $index ? array( 'loading' => 'eager', 'fetchpriority' => 'high', 'decoding' => 'async' ) : array() );
	printf( '<span>%s</span>', esc_html( $product->get_name() ) );
	echo '</a>';
}

function solidmint_home_catalog( $category = null, $sort = 'featured', $limit = 24 ) {
	if ( ! function_exists( 'wc_get_products' ) ) {
		return array();
	}
	$args = array( 'status' => 'publish', 'limit' => max( $limit, 6 ), 'visibility' => 'catalog',
		'orderby' => 'featured' === $sort ? 'menu_order ID' : 'title',
		'order' => 'descending' === $sort ? 'DESC' : 'ASC' );
	if ( $category ) {
		$args['category'] = array( $category->slug );
	}
	// Visibility filters may remove password-protected or out-of-stock results after the native query.
	// Continue only when a full result page did not supply enough displayable products.
	$visible = array();
	$args['page'] = 1;
	do {
		$batch = wc_get_products( $args );
		foreach ( $batch as $product ) {
			if ( solidmint_home_visible( $product ) ) {
				$visible[] = $product;
				if ( count( $visible ) === $limit ) {
					return $visible;
				}
			}
		}
		$args['page']++;
	} while ( count( $batch ) === $args['limit'] );
	return $visible;
}

function solidmint_home_visible( $product ) {
	return $product && 'publish' === $product->get_status() && $product->is_visible() &&
		in_array( $product->get_catalog_visibility(), array( 'visible', 'catalog' ), true ) &&
		'' === get_post_field( 'post_password', $product->get_id() );
}

function solidmint_home_shelves( $design, $categories, $sort, $limit = 24 ) {
	$groups = array(
		'sacred' => array( 'devotional-and-heritage', 'Ganesha figures, shrine reliefs and architectural models.' ),
		'play' => array( 'games-and-collectibles', 'Chess sets, display characters and tabletop pieces.' ),
		'interior' => array( 'for-the-home', 'Vessels, planters, shade shells and wall reliefs.' ),
		'space' => array( 'for-the-desk-and-shelf', 'Coordinated desk sets and standalone sculptures.' ),
	);
	$orders = array(
		'market' => array( 'play', 'sacred', 'space', 'interior' ),
		'gridline' => array( 'play', 'sacred', 'space', 'interior' ),
		'exchange' => array( 'play', 'space', 'sacred', 'interior' ),
		'blockparty' => array( 'play', 'interior', 'sacred', 'space' ),
		'gather' => array( 'sacred', 'space', 'play', 'interior' ),
	);
	$terms = array_column( $categories, null, 'slug' );
	$choices = array();
	foreach ( $orders[ $design ] ?? array_keys( $groups ) as $key ) {
		list( $slug, $copy ) = $groups[ $key ];
		if ( isset( $terms[ $slug ] ) ) {
			$choices[ $key ] = array( 'term' => $terms[ $slug ], 'copy' => $copy );
			unset( $terms[ $slug ] );
		}
	}
	// A merchant can use their own taxonomy. Prefer top-level departments for the remaining positions.
	$fallback = array_filter( $terms, static function ( $term ) { return ! $term->parent; } ) + $terms;
	foreach ( $fallback as $term ) {
		$choices[ $term->slug ] = array( 'term' => $term, 'copy' => '' );
	}
	$shelves = array();
	foreach ( $choices as $key => $shelf ) {
		$shelf['products'] = solidmint_home_catalog( $shelf['term'], $sort, $limit );
		if ( ! $shelf['products'] ) {
			continue;
		}
		$shelf['copy'] = wp_strip_all_tags( $shelf['term']->description ) ?: $shelf['copy'];
		$shelves[ $key ] = $shelf;
		if ( 4 === count( $shelves ) ) {
			break;
		}
	}
	return $shelves;
}

function solidmint_home_routes( $shelves, $keys = array() ) {
	foreach ( array_unique( array_merge( $keys, array_keys( $shelves ) ) ) as $key ) {
		if ( isset( $shelves[ $key ] ) ) {
			solidmint_home_categories( array( $shelves[ $key ]['term'] ) );
		}
	}
}

function solidmint_home_spotlights( $design, $shelves ) {
	if ( ! function_exists( 'wc_get_products' ) ) {
		return array();
	}
	$focus = array(
		'bazaar' => array( 'FF-DEV-002', 'FF-GAM-001', 'FF-COL-007' ),
		'market' => array( 'FF-GAM-001', 'FF-COL-007', 'FF-DEV-002' ),
		'atlas' => array( 'FF-ARC-001', 'FF-GAM-004', 'FF-DEV-002' ),
		'gridline' => array( 'FF-GAM-004', 'FF-DEV-002', 'FF-SHA-0521' ),
		'exchange' => array( 'FF-COL-007', 'FF-GAM-003', 'FF-DE-ARCH-001' ),
		'blockparty' => array( 'FF-GAM-002', 'FF-WAL-0521', 'FF-COL-007' ),
		'gather' => array( 'FF-DEV-003', 'FF-GAM-001', 'FF-DE-ARCH-001' ),
		'switchyard' => array( 'FF-DE-ARCH-001', 'FF-DEV-005', 'FF-GAM-002' ),
	);
	$products = array();
	$used = array();
	foreach ( $focus[ $design ] as $slot => $sku ) {
		$id = wc_get_product_id_by_sku( $sku );
		$product = $id ? wc_get_product( $id ) : false;
		if ( solidmint_home_visible( $product ) ) {
			$products[ $slot ] = $product;
			$used[ $id ] = true;
		}
	}
	$groups = array( 'DEV' => 'sacred', 'ARC' => 'sacred', 'ARCH' => 'sacred', 'GAM' => 'play',
		'COL' => 'play', 'WAL' => 'interior', 'SHA' => 'interior' );
	foreach ( $focus[ $design ] as $slot => $sku ) {
		if ( isset( $products[ $slot ] ) ) {
			continue;
		}
		$parts = explode( '-', $sku );
		$family = 'DE' === $parts[1] ? $parts[2] : $parts[1];
		$choices = $shelves[ $groups[ $family ] ]['products'] ?? array();
		foreach ( $choices as $product ) {
			if ( ! isset( $used[ $product->get_id() ] ) ) {
				$products[ $slot ] = $product;
				$used[ $product->get_id() ] = true;
				break;
			}
		}
	}
	if ( count( $products ) < 3 ) {
		// Prefer products that have a real photo, so the hero is never led by the default image.
		$fallback = solidmint_home_catalog( null, 'featured', 12 );
		usort( $fallback, static fn( $a, $b ) => (int) (bool) $b->get_image_id() <=> (int) (bool) $a->get_image_id() );
		for ( $slot = 0; $slot < 3; $slot++ ) {
			if ( isset( $products[ $slot ] ) ) {
				continue;
			}
			foreach ( $fallback as $product ) {
				if ( ! isset( $used[ $product->get_id() ] ) ) {
					$products[ $slot ] = $product;
					$used[ $product->get_id() ] = true;
					break;
				}
			}
		}
	}
	ksort( $products );
	return array_values( $products );
}

function solidmint_home_object_note( $product ) {
	$dimensions = array_filter( $product->get_dimensions( false ) );
	if ( $dimensions ) {
		return wc_format_dimensions( $dimensions );
	}
	// Original product records also carry reviewed dimensions in their description.
	if ( preg_match( '/<p>Design dimensions\s+([^<]+)<\/p>/i', $product->get_description(), $match ) ) {
		return rtrim( wp_strip_all_tags( $match[1] ), '.' );
	}
	$terms = get_the_terms( $product->get_id(), 'product_cat' );
	return $terms && ! is_wp_error( $terms ) ? $terms[0]->name : '';
}
