<?php
/**
 * One-page buying: the editable cart sits at the top of Checkout, and a stocked cart's address goes straight to Checkout.
 * An empty cart keeps the normal cart page so shoppers see its empty-state message and a way back to the shop.
 */
defined( 'ABSPATH' ) || exit;

function solidmint_one_page_checkout_active() {
	return function_exists( 'is_checkout' ) && is_checkout() && ! is_wc_endpoint_url() && WC()->cart && ! WC()->cart->is_empty();
}

add_filter( 'the_content', function ( $content ) {
	if ( in_the_loop() && is_main_query() && solidmint_one_page_checkout_active() && has_shortcode( $content, 'woocommerce_checkout' ) && ! has_shortcode( $content, 'woocommerce_cart' ) ) {
		$count = WC()->cart->get_cart_contents_count();
		$summary = sprintf(
			/* translators: 1: item count, 2: cart total */
			_n( '%1$d item · %2$s', '%1$d items · %2$s', $count, 'solidmint' ),
			$count,
			wp_strip_all_tags( WC()->cart->get_cart_total() )
		);
		$next = '<button type="button" class="button shop-step-next" data-next="address">' . esc_html__( 'Continue to delivery', 'solidmint' ) . '</button>';
		return '<div class="shop-checkout-grid" data-step="cart"><details class="shop-step shop-cart-step" open><summary><span class="shop-step-title">' . esc_html__( 'Cart', 'solidmint' ) . '</span><span class="shop-step-summary">' . esc_html( $summary ) . '</span></summary><div class="shop-step-body shop-checkout-cart">[woocommerce_cart]' . $next . '</div></details>' . $content . '</div>';
	}
	return $content;
}, 9 );

add_action( 'wp_enqueue_scripts', function () {
	if ( function_exists( 'is_checkout' ) && is_checkout() && ! is_wc_endpoint_url() ) {
		wp_enqueue_script( 'solidmint-checkout', get_template_directory_uri() . '/assets/checkout.js', array( 'jquery' ), wp_get_theme()->get( 'Version' ), array( 'in_footer' => true, 'strategy' => 'defer' ) );
	}
} );

add_action( 'template_redirect', function () {
	if ( function_exists( 'is_cart' ) && is_cart() && WC()->cart && ! WC()->cart->is_empty() && solidmint_page_has_checkout_shortcode() ) {
		wp_safe_redirect( wc_get_checkout_url() );
		exit;
	}
} );

function solidmint_page_has_checkout_shortcode() {
	$page = get_post( wc_get_page_id( 'checkout' ) );
	return $page && has_shortcode( $page->post_content, 'woocommerce_checkout' );
}

add_filter( 'body_class', function ( $classes ) {
	if ( solidmint_one_page_checkout_active() ) {
		$classes[] = 'solidmint-one-page-checkout';
	}
	return $classes;
} );

/** Payment is the third step; its heading sits outside #payment, which WooCommerce refreshes as a fragment. */
add_action( 'woocommerce_review_order_before_payment', function () {
	echo '<h3 class="shop-payment-title"><span class="shop-step-title">' . esc_html__( 'Payment', 'solidmint' ) . '</span></h3>';
} );
