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
}
add_action( 'pre_get_posts', 'solidmint_catalog_normalize_filters', 9 );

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
}
add_action( 'woocommerce_product_query', 'solidmint_catalog_filter_stock' );

function solidmint_catalog_is_filtered( $filtered ) {
	return $filtered || ( solidmint_catalog_filter_view() && '' !== solidmint_catalog_stock_value() );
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

function solidmint_catalog_filter_categories( array $filters ) {
	if ( is_search() || 'products' !== woocommerce_get_loop_display_mode() ) {
		return;
	}
	$parent = is_product_category() ? get_queried_object_id() : 0;
	$terms = get_terms( array( 'taxonomy' => 'product_cat', 'parent' => $parent, 'hide_empty' => true ) );
	if ( is_wp_error( $terms ) ) {
		return;
	}
	$links = array();
	foreach ( $terms as $term ) {
		if ( 'uncategorized' === $term->slug ) {
			continue;
		}
		$url = get_term_link( $term );
		if ( ! is_wp_error( $url ) ) {
			$links[] = array( 'name' => $term->name, 'url' => solidmint_catalog_filter_url( $url, $filters ) );
		}
	}
	if ( ! $links ) {
		return;
	}
	?>
	<nav class="shop-catalog-categories" aria-label="<?php esc_attr_e( 'Product categories', 'solidmint' ); ?>">
		<ul>
			<?php foreach ( $links as $link ) : ?>
				<li><a href="<?php echo esc_url( $link['url'] ); ?>"<?php if ( $filters ) : ?> rel="nofollow"<?php endif; ?>><?php echo esc_html( $link['name'] ); ?></a></li>
			<?php endforeach; ?>
		</ul>
	</nav>
	<?php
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
	$active = count( $filters ) + count( $chosen );
	if ( isset( $route['orderby'] ) ) {
		$filters['orderby'] = $route['orderby'];
	}
	solidmint_catalog_filter_categories( $filters + $attribute_fields );
	?>
	<details class="shop-facets"<?php if ( $active ) : ?> open<?php endif; ?>>
		<summary>
			<?php esc_html_e( 'Filter products', 'solidmint' ); ?>
			<?php if ( $active ) : ?>
				<span class="shop-facets-count"><?php /* translators: %s: number of filters applied. */ echo esc_html( sprintf( __( '%s active', 'solidmint' ), number_format_i18n( $active ) ) ); ?></span>
			<?php endif; ?>
		</summary>
		<div class="shop-facets-content">
			<form class="shop-facet-form" method="get" action="<?php echo esc_url( $base ); ?>">
				<?php foreach ( $route + $attribute_fields as $name => $value ) : ?>
					<input type="hidden" name="<?php echo esc_attr( $name ); ?>" value="<?php echo esc_attr( $value ); ?>">
				<?php endforeach; ?>
				<fieldset class="shop-facet-price">
					<legend><?php /* translators: %s: currency code. */ echo esc_html( sprintf( __( 'Price (%s)', 'solidmint' ), get_woocommerce_currency() ) ); ?></legend>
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
					<?php if ( $active ) : ?><a href="<?php echo esc_url( solidmint_catalog_filter_url( $base, $route ) ); ?>"><?php esc_html_e( 'Clear filters', 'solidmint' ); ?></a><?php endif; ?>
				</div>
			</form>
			<?php solidmint_catalog_filter_attributes( solidmint_catalog_attribute_facets( $chosen ), $base, $route + $filters + $attribute_fields ); ?>
		</div>
	</details>
	<?php
}

function solidmint_catalog_filter_hooks() {
	if ( ! class_exists( 'WooCommerce' ) ) {
		return;
	}
	add_action( 'woocommerce_before_shop_loop', 'solidmint_render_catalog_filters', 8 );
	add_action( 'woocommerce_no_products_found', 'solidmint_render_catalog_filters', 8 );
}
add_action( 'after_setup_theme', 'solidmint_catalog_filter_hooks', 25 );

function solidmint_catalog_filter_styles() {
	if ( solidmint_catalog_filter_view() && ! is_active_sidebar( 'solidmint-store-filters' ) ) {
		wp_enqueue_style( 'solidmint-catalog-filters', get_template_directory_uri() . '/assets/catalog-filters.css', array( 'solidmint-modern' ), wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_catalog_filter_styles', 20 );
