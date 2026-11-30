<?php
/** Missing-page recovery. */
defined( 'ABSPATH' ) || exit;
get_header();
?>
<main id="primary" class="shop-width shop-content">
	<h1><?php esc_html_e( 'Page not found', 'solidmint' ); ?></h1>
	<p><?php esc_html_e( 'Search for what you were looking for or browse the collection.', 'solidmint' ); ?></p>
	<?php solidmint_product_search(); ?>
	<p><a href="<?php echo esc_url( solidmint_shop_url() ); ?>"><?php esc_html_e( 'Browse the shop', 'solidmint' ); ?></a></p>
</main>
<?php get_footer(); ?>
