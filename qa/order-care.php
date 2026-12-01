<?php
/** Transactional regression checks. Run only against the disposable local Woo store. */
defined( 'ABSPATH' ) || exit;
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
	throw new RuntimeException( 'Run only in the disposable local QA store.' );
}
if ( ! function_exists( 'solidmint_order_care_submit' ) ) {
	throw new RuntimeException( 'Install an edition containing order-care.php first.' );
}
global $wpdb;
if ( false === $wpdb->query( 'START TRANSACTION' ) ) {
	throw new RuntimeException( 'Could not isolate customer/order fixtures.' );
}
$prior_user = get_current_user_id();
$checks = 0;
$assert = static function ( $condition, $description ) use ( &$checks ) {
	if ( ! $condition ) {
		throw new RuntimeException( $description );
	}
	++$checks;
};
try {
	$stamp = strtolower( wp_generate_password( 12, false ) );
	$user_id = wp_insert_user( array( 'user_login' => 'care-' . $stamp, 'user_pass' => wp_generate_password(), 'user_email' => $stamp . '@example.test', 'role' => 'customer' ) );
	$other_id = wp_insert_user( array( 'user_login' => 'care-other-' . $stamp, 'user_pass' => wp_generate_password(), 'user_email' => 'other-' . $stamp . '@example.test', 'role' => 'customer' ) );
	$assert( ! is_wp_error( $user_id ) && ! is_wp_error( $other_id ), 'Create disposable account fixtures.' );
	$order = wc_create_order( array( 'customer_id' => $user_id, 'status' => 'pending' ) );
	$order->set_total( 321 );
	$order->save();
	wp_set_current_user( $user_id );
	$make = static function ( $type = 'return', $message = 'The fixture item arrived with a damaged base.' ) use ( $order ) {
		$id = wp_generate_uuid4();
		return array( 'order_id' => (string) $order->get_id(), 'request_id' => $id, 'solidmint_care_nonce' => wp_create_nonce( 'solidmint_order_care_' . $order->get_id() . '_' . $id ), 'request_type' => $type, 'message' => $message );
	};
	$expect_error = static function ( $input, $code ) use ( $assert ) {
		$result = solidmint_order_care_submit( $input );
		$assert( is_wp_error( $result ) && $code === $result->get_error_code(), 'Reject invalid input: ' . $code );
	};
	$input = $make();
	$bad = $input;
	$bad['solidmint_care_nonce'] = 'wrong';
	$expect_error( $bad, 'care_denied' );
	$bad = $input;
	$bad['request_id'] = wp_generate_uuid4();
	$expect_error( $bad, 'care_denied' );
	$expect_error( $make( 'refund' ), 'care_details' );
	$expect_error( $make( 'return', str_repeat( 'x', 2001 ) ), 'care_details' );
	$expect_error( $make( 'return', '  ' ), 'care_details' );
	$bad = $input;
	$bad['message'] = array( 'malformed' );
	$expect_error( $bad, 'care_denied' );
	wp_set_current_user( $other_id );
	$foreign = $make(); // A valid nonce for the attacker is still insufficient.
	$expect_error( $foreign, 'care_denied' );
	ob_start();
	solidmint_order_care_form( $order->get_id() );
	$assert( '' === ob_get_clean(), 'Do not render another customer\'s form or receipts.' );
	$assert( array() === solidmint_order_care_actions( array(), $order ), 'Do not expose an action for another customer.' );
	wp_set_current_user( 0 );
	$expect_error( $input, 'care_denied' );
	wp_set_current_user( $user_id );
	$assert( isset( solidmint_order_care_actions( array(), $order )['solidmint-care'] ), 'Owner has native View order action.' );
	$submitted = solidmint_order_care_submit( $input );
	$assert( ! is_wp_error( $submitted ) && ! $submitted['duplicate'], 'Save owner return request.' . ( is_wp_error( $submitted ) ? ' ' . $submitted->get_error_code() : '' ) );
	$duplicate = solidmint_order_care_submit( $input );
	$assert( ! is_wp_error( $duplicate ) && $duplicate['duplicate'], 'Same form replay returns the original receipt.' );
	$duplicate = solidmint_order_care_submit( $make() );
	$assert( ! is_wp_error( $duplicate ) && $duplicate['duplicate'], 'Identical recent content from a fresh form is deduplicated.' );
	$expect_error( $make( 'enquiry', 'Different fixture question' ), 'care_rate' );
	$saved = wc_get_order( $order->get_id() );
	$saved->read_meta_data( true );
	$requests = $saved->get_meta( '_solidmint_care_requests', true );
	$assert( 1 === count( $requests ) && $input['message'] === $requests[0]['message'] && $user_id === $requests[0]['customer_id'], 'Durable owner-linked receipt exists exactly once.' );
	$notes = wc_get_order_notes( array( 'order_id' => $order->get_id(), 'type' => 'internal', 'limit' => -1 ) );
	$care_notes = array_filter( $notes, static function ( $note ) use ( $input ) { return false !== strpos( $note->content, $input['request_id'] ); } );
	$assert( 1 === count( $care_notes ), 'Exactly one traceable private note, no customer note/email.' );
	$assert( 'pending' === $saved->get_status() && 321.0 === (float) $saved->get_total() && 0.0 === (float) $saved->get_total_refunded(), 'Request leaves payment, total and order status unchanged.' );
	// Age the local receipt to test a new request without sleeping.
	$requests[0]['created'] -= 601;
	$saved->update_meta_data( '_solidmint_care_requests', $requests );
	$saved->save();
	$enquiry = $make( 'enquiry', '<b>Fixture</b> question <script>alert(1)</script>' );
	$key = 'solidmint_care_lock_' . $order->get_id();
	$fixture_lock = array( 'token' => wp_generate_uuid4(), 'expires' => time() + 120 );
	add_option( $key, $fixture_lock, '', false );
	$expect_error( $enquiry, 'care_busy' );
	solidmint_order_care_unlock( $key, array( 'token' => 'other', 'expires' => 0 ) );
	$assert( $fixture_lock === get_option( $key ), 'A competing request cannot release a lock it does not own.' );
	solidmint_order_care_unlock( $key, $fixture_lock );
	$stale_lock = array( 'token' => wp_generate_uuid4(), 'expires' => time() - 1 );
	add_option( $key, $stale_lock, '', false );
	$result = solidmint_order_care_submit( $enquiry );
	$assert( ! is_wp_error( $result ) && 'enquiry' === $result['receipt']['type'] && false === strpos( $result['receipt']['message'], '<' ), 'Expired lock recovers and enquiry is saved as plain text.' );
	$assert( false === get_option( $key ), 'Request releases its temporary lock.' );
	ob_start();
	solidmint_order_care_form( $order->get_id() );
	$form = ob_get_clean();
	$assert( false !== strpos( $form, 'maxlength="2000"' ) && false !== strpos( $form, 'solidmint_care_nonce' ) && false !== strpos( $form, 'aria-describedby="solidmint-care-message-help"' ), 'Owner form includes nonce, server-matched length and accessible guidance.' );
	ob_start();
	solidmint_order_care_admin( $saved );
	$assert( '' === ob_get_clean(), 'Customers cannot render the private staff panel.' );
	$admin = get_user_by( 'login', 'qaadmin' );
	wp_set_current_user( $admin ? $admin->ID : 0 );
	ob_start();
	solidmint_order_care_admin( $saved );
	$panel = ob_get_clean();
	$assert( false !== strpos( $panel, 'Solidmint customer requests' ) && false !== strpos( $panel, $input['request_id'] ), 'Store staff can review the saved receipt and its reference.' );
	WP_CLI::success( $checks . ' order-care regression assertions passed; fixtures are rolled back. HPOS enabled: ' . ( \Automattic\WooCommerce\Utilities\OrderUtil::custom_orders_table_usage_is_enabled() ? 'yes' : 'no' ) );
} finally {
	$wpdb->query( 'ROLLBACK' );
	wp_set_current_user( $prior_user );
	wp_cache_flush();
}
