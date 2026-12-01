<?php
/** Check native page setup, permissions and aliases without keeping fixture changes. */
defined( 'ABSPATH' ) || exit;
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
	throw new RuntimeException( 'Run this check only in the disposable local store.' );
}

$templates = array_column( solidmint_store_page_templates(), null, 'slug' );
if ( 16 !== count( $templates ) || empty( $templates['refund-returns']['content'] ) ) {
	throw new RuntimeException( 'The release must contain all 16 store-page drafts.' );
}
global $wpdb;
if ( false === $wpdb->query( 'START TRANSACTION' ) ) {
	throw new RuntimeException( 'Could not isolate the test page changes.' );
}
try {
	require_once ABSPATH . 'wp-admin/includes/post.php';
	$admin = get_user_by( 'login', 'qaadmin' );
	if ( ! $admin ) {
		throw new RuntimeException( 'Seed the disposable test store first.' );
	}
	wp_set_current_user( $admin->ID );
	$expect = static function ( $condition, $message ) {
		if ( ! $condition ) {
			throw new RuntimeException( $message );
		}
	};
	$put = static function ( $slug, $status, $title, $body ) use ( $expect ) {
		$page = get_page_by_path( $slug, OBJECT, array( 'page' ) );
		$date = gmdate( 'Y-m-d H:i:s', time() - 600 );
		$id = wp_insert_post( wp_slash( array(
			'ID' => $page ? $page->ID : 0,
			'post_type' => 'page', 'post_status' => $status, 'post_name' => $slug,
			'post_title' => $title, 'post_content' => $body,
			'post_date' => get_date_from_gmt( $date ), 'post_date_gmt' => $date,
		) ), true );
		$expect( ! is_wp_error( $id ) && $id, 'Test page could not be saved: ' . $slug );
		return $id;
	};
	remove_theme_mod( 'solidmint_returns_page' );
	$published_id = $put( 'refund_returns', 'publish', 'Local refund policy fixture', "<!-- wp:paragraph -->\n<p>&nbsp;</p>\n<!-- /wp:paragraph -->" );
	$expected_url = get_permalink( $published_id );
	$expect( $published_id === solidmint_refunds_page( true )->ID && $expected_url === solidmint_returns_url(), 'The standard Woo refund page must resolve when published.' );
	$privacy = $put( 'qa-configured-privacy', 'publish', 'Custom privacy title', '' );
	update_option( 'wp_page_for_privacy_policy', $privacy );
	$expect( $privacy === solidmint_find_template_page( 'privacy-policy', true )->ID, 'Use the configured published privacy page.' );
	$draft = $put( 'grievance', 'draft', 'Local empty draft', " \n" );
	$authored = array(
		'contact' => '[merchant_contact_plugin id="12"]',
		'help' => '<figure><img src="http://localhost:18080/example.png" alt=""></figure>',
		'about' => '<!-- wp:block {"ref":42} /-->',
		'product-care' => '<p>A merchant-authored care page.</p>',
	);
	foreach ( $authored as $slug => $body ) {
		$put( $slug, 'publish', 'Local merchant-content fixture', $body );
	}
	$restricted = new WP_User( wp_insert_user( array( 'user_login' => 'qa-pages-' . wp_generate_password( 10, false ), 'user_pass' => wp_generate_password(), 'role' => 'subscriber' ) ) );
	$restricted->add_cap( 'edit_pages' );
	$locked = $put( 'faq', 'publish', 'Local locked page', '' );
	update_post_meta( $locked, '_edit_lock', time() . ':' . $restricted->ID );
	wp_set_current_user( $restricted->ID );
	$denied = solidmint_prepare_store_page_drafts();
	$expect( $denied['skipped'] >= 2 && ! $denied['filled'], 'Respect capabilities on published pages and pages written by another user.' );
	$expect( '' === get_post( $privacy )->post_content, 'Leave the protected blank unmodified by an unauthorized user.' );
	wp_set_current_user( $admin->ID );

	$custom = solidmint_find_store_page( array( 'custom-orders' ) );
	if ( $custom ) {
		wp_update_post( array( 'ID' => $custom->ID, 'post_name' => 'qa-test-prior-custom-orders' ) );
	}
	$first = solidmint_prepare_store_page_drafts();
	$prepared = solidmint_find_store_page( array( 'custom-orders' ) );
	$repeated = solidmint_prepare_store_page_drafts( true );
	$expect( $first['created'] >= 1 && $first['filled'] >= 3 && ! $first['failed'] && ! $repeated['created'] && ! $repeated['filled'] && ! $repeated['refreshed'] && ! $repeated['failed'], 'Setup must create missing drafts and fill blanks only once.' );
	$expect( 'draft' === $prepared->post_status && $prepared->post_content === $templates['custom-orders']['content'], 'A new page must remain a draft with the starter copy.' );
	$expect( 'draft' === get_post( $draft )->post_status && $templates['grievance']['content'] === get_post( $draft )->post_content, 'Filling a blank draft must preserve its status.' );
	$expect( 'publish' === get_post( $published_id )->post_status && 'Local refund policy fixture' === get_post( $published_id )->post_title && $expected_url === get_permalink( $published_id ) && $templates['refund-returns']['content'] === get_post( $published_id )->post_content, 'Filling the blank public refund page must preserve its ID, title, URL and status.' );
	$expect( $templates['privacy-policy']['content'] === get_post( $privacy )->post_content, 'Fill the blank configured privacy page.' );
	$expect( $first['skipped'] >= 1 && '' === get_post( $locked )->post_content, 'Leave the page another WordPress user is editing alone.' );
	$expect( str_contains( do_shortcode( '[solidmint_page_link page="refund-returns"]Returns[/solidmint_page_link]' ), esc_url( $expected_url ) ), 'In-content links must resolve to the same public Woo refund alias.' );
	foreach ( $authored as $slug => $body ) {
		$expect( $body === get_page_by_path( $slug, OBJECT, array( 'page' ) )->post_content, 'Preserve existing merchant content: ' . $slug );
	}
	WP_CLI::success( 'All 16 templates, native policy aliases, blank-page recovery, permissions, content preservation and repeatability passed.' );
} finally {
	$wpdb->query( 'ROLLBACK' );
	wp_cache_flush();
}
