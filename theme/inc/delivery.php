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

/**
 * Courier quotes from a courier plugin (Shiprocket, Delhivery, Ekart or an aggregator).
 * Shoppers never see which courier ships their order: the theme reduces any number of quotes to one promise,
 * the full range of delivery days and the lowest charge, and ignores carrier names. A plugin supplies the quotes through
 * the solidmint_delivery_quotes filter as array( array( 'days_min' => int, 'days_max' => int, 'charge' => float|null ), ... ).
 * Keep courier lookups server-side with a short timeout and a transient cache so a slow courier cannot slow a page.
 */
function solidmint_delivery_quote_text( array $quotes ) {
	$min = 0;
	$max = 0;
	$charge = null;
	foreach ( $quotes as $quote ) {
		if ( ! is_array( $quote ) ) {
			continue;
		}
		$low = isset( $quote['days_min'] ) ? absint( $quote['days_min'] ) : 0;
		$high = isset( $quote['days_max'] ) ? absint( $quote['days_max'] ) : $low;
		if ( $low ) {
			$min = $min ? min( $min, $low ) : $low;
			$max = max( $max, $high, $low );
		}
		if ( isset( $quote['charge'] ) && is_numeric( $quote['charge'] ) ) {
			$charge = null === $charge ? (float) $quote['charge'] : min( $charge, (float) $quote['charge'] );
		}
	}
	$parts = array();
	if ( $min ) {
		/* translators: 1: fewest days, 2: most days. */
		$parts[] = $max > $min ? sprintf( __( 'Delivers in %1$d-%2$d days.', 'solidmint' ), $min, $max ) : sprintf( /* translators: %d: days. */ _n( 'Delivers in %d day.', 'Delivers in %d days.', $min, 'solidmint' ), $min );
	}
	if ( null !== $charge ) {
		$parts[] = $charge > 0 ? sprintf( /* translators: %s: delivery charge. */ __( 'Delivery from %s.', 'solidmint' ), wp_strip_all_tags( wc_price( $charge ) ) ) : __( 'Free delivery.', 'solidmint' );
	}
	return implode( ' ', $parts );
}

function solidmint_check_delivery( WP_REST_Request $request ) {
	$pin = (string) $request->get_param( 'pin' );
	$state = (string) $request->get_param( 'state' );
	$quotes = apply_filters( 'solidmint_delivery_quotes', array(), $pin, $state );
	$quotes = is_array( $quotes ) ? $quotes : array();
	$text = solidmint_delivery_quote_text( $quotes );
	if ( '' !== $text ) {
		return rest_ensure_response( array( 'configured' => true, 'message' => $text . ' ' . __( 'Confirm availability and charges at checkout.', 'solidmint' ) ) );
	}
	$zone = wc_get_shipping_zone( array( 'destination' => array( 'country' => 'IN', 'state' => $state, 'postcode' => $pin ) ) );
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
