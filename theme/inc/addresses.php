<?php
/**
 * Named delivery addresses ("Home", "Work") for signed-in shoppers, picked in one tap at checkout.
 * Checkout is also arranged as collapsible steps so the page stays short.
 */
defined( 'ABSPATH' ) || exit;

const SOLIDMINT_ADDRESS_META = 'solidmint_addresses';
const SOLIDMINT_ADDRESS_LIMIT = 6;

function solidmint_address_keys() {
	return array( 'first_name', 'last_name', 'address_1', 'address_2', 'city', 'state', 'postcode', 'country', 'phone' );
}

function solidmint_saved_addresses( $user_id ) {
	$addresses = get_user_meta( $user_id, SOLIDMINT_ADDRESS_META, true );
	return is_array( $addresses ) ? array_values( $addresses ) : array();
}

function solidmint_address_line( array $a ) {
	return implode( ', ', array_filter( array( trim( ( $a['first_name'] ?? '' ) . ' ' . ( $a['last_name'] ?? '' ) ), $a['address_1'] ?? '', $a['city'] ?? '', $a['postcode'] ?? '' ) ) );
}

/** Opens the delivery-address step and lists saved addresses. The step is collapsed when a saved address can be used. */
add_action( 'woocommerce_checkout_before_customer_details', function () {
	$addresses = is_user_logged_in() ? solidmint_saved_addresses( get_current_user_id() ) : array();
	printf( '<details class="shop-step shop-address-step" open><summary><span class="shop-step-title">%s</span><span class="shop-step-summary" data-address-summary></span></summary><div class="shop-step-body">',
		esc_html__( 'Delivery address', 'solidmint' ) );
	if ( ! $addresses ) {
		return;
	}
	printf( '<div class="shop-address-book" role="radiogroup" aria-label="%s" data-api="%s" data-nonce="%s">', esc_attr__( 'Saved addresses', 'solidmint' ), esc_url( rest_url( 'solidmint/v1/addresses' ) ), esc_attr( wp_create_nonce( 'wp_rest' ) ) );
	foreach ( $addresses as $i => $a ) {
		printf( '<div class="shop-address-chip" data-address-id="%1$s"><label><input type="radio" name="solidmint_address_choice" value="%1$s" data-fill="%2$s"%3$s><span class="shop-address-name">%4$s</span><span class="shop-address-line">%5$s</span></label><button type="button" data-remove-address="%1$s" aria-label="%6$s">%7$s</button></div>',
			esc_attr( $a['id'] ), esc_attr( wp_json_encode( $a['fields'] ) ), checked( 0, $i, false ), esc_html( $a['label'] ), esc_html( solidmint_address_line( $a['fields'] ) ),
			/* translators: %s: address name */
			esc_attr( sprintf( __( 'Remove address %s', 'solidmint' ), $a['label'] ) ), esc_html__( 'Remove', 'solidmint' ) );
	}
	printf( '<div class="shop-address-chip shop-address-new"><label><input type="radio" name="solidmint_address_choice" value="new"><span class="shop-address-name">%s</span></label></div></div>', esc_html__( 'Use a new address', 'solidmint' ) );
} );

add_action( 'woocommerce_checkout_after_customer_details', function () {
	echo '<p class="shop-step-error" role="alert" hidden></p><button type="button" class="button shop-step-next" data-next="payment">' . esc_html__( 'Continue to payment', 'solidmint' ) . '</button></div></details>';
} );

/** "Save this address" control, shown to signed-in shoppers under the billing fields. */
add_action( 'woocommerce_after_checkout_billing_form', function () {
	if ( ! is_user_logged_in() ) {
		return;
	}
	printf( '<div class="shop-save-address"><label><input type="checkbox" name="solidmint_save_address" value="1"> %s</label><input type="text" name="solidmint_address_label" maxlength="30" placeholder="%s" aria-label="%s"></div>',
		esc_html__( 'Save this address for next time', 'solidmint' ), esc_attr__( 'Name it, for example Home or Work', 'solidmint' ), esc_attr__( 'Address name', 'solidmint' ) );
} );

add_action( 'woocommerce_checkout_order_processed', function ( $order_id, $posted ) {
	if ( ! is_user_logged_in() || empty( $_POST['solidmint_save_address'] ) ) { // phpcs:ignore WordPress.Security.NonceVerification -- WooCommerce verified the checkout nonce.
		return;
	}
	$label = isset( $_POST['solidmint_address_label'] ) ? sanitize_text_field( wp_unslash( $_POST['solidmint_address_label'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	$label = mb_substr( $label ? $label : __( 'Address', 'solidmint' ), 0, 30 );
	$fields = array();
	foreach ( solidmint_address_keys() as $key ) {
		$fields[ $key ] = isset( $posted[ 'billing_' . $key ] ) ? sanitize_text_field( (string) $posted[ 'billing_' . $key ] ) : '';
	}
	$user_id = get_current_user_id();
	$addresses = array_values( array_filter( solidmint_saved_addresses( $user_id ), static fn( $a ) => strcasecmp( $a['label'], $label ) ) );
	array_unshift( $addresses, array( 'id' => substr( md5( $label . microtime() ), 0, 10 ), 'label' => $label, 'fields' => $fields ) );
	update_user_meta( $user_id, SOLIDMINT_ADDRESS_META, array_slice( $addresses, 0, SOLIDMINT_ADDRESS_LIMIT ) );
}, 10, 2 );

add_action( 'rest_api_init', function () {
	register_rest_route( 'solidmint/v1', '/addresses/(?P<id>[a-z0-9]+)', array(
		'methods' => 'DELETE',
		'permission_callback' => static fn() => is_user_logged_in(),
		'callback' => static function ( WP_REST_Request $request ) {
			$user_id = get_current_user_id();
			$kept = array_values( array_filter( solidmint_saved_addresses( $user_id ), static fn( $a ) => $a['id'] !== $request['id'] ) );
			update_user_meta( $user_id, SOLIDMINT_ADDRESS_META, $kept );
			return rest_ensure_response( array( 'remaining' => count( $kept ) ) );
		},
	) );
} );
