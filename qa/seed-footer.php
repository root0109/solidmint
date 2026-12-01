<?php
// Run after the theme is active. Local throwaway store only.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
    throw new RuntimeException( 'Run only in the disposable local store.' );
}
// Footer parity: publish the starter policy and help pages and show contact details, so the footer is fully populated.
if ( function_exists( 'solidmint_prepare_store_page_drafts' ) ) {
    wp_set_current_user( 1 );
    solidmint_prepare_store_page_drafts();
    foreach ( solidmint_store_page_templates() as $template ) {
        $page = solidmint_find_template_page( $template['slug'] );
        if ( $page && 'draft' === $page->post_status ) wp_update_post( [ 'ID' => $page->ID, 'post_status' => 'publish' ] );
    }
}
set_theme_mod( 'solidmint_contact_email', 'support@example.test' );
set_theme_mod( 'solidmint_contact_phone', '+91 00000 00000' );
set_theme_mod( 'solidmint_contact_hours', 'Mon to Sat, 10am to 6pm IST' );
