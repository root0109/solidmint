<?php
/** Navigation and published destinations. */
defined( 'ABSPATH' ) || exit;

function solidmint_page_url( $slug ) {
	static $cache = array();
	return $cache[ $slug ] ??= solidmint_public_page_url( get_page_by_path( $slug, OBJECT, array( 'page' ) ) );
}

function solidmint_public_page_url( $page ) {
	if ( is_numeric( $page ) && $page > 0 ) {
		$page = get_post( (int) $page );
	}
	return $page instanceof WP_Post && 'page' === $page->post_type && 'publish' === $page->post_status && '' === $page->post_password
		? get_permalink( $page ) : '';
}

function solidmint_account_url() {
	return function_exists( 'wc_get_page_id' ) && solidmint_public_page_url( wc_get_page_id( 'myaccount' ) )
		? wc_get_page_permalink( 'myaccount' ) : '';
}

function solidmint_cart_url() {
	return function_exists( 'wc_get_page_id' ) && solidmint_public_page_url( wc_get_page_id( 'cart' ) )
		? wc_get_cart_url() : '';
}

function solidmint_shop_url() {
	return function_exists( 'wc_get_page_id' ) && solidmint_public_page_url( wc_get_page_id( 'shop' ) )
		? wc_get_page_permalink( 'shop' ) : home_url( '/' );
}

function solidmint_shipping_url() {
	return solidmint_public_page_url( solidmint_find_template_page( 'shipping', true ) );
}

function solidmint_policy_links() {
	$terms = solidmint_public_page_url( solidmint_find_template_page( 'terms', true ) );
	$privacy = solidmint_public_page_url( get_option( 'wp_page_for_privacy_policy' ) ) ? get_privacy_policy_url() : '';
	return array(
		array( __( 'Privacy Policy', 'solidmint' ), $privacy ?: solidmint_page_url( 'privacy-policy' ) ),
		array( __( 'Returns and refunds', 'solidmint' ), solidmint_returns_url() ),
		array( __( 'Terms of Service', 'solidmint' ), $terms ),
		array( __( 'Shipping Policy', 'solidmint' ), solidmint_shipping_url() ),
	);
}

function solidmint_brand() {
	if ( has_custom_logo() ) {
		the_custom_logo();
		return;
	}
	?>
	<a class="solidmint-wordmark" href="<?php echo esc_url( home_url( '/' ) ); ?>"<?php if ( is_front_page() ) : ?> aria-current="page"<?php endif; ?>>
		<img src="<?php echo esc_url( get_template_directory_uri() . '/assets/solidmint-mark.svg' ); ?>" alt="" width="32" height="32">
		<span><?php echo esc_html( get_bloginfo( 'name', 'display' ) ?: __( 'Solidmint', 'solidmint' ) ); ?></span>
	</a>
	<?php
}

function solidmint_chrome_icon( $name ) {
	$icons = array(
		'search' => '<circle cx="10.75" cy="10.75" r="6.25"/><path d="m15.5 15.5 4.75 4.75"/>',
		'saved' => '<path d="M6 5a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v15l-6-4-6 4z"/>',
		'compare' => '<path d="M5 8h14M5 16h14m-4-12 4 4-4 4m-6 0-4 4 4 4"/>',
		'recent' => '<path d="M3 12a9 9 0 1 1 2.6 6.4M3 7v5h5m4-5v5l3 2"/>',
		'view' => '<path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z"/><circle cx="12" cy="12" r="2.25"/>',
		'bag' => '<path d="M5 8h14l1 12H4L5 8zm4 1V7a3 3 0 0 1 6 0v2"/>',
		'account' => '<circle cx="12" cy="8" r="3.25"/><path d="M5 20v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1"/>',
	);
	if ( isset( $icons[ $name ] ) ) {
		printf( '<svg class="shop-icon" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">%s</svg>', $icons[ $name ] ); // Fixed, locally defined artwork.
	}
}

function solidmint_categories() {
	if ( ! taxonomy_exists( 'product_cat' ) ) {
		return array();
	}
	$terms = get_terms( array( 'taxonomy' => 'product_cat', 'hide_empty' => true, 'pad_counts' => true ) );
	if ( is_wp_error( $terms ) ) {
		return array();
	}
	$default = (int) get_option( 'default_product_cat' );
	return array_values( array_filter( $terms, static function ( $term ) use ( $default ) {
		return $default !== (int) $term->term_id || 'uncategorized' !== $term->slug;
	} ) );
}

function solidmint_menu_tree( $location ) {
	$locations = get_nav_menu_locations();
	if ( empty( $locations[ $location ] ) ) {
		return array();
	}
	$tree = array();
	foreach ( wp_get_nav_menu_items( $locations[ $location ] ) ?: array() as $item ) {
		if ( ! empty( $item->_invalid ) || ( 'post_type' === $item->type && 'publish' !== get_post_status( $item->object_id ) ) ) {
			continue;
		}
		$tree[ (int) $item->menu_item_parent ][] = $item;
	}
	return $tree;
}

function solidmint_navigation_link( $title, $url, $current = false ) {
	$href = esc_url( $url );
	if ( $href && '#' !== $href ) {
		printf( '<a href="%s" tabindex="0"%s>%s</a>', $href, $current ? ' aria-current="page"' : '', esc_html( $title ) );
	}
}

function solidmint_menu_current( $item ) {
	return (int) $item->object_id === get_queried_object_id() && (
		( 'post_type' === $item->type && is_singular( $item->object ) ) ||
		( 'taxonomy' === $item->type && ( is_tax( $item->object ) || is_category() || is_tag() ) )
	);
}

function solidmint_category_shortcuts( $categories, $primary_menu ) {
	$menu_urls = array_column( $primary_menu[0] ?? array(), 'url' );
	$visible = 0;
	foreach ( $categories as $category ) {
		if ( $category->parent ) {
			continue;
		}
		$url = get_term_link( $category );
		if ( is_wp_error( $url ) || in_array( $url, $menu_urls, true ) ) {
			continue;
		}
		?>
		<span class="nav-category-shortcut"><?php solidmint_navigation_link( $category->name, $url, is_tax( 'product_cat', $category->term_id ) ); ?></span>
		<?php
		if ( ++$visible === 4 ) {
			break;
		}
	}
}

function solidmint_primary_navigation( $tree = null ) {
	$tree = $tree ?? solidmint_menu_tree( 'primary' );
	foreach ( $tree[0] ?? array() as $root ) {
		$children = $tree[ (int) $root->ID ] ?? array();
		if ( ! $children ) {
			solidmint_navigation_link( $root->title, $root->url, solidmint_menu_current( $root ) );
			continue;
		}
		?>
		<details class="nav-group" name="solidmint-navigation" data-dismiss-details>
			<summary><?php echo esc_html( $root->title ); ?></summary>
			<div class="nav-panel">
				<?php solidmint_navigation_link( sprintf( __( 'View %s', 'solidmint' ), $root->title ), $root->url, solidmint_menu_current( $root ) ); ?>
				<ul class="nav-columns">
				<?php foreach ( $children as $child ) : ?>
					<?php $grandchildren = $tree[ (int) $child->ID ] ?? array(); ?>
					<?php if ( ! $grandchildren && ( ! esc_url( $child->url ) || '#' === $child->url ) ) { continue; } ?>
					<li>
						<?php if ( esc_url( $child->url ) && '#' !== $child->url ) : ?>
							<?php solidmint_navigation_link( $child->title, $child->url, solidmint_menu_current( $child ) ); ?>
						<?php else : ?>
							<strong><?php echo esc_html( $child->title ); ?></strong>
						<?php endif; ?>
						<?php if ( $grandchildren ) : ?>
							<ul>
							<?php foreach ( $grandchildren as $grandchild ) : ?>
								<?php if ( ! esc_url( $grandchild->url ) || '#' === $grandchild->url ) { continue; } ?>
								<li><?php solidmint_navigation_link( $grandchild->title, $grandchild->url, solidmint_menu_current( $grandchild ) ); ?></li>
							<?php endforeach; ?>
							</ul>
						<?php endif; ?>
					</li>
				<?php endforeach; ?>
				</ul>
			</div>
		</details>
		<?php
	}
}

function solidmint_footer_menu( $location, $title, $fallbacks ) {
	$tree = solidmint_menu_tree( $location );
	$links = array_merge( ...array_values( $tree ?: array( array() ) ) );
	$destinations = array();
	$linked_urls = array();
	foreach ( $links as $item ) {
		$url = esc_url( $item->url );
		if ( $url && '#' !== $url ) {
			$destinations[] = array( $item->title, $item->url, solidmint_menu_current( $item ) );
			$linked_urls[ untrailingslashit( $url ) ] = true;
		}
	}
	if ( ! $destinations || 'footer_policies' === $location ) {
		$current = is_singular( 'page' ) ? get_permalink( get_queried_object_id() ) : '';
		foreach ( $fallbacks as $entry ) {
			$url = esc_url( $entry[1] );
			if ( $url && '#' !== $url && ! isset( $linked_urls[ untrailingslashit( $url ) ] ) ) {
				$destinations[] = array( $entry[0], $entry[1], $entry[2] ?? $entry[1] === $current );
				$linked_urls[ untrailingslashit( $url ) ] = true;
			}
		}
	}
	if ( ! $destinations ) {
		return;
	}
	?>
	<section class="footer-column">
		<h2><?php echo esc_html( $title ); ?></h2>
		<ul><?php foreach ( $destinations as $entry ) : ?>
			<li><?php solidmint_navigation_link( $entry[0], $entry[1], $entry[2] ); ?></li>
		<?php endforeach; ?></ul>
	</section>
	<?php
}

function solidmint_store_navigation( $directory = false ) {
	$shop_url = solidmint_shop_url();
	$shop_links = array(
		array( home_url( '/' ) === $shop_url ? __( 'Home', 'solidmint' ) : __( 'All products', 'solidmint' ), $shop_url ),
		array( __( 'Browse collections', 'solidmint' ), solidmint_page_url( 'collections' ) ),
	);
	$categories = solidmint_categories();
	foreach ( $directory ? $categories : array_slice( $categories, 0, 4 ) as $category ) {
		$url = get_term_link( $category );
		if ( ! is_wp_error( $url ) ) {
			$shop_links[] = array( $category->name, $url, is_tax( 'product_cat', $category->term_id ) );
		}
	}
	$account_url = solidmint_account_url();
	$orders_enabled = $account_url && get_option( 'woocommerce_myaccount_orders_endpoint' );
	$company_links = array(
		array( __( 'About Solidmint', 'solidmint' ), solidmint_page_url( 'about' ) ),
		array( __( 'Custom Orders', 'solidmint' ), solidmint_page_url( 'custom-orders' ) ),
		array( __( 'Grievance Redressal', 'solidmint' ), solidmint_page_url( 'grievance' ) ),
	);
	if ( ! $directory ) {
		$company_links[] = array( __( 'Site Map', 'solidmint' ), solidmint_page_url( 'site-map' ) );
	}
	?>
	<nav class="footer-navigation" aria-label="<?php echo esc_attr( $directory ? __( 'Store directory', 'solidmint' ) : __( 'Footer', 'solidmint' ) ); ?>">
		<?php
		solidmint_footer_menu( 'footer_shop', __( 'Shop', 'solidmint' ), $shop_links );
		solidmint_footer_menu( 'footer_help', __( 'Customer care', 'solidmint' ), array(
			array( __( 'Help Centre', 'solidmint' ), solidmint_page_url( 'help' ) ),
			array( __( 'Contact Us', 'solidmint' ), solidmint_page_url( 'contact' ) ),
			array( __( 'Track Your Order', 'solidmint' ), solidmint_page_url( 'track-order' ) ),
			array( __( 'Payments and Billing', 'solidmint' ), solidmint_page_url( 'payments' ) ),
			array( __( 'Cancellations and Changes', 'solidmint' ), solidmint_page_url( 'cancellations' ) ),
			array( __( 'Product Care', 'solidmint' ), solidmint_public_page_url( solidmint_find_template_page( 'product-care', true ) ) ),
			array( $orders_enabled ? __( 'My orders', 'solidmint' ) : __( 'My account', 'solidmint' ), $orders_enabled ? wc_get_account_endpoint_url( 'orders' ) : $account_url ),
			array( __( 'Frequently Asked Questions', 'solidmint' ), solidmint_page_url( 'faq' ) ),
		) );
		solidmint_footer_menu( 'footer_company', __( 'Company', 'solidmint' ), $company_links );
		solidmint_footer_menu( 'footer_policies', __( 'Store policies', 'solidmint' ), solidmint_policy_links() );
		?>
	</nav>
	<?php
}

function solidmint_page_reference( $atts, $content = '' ) {
	$atts = shortcode_atts( array( 'page' => '' ), $atts, 'solidmint_page_link' );
	$slug = sanitize_title( $atts['page'] );
	$url = match ( $slug ) {
		'shop' => solidmint_shop_url(),
		'my-account' => solidmint_account_url() ?: solidmint_page_url( $slug ),
		default => $slug ? solidmint_public_page_url( solidmint_find_template_page( $slug, true ) ) : '',
	};
	if ( ! $url ) {
		return esc_html( $content );
	}
	return sprintf( '<a href="%s">%s</a>', esc_url( $url ), esc_html( $content ) );
}
add_shortcode( 'solidmint_page_link', 'solidmint_page_reference' );

function solidmint_directory() {
	ob_start();
	solidmint_store_navigation( true );
	return ob_get_clean();
}
add_shortcode( 'solidmint_directory', 'solidmint_directory' );

/** Group flat category terms as parent => children, biggest first. */
function solidmint_category_groups( array $categories ) {
	$ids = wp_list_pluck( $categories, 'term_id' );
	$groups = array();
	foreach ( $categories as $category ) {
		$parent = in_array( (int) $category->parent, array_map( 'intval', $ids ), true ) ? (int) $category->parent : 0;
		$groups[ $parent ][] = $category;
	}
	foreach ( $groups as &$list ) {
		usort( $list, static fn( $a, $b ) => $b->count <=> $a->count ?: strcmp( $a->name, $b->name ) );
	}
	return $groups;
}

/** Departments menu that stays readable with 50+ categories: parents with their top children. */
function solidmint_department_columns( array $categories ) {
	$groups = solidmint_category_groups( $categories );
	echo '<ul class="nav-columns nav-departments">';
	foreach ( $groups[0] ?? array() as $parent ) {
		$url = get_term_link( $parent );
		if ( is_wp_error( $url ) ) {
			continue;
		}
		echo '<li>';
		solidmint_navigation_link( $parent->name, $url, is_tax( 'product_cat', $parent->term_id ) );
		$children = $groups[ $parent->term_id ] ?? array();
		if ( $children ) {
			echo '<ul>';
			foreach ( array_slice( $children, 0, 5 ) as $child ) {
				$child_url = get_term_link( $child );
				if ( ! is_wp_error( $child_url ) ) {
					echo '<li>';
					solidmint_navigation_link( $child->name, $child_url, is_tax( 'product_cat', $child->term_id ) );
					echo '</li>';
				}
			}
			if ( count( $children ) > 5 ) {
				/* translators: %s: number of sub-categories. */
				printf( '<li><a class="nav-more" href="%s">%s</a></li>', esc_url( $url ), esc_html( sprintf( __( 'All %s', 'solidmint' ), number_format_i18n( count( $children ) ) ) ) );
			}
			echo '</ul>';
		}
		echo '</li>';
	}
	echo '</ul>';
}

/** Category directory: grouped by parent with a find-as-you-type box once the list is long. */
function solidmint_collections() {
	$categories = solidmint_categories();
	$groups = solidmint_category_groups( $categories );
	$sections = array();
	foreach ( $groups[0] ?? array() as $parent ) {
		$url = get_term_link( $parent );
		if ( is_wp_error( $url ) ) {
			continue;
		}
		$items = '';
		foreach ( $groups[ $parent->term_id ] ?? array() as $child ) {
			$child_url = get_term_link( $child );
			if ( ! is_wp_error( $child_url ) ) {
				$items .= sprintf( '<li><a href="%s">%s</a></li>', esc_url( $child_url ), esc_html( $child->name ) );
			}
		}
		$sections[] = sprintf( '<li class="shop-collection-group"><a class="shop-collection-parent" href="%s">%s <span>%s</span></a>%s</li>', esc_url( $url ), esc_html( $parent->name ), esc_html( number_format_i18n( $parent->count ) ), $items ? '<ul>' . $items . '</ul>' : '' );
	}
	if ( ! $sections ) {
		return '';
	}
	$finder = count( $categories ) > 12 ? sprintf( '<input type="search" class="shop-collection-find" data-filter-list="#shop-collection-directory" placeholder="%s" aria-label="%s">', esc_attr__( 'Find a category', 'solidmint' ), esc_attr__( 'Find a category', 'solidmint' ) ) : '';
	return $finder . '<ul id="shop-collection-directory" class="shop-collection-directory">' . implode( '', $sections ) . '</ul>';
}
add_shortcode( 'solidmint_collections', 'solidmint_collections' );
