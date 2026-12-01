<?php
/** Staff-entered shipment tracking, gift message and per-product dispatch time. No courier or sender dependency. */
defined( 'ABSPATH' ) || exit;

/* ---- Shipment tracking: staff enter it on the order; shoppers see the number and link, never the carrier. ---- */

function solidmint_shipment_fields() {
	return array(
		'carrier' => __( 'Carrier (staff only)', 'solidmint' ),
		'tracking' => __( 'Tracking number', 'solidmint' ),
		'url' => __( 'Tracking link (optional)', 'solidmint' ),
		'dispatched' => __( 'Dispatch date', 'solidmint' ),
	);
}

function solidmint_shipment_screens() {
	$screens = array( 'shop_order' );
	if ( function_exists( 'wc_get_page_screen_id' ) ) {
		$screens[] = wc_get_page_screen_id( 'shop-order' );
	}
	return array_unique( $screens );
}

function solidmint_shipment_register_box() {
	add_meta_box( 'solidmint-shipment', __( 'Solidmint shipment', 'solidmint' ), 'solidmint_shipment_box', solidmint_shipment_screens(), 'side', 'default' );
}
add_action( 'add_meta_boxes', 'solidmint_shipment_register_box' );

function solidmint_shipment_box( $post_or_order ) {
	$order = wc_get_order( $post_or_order instanceof WP_Post ? $post_or_order->ID : $post_or_order );
	if ( ! $order ) {
		return;
	}
	wp_nonce_field( 'solidmint_shipment', 'solidmint_shipment_nonce' );
	foreach ( solidmint_shipment_fields() as $key => $label ) {
		printf(
			'<p><label for="sm-ship-%1$s"><strong>%2$s</strong></label><br><input class="widefat" id="sm-ship-%1$s" type="%3$s" name="solidmint_ship_%1$s" value="%4$s"></p>',
			esc_attr( $key ), esc_html( $label ), 'dispatched' === $key ? 'date' : ( 'url' === $key ? 'url' : 'text' ), esc_attr( $order->get_meta( '_solidmint_ship_' . $key ) )
		);
	}
	echo '<p class="description">' . esc_html__( 'The tracking number, link and dispatch date show to the shopper. The carrier stays internal.', 'solidmint' ) . '</p>';
}

function solidmint_shipment_save( $order_id ) {
	if ( ! isset( $_POST['solidmint_shipment_nonce'] ) || ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['solidmint_shipment_nonce'] ) ), 'solidmint_shipment' ) || ! current_user_can( 'edit_shop_order', $order_id ) ) {
		return;
	}
	$order = wc_get_order( $order_id );
	if ( ! $order ) {
		return;
	}
	$before = $order->get_meta( '_solidmint_ship_tracking' );
	foreach ( array_keys( solidmint_shipment_fields() ) as $key ) {
		$raw = isset( $_POST[ 'solidmint_ship_' . $key ] ) ? wp_unslash( $_POST[ 'solidmint_ship_' . $key ] ) : '';
		$value = 'url' === $key ? esc_url_raw( $raw, array( 'https', 'http' ) ) : sanitize_text_field( $raw );
		if ( 'dispatched' === $key && $value && ! preg_match( '/^\d{4}-\d{2}-\d{2}$/', $value ) ) {
			$value = '';
		}
		$order->update_meta_data( '_solidmint_ship_' . $key, $value );
	}
	$order->save();
	if ( $order->get_meta( '_solidmint_ship_tracking' ) && $before !== $order->get_meta( '_solidmint_ship_tracking' ) ) {
		$order->add_order_note( __( 'Tracking details added; shown to the customer on the order page.', 'solidmint' ) );
	}
}
add_action( 'woocommerce_process_shop_order_meta', 'solidmint_shipment_save' );

/** Shopper-facing block, used on the order page and in emails. */
function solidmint_shipment_markup( WC_Order $order, $plain = false ) {
	$tracking = $order->get_meta( '_solidmint_ship_tracking' );
	$date = $order->get_meta( '_solidmint_ship_dispatched' );
	if ( ! $tracking && ! $date ) {
		return '';
	}
	$url = esc_url( $order->get_meta( '_solidmint_ship_url' ), array( 'https', 'http' ) );
	$parts = array();
	if ( $date ) {
		/* translators: %s: dispatch date. */
		$parts[] = sprintf( __( 'Dispatched on %s', 'solidmint' ), wp_date( get_option( 'date_format' ), strtotime( $date ) ) );
	}
	if ( $tracking ) {
		/* translators: %s: tracking number. */
		$parts[] = sprintf( __( 'Tracking number: %s', 'solidmint' ), $tracking );
	}
	if ( $plain ) {
		return "\n" . __( 'Shipment', 'solidmint' ) . "\n" . implode( "\n", $parts ) . ( $url ? "\n" . $url : '' ) . "\n";
	}
	$html = '<section class="shop-shipment"><h2>' . esc_html__( 'Shipment', 'solidmint' ) . '</h2><p>' . implode( '<br>', array_map( 'esc_html', $parts ) ) . '</p>';
	if ( $url ) {
		$html .= '<p><a class="button" href="' . esc_url( $url ) . '" rel="noopener">' . esc_html__( 'Track parcel', 'solidmint' ) . '</a></p>';
	}
	return $html . '</section>';
}

add_action( 'woocommerce_order_details_after_order_table', static function ( $order ) {
	echo solidmint_shipment_markup( $order ); // phpcs:ignore WordPress.Security.EscapeOutput -- built from escaped parts.
} );
add_action( 'woocommerce_email_order_meta', static function ( $order, $sent_to_admin, $plain_text ) {
	echo solidmint_shipment_markup( $order, (bool) $plain_text ); // phpcs:ignore WordPress.Security.EscapeOutput
}, 15, 3 );

/* ---- Gift message at checkout ---- */

add_action( 'woocommerce_after_order_notes', static function () {
	?>
	<details class="shop-gift">
		<summary><?php esc_html_e( 'This is a gift', 'solidmint' ); ?></summary>
		<label for="solidmint_gift_message"><?php esc_html_e( 'Gift message (printed on a note, no prices shown)', 'solidmint' ); ?></label>
		<textarea id="solidmint_gift_message" name="solidmint_gift_message" maxlength="200" rows="3"></textarea>
	</details>
	<?php
} );

add_action( 'woocommerce_checkout_create_order', static function ( $order ) {
	// WooCommerce has already verified the checkout nonce before this hook runs.
	$message = isset( $_POST['solidmint_gift_message'] ) ? sanitize_textarea_field( wp_unslash( $_POST['solidmint_gift_message'] ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	$message = mb_substr( $message, 0, 200 );
	if ( '' !== $message ) {
		$order->update_meta_data( '_solidmint_gift_message', $message );
	}
} );

add_action( 'woocommerce_admin_order_data_after_shipping_address', static function ( $order ) {
	$message = $order->get_meta( '_solidmint_gift_message' );
	if ( $message ) {
		echo '<p><strong>' . esc_html__( 'Gift message', 'solidmint' ) . ':</strong><br>' . nl2br( esc_html( $message ) ) . '</p>';
	}
} );
add_action( 'woocommerce_order_details_after_order_table', static function ( $order ) {
	$message = $order->get_meta( '_solidmint_gift_message' );
	if ( $message ) {
		echo '<section class="shop-shipment"><h2>' . esc_html__( 'Gift message', 'solidmint' ) . '</h2><p>' . nl2br( esc_html( $message ) ) . '</p></section>';
	}
}, 20 );

/* ---- Per-product dispatch time, entered by staff ---- */

add_action( 'woocommerce_product_options_general_product_data', static function () {
	woocommerce_wp_text_input( array(
		'id' => '_solidmint_dispatch_days',
		'label' => __( 'Dispatch in (days)', 'solidmint' ),
		'description' => __( 'Shown on the product page, for example 2 or 3-5. Leave blank to show nothing.', 'solidmint' ),
		'desc_tip' => true,
	) );
} );
add_action( 'woocommerce_process_product_meta', static function ( $product_id ) {
	// WooCommerce verifies its own product nonce and capability before this hook.
	$value = isset( $_POST['_solidmint_dispatch_days'] ) ? trim( sanitize_text_field( wp_unslash( $_POST['_solidmint_dispatch_days'] ) ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	update_post_meta( $product_id, '_solidmint_dispatch_days', preg_match( '/^\d{1,2}(-\d{1,2})?$/', $value ) ? $value : '' );
} );
add_action( 'woocommerce_single_product_summary', static function () {
	global $product;
	$days = $product instanceof WC_Product ? get_post_meta( $product->get_id(), '_solidmint_dispatch_days', true ) : '';
	if ( $days && $product->is_in_stock() ) {
		/* translators: %s: number of days or a range such as 3-5. */
		printf( '<p class="shop-dispatch-time">%s</p>', esc_html( sprintf( _n( 'Dispatches from Lucknow within %s day', 'Dispatches from Lucknow within %s days', 1 === (int) $days ? 1 : 2, 'solidmint' ), str_replace( '-', '–', $days ) ) ) );
	}
}, 26 );
