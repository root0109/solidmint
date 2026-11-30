<?php
/** Add local fixtures for the first India feature-parity tests. */
defined( 'ABSPATH' ) || exit;
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
	throw new RuntimeException( 'Run commerce fixtures only in the disposable local store.' );
}
update_option( 'woocommerce_coming_soon', 'no' );

$attribute_id = wc_attribute_taxonomy_id_by_name( 'qa-finish' );
if ( ! $attribute_id ) {
	$attribute_id = wc_create_attribute( array( 'name' => 'QA Finish', 'slug' => 'qa-finish', 'type' => 'select' ) );
}
if ( is_wp_error( $attribute_id ) || ! $attribute_id ) {
	throw new RuntimeException( 'Could not create the test finish attribute.' );
}
$taxonomy = wc_attribute_taxonomy_name( 'qa-finish' );
if ( ! taxonomy_exists( $taxonomy ) ) {
	register_taxonomy( $taxonomy, array( 'product' ), array( 'hierarchical' => true, 'label' => 'QA Finish' ) );
}
$fixture_products = array( 'CHESS' => 'Matte', 'ROBOT' => 'Satin', 'GAME' => 'Matte' );
foreach ( $fixture_products as $name => $finish ) {
	$id = wc_get_product_id_by_sku( 'PARITY-QA-' . $name );
	$product = $id ? wc_get_product( $id ) : false;
	if ( ! $product ) {
		throw new RuntimeException( 'Run the local parity catalogue fixtures first.' );
	}
	$term = get_term_by( 'name', $finish, $taxonomy );
	$term_id = $term ? $term->term_id : wp_insert_term( $finish, $taxonomy );
	if ( is_wp_error( $term_id ) ) {
		throw new RuntimeException( $term_id->get_error_message() );
	}
	$attribute = new WC_Product_Attribute();
	$attribute->set_id( $attribute_id );
	$attribute->set_name( $taxonomy );
	$attribute->set_visible( true );
	$attribute->set_options( array( (int) ( is_array( $term_id ) ? $term_id['term_id'] : $term_id ) ) );
	$attributes = $product->get_attributes();
	$attributes[ $taxonomy ] = $attribute;
	$product->set_attributes( $attributes );
	if ( 'CHESS' === $name ) {
		$product->set_rating_counts( array( 5 => 1 ) );
		$product->set_average_rating( '5.00' );
		$product->set_review_count( 1 );
	}
	$product->save();
}

$variable = wc_get_product( wc_get_product_id_by_sku( 'QA-VARIABLE' ) );
if ( $variable && $variable->is_type( 'variable' ) ) {
	foreach ( $variable->get_children() as $variation_id ) {
		$variation = wc_get_product( $variation_id );
		if ( $variation && 'Blue' === $variation->get_attribute( 'colour' ) ) {
			$variation->set_regular_price( '1799' );
			$variation->save();
		}
	}
	WC_Product_Variable::sync( $variable );
}

$customer = get_user_by( 'login', 'qacare' );
if ( ! $customer ) {
	$customer_id = wp_insert_user( array( 'user_login' => 'qacare', 'user_pass' => 'local-test-only', 'user_email' => 'qa-care@example.test', 'role' => 'customer' ) );
	if ( is_wp_error( $customer_id ) ) {
		throw new RuntimeException( $customer_id->get_error_message() );
	}
	$customer = get_user_by( 'id', $customer_id );
}
$orders = wc_get_orders( array( 'limit' => 1, 'customer_id' => $customer->ID ) );
if ( $orders ) {
	$order = $orders[0];
} else {
	$order = wc_create_order( array( 'customer_id' => $customer->ID, 'status' => 'pending' ) );
	if ( is_wp_error( $order ) ) {
		throw new RuntimeException( $order->get_error_message() );
	}
	$order->add_product( wc_get_product( wc_get_product_id_by_sku( 'PARITY-QA-DEVOTIONAL' ) ), 1 );
	$order->update_meta_data( '_solidmint_qa_care_order', '1' );
	$order->calculate_totals();
	$order->save();
}
WP_CLI::success( 'Native attribute terms and a disposable owned order are ready.' );
