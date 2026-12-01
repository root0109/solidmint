<?php
/** Optional product video: a YouTube or Vimeo link per product, opened in a lightbox so no video code loads until it is wanted. */
defined( 'ABSPATH' ) || exit;

/** Returns array( provider, id ) for a YouTube or Vimeo link, or an empty array. */
function solidmint_parse_video_url( $url ) {
	$url = trim( (string) $url );
	if ( preg_match( '~^https?://(?:www\.|m\.)?(?:youtube\.com/(?:watch\?(?:[^#]*&)?v=|embed/|shorts/)|youtu\.be/)([A-Za-z0-9_-]{11})~', $url, $m ) ) {
		return array( 'youtube', $m[1] );
	}
	if ( preg_match( '~^https?://(?:www\.)?vimeo\.com/(?:video/)?(\d{6,12})~', $url, $m ) ) {
		return array( 'vimeo', $m[1] );
	}
	return array();
}

function solidmint_video_embed_url( $url ) {
	$parsed = solidmint_parse_video_url( $url );
	if ( ! $parsed ) {
		return '';
	}
	return 'youtube' === $parsed[0]
		? 'https://www.youtube-nocookie.com/embed/' . $parsed[1] . '?autoplay=1&rel=0'
		: 'https://player.vimeo.com/video/' . $parsed[1] . '?autoplay=1&dnt=1';
}

add_action( 'woocommerce_product_options_general_product_data', static function () {
	woocommerce_wp_text_input( array(
		'id' => '_solidmint_video_url',
		'label' => __( 'Product video link', 'solidmint' ),
		'description' => __( 'A YouTube or Vimeo address. It opens in a lightbox from the product gallery.', 'solidmint' ),
		'desc_tip' => true,
		'type' => 'url',
	) );
} );
add_action( 'woocommerce_process_product_meta', static function ( $product_id ) {
	// WooCommerce verifies its own product nonce and capability before this hook.
	$url = isset( $_POST['_solidmint_video_url'] ) ? esc_url_raw( trim( wp_unslash( $_POST['_solidmint_video_url'] ) ), array( 'https', 'http' ) ) : ''; // phpcs:ignore WordPress.Security.NonceVerification
	update_post_meta( $product_id, '_solidmint_video_url', solidmint_parse_video_url( $url ) ? $url : '' );
} );

function solidmint_product_video( $product_id ) {
	$url = get_post_meta( $product_id, '_solidmint_video_url', true );
	return $url && solidmint_parse_video_url( $url ) ? $url : '';
}

// WooCommerce prints gallery slides inside the gallery wrapper, so the button goes in the buying column instead.
add_action( 'woocommerce_single_product_summary', static function () {
	global $product;
	if ( $product instanceof WC_Product && solidmint_product_video( $product->get_id() ) ) {
		printf(
			'<button type="button" class="shop-video-button" data-video-open><svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg><span>%s</span></button>',
			esc_html__( 'Watch video', 'solidmint' )
		);
	}
}, 36 );

add_action( 'wp_footer', static function () {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return;
	}
	$embed = solidmint_video_embed_url( solidmint_product_video( get_queried_object_id() ) );
	if ( ! $embed ) {
		return;
	}
	?>
	<dialog class="shop-video-dialog" data-video-dialog data-embed="<?php echo esc_url( $embed ); ?>" aria-label="<?php esc_attr_e( 'Product video', 'solidmint' ); ?>">
		<form method="dialog"><button type="submit" class="shop-video-close" autofocus><?php esc_html_e( 'Close', 'solidmint' ); ?></button></form>
		<div class="shop-video-frame" data-video-frame></div>
	</dialog>
	<?php
}, 20 );
