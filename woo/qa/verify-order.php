<?php
/** Read a local checkout in WooCommerce and verify an offline administrative refund. */
defined( 'ABSPATH' ) || exit;

if ( 'http://localhost:18080' !== untrailingslashit( home_url() ) || ! defined( 'WP_CLI' ) || ! WP_CLI ) {
	throw new RuntimeException( 'Run the refund check only in the disposable local store.' );
}

$orders = wc_get_orders( array( 'limit' => 10, 'billing_email' => 'qa@example.test', 'orderby' => 'date', 'order' => 'DESC' ) );
$order = null;
foreach ( $orders as $candidate ) {
	if ( 'bacs' === $candidate->get_payment_method() && $candidate->get_remaining_refund_amount() > 0 ) {
		$order = $candidate;
		break;
	}
}
if ( ! $order || 'INR' !== $order->get_currency() || 'IN' !== $order->get_billing_country() ||
	'226001' !== $order->get_billing_postcode() || $order->get_item_count() !== 2 || ! in_array( 'qa10', $order->get_coupon_codes(), true ) ) {
	throw new RuntimeException( 'Run the disposable prepaid order fixture with both products and its coupon before checking a refund.' );
}

$has_variation = false;
foreach ( $order->get_items() as $item ) {
	$has_variation = $has_variation || $item->get_variation_id() > 0;
}
if ( ! $has_variation || (float) $order->get_shipping_total() <= 0 ) {
	throw new RuntimeException( 'The local order should contain a variation and a positive delivery charge.' );
}

if ( $order->is_paid() || ! $order->has_status( 'on-hold' ) ) {
	throw new RuntimeException( 'A test transfer must wait on hold until funds are cleared.' );
}
$order->payment_complete( 'disposable-qa-transfer' );
if ( ! wc_get_order( $order->get_id() )->is_paid() ) {
	throw new RuntimeException( 'WooCommerce did not confirm the simulated prepaid transfer.' );
}

$refund = wc_create_refund( array(
	'order_id' => $order->get_id(),
	'amount' => $order->get_remaining_refund_amount(),
	'reason' => 'Disposable local test refund',
	'refund_payment' => false,
) );
if ( is_wp_error( $refund ) || ! wc_get_order( $order->get_id() )->has_status( 'refunded' ) ) {
	throw new RuntimeException( 'WooCommerce did not record the offline refund.' );
}
WP_CLI::success( 'Local order record, INR, variation, coupon and delivery charge verified, then fully refunded in WooCommerce.' );
