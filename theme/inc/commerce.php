<?php
/** Native commerce layout and product interactions. */
defined( 'ABSPATH' ) || exit;

// Solidmint accepts prepaid orders. Apply the same rule to classic and Store API checkout.
function solidmint_prepaid_gateways( $gateways ) {
	unset( $gateways['cod'] );
	return $gateways;
}
add_filter( 'woocommerce_available_payment_gateways', 'solidmint_prepaid_gateways', PHP_INT_MAX );

function solidmint_product_search( $field_id = '' ) {
	$id = $field_id ?: wp_unique_id( 'solidmint-product-search-' );
	$commerce = function_exists( 'wc_get_products' );
	$label = $commerce ? __( 'Search products', 'solidmint' ) : __( 'Search the site', 'solidmint' );
	?>
	<form class="shop-search" role="search" aria-label="<?php echo esc_attr( $label ); ?>" method="get" action="<?php echo esc_url( home_url( '/' ) ); ?>"<?php if ( $commerce ) : ?> data-product-suggestions="<?php echo esc_url( rest_url( 'wc/store/v1/products' ) ); ?>"<?php endif; ?>>
		<label class="screen-reader-text" for="<?php echo esc_attr( $id ); ?>"><?php echo esc_html( $label ); ?></label>
		<input type="search" id="<?php echo esc_attr( $id ); ?>" name="s" value="<?php echo get_search_query(); ?>" placeholder="<?php echo esc_attr( $label ); ?>" required>
		<?php if ( $commerce ) : ?><input type="hidden" name="post_type" value="product"><?php endif; ?>
		<button type="submit" aria-label="<?php esc_attr_e( 'Search', 'solidmint' ); ?>"><?php if ( $field_id && function_exists( 'solidmint_chrome_icon' ) ) { solidmint_chrome_icon( 'search' ); } else { esc_html_e( 'Search', 'solidmint' ); } ?></button>
		<?php if ( $commerce ) : ?><ul class="shop-search-suggestions" aria-label="<?php esc_attr_e( 'Product suggestions', 'solidmint' ); ?>" hidden></ul><?php endif; ?>
	</form>
	<?php
}

function solidmint_placeholder_src() {
	return get_template_directory_uri() . '/assets/placeholder-product.svg';
}
add_filter( 'woocommerce_placeholder_img_src', 'solidmint_placeholder_src' );

function solidmint_render_image( WC_Product $product, $size = 'woocommerce_thumbnail', array $attributes = array() ) {
	if ( $product->get_image_id() || ( $product->is_type( 'variation' ) && $product->get_parent_id() ) ) {
		// Core builds and escapes this markup; wp_kses_post() would strip fetchpriority, decoding, srcset and sizes.
		echo $product->get_image( $size, $attributes ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
	} else {
		printf( '<div class="shop-image-placeholder"><img src="%s" alt="" width="600" height="600" loading="%s" decoding="async"></div>', esc_url( solidmint_placeholder_src() ), esc_attr( $attributes['loading'] ?? 'lazy' ) );
	}
}

function solidmint_render_products( array $products ) {
	global $post, $product, $woocommerce_loop;
	$previous = array( $post, $product, $woocommerce_loop );
	wc_setup_loop( array( 'columns' => 4, 'total' => count( $products ), 'is_shortcode' => true ) );
	woocommerce_product_loop_start();
	foreach ( $products as $item ) {
		$post = get_post( $item->get_id() );
		if ( ! $post ) {
			continue;
		}
		setup_postdata( $post );
		$product = $item;
		wc_get_template_part( 'content', 'product' );
	}
	woocommerce_product_loop_end();
	list( $post, $product, $woocommerce_loop ) = $previous;
	if ( $post instanceof WP_Post ) {
		setup_postdata( $post );
		$product = $previous[1];
	}
}

function solidmint_open_woo_content() {
	echo '<main id="primary" class="shop-content shop-width shop-commerce">';
}

function solidmint_close_woo_content() {
	echo '</main>';
}

function solidmint_woo_layout() {
	if ( ! class_exists( 'WooCommerce' ) ) {
		return;
	}
	remove_action( 'woocommerce_before_main_content', 'woocommerce_output_content_wrapper', 10 );
	remove_action( 'woocommerce_after_main_content', 'woocommerce_output_content_wrapper_end', 10 );
	remove_action( 'woocommerce_sidebar', 'woocommerce_get_sidebar', 10 );
	add_action( 'woocommerce_before_main_content', 'solidmint_open_woo_content', 10 );
	add_action( 'woocommerce_after_main_content', 'solidmint_close_woo_content', 10 );
	add_action( 'woocommerce_single_product_summary', 'solidmint_product_tools', 38 );
	add_action( 'woocommerce_before_single_product_summary', 'solidmint_open_product_layout', 1 );
	add_action( 'woocommerce_after_single_product_summary', 'solidmint_close_product_layout', 1 );
	add_action( 'woocommerce_after_single_product_summary', 'solidmint_mobile_buy', 2 );
	add_action( 'woocommerce_single_product_summary', 'solidmint_product_eyebrow', 4 );
	add_action( 'woocommerce_single_product_summary', 'solidmint_product_policies', 42 );

	remove_action( 'woocommerce_before_shop_loop_item', 'woocommerce_template_loop_product_link_open', 10 );
	remove_action( 'woocommerce_before_shop_loop_item_title', 'woocommerce_show_product_loop_sale_flash', 10 );
	remove_action( 'woocommerce_after_shop_loop_item_title', 'woocommerce_template_loop_rating', 5 );
	add_action( 'woocommerce_after_shop_loop_item_title', 'solidmint_card_meta', 5 );
	remove_action( 'woocommerce_before_shop_loop_item_title', 'woocommerce_template_loop_product_thumbnail', 10 );
	remove_action( 'woocommerce_shop_loop_item_title', 'woocommerce_template_loop_product_title', 10 );
	remove_action( 'woocommerce_after_shop_loop_item', 'woocommerce_template_loop_product_link_close', 5 );
	add_action( 'woocommerce_before_shop_loop_item', 'solidmint_card_open', 10 );
	add_action( 'woocommerce_shop_loop_item_title', 'solidmint_card_title', 10 );
	add_action( 'woocommerce_after_shop_loop_item', 'solidmint_open_card_cta', 8 );
	add_action( 'woocommerce_after_shop_loop_item', 'solidmint_card_end', 12 );
}
add_action( 'after_setup_theme', 'solidmint_woo_layout', 20 );

function solidmint_store_filters() {
	if ( is_active_sidebar( 'solidmint-store-filters' ) ) {
		printf( '<section class="shop-catalog-filters" aria-label="%s">', esc_attr__( 'Filter products', 'solidmint' ) );
		dynamic_sidebar( 'solidmint-store-filters' );
		echo '</section>';
	}
}

function solidmint_mini_cart() {
	if ( ! solidmint_cart_url() || ! WP_Block_Type_Registry::get_instance()->is_registered( 'woocommerce/mini-cart' ) ) {
		return '';
	}
	return do_blocks( '<!-- wp:woocommerce/mini-cart /-->' );
}

function solidmint_open_product_layout() {
	echo '<div class="shop-product-layout">';
}

function solidmint_close_product_layout() {
	echo '</div>';
}

function solidmint_mobile_buy() {
	global $product;
	if ( ! $product instanceof WC_Product || ! $product->is_purchasable() || ! $product->is_in_stock() || ! $product->is_type( array( 'simple', 'variable' ) ) ) {
		return;
	}
	?>
	<div class="shop-mobile-buy" data-mobile-buy hidden>
		<div><strong><?php echo esc_html( $product->get_name() ); ?></strong><?php echo wp_kses_post( $product->get_price_html() ); ?></div>
		<button type="button"><?php echo $product->is_type( 'variable' ) ? esc_html__( 'Choose options', 'solidmint' ) : esc_html__( 'Add to cart', 'solidmint' ); ?></button>
	</div>
	<?php
}

function solidmint_product_category( WC_Product $product ) {
	$category_ids = $product->get_category_ids();
	$category = $category_ids ? get_term( $category_ids[0], 'product_cat' ) : null;
	return $category instanceof WP_Term && 'uncategorized' !== $category->slug ? $category->name : '';
}

function solidmint_product_eyebrow() {
	global $product;
	$label = $product instanceof WC_Product ? solidmint_product_category( $product ) : '';
	if ( $label ) {
		printf( '<p class="shop-product-eyebrow">%s</p>', esc_html( $label ) );
	}
}

function solidmint_product_policies() {
	$links = array_filter( array(
		__( 'Delivery', 'solidmint' ) => solidmint_shipping_url(),
		__( 'Returns and refunds', 'solidmint' ) => solidmint_returns_url(),
		__( 'Product care', 'solidmint' ) => solidmint_public_page_url( solidmint_find_template_page( 'product-care', true ) ),
	) );
	if ( ! $links ) {
		return;
	}
	printf( '<nav class="shop-product-policies" aria-label="%s">', esc_attr__( 'Product and delivery terms', 'solidmint' ) );
	foreach ( $links as $title => $url ) {
		solidmint_navigation_link( $title, $url );
	}
	echo '</nav>';
}

function solidmint_item_attributes( WC_Product $product, $current = false, $category = null ) {
	$availability = array(
		'instock' => __( 'In stock', 'solidmint' ),
		'outofstock' => __( 'Out of stock', 'solidmint' ),
		'onbackorder' => __( 'Available on backorder', 'solidmint' ),
	);
	echo ' data-store-item';
	if ( $current ) {
		echo ' data-current-item';
	}
	printf( ' data-id="%s" data-title="%s" data-url="%s" data-price="%s" data-category="%s" data-availability="%s" data-description="%s"',
		esc_attr( (string) $product->get_id() ),
		esc_attr( $product->get_name() ),
		esc_url( $product->get_permalink() ),
		esc_attr( wp_strip_all_tags( $product->get_price_html() ) ),
		esc_attr( $category ?? solidmint_product_category( $product ) ),
		esc_attr( $availability[ $product->get_stock_status() ] ?? '' ),
		esc_attr( wp_trim_words( wp_strip_all_tags( $product->get_short_description() ), 38 ) )
	);
}

function solidmint_buyer_actions( $product, $on_card = false ) {
	$save = $on_card ? __( 'Save', 'solidmint' ) : __( 'Save item', 'solidmint' );
	$compare = $on_card ? __( 'Compare', 'solidmint' ) : __( 'Compare item', 'solidmint' );
	$quick = __( 'Quick look', 'solidmint' );
	?>
	<div class="shop-buyer-actions<?php echo $on_card ? ' shop-card-tools' : ''; ?>">
		<div data-store-enhanced hidden>
			<button type="button" data-item-toggle="saved" aria-pressed="false" title="<?php echo esc_attr( $save ); ?>"><?php if ( $on_card ) { solidmint_chrome_icon( 'saved' ); } ?><span<?php echo $on_card ? ' class="screen-reader-text"' : ''; ?>><?php echo esc_html( $save ); ?></span></button>
			<button type="button" data-item-toggle="compare" aria-pressed="false" title="<?php echo esc_attr( $compare ); ?>"><?php if ( $on_card ) { solidmint_chrome_icon( 'compare' ); } ?><span<?php echo $on_card ? ' class="screen-reader-text"' : ''; ?>><?php echo esc_html( $compare ); ?></span></button>
		</div>
		<?php if ( $on_card ) : ?>
			<a href="<?php echo esc_url( $product->get_permalink() ); ?>" data-quick-product data-open-label="<?php esc_attr_e( 'View product', 'solidmint' ); ?>" title="<?php echo esc_attr( $quick ); ?>"><?php solidmint_chrome_icon( 'view' ); ?><span class="screen-reader-text"><?php echo esc_html( $quick ); ?></span></a>
		<?php endif; ?>
	</div>
	<p class="shop-list-status" data-store-status role="status"></p>
	<?php
}

function solidmint_product_tools() {
	global $product;
	if ( ! $product instanceof WC_Product ) {
		return;
	}
	?><div class="shop-product-tools"<?php solidmint_item_attributes( $product, true ); ?>>
		<?php solidmint_buyer_actions( $product ); ?>
	</div><?php
}

/** Whole-percent saving for a simple product on sale; variable products fall back to a plain Sale label. */
function solidmint_discount_percent( WC_Product $product ) {
	if ( $product->is_type( 'variable' ) ) {
		return 0;
	}
	$regular = (float) $product->get_regular_price();
	$sale = (float) $product->get_sale_price();
	return ( $regular > 0 && $sale > 0 && $sale < $regular ) ? (int) floor( ( 1 - $sale / $regular ) * 100 ) : 0;
}

/** One badge at most: sold out, then sale, then featured. Text stays real text for assistive technology. */
function solidmint_card_badges( WC_Product $product ) {
	if ( ! $product->is_in_stock() ) {
		$badge = array( 'soldout', __( 'Out of stock', 'solidmint' ) );
	} elseif ( $product->is_on_sale() ) {
		$percent = solidmint_discount_percent( $product );
		/* translators: %d: discount percentage. */
		$badge = array( 'sale', $percent ? sprintf( __( '%d%% off', 'solidmint' ), $percent ) : __( 'Sale', 'solidmint' ) );
	} elseif ( $product->is_featured() ) {
		$badge = array( 'featured', __( 'Featured', 'solidmint' ) );
	} else {
		return;
	}
	printf( '<span class="shop-badges"><span class="shop-badge shop-badge-%s">%s</span></span>', esc_attr( $badge[0] ), esc_html( $badge[1] ) );
}

/** Rating chip and a low-stock cue, both from real WooCommerce data (nothing is printed without it). */
function solidmint_card_meta() {
	global $product;
	if ( ! $product instanceof WC_Product ) {
		return;
	}
	$reviews = (int) $product->get_review_count();
	$rating = (float) $product->get_average_rating();
	if ( $reviews > 0 && $rating > 0 ) {
		/* translators: 1: average rating, 2: number of reviews. */
		$label = sprintf( __( 'Rated %1$s out of 5 from %2$s reviews', 'solidmint' ), number_format_i18n( $rating, 1 ), number_format_i18n( $reviews ) );
		printf( '<p class="shop-rating" aria-label="%s"><span class="shop-rating-chip" aria-hidden="true">%s</span><span aria-hidden="true">(%s)</span></p>',
			esc_attr( $label ), esc_html( number_format_i18n( $rating, 1 ) ), esc_html( number_format_i18n( $reviews ) ) );
	}
	$stock = $product->get_stock_quantity();
	if ( $product->managing_stock() && $product->is_in_stock() && null !== $stock && $stock > 0 && $stock <= 5 ) {
		/* translators: %d: units left in stock. */
		printf( '<p class="shop-stock-cue">%s</p>', esc_html( sprintf( _n( 'Only %d left', 'Only %d left', $stock, 'solidmint' ), $stock ) ) );
	}
}

function solidmint_card_open() {
	global $product;
	$category = solidmint_product_category( $product );
	printf( '<a href="%s" class="shop-tile-media" aria-label="%s">', esc_url( $product->get_permalink() ), esc_attr( sprintf( __( 'View %s', 'solidmint' ), $product->get_name() ) ) );
	// The WordPress medium size keeps the original aspect ratio, unlike a cropped Woo thumbnail.
	$size = 'contain' === solidmint_current_card_fit() ? 'medium' : 'woocommerce_thumbnail';
	// Tell the browser the rendered width so it picks the smallest sufficient file from the srcset.
	solidmint_render_image( $product, $size, array( 'sizes' => '(max-width: 640px) 46vw, (max-width: 1100px) 30vw, 260px' ) );
	// A second view appears on hover, as on Flipkart and Myntra. Its file is fetched only on the first hover.
	$gallery = $product->get_image_id() ? $product->get_gallery_image_ids() : array();
	if ( $gallery ) {
		$alt = wp_get_attachment_image_url( $gallery[0], $size );
		if ( $alt ) {
			printf( '<img class="shop-tile-alt" data-src="%s" alt="" width="600" height="600" decoding="async" aria-hidden="true">', esc_url( $alt ) );
		}
		printf( '<span class="shop-tile-count" aria-hidden="true">%s%s</span>', function_exists( 'solidmint_product_video' ) && solidmint_product_video( $product->get_id() ) ? '▶ ' : '', esc_html( sprintf( '1/%d', count( $gallery ) + 1 ) ) );
	}
	echo '</a>';
	solidmint_card_badges( $product );
	echo '<div class="shop-tile-copy"';
	solidmint_item_attributes( $product, false, $category );
	echo '>';
	if ( $category ) {
		printf( '<p class="shop-card-category">%s</p>', esc_html( $category ) );
	}
}

function solidmint_card_title() {
	global $product;
	printf( '<h2 class="%s"><a href="%s">%s</a></h2>', esc_attr( apply_filters( 'woocommerce_product_loop_title_classes', 'woocommerce-loop-product__title shop-card-title' ) ), esc_url( $product->get_permalink() ), esc_html( $product->get_name() ) );
}

function solidmint_open_card_cta() {
	echo '<div class="shop-card-cta">';
}

function solidmint_card_end() {
	global $product;
	echo '</div>';
	solidmint_buyer_actions( $product, true );
	echo '</div>';
}

function solidmint_product_classes( $classes, $product ) {
	if ( ! is_product() || get_queried_object_id() !== $product->get_id() ) {
		$classes[] = 'shop-tile';
	}
	return $classes;
}
add_filter( 'woocommerce_post_class', 'solidmint_product_classes', 10, 2 );

/** Return shoppers to the page they came from after signing in to save an item. */
function solidmint_return_url() {
	$raw = isset( $_GET['solidmint_return'] ) ? wp_unslash( $_GET['solidmint_return'] ) : '';
	if ( ! $raw && ! empty( $_REQUEST['_wp_http_referer'] ) ) {
		parse_str( (string) wp_parse_url( wp_unslash( $_REQUEST['_wp_http_referer'] ), PHP_URL_QUERY ), $query );
		$raw = $query['solidmint_return'] ?? '';
	}
	return $raw ? wp_validate_redirect( esc_url_raw( rawurldecode( $raw ) ), '' ) : '';
}
add_filter( 'woocommerce_login_redirect', function ( $redirect ) {
	$return = solidmint_return_url();
	return $return ? $return : $redirect;
} );
add_action( 'woocommerce_before_customer_login_form', function () {
	if ( solidmint_return_url() && ! wc_notice_count( 'notice' ) ) {
		$text = 'yes' === get_option( 'woocommerce_enable_myaccount_registration' )
			? __( 'Sign in or create an account to keep your saved items.', 'solidmint' )
			: __( 'Sign in to keep your saved items.', 'solidmint' );
		wc_print_notice( $text, 'notice' );
	}
} );
