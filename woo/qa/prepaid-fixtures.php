<?php
/** Local prepaid checkout fixture. Never use these labels on a live store. */
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
	throw new RuntimeException( 'Prepaid fixtures are restricted to the disposable localhost store.' );
}
update_option( 'woocommerce_cod_settings', array_replace( (array) get_option( 'woocommerce_cod_settings' ), array( 'enabled' => 'no' ) ) );
update_option( 'woocommerce_bacs_settings', array(
	'enabled' => 'yes', 'title' => 'Test prepaid transfer',
	'description' => 'Local checkout fixture. Use no real payment details.', 'instructions' => '',
) );
