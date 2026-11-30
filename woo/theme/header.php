<?php
/** Shared store header. */
defined( 'ABSPATH' ) || exit;
$cart_url = solidmint_cart_url();
$account_url = solidmint_account_url();
$cart_block = solidmint_mini_cart();
$announcement = get_theme_mod( 'solidmint_announcement', '' );
$categories = solidmint_categories();
$shop_url = solidmint_shop_url();
$primary_menu = solidmint_menu_tree( 'primary' );
?>
<!doctype html>
<html <?php language_attributes(); ?>>
<head>
	<meta charset="<?php bloginfo( 'charset' ); ?>">
	<meta name="viewport" content="width=device-width, initial-scale=1">
	<?php wp_head(); ?>
</head>
<body <?php body_class(); ?>>
<?php wp_body_open(); ?>
<a class="skip-link screen-reader-text" href="#primary"><?php esc_html_e( 'Skip to content', 'solidmint' ); ?></a>
<header class="site-header">
	<?php if ( $announcement ) : ?>
		<div class="shop-announcement">
			<div class="shop-width">
				<span><?php echo esc_html( $announcement ); ?></span>
				<button type="button" data-announcement-dismiss data-store-enhanced hidden aria-label="<?php esc_attr_e( 'Dismiss announcement', 'solidmint' ); ?>">×</button>
			</div>
		</div>
	<?php endif; ?>
	<div class="shop-width header-main">
		<div class="site-brand">
			<?php solidmint_brand(); ?>
		</div>
		<?php solidmint_product_search( 'ShopSearch' ); ?>
		<nav class="store-tools" aria-label="<?php esc_attr_e( 'Shopping tools', 'solidmint' ); ?>">
			<button class="shop-tool" type="button" data-store-panel="saved" data-store-enhanced hidden>
				<?php solidmint_chrome_icon( 'saved' ); ?><span class="shop-tool-label"><?php esc_html_e( 'Saved', 'solidmint' ); ?></span>
			</button>
			<button class="shop-tool" type="button" data-store-panel="compare" data-store-enhanced hidden>
				<?php solidmint_chrome_icon( 'compare' ); ?><span class="shop-tool-label"><?php esc_html_e( 'Compare', 'solidmint' ); ?></span>
			</button>
			<button class="shop-tool" type="button" data-store-panel="recent" data-store-enhanced hidden aria-label="<?php esc_attr_e( 'History of recently viewed products', 'solidmint' ); ?>">
				<?php solidmint_chrome_icon( 'recent' ); ?><span class="shop-tool-label"><?php esc_html_e( 'History', 'solidmint' ); ?></span>
			</button>
			<?php if ( $account_url && is_user_logged_in() ) : ?>
				<details class="account-group" data-dismiss-details>
					<summary class="shop-tool"><?php solidmint_chrome_icon( 'account' ); ?><span class="shop-tool-label"><?php esc_html_e( 'Account', 'solidmint' ); ?></span></summary>
					<div class="nav-panel">
						<?php solidmint_navigation_link( __( 'My account', 'solidmint' ), $account_url ); ?>
						<?php if ( get_option( 'woocommerce_myaccount_orders_endpoint' ) ) : ?>
							<?php solidmint_navigation_link( __( 'My orders', 'solidmint' ), wc_get_account_endpoint_url( 'orders' ) ); ?>
						<?php endif; ?>
						<?php solidmint_navigation_link( __( 'Sign out', 'solidmint' ), wc_logout_url() ); ?>
					</div>
				</details>
			<?php elseif ( $account_url ) : ?>
				<a class="shop-tool" href="<?php echo esc_url( $account_url ); ?>"><?php solidmint_chrome_icon( 'account' ); ?><span class="shop-tool-label"><?php esc_html_e( 'Sign in', 'solidmint' ); ?></span></a>
			<?php endif; ?>
			<?php if ( $cart_url ) : ?>
				<div class="store-cart">
					<?php if ( $cart_block ) : ?><div class="shop-mini-cart"><?php echo $cart_block; // WooCommerce owns this block's interactive drawer and live count. ?></div><?php endif; ?>
					<a class="shop-tool store-cart-link" href="<?php echo esc_url( $cart_url ); ?>">
						<?php if ( ! $cart_block ) { solidmint_chrome_icon( 'bag' ); } ?>
						<span class="<?php echo $cart_block ? 'store-cart-label' : 'shop-tool-label'; ?>"><?php esc_html_e( 'Cart', 'solidmint' ); ?></span>
					</a>
				</div>
			<?php endif; ?>
		</nav>
	</div>
	<nav class="store-navigation" aria-label="<?php esc_attr_e( 'Shop navigation', 'solidmint' ); ?>">
		<div class="shop-width nav-row">
			<?php if ( $categories ) : ?>
				<details class="nav-group department-group" name="solidmint-navigation" data-dismiss-details>
					<summary><?php esc_html_e( 'Departments', 'solidmint' ); ?></summary>
					<div class="nav-panel">
						<ul class="nav-columns">
							<?php foreach ( $categories as $category ) : ?>
								<?php $url = get_term_link( $category ); if ( is_wp_error( $url ) ) { continue; } ?>
								<li><?php solidmint_navigation_link( $category->name, $url, is_tax( 'product_cat', $category->term_id ) ); ?></li>
							<?php endforeach; ?>
						</ul>
					</div>
				</details>
			<?php endif; ?>
			<?php if ( home_url( '/' ) !== $shop_url ) { solidmint_navigation_link( __( 'Shop all', 'solidmint' ), $shop_url, function_exists( 'is_shop' ) && is_shop() ); } ?>
			<?php solidmint_category_shortcuts( $categories, $primary_menu ); ?>
			<?php solidmint_primary_navigation( $primary_menu ); ?>
		</div>
	</nav>
</header>
