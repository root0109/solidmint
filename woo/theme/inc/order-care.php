<?php
/** Authenticated order care. WooCommerce retains all account routes and order storage. */
defined( 'ABSPATH' ) || exit;

function solidmint_order_care_types() {
	return array(
		'enquiry' => __( 'Order enquiry', 'solidmint' ),
		'return' => __( 'Return request', 'solidmint' ),
	);
}

function solidmint_order_care_owned_order( $order_id ) {
	if ( ! is_user_logged_in() || ! function_exists( 'wc_get_order' ) ) {
		return false;
	}
	$order = wc_get_order( $order_id );
	return $order instanceof WC_Order && (int) $order->get_customer_id() === get_current_user_id() ? $order : false;
}

function solidmint_order_care_receipts( WC_Order $order ) {
	$stored = $order->get_meta( '_solidmint_care_requests', true );
	return is_array( $stored ) ? array_values( array_filter( $stored, 'is_array' ) ) : array();
}

function solidmint_order_care_actions( $actions, $order ) {
	if ( solidmint_order_care_owned_order( $order->get_id() ) ) {
		$actions['solidmint-care'] = array(
			'url' => $order->get_view_order_url() . '#solidmint-order-care',
			'name' => __( 'Help / return', 'solidmint' ),
			'aria-label' => sprintf( __( 'Help or request a return for order %s', 'solidmint' ), $order->get_order_number() ),
		);
	}
	return $actions;
}
add_filter( 'woocommerce_my_account_my_orders_actions', 'solidmint_order_care_actions', 10, 2 );

function solidmint_order_care_assets() {
	if ( function_exists( 'is_account_page' ) && is_account_page() ) {
		wp_enqueue_style( 'solidmint-order-care', get_template_directory_uri() . '/assets/order-care.css', array( 'solidmint-modern' ), wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_order_care_assets', 20 );

function solidmint_order_care_form( $order_id ) {
	$order = solidmint_order_care_owned_order( $order_id );
	if ( ! $order ) {
		return;
	}
	$request_id = wp_generate_uuid4();
	$requests = solidmint_order_care_receipts( $order );
	?>
	<section id="solidmint-order-care" class="shop-order-care" aria-labelledby="solidmint-order-care-title">
		<h2 id="solidmint-order-care-title"><?php esc_html_e( 'Help with this order', 'solidmint' ); ?></h2>
		<p><?php esc_html_e( 'Send Solidmint an order enquiry or return request. Include the item name and what happened.', 'solidmint' ); ?></p>
		<p id="solidmint-care-explanation"><?php esc_html_e( 'The store team reviews requests and decides eligibility and next steps. Keep the item and packaging while you await instructions.', 'solidmint' ); ?></p>
		<?php if ( solidmint_returns_url() ) : ?>
			<p><a href="<?php echo esc_url( solidmint_returns_url() ); ?>"><?php esc_html_e( 'Read the returns and refunds policy', 'solidmint' ); ?></a></p>
		<?php endif; ?>
		<form method="post" action="<?php echo esc_url( $order->get_view_order_url() ); ?>" aria-describedby="solidmint-care-explanation">
			<input type="hidden" name="solidmint_order_care" value="1">
			<input type="hidden" name="order_id" value="<?php echo esc_attr( $order->get_id() ); ?>">
			<input type="hidden" name="request_id" value="<?php echo esc_attr( $request_id ); ?>">
			<?php wp_nonce_field( 'solidmint_order_care_' . $order->get_id() . '_' . $request_id, 'solidmint_care_nonce', false ); ?>
			<p><label for="solidmint-care-type"><?php esc_html_e( 'Request type', 'solidmint' ); ?> <span aria-hidden="true">*</span></label>
			<select id="solidmint-care-type" name="request_type" required>
				<?php foreach ( solidmint_order_care_types() as $value => $label ) : ?><option value="<?php echo esc_attr( $value ); ?>"><?php echo esc_html( $label ); ?></option><?php endforeach; ?>
			</select></p>
			<p><label for="solidmint-care-message"><?php esc_html_e( 'Request details', 'solidmint' ); ?> <span aria-hidden="true">*</span></label>
			<textarea id="solidmint-care-message" name="message" rows="6" maxlength="2000" required aria-describedby="solidmint-care-message-help"></textarea>
			<span id="solidmint-care-message-help"><?php esc_html_e( 'Required. Up to 2,000 characters. Do not include passwords, card details, UPI PINs or other sensitive payment information. Attachments are not accepted here.', 'solidmint' ); ?></span></p>
			<button type="submit" class="button"><?php esc_html_e( 'Submit request', 'solidmint' ); ?></button>
		</form>
		<?php if ( $requests ) : ?>
			<h3><?php esc_html_e( 'Your submitted requests', 'solidmint' ); ?></h3>
			<ul class="shop-order-care-receipts">
			<?php foreach ( array_reverse( array_slice( $requests, -5 ) ) as $request ) : ?>
				<li><?php echo esc_html( sprintf( __( '%1$s · %2$s · Reference %3$s — submitted for review', 'solidmint' ), solidmint_order_care_types()[ $request['type'] ] ?? '', wp_date( get_option( 'date_format' ) . ' ' . get_option( 'time_format' ), $request['created'] ), $request['id'] ) ); ?></li>
			<?php endforeach; ?>
			</ul>
		<?php endif; ?>
	</section>
	<?php
}
add_action( 'woocommerce_view_order', 'solidmint_order_care_form', 30 );

/** Compare-and-delete only our lock, never another concurrent request's lock. */
function solidmint_order_care_unlock( $key, $value ) {
	global $wpdb;
	$wpdb->delete( $wpdb->options, array( 'option_name' => $key, 'option_value' => maybe_serialize( $value ) ), array( '%s', '%s' ) );
	wp_cache_delete( $key, 'options' );
}

/** Returns a persisted receipt or WP_Error; never changes payment/order status. */
function solidmint_order_care_submit( $input ) {
	$denied = new WP_Error( 'care_denied', __( 'This request could not be submitted. Sign in to the account that placed the order and reopen it.', 'solidmint' ) );
	if ( ! is_array( $input ) || ! isset( $input['order_id'], $input['request_id'], $input['solidmint_care_nonce'], $input['request_type'], $input['message'] ) ) {
		return $denied;
	}
	foreach ( array( 'order_id', 'request_id', 'solidmint_care_nonce', 'request_type', 'message' ) as $field ) {
		if ( ! is_string( $input[ $field ] ) ) {
			return $denied;
		}
	}
	if ( ! ctype_digit( $input['order_id'] ) ) {
		return $denied;
	}
	$order_id = absint( $input['order_id'] );
	$request_id = $input['request_id'];
	if ( ! solidmint_order_care_owned_order( $order_id ) || ! wp_is_uuid( $request_id, 4 ) ||
		! wp_verify_nonce( $input['solidmint_care_nonce'], 'solidmint_order_care_' . $order_id . '_' . $request_id ) ) {
		return $denied;
	}
	$type = $input['request_type'];
	$message = trim( sanitize_textarea_field( $input['message'] ) );
	if ( ! isset( solidmint_order_care_types()[ $type ] ) || '' === $message || strlen( $input['message'] ) > 8000 ||
		( function_exists( 'mb_strlen' ) ? mb_strlen( $message, 'UTF-8' ) : strlen( $message ) ) > 2000 ) {
		return new WP_Error( 'care_details', __( 'Choose an order enquiry or return request and enter details of up to 2,000 characters. Your request has not been saved.', 'solidmint' ) );
	}
	// Use the unique options key for an atomic, insert-only lock.
	global $wpdb;
	$key = 'solidmint_care_lock_' . $order_id;
	$lock = array( 'token' => wp_generate_uuid4(), 'expires' => time() + 120 );
	$previous = get_option( $key );
	if ( is_array( $previous ) && isset( $previous['expires'] ) && $previous['expires'] < time() ) {
		solidmint_order_care_unlock( $key, $previous );
	}
	$inserted = $wpdb->query( $wpdb->prepare(
		"INSERT IGNORE INTO {$wpdb->options} (option_name, option_value, autoload) VALUES (%s, %s, %s)",
		$key, maybe_serialize( $lock ), 'off'
	) );
	if ( 1 !== $inserted ) {
		return new WP_Error( 'care_busy', __( 'Another request is being saved. Wait a moment, then reopen this order to check your submitted requests before trying again.', 'solidmint' ) );
	}
	wp_cache_delete( 'notoptions', 'options' );
	try {
		// Reload under the lock so a second submission sees the first receipt in HPOS or legacy storage.
		$order = solidmint_order_care_owned_order( $order_id );
		if ( ! $order ) {
			return $denied;
		}
		$order->read_meta_data( true );
		$requests = solidmint_order_care_receipts( $order );
		foreach ( $requests as $receipt ) {
			if ( $request_id === $receipt['id'] || ( $type === $receipt['type'] && $message === $receipt['message'] && $receipt['created'] > time() - 600 ) ) {
				return array( 'order_id' => $order_id, 'receipt' => $receipt, 'duplicate' => true );
			}
		}
		$last = end( $requests );
		if ( $last && $last['created'] > time() - 60 ) {
			return new WP_Error( 'care_rate', __( 'Please wait one minute between new requests for this order. Your earlier request is already saved below.', 'solidmint' ) );
		}
		$receipt = array( 'id' => $request_id, 'customer_id' => get_current_user_id(), 'type' => $type, 'message' => $message, 'created' => time() );
		$requests[] = $receipt;
		// This private metadata is the durable source of truth, also displayed to staff below.
		$order->update_meta_data( '_solidmint_care_requests', $requests );
		$order->save_meta_data();
		$order->read_meta_data( true );
		$persisted = solidmint_order_care_receipts( $order );
		if ( ! in_array( $receipt, $persisted, true ) ) {
			return new WP_Error( 'care_save', __( 'We could not confirm that your request was saved. Reopen this order and check your submitted requests before trying again.', 'solidmint' ) );
		}
		try {
			$order->add_order_note( sprintf( "Solidmint customer request [%s]\n%s · Customer account %d\n%s\nPending store review.", $request_id, solidmint_order_care_types()[ $type ], get_current_user_id(), $message ), false, false );
		} catch ( Throwable $note_error ) {
			// A failed convenience note does not erase the saved receipt in the staff order panel.
		}
		return array( 'order_id' => $order_id, 'receipt' => $receipt, 'duplicate' => false );
	} catch ( Throwable $error ) {
		return new WP_Error( 'care_save', __( 'We could not confirm that your request was saved. Reopen this order and check your submitted requests before trying again.', 'solidmint' ) );
	} finally {
		solidmint_order_care_unlock( $key, $lock );
	}
}

function solidmint_order_care_post() {
	if ( 'POST' !== ( $_SERVER['REQUEST_METHOD'] ?? '' ) || '1' !== ( $_POST['solidmint_order_care'] ?? '' ) ||
		! function_exists( 'is_wc_endpoint_url' ) || ! is_account_page() || ! is_wc_endpoint_url( 'view-order' ) ) {
		return;
	}
	$fallback = wc_get_page_permalink( 'myaccount' );
	if ( ! is_user_logged_in() ) {
		wp_safe_redirect( $fallback, 303 );
		exit;
	}
	$result = solidmint_order_care_submit( wp_unslash( $_POST ) );
	if ( is_wp_error( $result ) ) {
		wc_add_notice( $result->get_error_message(), 'error' );
		// Only an authenticated owner may be redirected to an order-specific route.
		$id = isset( $_POST['order_id'] ) && is_string( $_POST['order_id'] ) ? absint( $_POST['order_id'] ) : 0;
		$order = solidmint_order_care_owned_order( $id );
	} else {
		wc_add_notice( sprintf( __( 'Request saved for store review. Your reference is %s. Check this order for your submitted request.', 'solidmint' ), $result['receipt']['id'] ), 'success' );
		$order = solidmint_order_care_owned_order( $result['order_id'] );
	}
	wp_safe_redirect( $order ? $order->get_view_order_url() . '#solidmint-order-care' : $fallback, 303 );
	exit;
}
add_action( 'template_redirect', 'solidmint_order_care_post', 5 );

/** Staff can see the authoritative receipts even if an order-note insert fails. */
function solidmint_order_care_admin( $order ) {
	if ( ! current_user_can( 'edit_shop_order', $order->get_id() ) ) {
		return;
	}
	$requests = solidmint_order_care_receipts( $order );
	if ( ! $requests ) {
		return;
	}
	echo '<div class="order_data_column" style="clear:both;width:100%"><h3>' . esc_html__( 'Solidmint customer requests', 'solidmint' ) . '</h3>';
	foreach ( array_reverse( $requests ) as $request ) {
		echo '<p><strong>' . esc_html( solidmint_order_care_types()[ $request['type'] ] ?? '' ) . '</strong> · ' . esc_html( wp_date( 'Y-m-d H:i T', $request['created'] ) ) . '<br>';
		echo esc_html( sprintf( __( 'Reference %1$s · Customer account %2$d', 'solidmint' ), $request['id'], $request['customer_id'] ) ) . '<br>';
		echo nl2br( esc_html( $request['message'] ) ) . '</p>';
	}
	echo '<p>' . esc_html__( 'Requests require staff review. Manage approvals, communication and any refund separately in WooCommerce.', 'solidmint' ) . '</p></div>';
}
add_action( 'woocommerce_admin_order_data_after_order_details', 'solidmint_order_care_admin' );
