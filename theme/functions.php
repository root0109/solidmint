<?php
/** Solidmint theme bootstrap. */
defined( 'ABSPATH' ) || exit;

require_once __DIR__ . '/edition.php';
require_once __DIR__ . '/inc/navigation.php';
require_once __DIR__ . '/inc/commerce.php';
require_once __DIR__ . '/inc/catalog-filters.php';
require_once __DIR__ . '/inc/seo.php';
require_once __DIR__ . '/inc/store-pages.php';
require_once __DIR__ . '/inc/order-care.php';
require_once __DIR__ . '/inc/delivery.php';
require_once __DIR__ . '/inc/palette.php';
require_once __DIR__ . '/inc/campaigns.php';
require_once __DIR__ . '/inc/wishlist.php';
require_once __DIR__ . '/inc/checkout-flow.php';
require_once __DIR__ . '/inc/addresses.php';
require_once __DIR__ . '/inc/fulfilment.php';
require_once __DIR__ . '/inc/compare.php';
require_once __DIR__ . '/inc/product-video.php';
require_once __DIR__ . '/inc/product-highlights.php';

function solidmint_setup() {
	load_theme_textdomain( 'solidmint', get_template_directory() . '/languages' );
	add_theme_support( 'title-tag' );
	add_theme_support( 'automatic-feed-links' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'custom-logo', array( 'width' => 280, 'height' => 64, 'flex-width' => true, 'flex-height' => true ) );
	add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'script', 'style' ) );
	add_theme_support( 'align-wide' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'editor-styles' );
	add_editor_style( 'style.css' );
	add_theme_support( 'woocommerce', array( 'thumbnail_image_width' => 400, 'single_image_width' => 800, 'gallery_thumbnail_image_width' => 120, 'product_grid' => array( 'default_rows' => 4, 'default_columns' => 4, 'min_columns' => 2, 'max_columns' => 5 ) ) );
	add_theme_support( 'wc-product-gallery-zoom' );
	add_theme_support( 'wc-product-gallery-lightbox' );
	add_theme_support( 'wc-product-gallery-slider' );
	register_nav_menus( array(
		'primary' => __( 'Main menu', 'solidmint' ),
		'footer_shop' => __( 'Footer — Shop', 'solidmint' ),
		'footer_help' => __( 'Footer — Customer care', 'solidmint' ),
		'footer_company' => __( 'Footer — Company', 'solidmint' ),
		'footer_policies' => __( 'Footer — Policies', 'solidmint' ),
	) );
}
add_action( 'after_setup_theme', 'solidmint_setup' );

function solidmint_enqueue() {
	$version = wp_get_theme()->get( 'Version' );
	$directory = get_template_directory_uri();
	wp_enqueue_style( 'solidmint', get_stylesheet_uri(), array(), $version );
	wp_register_style( 'solidmint-edition', $directory . '/designs/' . SOLIDMINT_DESIGN . '.css', array( 'solidmint' ), $version );
	$chrome_dependencies = array( 'solidmint' );
	if ( is_front_page() ) {
		wp_enqueue_style( 'solidmint-home', $directory . '/assets/home.css', array( 'solidmint' ), $version );
		wp_enqueue_style( 'solidmint-edition' );
		$chrome_dependencies[] = 'solidmint-edition';
	}
	wp_enqueue_style( 'solidmint-commerce', $directory . '/assets/commerce.css', array( 'solidmint' ), $version );
	wp_enqueue_style( 'solidmint-chrome', $directory . '/assets/chrome.css', $chrome_dependencies, $version );
	wp_enqueue_style( 'solidmint-modern', $directory . '/assets/modern.css', array( 'solidmint-commerce', 'solidmint-chrome' ), $version );
	wp_enqueue_script( 'solidmint', $directory . '/assets/storefront.js', array(), $version, array( 'in_footer' => true, 'strategy' => 'defer' ) );
	if ( is_singular() && comments_open() && get_option( 'thread_comments' ) ) {
		wp_enqueue_script( 'comment-reply' );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_enqueue' );

function solidmint_footer_widgets() {
	register_sidebar( array(
		'name' => __( 'Footer content', 'solidmint' ),
		'id' => 'solidmint-footer',
		'before_widget' => '<section id="%1$s" class="footer-widget %2$s">',
		'after_widget' => '</section>',
		'before_title' => '<h2>',
		'after_title' => '</h2>',
	) );
	register_sidebar( array(
		'name' => __( 'Store filters', 'solidmint' ),
		'id' => 'solidmint-store-filters',
		'before_widget' => '<section id="%1$s" class="shop-filter-widget %2$s">',
		'after_widget' => '</section>',
		'before_title' => '<h2>',
		'after_title' => '</h2>',
	) );
}
add_action( 'widgets_init', 'solidmint_footer_widgets' );

function solidmint_add_options( $customize ) {
	$customize->add_section( 'solidmint_store', array( 'title' => __( 'Solidmint storefront', 'solidmint' ), 'priority' => 32 ) );
	$customize->add_setting( 'solidmint_show_footer_widgets', array( 'default' => false, 'sanitize_callback' => 'rest_sanitize_boolean' ) );
	$customize->add_control( 'solidmint_show_footer_widgets', array(
		'section' => 'solidmint_store', 'label' => __( 'Show additional footer widgets', 'solidmint' ), 'type' => 'checkbox',
	) );
	$customize->add_setting( 'solidmint_returns_page', array( 'default' => 0, 'sanitize_callback' => 'absint' ) );
	$customize->add_control( 'solidmint_returns_page', array(
		'section' => 'solidmint_store', 'label' => __( 'Returns and refunds page', 'solidmint' ), 'type' => 'dropdown-pages',
		'description' => __( 'Select your published policy. The theme checks the standard policy addresses when this is blank.', 'solidmint' ),
	) );
	foreach ( array(
		'solidmint_operator' => array( __( 'Operating company', 'solidmint' ), 'Zaprit Technologies' ),
		'solidmint_announcement' => array( __( 'Announcement', 'solidmint' ), '' ),
		'solidmint_contact_email' => array( __( 'Support email (shown in footer)', 'solidmint' ), '' ),
		'solidmint_contact_phone' => array( __( 'Support phone (shown in footer)', 'solidmint' ), '' ),
		'solidmint_contact_hours' => array( __( 'Support hours (shown in footer)', 'solidmint' ), '' ),
	) as $setting => $details ) {
		$customize->add_setting( $setting, array( 'default' => $details[1], 'sanitize_callback' => 'sanitize_text_field' ) );
		$customize->add_control( $setting, array( 'section' => 'solidmint_store', 'label' => $details[0], 'type' => 'text' ) );
	}
	foreach ( array( 'instagram' => 'Instagram', 'facebook' => 'Facebook', 'youtube' => 'YouTube', 'pinterest' => 'Pinterest', 'x' => 'X', 'linkedin' => 'LinkedIn', 'whatsapp' => 'WhatsApp' ) as $key => $label ) {
		$setting = 'solidmint_social_' . $key;
		$customize->add_setting( $setting, array( 'default' => '', 'sanitize_callback' => 'esc_url_raw' ) );
		$customize->add_control( $setting, array( 'section' => 'solidmint_store', 'label' => $label, 'type' => 'url' ) );
	}
}
add_action( 'customize_register', 'solidmint_add_options' );

/** Remove head output a store never uses: fewer bytes and one fewer script on every page. */
function solidmint_trim_head() {
	remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
	remove_action( 'wp_print_styles', 'print_emoji_styles' );
	remove_action( 'wp_head', 'wp_generator' );
	remove_action( 'wp_head', 'wlwmanifest_link' );
	remove_action( 'wp_head', 'rsd_link' );
	remove_action( 'wp_head', 'wp_shortlink_wp_head', 10 );
}
add_action( 'init', 'solidmint_trim_head' );

/** Floating help button, shown only when a WhatsApp link is set in Customize > Solidmint storefront. */
function solidmint_help_button() {
	$url = get_theme_mod( 'solidmint_social_whatsapp', '' );
	if ( ! $url ) {
		return;
	}
	printf( '<a class="shop-help-button" href="%s" rel="noopener"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v12H8l-4 4z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/></svg><span>%s</span></a>', esc_url( $url ), esc_html__( 'Chat with us', 'solidmint' ) );
}
add_action( 'wp_footer', 'solidmint_help_button' );

function solidmint_fallback_icon() {
	if ( ! has_site_icon() ) {
		printf( '<link rel="icon" href="%s" type="image/svg+xml">' . "\n", esc_url( get_template_directory_uri() . '/assets/solidmint-mark.svg' ) );
	}
}
add_action( 'wp_head', 'solidmint_fallback_icon', 6 );

function solidmint_body_classes( $classes ) {
	$classes[] = 'solidmint-edition-' . SOLIDMINT_DESIGN;
	return $classes;
}
add_filter( 'body_class', 'solidmint_body_classes' );

