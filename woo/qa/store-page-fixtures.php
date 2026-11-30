<?php
/** Show the real starter copy in the non-indexable local preview. */
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) || (int) get_option( 'blog_public' ) ) {
	throw new RuntimeException( 'Store page fixtures require the non-indexed disposable localhost store.' );
}

$templates = solidmint_store_page_templates();
$old_marker = '<p><strong>DUMMY LOCAL QA PAGE.</strong> This staging content exists only to test navigation and page layout.';
foreach ( $templates as $template ) {
	// Keep the preview URL used by the existing browser suites.
	$slug = 'refund-returns' === $template['slug'] ? 'returns' : $template['slug'];
	$page = solidmint_find_store_page( array( $slug ) );
	if ( $page && $template['content'] === $page->post_content && 'publish' === $page->post_status ) {
		$id = $page->ID;
	} elseif ( $page ) {
		$legacy_contact = 'contact' === $slug && 'Contact our team at hello@example.test.' === $page->post_content;
		if ( ! $legacy_contact && $template['content'] !== $page->post_content && ! solidmint_store_page_is_empty( $page->post_content ) &&
			! solidmint_store_page_is_prior( $page->post_content, $template ) && ! str_starts_with( $page->post_content, $old_marker ) ) {
			continue;
		}
		$id = wp_update_post( wp_slash( array( 'ID' => $page->ID, 'post_content' => $template['content'], 'post_status' => 'publish' ) ), true );
	} else {
		$id = wp_insert_post( wp_slash( array(
			'post_type' => 'page', 'post_status' => 'publish', 'post_name' => $slug, 'post_title' => $template['title'], 'post_content' => $template['content'],
		) ), true );
	}
	if ( is_wp_error( $id ) ) {
		throw new RuntimeException( $id->get_error_message() );
	}
	if ( 'privacy-policy' === $slug ) {
		update_option( 'wp_page_for_privacy_policy', $id );
	} elseif ( 'terms' === $slug ) {
		update_option( 'woocommerce_terms_page_id', $id );
	}
}
return $templates;
