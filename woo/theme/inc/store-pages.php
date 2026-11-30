<?php
/** Native page selection and the merchant's draft page setup screen. */
defined( 'ABSPATH' ) || exit;

function solidmint_returns_aliases() {
	return array( 'refund-returns', 'refund_returns', 'refund-and-returns-policy', 'returns-and-refunds', 'refund-policy', 'returns' );
}

function solidmint_find_store_page( $slugs, $published_only = false ) {
	foreach ( $slugs as $slug ) {
		$page = get_page_by_path( $slug, OBJECT, array( 'page' ) );
		if ( ! $page || in_array( $page->post_status, array( 'trash', 'auto-draft' ), true ) ) {
			continue;
		}
		if ( ! $published_only || ( 'publish' === $page->post_status && '' === $page->post_password ) ) {
			return $page;
		}
	}
	return null;
}

function solidmint_refunds_page( $published_only = false ) {
	return solidmint_find_template_page( 'refund-returns', $published_only );
}

function solidmint_returns_url() {
	$page = solidmint_refunds_page( true );
	return $page ? get_permalink( $page ) : '';
}

function solidmint_store_page_templates() {
	$path = get_template_directory() . '/assets/store-pages.json';
	return is_readable( $path ) ? (array) json_decode( file_get_contents( $path ), true ) : array();
}

function solidmint_find_template_page( $slug, $published_only = false ) {
	$slugs = array( $slug );
	$selected_id = 0;
	if ( 'refund-returns' === $slug ) {
		$selected_id = absint( get_theme_mod( 'solidmint_returns_page', 0 ) );
		$slugs = solidmint_returns_aliases();
	} elseif ( 'privacy-policy' === $slug ) {
		$selected_id = absint( get_option( 'wp_page_for_privacy_policy' ) );
	} elseif ( 'terms' === $slug ) {
		$selected_id = function_exists( 'wc_get_page_id' ) ? wc_get_page_id( 'terms' ) : absint( get_option( 'woocommerce_terms_page_id' ) );
		$slugs[] = 'terms-of-service';
	} elseif ( 'shipping' === $slug ) {
		$slugs[] = 'shipping-policy';
	} elseif ( 'product-care' === $slug ) {
		$slugs[] = 'care';
	}
	$selected = $selected_id > 0 ? get_post( $selected_id ) : null;
	if ( solidmint_public_page_url( $selected ) ) {
		return $selected;
	}
	$published = solidmint_find_store_page( $slugs, true );
	if ( $published || $published_only ) {
		return $published;
	}
	if ( $selected instanceof WP_Post && 'page' === $selected->post_type && ! in_array( $selected->post_status, array( 'trash', 'auto-draft' ), true ) ) {
		return $selected;
	}
	return solidmint_find_store_page( $slugs );
}

function solidmint_store_page_is_empty( $content ) {
	// Keep media, shortcodes, synced patterns, block attributes and custom markup.
	$content = preg_replace( '/<!--\s*\/?wp:paragraph\s*-->|<\/?p\s*>/i', '', $content );
	return 1 === preg_match( '/\A[\s\p{Z}]*\z/u', html_entity_decode( $content, ENT_QUOTES | ENT_HTML5, 'UTF-8' ) );
}

function solidmint_store_page_is_prior( $content, $template ) {
	return isset( $template['prior_sha256'] ) && hash_equals( $template['prior_sha256'], hash( 'sha256', $content ) );
}

function solidmint_prepare_store_page_drafts( $refresh_prior = false ) {
	$counts = array( 'created' => 0, 'filled' => 0, 'refreshed' => 0, 'found' => 0, 'skipped' => 0, 'failed' => 0 );
	$store_routes = array( absint( get_option( 'page_on_front' ) ), absint( get_option( 'page_for_posts' ) ) );
	if ( function_exists( 'wc_get_page_id' ) ) {
		$store_routes = array_merge( $store_routes, array_map( 'wc_get_page_id', array( 'shop', 'cart', 'checkout', 'myaccount' ) ) );
	}
	foreach ( solidmint_store_page_templates() as $template ) {
		$page = solidmint_find_template_page( $template['slug'] );
		if ( $page ) {
			if ( ! solidmint_store_page_is_empty( $page->post_content ) && ( ! $refresh_prior || ! solidmint_store_page_is_prior( $page->post_content, $template ) ) ) {
				++$counts['found'];
			} elseif ( ! current_user_can( 'edit_post', $page->ID ) || in_array( $page->ID, $store_routes, true ) ||
				( function_exists( 'wp_check_post_lock' ) && wp_check_post_lock( $page->ID ) ) ) {
				++$counts['skipped'];
			} else {
				// Another request may have saved this page since its template was resolved.
				wp_cache_delete( $page->ID, 'posts' );
				$latest = get_post( $page->ID );
				$blank = $latest && solidmint_store_page_is_empty( $latest->post_content );
				$prior = $latest && $refresh_prior && solidmint_store_page_is_prior( $latest->post_content, $template );
				if ( ! $latest || 'trash' === $latest->post_status || ( ! $blank && ! $prior ) ) {
					++$counts['skipped'];
					continue;
				}
				$id = wp_update_post( wp_slash( array( 'ID' => $page->ID, 'post_content' => $template['content'] ) ), true );
				++$counts[ $id && ! is_wp_error( $id ) ? ( $blank ? 'filled' : 'refreshed' ) : 'failed' ];
			}
			continue;
		}
		if ( ! current_user_can( get_post_type_object( 'page' )->cap->create_posts ) ) {
			++$counts['skipped'];
			continue;
		}
		$id = wp_insert_post( wp_slash( array(
			'post_type' => 'page',
			'post_status' => 'draft',
			'post_title' => $template['title'],
			'post_name' => $template['slug'],
			'post_content' => $template['content'],
		) ), true );
		++$counts[ $id && ! is_wp_error( $id ) ? 'created' : 'failed' ];
	}
	return $counts;
}

function solidmint_store_pages_menu() {
	add_theme_page( __( 'Solidmint store pages', 'solidmint' ), __( 'Solidmint store pages', 'solidmint' ), 'edit_pages', 'solidmint-store-pages', 'solidmint_store_pages_admin' );
}
add_action( 'admin_menu', 'solidmint_store_pages_menu' );

function solidmint_store_pages_submit() {
	if ( ! current_user_can( 'edit_pages' ) ) {
		wp_die( esc_html__( 'You cannot create store pages.', 'solidmint' ) );
	}
	check_admin_referer( 'solidmint_prepare_pages' );
	$counts = solidmint_prepare_store_page_drafts( '1' === ( $_POST['solidmint_refresh_prior'] ?? '' ) );
	wp_safe_redirect( add_query_arg( array_merge( array( 'page' => 'solidmint-store-pages' ), $counts ), admin_url( 'themes.php' ) ) );
	exit;
}
add_action( 'admin_post_solidmint_prepare_pages', 'solidmint_store_pages_submit' );

function solidmint_store_pages_admin() {
	?>
	<div class="wrap">
		<h1><?php esc_html_e( 'Solidmint store pages', 'solidmint' ); ?></h1>
		<p><?php esc_html_e( 'Add Solidmint starter copy to blank store pages. Published pages stay public. New pages are saved as drafts. Review your business details and terms before using these pages in a live store.', 'solidmint' ); ?></p>
		<p><?php esc_html_e( 'Before launch, add your verified customer care channels, business address and grievance contact. Confirm the shipping, returns and privacy details for your store.', 'solidmint' ); ?></p>
		<p><?php esc_html_e( 'Pages with content are preserved by default. The optional refresh applies only to exact matches of the previous Solidmint starter text. Open Edit page to update any page by hand.', 'solidmint' ); ?></p>
		<?php if ( isset( $_GET['created'], $_GET['filled'], $_GET['refreshed'], $_GET['found'], $_GET['skipped'], $_GET['failed'] ) ) : ?>
			<div class="notice notice-info"><p><?php echo esc_html( sprintf( __( 'Drafts created: %1$d. Blank pages filled: %2$d. Starter pages refreshed: %3$d. Pages kept: %4$d. Skipped: %5$d. Failed: %6$d.', 'solidmint' ), absint( $_GET['created'] ), absint( $_GET['filled'] ), absint( $_GET['refreshed'] ), absint( $_GET['found'] ), absint( $_GET['skipped'] ), absint( $_GET['failed'] ) ) ); ?></p></div>
		<?php endif; ?>
		<form method="post" action="<?php echo esc_url( admin_url( 'admin-post.php' ) ); ?>">
			<input type="hidden" name="action" value="solidmint_prepare_pages">
			<?php wp_nonce_field( 'solidmint_prepare_pages' ); ?>
			<p><label><input type="checkbox" name="solidmint_refresh_prior" value="1"> <?php esc_html_e( 'Refresh unedited Solidmint starter pages, including published pages.', 'solidmint' ); ?></label></p>
			<?php submit_button( __( 'Apply store page setup', 'solidmint' ) ); ?>
		</form>
		<?php foreach ( solidmint_store_page_templates() as $template ) : ?>
			<?php $page = solidmint_find_template_page( $template['slug'] ); ?>
			<section>
				<h2><?php echo esc_html( $template['title'] ); ?></h2>
				<?php if ( $page ) : ?>
					<p><?php echo esc_html( get_post_status_object( $page->post_status )->label ?? $page->post_status ); ?>
					<?php if ( current_user_can( 'edit_post', $page->ID ) ) : ?>
						<a href="<?php echo esc_url( get_edit_post_link( $page->ID, 'raw' ) ); ?>"><?php esc_html_e( 'Edit page', 'solidmint' ); ?></a>
					<?php endif; ?></p>
				<?php endif; ?>
				<details><summary><?php esc_html_e( 'View Solidmint starter copy', 'solidmint' ); ?></summary>
					<textarea readonly rows="9" class="large-text code" aria-label="<?php echo esc_attr( $template['title'] ); ?>"><?php echo esc_textarea( $template['content'] ); ?></textarea>
				</details>
			</section>
		<?php endforeach; ?>
	</div>
	<?php
}
