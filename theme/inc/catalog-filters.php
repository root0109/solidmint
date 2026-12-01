<?php
/** No-script facets for the main WooCommerce catalog loop. */
defined( 'ABSPATH' ) || exit;

function solidmint_catalog_filter_view() {
	return function_exists( 'is_shop' ) && ( is_shop() || is_product_category() );
}

function solidmint_catalog_filter_input( $key ) {
	return isset( $_GET[ $key ] ) && is_string( $_GET[ $key ] ) ? wp_unslash( $_GET[ $key ] ) : '';
}

function solidmint_catalog_stock_options() {
	$options = wc_get_product_stock_status_options();
	if ( 'yes' === get_option( 'woocommerce_hide_out_of_stock_items' ) ) {
		unset( $options['outofstock'] );
	}
	return $options;
}

function solidmint_catalog_stock_value() {
	$value = sanitize_key( solidmint_catalog_filter_input( 'filter_stock_status' ) );
	return isset( solidmint_catalog_stock_options()[ $value ] ) ? $value : '';
}

function solidmint_catalog_normalize_filters( WP_Query $query ) {
	if ( is_admin() || ! $query->is_main_query() || $query->is_feed() || ! solidmint_catalog_filter_view() ) {
		return;
	}

	// A script-free GET form sends empty fields. WooCommerce treats a present, empty maximum as zero.
	foreach ( array( 'min_price', 'max_price' ) as $key ) {
		$value = trim( solidmint_catalog_filter_input( $key ) );
		if ( is_numeric( $value ) && is_finite( (float) $value ) && (float) $value >= 0 ) {
			$_GET[ $key ] = wc_format_decimal( (float) $value, wc_get_price_decimals() );
		} else {
			unset( $_GET[ $key ] );
		}
	}
	if ( isset( $_GET['min_price'], $_GET['max_price'] ) && (float) $_GET['min_price'] > (float) $_GET['max_price'] ) {
		list( $_GET['min_price'], $_GET['max_price'] ) = array( $_GET['max_price'], $_GET['min_price'] );
	}

	$ratings = array_intersect( range( 1, 5 ), explode( ',', solidmint_catalog_filter_input( 'rating_filter' ) ) );
	if ( $ratings ) {
		$_GET['rating_filter'] = implode( ',', $ratings );
	} else {
		unset( $_GET['rating_filter'] );
	}
	$stock = solidmint_catalog_stock_value();
	if ( $stock ) {
		$_GET['filter_stock_status'] = $stock;
	} else {
		unset( $_GET['filter_stock_status'] );
	}
	foreach ( array( 'filter_on_sale', 'filter_featured' ) as $key ) {
		if ( '1' === solidmint_catalog_filter_input( $key ) ) {
			$_GET[ $key ] = '1';
		} else {
			unset( $_GET[ $key ] );
		}
	}
	$discount = (int) solidmint_catalog_filter_input( 'filter_discount' );
	if ( in_array( $discount, array( 10, 25, 50 ), true ) ) {
		$_GET['filter_discount'] = (string) $discount;
	} else {
		unset( $_GET['filter_discount'] );
	}
}
add_action( 'pre_get_posts', 'solidmint_catalog_normalize_filters', 9 );

/** Best discount percentage per product on sale, cached because it reads every sale product. */
function solidmint_discount_map() {
	$map = get_transient( 'solidmint_discount_map' );
	if ( is_array( $map ) ) {
		return $map;
	}
	$map = array();
	foreach ( wc_get_product_ids_on_sale() as $id ) {
		$product = wc_get_product( $id );
		if ( ! $product || ! $product->is_on_sale() ) {
			continue;
		}
		$pairs = array();
		if ( $product->is_type( 'variable' ) ) {
			foreach ( $product->get_children() as $child_id ) {
				$child = wc_get_product( $child_id );
				$child && $pairs[] = array( (float) $child->get_regular_price(), (float) $child->get_sale_price() );
			}
		} else {
			$pairs[] = array( (float) $product->get_regular_price(), (float) $product->get_sale_price() );
		}
		$best = 0;
		foreach ( $pairs as $pair ) {
			if ( $pair[0] > 0 && $pair[1] > 0 && $pair[1] < $pair[0] ) {
				$best = max( $best, (int) floor( ( 1 - $pair[1] / $pair[0] ) * 100 ) );
			}
		}
		if ( $best ) {
			$map[ (int) $id ] = $best;
		}
	}
	set_transient( 'solidmint_discount_map', $map, HOUR_IN_SECONDS );
	return $map;
}
function solidmint_discount_map_reset() {
	delete_transient( 'solidmint_discount_map' );
	delete_transient( 'solidmint_price_bands' );
}
/** Reset only when a price or sale field changes, not on every stock decrement. */
function solidmint_discount_map_maybe_reset( $product, $props ) {
	if ( array_intersect( (array) $props, array( 'regular_price', 'sale_price', 'price', 'date_on_sale_from', 'date_on_sale_to', 'status', 'catalog_visibility' ) ) ) {
		solidmint_discount_map_reset();
	}
}
add_action( 'woocommerce_product_object_updated_props', 'solidmint_discount_map_maybe_reset', 10, 2 );
add_action( 'woocommerce_new_product', 'solidmint_discount_map_reset' );
add_action( 'woocommerce_new_product_variation', 'solidmint_discount_map_reset' );
add_action( 'woocommerce_delete_product', 'solidmint_discount_map_reset' );
add_action( 'woocommerce_trash_product', 'solidmint_discount_map_reset' );

/** Four price bands sized to the catalogue, so the chips always match real prices. */
function solidmint_catalog_price_bands() {
	global $wpdb;
	$bands = get_transient( 'solidmint_price_bands' );
	if ( is_array( $bands ) ) {
		return $bands;
	}
	$bands = array();
	$high = (float) $wpdb->get_var( "SELECT MAX(l.max_price) FROM {$wpdb->wc_product_meta_lookup} l JOIN {$wpdb->posts} p ON p.ID = l.product_id WHERE p.post_status = 'publish' AND p.post_type = 'product'" );
	if ( $high >= 40 ) {
		$raw = $high / 4;
		$unit = 10 ** floor( log10( $raw ) );
		$step = $unit * 10;
		foreach ( array( 1, 2, 2.5, 5 ) as $multiple ) {
			if ( $raw <= $unit * $multiple ) {
				$step = $unit * $multiple;
				break;
			}
		}
		$step = max( 1, (int) round( $step ) );
		$bands = array( array( 0, $step ), array( $step, 2 * $step ), array( 2 * $step, 3 * $step ), array( 3 * $step, 0 ) );
	}
	set_transient( 'solidmint_price_bands', $bands, HOUR_IN_SECONDS );
	return $bands;
}

function solidmint_catalog_filter_stock( WP_Query $query ) {
	if ( ! $query->is_main_query() || $query->is_feed() || ! solidmint_catalog_filter_view() ) {
		return;
	}
	$stock = solidmint_catalog_stock_value();
	if ( $stock ) {
		$query->set( 'meta_query', array(
			'relation' => 'AND',
			(array) $query->get( 'meta_query' ),
			array( 'key' => '_stock_status', 'value' => $stock ),
		) );
	}
	$ids = null;
	if ( '1' === solidmint_catalog_filter_input( 'filter_on_sale' ) ) {
		$ids = array_map( 'absint', wc_get_product_ids_on_sale() );
	}
	$discount = (int) solidmint_catalog_filter_input( 'filter_discount' );
	if ( $discount ) {
		$match = array_keys( array_filter( solidmint_discount_map(), static fn( $percent ) => $percent >= $discount ) );
		$ids = null === $ids ? $match : array_values( array_intersect( $ids, $match ) );
	}
	if ( null !== $ids ) {
		$existing = array_filter( (array) $query->get( 'post__in' ) );
		$query->set( 'post__in', ( $existing ? array_values( array_intersect( $ids, $existing ) ) : $ids ) ?: array( 0 ) );
	}
	if ( '1' === solidmint_catalog_filter_input( 'filter_featured' ) ) {
		$tax = (array) $query->get( 'tax_query' );
		$tax[] = array( 'taxonomy' => 'product_visibility', 'field' => 'name', 'terms' => 'featured', 'operator' => 'IN' );
		$query->set( 'tax_query', $tax );
	}
}
add_action( 'woocommerce_product_query', 'solidmint_catalog_filter_stock' );

function solidmint_catalog_is_filtered( $filtered ) {
	return $filtered || ( solidmint_catalog_filter_view() && ( '' !== solidmint_catalog_stock_value() || '1' === solidmint_catalog_filter_input( 'filter_on_sale' ) || '1' === solidmint_catalog_filter_input( 'filter_featured' ) || (int) solidmint_catalog_filter_input( 'filter_discount' ) ) );
}
add_filter( 'woocommerce_is_filtered', 'solidmint_catalog_is_filtered' );

// A one-product search still needs its search context and a way to clear filters.
add_filter( 'woocommerce_redirect_single_search_result', '__return_false' );

function solidmint_catalog_filter_route() {
	if ( is_product_category() ) {
		$url = get_term_link( get_queried_object() );
	} elseif ( is_search() ) {
		$url = home_url( '/' );
	} elseif ( '' === get_option( 'permalink_structure' ) ) {
		// WooCommerce redirects ?page_id=SHOP to the product archive and discards other arguments.
		$url = get_post_type_archive_link( 'product' );
	} else {
		$url = wc_get_page_permalink( 'shop', get_post_type_archive_link( 'product' ) );
	}
	if ( ! is_string( $url ) || ! $url ) {
		return array( '', array() );
	}
	// GET forms replace the action's query string, so plain permalink keys become hidden fields.
	$fields = array();
	wp_parse_str( (string) wp_parse_url( $url, PHP_URL_QUERY ), $fields );
	if ( is_search() ) {
		$fields['s'] = get_search_query( false );
		$fields['post_type'] = 'product';
	}
	$orderby = sanitize_key( solidmint_catalog_filter_input( 'orderby' ) );
	if ( $orderby ) {
		$fields['orderby'] = $orderby;
	}
	return array( strtok( $url, '?#' ), array_filter( $fields, 'is_scalar' ) );
}

function solidmint_catalog_filter_url( $base, array $fields ) {
	return add_query_arg( array_map( 'rawurlencode', $fields ), $base );
}

function solidmint_catalog_filter_terms() {
	if ( is_search() || 'products' !== woocommerce_get_loop_display_mode() ) {
		return array();
	}
	$parent = is_product_category() ? get_queried_object_id() : 0;
	$terms = get_terms( array( 'taxonomy' => 'product_cat', 'parent' => $parent, 'hide_empty' => true, 'orderby' => 'count', 'order' => 'DESC' ) );
	return is_wp_error( $terms ) ? array() : array_values( array_filter( $terms, static fn( $term ) => 'uncategorized' !== $term->slug ) );
}

/** One scrolling row of the biggest categories, for phones where the filter rail is collapsed. */
function solidmint_catalog_filter_categories( array $filters, array $terms ) {
	$links = array();
	foreach ( array_slice( $terms, 0, 12 ) as $term ) {
		$url = get_term_link( $term );
		if ( ! is_wp_error( $url ) ) {
			$links[] = array( 'name' => $term->name, 'url' => solidmint_catalog_filter_url( $url, $filters ) );
		}
	}
	if ( ! $links ) {
		return;
	}
	$all = count( $terms ) > 12 ? solidmint_page_url( 'collections' ) : '';
	?>
	<nav class="shop-catalog-categories" aria-label="<?php esc_attr_e( 'Product categories', 'solidmint' ); ?>">
		<ul>
			<?php foreach ( $links as $link ) : ?>
				<li><a href="<?php echo esc_url( $link['url'] ); ?>"<?php if ( $filters ) : ?> rel="nofollow"<?php endif; ?>><?php echo esc_html( $link['name'] ); ?></a></li>
			<?php endforeach; ?>
			<?php if ( $all ) : ?><li><a class="shop-all-categories" href="<?php echo esc_url( $all ); ?>"><?php /* translators: %s: number of categories. */ echo esc_html( sprintf( __( 'All %s categories', 'solidmint' ), number_format_i18n( count( $terms ) ) ) ); ?></a></li><?php endif; ?>
		</ul>
	</nav>
	<?php
}

/** Category list for the filter rail: the biggest eight, the rest behind a searchable "more". */
function solidmint_catalog_filter_category_list( array $filters, array $terms ) {
	if ( ! $terms ) {
		return;
	}
	$items = array();
	foreach ( $terms as $term ) {
		$url = get_term_link( $term );
		if ( ! is_wp_error( $url ) ) {
			$items[] = sprintf( '<li><a href="%s" rel="nofollow">%s <span>%s</span></a></li>', esc_url( solidmint_catalog_filter_url( $url, $filters ) ), esc_html( $term->name ), esc_html( number_format_i18n( $term->count ) ) );
		}
	}
	$head = array_slice( $items, 0, 8 );
	$rest = array_slice( $items, 8 );
	?>
	<div class="shop-facet-group shop-facet-categories">
		<h2><?php echo is_product_category() ? esc_html__( 'Sub-categories', 'solidmint' ) : esc_html__( 'Categories', 'solidmint' ); ?></h2>
		<?php if ( is_product_category() ) : ?>
			<p><a href="<?php echo esc_url( wc_get_page_permalink( 'shop' ) ); ?>">&larr; <?php esc_html_e( 'All products', 'solidmint' ); ?></a></p>
		<?php endif; ?>
		<ul><?php echo implode( '', $head ); // Built from escaped parts above. ?></ul>
		<?php if ( $rest ) : ?>
			<details class="shop-facet-more">
				<summary><?php /* translators: %s: number of further categories. */ echo esc_html( sprintf( __( 'Show %s more', 'solidmint' ), number_format_i18n( count( $rest ) ) ) ); ?></summary>
				<?php if ( count( $rest ) > 6 ) : ?>
					<input type="search" data-filter-list="#shop-facet-more-list" placeholder="<?php esc_attr_e( 'Find a category', 'solidmint' ); ?>" aria-label="<?php esc_attr_e( 'Find a category', 'solidmint' ); ?>">
				<?php endif; ?>
				<ul id="shop-facet-more-list"><?php echo implode( '', $rest ); // Built from escaped parts above. ?></ul>
			</details>
		<?php endif; ?>
	</div>
	<?php
}

/** A quick-filter link that adds or removes one query argument and keeps the rest. */
function solidmint_catalog_quick_link( $base, array $fields, array $change, $label, $selected ) {
	$args = $fields;
	foreach ( $change as $key => $value ) {
		if ( $selected || null === $value ) {
			unset( $args[ $key ] );
		} else {
			$args[ $key ] = $value;
		}
	}
	printf( '<li><a href="%s" rel="nofollow"%s>%s%s</a></li>', esc_url( solidmint_catalog_filter_url( $base, $args ) ), $selected ? ' class="is-selected" aria-current="true"' : '', $selected ? '<span aria-hidden="true">✓ </span>' : '', esc_html( $label ) );
}

function solidmint_catalog_filter_ratings( $current ) {
	if ( ! wc_review_ratings_enabled() && ! $current ) {
		return array();
	}
	$slugs = array( 'rated-1', 'rated-2', 'rated-3', 'rated-4', 'rated-5' );
	$terms = get_terms( array( 'taxonomy' => 'product_visibility', 'slug' => $slugs, 'hide_empty' => true, 'fields' => 'ids' ) );
	if ( ! $current && ( ! $terms || is_wp_error( $terms ) ) ) {
		return array();
	}
	$options = array( '5' => __( '5 stars', 'solidmint' ) );
	foreach ( array( 4, 3, 2, 1 ) as $minimum ) {
		/* translators: %s: minimum number of stars. */
		$options[ implode( ',', range( $minimum, 5 ) ) ] = sprintf( _n( '%s star and up', '%s stars and up', $minimum, 'solidmint' ), number_format_i18n( $minimum ) );
	}
	if ( $current && ! isset( $options[ $current ] ) ) {
		/* translators: %s: selected star ratings. */
		$options[ $current ] = sprintf( __( 'Selected stars (%s)', 'solidmint' ), str_replace( ',', ', ', $current ) );
	}
	return $options;
}

function solidmint_catalog_attribute_facets( array $chosen ) {
	if ( ! class_exists( 'WC_Widget_Layered_Nav' ) ) {
		return array();
	}
	// Count against WooCommerce's full main query, including its search, visibility and lookup tables.
	$layered_nav = new class() extends WC_Widget_Layered_Nav {
		public function count_terms( array $terms, $taxonomy, $query_type ) {
			return $this->get_filtered_term_product_counts( wp_list_pluck( $terms, 'term_id' ), $taxonomy, $query_type );
		}
	};
	$facets = array();
	foreach ( wc_get_attribute_taxonomies() as $attribute ) {
		$name = $attribute->attribute_name;
		$taxonomy = wc_attribute_taxonomy_name( $name );
		$selection = $chosen[ $taxonomy ]['terms'] ?? array();
		$query_type = $chosen[ $taxonomy ]['query_type'] ?? 'or';
		$terms = get_terms( array( 'taxonomy' => $taxonomy, 'hide_empty' => ! $selection ) );
		if ( ! $terms || is_wp_error( $terms ) ) {
			continue;
		}
		$counts = $layered_nav->count_terms( $terms, $taxonomy, $query_type );
		$options = array();
		foreach ( $terms as $term ) {
			if ( ! empty( $counts[ $term->term_id ] ) || in_array( $term->slug, $selection, true ) ) {
				$options[ $term->slug ] = $term->name;
			}
		}
		if ( $options ) {
			$facets[ $name ] = array(
				'label' => wc_attribute_label( $taxonomy ),
				'options' => $options,
				'chosen' => $selection,
				'query_type' => $query_type,
			);
		}
	}
	return $facets;
}

function solidmint_catalog_filter_attributes( array $facets, $base, array $fields ) {
	?>
	<?php foreach ( $facets as $name => $facet ) : ?>
		<div class="shop-facet-group">
			<h2><?php echo esc_html( $facet['label'] ); ?></h2>
			<ul>
				<?php foreach ( $facet['options'] as $slug => $label ) :
					$slug = (string) $slug;
					$selected = in_array( $slug, $facet['chosen'], true );
					$terms = $selected ? array_diff( $facet['chosen'], array( $slug ) ) : array_merge( $facet['chosen'], array( $slug ) );
					$args = $fields;
					if ( $terms ) {
						$args[ 'filter_' . $name ] = implode( ',', $terms );
						$args[ 'query_type_' . $name ] = $facet['query_type'];
					} else {
						unset( $args[ 'filter_' . $name ], $args[ 'query_type_' . $name ] );
					}
					?>
					<li><a href="<?php echo esc_url( solidmint_catalog_filter_url( $base, $args ) ); ?>" rel="nofollow"<?php if ( $selected ) : ?> class="is-selected"<?php endif; ?>><?php if ( $selected ) : ?><span class="screen-reader-text"><?php esc_html_e( 'Remove filter', 'solidmint' ); ?> </span><span aria-hidden="true">✓ </span><?php endif; ?><?php echo esc_html( $label ); ?></a></li>
				<?php endforeach; ?>
			</ul>
		</div>
	<?php endforeach; ?>
	<?php
}

function solidmint_render_catalog_filters() {
	if ( ! empty( $GLOBALS['solidmint_catalog_layout_open'] ) ) {
		return;
	}
	if ( wc_get_loop_prop( 'is_shortcode' ) ) {
		return;
	}
	if ( is_active_sidebar( 'solidmint-store-filters' ) ) {
		solidmint_store_filters();
		return;
	}
	if ( ! solidmint_catalog_filter_view() ) {
		return;
	}
	list( $base, $route ) = solidmint_catalog_filter_route();
	if ( ! $base ) {
		return;
	}

	$prices = array(
		'min_price' => __( 'Minimum', 'solidmint' ),
		'max_price' => __( 'Maximum', 'solidmint' ),
	);
	$price_step = wc_format_decimal( 10 ** -wc_get_price_decimals(), wc_get_price_decimals() );
	$stock = solidmint_catalog_stock_value();
	$rating = solidmint_catalog_filter_input( 'rating_filter' );
	$ratings = solidmint_catalog_filter_ratings( $rating );
	$filters = array_filter( array(
		'min_price' => solidmint_catalog_filter_input( 'min_price' ),
		'max_price' => solidmint_catalog_filter_input( 'max_price' ),
		'filter_stock_status' => $stock,
		'rating_filter' => $rating,
	), static fn( $value ) => '' !== $value );
	$chosen = WC_Query::get_layered_nav_chosen_attributes();
	$attribute_fields = array();
	foreach ( $chosen as $taxonomy => $data ) {
		$name = wc_attribute_taxonomy_slug( $taxonomy );
		$attribute_fields[ 'filter_' . $name ] = implode( ',', $data['terms'] );
		$attribute_fields[ 'query_type_' . $name ] = $data['query_type'];
	}
	$active = count( array_diff_key( $filters, array( 'min_price' => 1, 'max_price' => 1 ) ) ) + ( isset( $filters['min_price'] ) || isset( $filters['max_price'] ) ? 1 : 0 ) + array_sum( array_map( static fn( $data ) => count( $data['terms'] ), $chosen ) );
	if ( isset( $route['orderby'] ) ) {
		$filters['orderby'] = $route['orderby'];
	}
	$terms = solidmint_catalog_filter_terms();
	$all_filters = $filters + $attribute_fields;
	$on_sale = '1' === solidmint_catalog_filter_input( 'filter_on_sale' );
	$featured = '1' === solidmint_catalog_filter_input( 'filter_featured' );
	$discount = (int) solidmint_catalog_filter_input( 'filter_discount' );
	$min = $filters['min_price'] ?? '';
	$max = $filters['max_price'] ?? '';
	$bands = solidmint_catalog_price_bands();
	$flags = array();
	foreach ( array( 'filter_on_sale' => $on_sale, 'filter_featured' => $featured ) as $key => $value ) {
		if ( $value ) {
			$flags[ $key ] = '1';
		}
	}
	if ( $discount ) {
		$flags['filter_discount'] = (string) $discount;
	}
	$active += count( $flags );
	$all_filters += $flags;
	$state = $route + $all_filters;
	$clear_url = solidmint_catalog_filter_url( $base, $route );
	$has_sale = (bool) wc_get_product_ids_on_sale();
	$has_featured = (bool) wc_get_featured_product_ids();
	$labels = array(
		'filter_on_sale' => __( 'On sale', 'solidmint' ),
		'filter_featured' => __( 'Featured', 'solidmint' ),
		'filter_stock_status' => $stock ? ( solidmint_catalog_stock_options()[ $stock ] ?? $stock ) : '',
		'rating_filter' => $rating ? ( $ratings[ $rating ] ?? '' ) : '',
	);
	if ( $discount ) {
		/* translators: %d: minimum discount percent. */
		$labels['filter_discount'] = sprintf( __( '%d%% off or more', 'solidmint' ), $discount );
	}
	if ( '' !== $min || '' !== $max ) {
		$labels['price'] = implode( ' – ', array_filter( array( '' !== $min ? wp_strip_all_tags( wc_price( $min ) ) : '', '' !== $max ? wp_strip_all_tags( wc_price( $max ) ) : '' ) ) );
	}
	$attribute_chips = array();
	foreach ( $chosen as $taxonomy => $data ) {
		$name = wc_attribute_taxonomy_slug( $taxonomy );
		foreach ( $data['terms'] as $slug ) {
			$term = get_term_by( 'slug', $slug, $taxonomy );
			$remaining = array_diff( $data['terms'], array( $slug ) );
			$remove = $state;
			if ( $remaining ) {
				$remove[ 'filter_' . $name ] = implode( ',', $remaining );
			} else {
				unset( $remove[ 'filter_' . $name ], $remove[ 'query_type_' . $name ] );
			}
			$attribute_chips[] = array( $term ? $term->name : $slug, $remove );
		}
	}
	solidmint_catalog_filter_categories( $all_filters, $terms );
	?>
	<div class="shop-catalog-layout">
	<aside class="shop-filter-rail" aria-label="<?php esc_attr_e( 'Filter products', 'solidmint' ); ?>">
	<details class="shop-facets" open>
		<summary>
			<?php esc_html_e( 'Filters', 'solidmint' ); ?>
			<?php if ( $active ) : ?>
				<span class="shop-facets-count"><?php /* translators: %s: number of filters applied. */ echo esc_html( sprintf( __( '%s active', 'solidmint' ), number_format_i18n( $active ) ) ); ?></span>
			<?php endif; ?>
		</summary>
		<div class="shop-facets-content">
			<?php if ( $active ) : ?>
				<div class="shop-active-filters">
					<ul>
						<?php foreach ( $labels as $key => $label ) : ?>
							<?php
							if ( '' === $label ) {
								continue;
							}
							$remove = $state;
							if ( 'price' === $key ) {
								unset( $remove['min_price'], $remove['max_price'] );
							} else {
								unset( $remove[ $key ] );
							}
							?>
							<li><a href="<?php echo esc_url( solidmint_catalog_filter_url( $base, $remove ) ); ?>" rel="nofollow"><?php echo esc_html( $label ); ?> <span aria-hidden="true">×</span><span class="screen-reader-text"><?php esc_html_e( 'Remove filter', 'solidmint' ); ?></span></a></li>
						<?php endforeach; ?>
						<?php foreach ( $attribute_chips as $chip ) : ?>
							<li><a href="<?php echo esc_url( solidmint_catalog_filter_url( $base, $chip[1] ) ); ?>" rel="nofollow"><?php echo esc_html( $chip[0] ); ?> <span aria-hidden="true">×</span><span class="screen-reader-text"><?php esc_html_e( 'Remove filter', 'solidmint' ); ?></span></a></li>
						<?php endforeach; ?>
					</ul>
					<a href="<?php echo esc_url( $clear_url ); ?>"><?php esc_html_e( 'Clear all', 'solidmint' ); ?></a>
				</div>
			<?php endif; ?>
			<?php solidmint_catalog_filter_category_list( $all_filters, $terms ); ?>
			<?php if ( $has_sale || $has_featured ) : ?>
				<div class="shop-facet-group">
					<h2><?php esc_html_e( 'Offers', 'solidmint' ); ?></h2>
					<ul>
						<?php
						$has_sale && solidmint_catalog_quick_link( $base, $state, array( 'filter_on_sale' => '1' ), __( 'On sale', 'solidmint' ), $on_sale );
						$has_featured && solidmint_catalog_quick_link( $base, $state, array( 'filter_featured' => '1' ), __( 'Featured', 'solidmint' ), $featured );
						if ( $has_sale ) {
							foreach ( array( 10, 25, 50 ) as $percent ) {
								/* translators: %d: minimum discount percent. */
								solidmint_catalog_quick_link( $base, $state, array( 'filter_discount' => (string) $percent ), sprintf( __( '%d%% off or more', 'solidmint' ), $percent ), $discount === $percent );
							}
						}
						?>
					</ul>
				</div>
			<?php endif; ?>
			<?php if ( $bands ) : ?>
				<div class="shop-facet-group">
					<h2><?php esc_html_e( 'Price', 'solidmint' ); ?></h2>
					<ul>
						<?php
						foreach ( $bands as $band ) {
							list( $lo, $hi ) = $band;
							$label = ! $lo ? sprintf( /* translators: %s: price. */ __( 'Under %s', 'solidmint' ), wp_strip_all_tags( wc_price( $hi ) ) ) : ( ! $hi ? sprintf( /* translators: %s: price. */ __( '%s and above', 'solidmint' ), wp_strip_all_tags( wc_price( $lo ) ) ) : wp_strip_all_tags( wc_price( $lo ) ) . ' – ' . wp_strip_all_tags( wc_price( $hi ) ) );
							$selected = (float) $min === (float) $lo && (float) $max === (float) $hi && ( $lo || $hi ) && ( '' !== $min || '' !== $max );
							$args = $state;
							unset( $args['min_price'], $args['max_price'] );
							if ( ! $selected ) {
								$lo && $args['min_price'] = (string) $lo;
								$hi && $args['max_price'] = (string) $hi;
							}
							printf( '<li><a href="%s" rel="nofollow"%s>%s%s</a></li>', esc_url( solidmint_catalog_filter_url( $base, $args ) ), $selected ? ' class="is-selected" aria-current="true"' : '', $selected ? '<span aria-hidden="true">✓ </span>' : '', esc_html( $label ) );
						}
						?>
					</ul>
				</div>
			<?php endif; ?>
			<form class="shop-facet-form" method="get" action="<?php echo esc_url( $base ); ?>">
				<?php foreach ( $route + $attribute_fields + $flags as $name => $value ) : ?>
					<input type="hidden" name="<?php echo esc_attr( $name ); ?>" value="<?php echo esc_attr( $value ); ?>">
				<?php endforeach; ?>
				<fieldset class="shop-facet-price">
					<legend><?php /* translators: %s: currency code. */ echo esc_html( sprintf( __( 'Custom price (%s)', 'solidmint' ), get_woocommerce_currency() ) ); ?></legend>
					<div>
						<?php foreach ( $prices as $key => $label ) : ?>
							<label><?php echo esc_html( $label ); ?><input type="number" name="<?php echo esc_attr( $key ); ?>" min="0" step="<?php echo esc_attr( $price_step ); ?>" inputmode="decimal" value="<?php echo esc_attr( $filters[ $key ] ?? '' ); ?>"></label>
						<?php endforeach; ?>
					</div>
				</fieldset>
				<label>
					<?php esc_html_e( 'Availability', 'solidmint' ); ?>
					<select name="filter_stock_status">
						<option value=""><?php esc_html_e( 'Any availability', 'solidmint' ); ?></option>
						<?php foreach ( solidmint_catalog_stock_options() as $value => $label ) : ?>
							<option value="<?php echo esc_attr( $value ); ?>" <?php selected( $stock, $value ); ?>><?php echo esc_html( $label ); ?></option>
						<?php endforeach; ?>
					</select>
				</label>
				<?php if ( $ratings ) : ?>
					<label>
						<?php esc_html_e( 'Customer rating', 'solidmint' ); ?>
						<select name="rating_filter">
							<option value=""><?php esc_html_e( 'Any rating', 'solidmint' ); ?></option>
							<?php foreach ( $ratings as $value => $label ) : ?>
								<option value="<?php echo esc_attr( $value ); ?>" <?php selected( $rating, $value ); ?>><?php echo esc_html( $label ); ?></option>
							<?php endforeach; ?>
						</select>
					</label>
				<?php endif; ?>
				<div class="shop-facet-actions">
					<button type="submit"><?php esc_html_e( 'Apply filters', 'solidmint' ); ?></button>
					<?php if ( $active ) : ?><a href="<?php echo esc_url( $clear_url ); ?>"><?php esc_html_e( 'Clear filters', 'solidmint' ); ?></a><?php endif; ?>
				</div>
			</form>
			<?php solidmint_catalog_filter_attributes( solidmint_catalog_attribute_facets( $chosen ), $base, $route + $all_filters ); ?>
		</div>
	</details>
	</aside>
	<div class="shop-catalog-main">
	<?php
	$GLOBALS['solidmint_catalog_layout_open'] = true;
}

function solidmint_close_catalog_layout() {
	if ( ! empty( $GLOBALS['solidmint_catalog_layout_open'] ) ) {
		echo '</div></div>';
		$GLOBALS['solidmint_catalog_layout_open'] = false;
	}
}

function solidmint_catalog_filter_hooks() {
	if ( ! class_exists( 'WooCommerce' ) ) {
		return;
	}
	add_action( 'woocommerce_before_shop_loop', 'solidmint_render_catalog_filters', 8 );
	add_action( 'woocommerce_no_products_found', 'solidmint_render_catalog_filters', 8 );
	add_action( 'woocommerce_after_shop_loop', 'solidmint_close_catalog_layout', 20 );
	add_action( 'woocommerce_no_products_found', 'solidmint_close_catalog_layout', 20 );
}
add_action( 'after_setup_theme', 'solidmint_catalog_filter_hooks', 25 );

function solidmint_catalog_filter_styles() {
	if ( solidmint_catalog_filter_view() && ! is_active_sidebar( 'solidmint-store-filters' ) ) {
		wp_enqueue_style( 'solidmint-catalog-filters', get_template_directory_uri() . '/assets/catalog-filters.css', array( 'solidmint-modern' ), wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_catalog_filter_styles', 20 );
