<?php
/** Shared store footer and buyer-tools dialog. */
defined( 'ABSPATH' ) || exit;
$operator = trim( get_theme_mod( 'solidmint_operator', 'Zaprit Technologies' ) );
$social_links = array();
foreach ( array( 'instagram' => 'Instagram', 'facebook' => 'Facebook', 'youtube' => 'YouTube', 'pinterest' => 'Pinterest', 'x' => 'X', 'linkedin' => 'LinkedIn', 'whatsapp' => 'WhatsApp' ) as $network => $label ) {
	$url = esc_url_raw( get_theme_mod( 'solidmint_social_' . $network, '' ), array( 'https', 'http' ) );
	if ( $url && wp_parse_url( $url, PHP_URL_HOST ) ) {
		$social_links[ $label ] = $url;
	}
}
$payment_gateways = array();
if ( function_exists( 'WC' ) && isset( WC()->session ) && solidmint_public_page_url( wc_get_page_id( 'checkout' ) ) ) {
	$payment_gateways = WC()->payment_gateways()->get_available_payment_gateways();
}
?>

<footer class="site-footer" data-site-footer>
	<div class="shop-width footer-shell">
		<div class="footer-main">
			<div class="footer-brand">
				<?php solidmint_brand(); ?>
				<?php if ( $operator ) : ?>
					<p><?php echo esc_html( sprintf( __( 'Operated by %s', 'solidmint' ), $operator ) ); ?></p>
				<?php endif; ?>
				<p><?php esc_html_e( 'Dispatch from Lucknow, India', 'solidmint' ); ?></p>
				<?php if ( $social_links ) : ?>
				<ul class="footer-social" role="list" aria-label="<?php esc_attr_e( 'Follow Solidmint', 'solidmint' ); ?>">
						<?php foreach ( $social_links as $label => $url ) : ?>
							<li><a href="<?php echo esc_url( $url ); ?>" rel="me noopener"><?php echo esc_html( $label ); ?></a></li>
						<?php endforeach; ?>
					</ul>
				<?php endif; ?>
			</div>
			<?php solidmint_store_navigation(); ?>
		</div>
		<?php if ( get_theme_mod( 'solidmint_show_footer_widgets', false ) && is_active_sidebar( 'solidmint-footer' ) ) : ?>
			<div class="footer-widgets"><?php dynamic_sidebar( 'solidmint-footer' ); ?></div>
		<?php endif; ?>
		<div class="footer-bottom">
			<small>&copy; <?php echo esc_html( wp_date( 'Y' ) ); ?> <?php echo esc_html( $operator ?: get_bloginfo( 'name', 'display' ) ); ?></small>
			<?php if ( $payment_gateways ) : ?>
				<ul class="footer-payments" role="list" aria-label="<?php esc_attr_e( 'Payment options', 'solidmint' ); ?>">
					<?php foreach ( $payment_gateways as $gateway ) : ?>
						<?php $icon = wp_kses_post( $gateway->get_icon() ); ?>
						<li>
							<?php if ( $icon ) : ?>
								<span aria-hidden="true"><?php echo $icon; // WooCommerce gateway icon filtered above. ?></span>
								<span class="screen-reader-text"><?php echo esc_html( wp_strip_all_tags( $gateway->get_title() ) ); ?></span>
							<?php else : ?>
								<span><?php echo esc_html( wp_strip_all_tags( $gateway->get_title() ) ); ?></span>
							<?php endif; ?>
						</li>
					<?php endforeach; ?>
				</ul>
			<?php endif; ?>
		</div>
	</div>
</footer>
<dialog class="shop-dialog" id="solidmint-buyer-tools" aria-labelledby="solidmint-buyer-title"
	data-empty="<?php esc_attr_e( 'No items in this list yet.', 'solidmint' ); ?>"
	data-remove="<?php esc_attr_e( 'Remove', 'solidmint' ); ?>"
	data-clear="<?php esc_attr_e( 'Clear list', 'solidmint' ); ?>"
	data-compare-limit="<?php esc_attr_e( 'Compare up to four products. Remove one to add another.', 'solidmint' ); ?>"
	data-compare-price="<?php esc_attr_e( 'Price when added', 'solidmint' ); ?>"
	data-compare-category="<?php esc_attr_e( 'Category', 'solidmint' ); ?>"
	data-compare-availability="<?php esc_attr_e( 'Availability when added', 'solidmint' ); ?>">
	<div class="dialog-heading">
		<h2 id="solidmint-buyer-title"></h2>
		<form method="dialog"><button type="submit" autofocus><?php esc_html_e( 'Close', 'solidmint' ); ?></button></form>
	</div>
	<div data-panel-content></div>
	<button type="button" data-clear-items hidden><?php esc_html_e( 'Clear list', 'solidmint' ); ?></button>
</dialog>
<?php wp_footer(); ?>
</body>
</html>
