<?php
/**
 * Account-linked saved items. Signed-in shoppers keep one list across devices (user meta);
 * guests are sent to sign in when they save, and their browser list is merged on arrival.
 */
defined( 'ABSPATH' ) || exit;

const SOLIDMINT_SAVED_META = 'solidmint_saved_products';
const SOLIDMINT_SAVED_LIMIT = 40;

function solidmint_saved_ids( $user_id ) {
	$ids = get_user_meta( $user_id, SOLIDMINT_SAVED_META, true );
	return is_array( $ids ) ? array_values( array_unique( array_map( 'absint', $ids ) ) ) : array();
}

/** Build the display record for a saved product, from store data (never from the client). */
function solidmint_saved_item( $id ) {
	$product = wc_get_product( $id );
	if ( ! $product || 'publish' !== $product->get_status() ) {
		return null;
	}
	$availability = array(
		'instock' => __( 'In stock', 'solidmint' ),
		'outofstock' => __( 'Out of stock', 'solidmint' ),
		'onbackorder' => __( 'Available on backorder', 'solidmint' ),
	);
	return array(
		'id' => (string) $product->get_id(),
		'title' => $product->get_name(),
		'url' => $product->get_permalink(),
		'price' => html_entity_decode( wp_strip_all_tags( $product->get_price_html() ), ENT_QUOTES, 'UTF-8' ),
		'category' => solidmint_product_category( $product ),
		'availability' => $availability[ $product->get_stock_status() ] ?? '',
		'description' => wp_trim_words( wp_strip_all_tags( $product->get_short_description() ), 38 ),
	);
}

function solidmint_saved_response( $ids ) {
	$items = array();
	foreach ( $ids as $id ) {
		$item = solidmint_saved_item( $id );
		if ( $item ) {
			$items[] = $item;
		}
	}
	return rest_ensure_response( array( 'items' => $items ) );
}

add_action( 'rest_api_init', function () {
	$can = static fn() => is_user_logged_in();
	register_rest_route( 'solidmint/v1', '/saved', array(
		array(
			'methods' => 'GET',
			'permission_callback' => $can,
			'callback' => static fn() => solidmint_saved_response( solidmint_saved_ids( get_current_user_id() ) ),
		),
		array(
			'methods' => 'POST',
			'permission_callback' => $can,
			'args' => array( 'ids' => array( 'required' => true, 'type' => 'array', 'items' => array( 'type' => 'integer' ) ) ),
			'callback' => static function ( WP_REST_Request $request ) {
				$ids = array_slice( array_values( array_unique( array_filter( array_map( 'absint', (array) $request['ids'] ) ) ) ), 0, SOLIDMINT_SAVED_LIMIT );
				$ids = array_values( array_filter( $ids, static fn( $id ) => 'product' === get_post_type( $id ) ) );
				update_user_meta( get_current_user_id(), SOLIDMINT_SAVED_META, $ids );
				return solidmint_saved_response( $ids );
			},
		),
	) );
} );

/** Attributes the storefront script reads from the dialog: the endpoint and its nonce, for signed-in shoppers only. */
function solidmint_saved_dialog_attributes() {
	if ( is_user_logged_in() ) {
		return sprintf( 'data-saved-api="%s" data-saved-nonce="%s" ', esc_url( rest_url( 'solidmint/v1/saved' ) ), esc_attr( wp_create_nonce( 'wp_rest' ) ) );
	}
	return '';
}
