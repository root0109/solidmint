<?php
/** Store appearance controls for the Customizer and the WordPress colour picker. */
defined( 'ABSPATH' ) || exit;

function solidmint_palette_choices() {
	$choices = array(
		'original' => __( 'Edition original', 'solidmint' ),
		'ocean' => __( 'Ocean blue', 'solidmint' ),
		'forest' => __( 'Forest green', 'solidmint' ),
		'plum' => __( 'Plum', 'solidmint' ),
		'terracotta' => __( 'Terracotta', 'solidmint' ),
	);
	if ( 'gridline' === SOLIDMINT_DESIGN ) {
		$choices['retail-blue'] = __( 'Retail Blue and Yellow', 'solidmint' );
	}
	return $choices;
}

function solidmint_sanitize_palette( $choice ) {
	return is_string( $choice ) && isset( solidmint_palette_choices()[ $choice ] ) ? $choice : 'original';
}

function solidmint_current_palette() {
	return solidmint_sanitize_palette( get_theme_mod( 'solidmint_color_palette', 'original' ) );
}

function solidmint_card_size_choices() {
	return array(
		'showcase' => __( 'Showcase (fluid, peer-style)', 'solidmint' ),
		'compact' => __( 'Compact', 'solidmint' ),
		'standard' => __( 'Standard', 'solidmint' ),
		'roomy' => __( 'Roomy', 'solidmint' ),
	);
}

function solidmint_sanitize_card_size( $choice ) {
	return is_string( $choice ) && isset( solidmint_card_size_choices()[ $choice ] ) ? $choice : 'standard';
}

function solidmint_sanitize_card_fit( $choice ) {
	return 'cover' === $choice ? 'cover' : 'contain';
}

function solidmint_current_card_fit() {
	return solidmint_sanitize_card_fit( get_theme_mod( 'solidmint_card_image_fit', 'contain' ) );
}

function solidmint_palette_settings( $customizer ) {
	$customizer->add_section( 'solidmint_colors', array(
		'title' => __( 'Solidmint appearance', 'solidmint' ),
		'priority' => 34,
		'description' => __( 'Preview the website colours, catalog card size and how product photos fit their cards.', 'solidmint' ),
	) );
	$customizer->add_setting( 'solidmint_color_palette', array(
		'default' => 'original',
		'sanitize_callback' => 'solidmint_sanitize_palette',
		'transport' => 'refresh',
	) );
	$customizer->add_control( 'solidmint_color_palette', array(
		'section' => 'solidmint_colors',
		'type' => 'select',
		'label' => __( 'Website colour scheme', 'solidmint' ),
		'choices' => solidmint_palette_choices(),
	) );
	$customizer->add_setting( 'solidmint_card_size', array(
		'default' => 'standard', 'sanitize_callback' => 'solidmint_sanitize_card_size', 'transport' => 'refresh',
	) );
	$customizer->add_control( 'solidmint_card_size', array(
		'section' => 'solidmint_colors', 'type' => 'select',
		'label' => __( 'Product card size', 'solidmint' ),
		'description' => __( 'Changes the product cards on the homepage, shop, category, search and related product lists.', 'solidmint' ),
		'choices' => solidmint_card_size_choices(),
	) );
	$customizer->add_setting( 'solidmint_card_image_fit', array(
		'default' => 'contain', 'sanitize_callback' => 'solidmint_sanitize_card_fit', 'transport' => 'refresh',
	) );
	$customizer->add_control( 'solidmint_card_image_fit', array(
		'section' => 'solidmint_colors', 'type' => 'select',
		'label' => __( 'Product card image fit', 'solidmint' ),
		'choices' => array( 'contain' => __( 'Show entire photo', 'solidmint' ), 'cover' => __( 'Fill the frame', 'solidmint' ) ),
	) );
}
add_action( 'customize_register', 'solidmint_palette_settings' );

function solidmint_enqueue_palette() {
	$palette = solidmint_current_palette();
	if ( 'original' !== $palette ) {
		wp_enqueue_style( 'solidmint-palette', get_template_directory_uri() . '/assets/palettes/' . $palette . '.css',
			array( 'solidmint' ), wp_get_theme()->get( 'Version' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_enqueue_palette', 15 );

function solidmint_palette_class( $classes ) {
	$classes[] = 'solidmint-palette-' . solidmint_current_palette();
	$classes[] = 'solidmint-cards-' . solidmint_sanitize_card_size( get_theme_mod( 'solidmint_card_size', 'standard' ) );
	$classes[] = 'solidmint-card-image-' . solidmint_current_card_fit();
	return $classes;
}
add_filter( 'body_class', 'solidmint_palette_class' );

function solidmint_palette_theme_data( WP_Theme_JSON_Data $theme ) {
	$palette = solidmint_current_palette();
	if ( 'original' === $palette ) {
		return $theme;
	}
	$path = get_template_directory() . '/assets/palettes.json';
	$definitions = is_readable( $path ) ? json_decode( file_get_contents( $path ), true ) : null;
	$colors = $definitions[ $palette ] ?? null;
	if ( ! is_array( $colors ) || count( $colors ) !== 5 ) {
		return $theme;
	}
	$swatches = array();
	foreach ( array( 'canvas', 'ink', 'action', 'header', 'highlight' ) as $index => $slug ) {
		$swatches[] = array( 'slug' => $slug, 'name' => ucfirst( $slug ), 'color' => $colors[ $index ] );
	}
	$swatches[] = array( 'slug' => 'paper', 'name' => __( 'Paper', 'solidmint' ), 'color' => '#ffffff' );
	return $theme->update_with( array( 'version' => 3, 'settings' => array( 'color' => array( 'palette' => $swatches ) ) ) );
}
add_filter( 'wp_theme_json_data_theme', 'solidmint_palette_theme_data' );

/** Fresh activations start on the fluid Showcase cards; sites that already chose (or inherited) a size keep it. */
function solidmint_default_card_size_on_activation() {
	if ( null === get_theme_mod( 'solidmint_card_size', null ) ) {
		set_theme_mod( 'solidmint_card_size', 'showcase' );
	}
}
add_action( 'after_switch_theme', 'solidmint_default_card_size_on_activation' );
