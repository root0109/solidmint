<?php
/** A storefront lookup against WooCommerce's configured Indian shipping zones. */
defined( 'ABSPATH' ) || exit;

function solidmint_india_shipping_enabled() {
	return function_exists( 'wc_shipping_enabled' ) && wc_shipping_enabled() && isset( WC()->countries->get_shipping_countries()['IN'] );
}

function solidmint_register_delivery_route() {
	if ( ! solidmint_india_shipping_enabled() ) {
		return;
	}
	register_rest_route( 'solidmint/v1', '/delivery', array(
		'methods' => WP_REST_Server::READABLE,
		'callback' => 'solidmint_check_delivery',
		'permission_callback' => '__return_true',
		'args' => array(
			'pin' => array( 'required' => true, 'type' => 'string', 'pattern' => '^[1-9][0-9]{5}$' ),
			'state' => array( 'required' => true, 'type' => 'string', 'enum' => array_keys( WC()->countries->get_states( 'IN' ) ) ),
		),
	) );
}
add_action( 'rest_api_init', 'solidmint_register_delivery_route' );

function solidmint_check_delivery( WP_REST_Request $request ) {
	$zone = wc_get_shipping_zone( array( 'destination' => array(
		'country' => 'IN', 'state' => $request->get_param( 'state' ), 'postcode' => $request->get_param( 'pin' ),
	) ) );
	foreach ( $zone->get_shipping_methods( true ) as $method ) {
		if ( ! in_array( $method->id, array( 'local_pickup', 'pickup_location' ), true ) ) {
			return rest_ensure_response( array( 'configured' => true, 'message' => __( 'A delivery method is configured for this area. Confirm availability and charges at checkout.', 'solidmint' ) ) );
		}
	}
	return rest_ensure_response( array( 'configured' => false, 'message' => __( 'We found no delivery method for this state and PIN code. Check your details or contact us.', 'solidmint' ) ) );
}

function solidmint_delivery_form() {
	global $product;
	if ( ! $product instanceof WC_Product || ! $product->needs_shipping() || ! solidmint_india_shipping_enabled() ) {
		return;
	}
	?>
	<form class="shop-delivery" data-delivery-check="<?php echo esc_url( rest_url( 'solidmint/v1/delivery' ) ); ?>" data-error="<?php esc_attr_e( 'Could not look up delivery. Check your PIN code or enter your address at checkout.', 'solidmint' ); ?>" hidden>
		<h2><?php esc_html_e( 'Check delivery', 'solidmint' ); ?></h2>
		<div class="shop-delivery-fields">
			<label><?php esc_html_e( 'State or territory', 'solidmint' ); ?>
				<select name="state" required autocomplete="address-level1">
					<option value=""><?php esc_html_e( 'Select a state', 'solidmint' ); ?></option>
					<?php foreach ( WC()->countries->get_states( 'IN' ) as $key => $state ) : ?>
						<option value="<?php echo esc_attr( $key ); ?>"><?php echo esc_html( $state ); ?></option>
					<?php endforeach; ?>
				</select>
			</label>
			<label><?php esc_html_e( 'PIN code', 'solidmint' ); ?>
				<input name="pin" type="text" inputmode="numeric" autocomplete="postal-code" maxlength="6" pattern="[1-9][0-9]{5}" placeholder="226001" required>
			</label>
			<button type="submit"><?php esc_html_e( 'Check', 'solidmint' ); ?></button>
		</div>
		<p class="shop-delivery-status" role="status"></p>
	</form>
	<?php
}
add_action( 'woocommerce_single_product_summary', 'solidmint_delivery_form', 36 );
