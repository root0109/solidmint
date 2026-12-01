<?php
/**
 * Campaigns: scheduled banners, festival looks, countdowns, an offer pop-up and free-delivery progress.
 * Everything is off until the merchant switches it on in Appearance > Customize > Solidmint campaigns,
 * and nothing extra is downloaded while it is off.
 */
defined( 'ABSPATH' ) || exit;

const SOLIDMINT_CAMPAIGN_SLOTS = 3;

function solidmint_festival_choices() {
	return array(
		'none' => __( 'None', 'solidmint' ),
		'diwali' => __( 'Diwali', 'solidmint' ),
		'holi' => __( 'Holi', 'solidmint' ),
		'navratri' => __( 'Navratri and Durga Puja', 'solidmint' ),
		'eid' => __( 'Eid', 'solidmint' ),
		'rakhi' => __( 'Raksha Bandhan', 'solidmint' ),
		'christmas' => __( 'Christmas and New Year', 'solidmint' ),
		'national-day' => __( 'Republic or Independence Day', 'solidmint' ),
		'fire-sale' => __( 'Fire sale', 'solidmint' ),
		'end-of-season' => __( 'End of season sale', 'solidmint' ),
	);
}

function solidmint_campaign_styles() {
	return array(
		'sale' => __( 'Sale (fire colours)', 'solidmint' ),
		'festival' => __( 'Festival (follows the festival look)', 'solidmint' ),
		'info' => __( 'Information (store colours)', 'solidmint' ),
	);
}

function solidmint_sanitize_festival( $value ) {
	return is_string( $value ) && isset( solidmint_festival_choices()[ $value ] ) ? $value : 'none';
}

function solidmint_sanitize_campaign_style( $value ) {
	return is_string( $value ) && isset( solidmint_campaign_styles()[ $value ] ) ? $value : 'sale';
}

function solidmint_sanitize_campaign_time( $value ) {
	return is_string( $value ) && preg_match( '/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}$/', $value ) ? $value : '';
}

function solidmint_sanitize_campaign_scope( $value ) {
	return 'all' === $value ? 'all' : 'home';
}

/** Parse a datetime-local value in the store's own timezone (Asia/Kolkata for this store). */
function solidmint_campaign_time( $value ) {
	if ( '' === solidmint_sanitize_campaign_time( $value ) ) {
		return 0;
	}
	try {
		return ( new DateTimeImmutable( $value, wp_timezone() ) )->getTimestamp();
	} catch ( Exception $error ) {
		return 0;
	}
}

function solidmint_window_active( $start, $end ) {
	$now = time();
	$from = solidmint_campaign_time( $start );
	$until = solidmint_campaign_time( $end );
	return ( ! $from || $now >= $from ) && ( ! $until || $now < $until );
}

function solidmint_active_festival() {
	$festival = solidmint_sanitize_festival( get_theme_mod( 'solidmint_festival', 'none' ) );
	if ( 'none' === $festival || ! solidmint_window_active( get_theme_mod( 'solidmint_festival_start', '' ), get_theme_mod( 'solidmint_festival_end', '' ) ) ) {
		return '';
	}
	return $festival;
}

function solidmint_campaign_slides() {
	$slides = array();
	for ( $i = 1; $i <= SOLIDMINT_CAMPAIGN_SLOTS; $i++ ) {
		$key = "solidmint_campaign_{$i}_";
		$headline = trim( (string) get_theme_mod( $key . 'headline', '' ) );
		if ( ! get_theme_mod( $key . 'on', false ) || '' === $headline ) {
			continue;
		}
		$start = get_theme_mod( $key . 'start', '' );
		$end = get_theme_mod( $key . 'end', '' );
		if ( ! solidmint_window_active( $start, $end ) ) {
			continue;
		}
		$slides[] = array(
			'headline' => $headline,
			'text' => (string) get_theme_mod( $key . 'text', '' ),
			'label' => (string) get_theme_mod( $key . 'cta', '' ),
			'url' => (string) get_theme_mod( $key . 'url', '' ),
			'style' => solidmint_sanitize_campaign_style( get_theme_mod( $key . 'style', 'sale' ) ),
			'image' => absint( get_theme_mod( $key . 'image', 0 ) ),
			'mobile' => absint( get_theme_mod( $key . 'mobile', 0 ) ),
			'end' => solidmint_campaign_time( $end ),
			'countdown' => (bool) get_theme_mod( $key . 'countdown', true ),
		);
	}
	return $slides;
}

function solidmint_offer_popup() {
	if ( ! get_theme_mod( 'solidmint_offer_on', false ) || ! solidmint_window_active( get_theme_mod( 'solidmint_offer_start', '' ), get_theme_mod( 'solidmint_offer_end', '' ) ) ) {
		return null;
	}
	$title = trim( (string) get_theme_mod( 'solidmint_offer_title', '' ) );
	if ( '' === $title || ( function_exists( 'is_cart' ) && ( is_cart() || is_checkout() ) ) ) {
		return null;
	}
	return array(
		'title' => $title,
		'text' => (string) get_theme_mod( 'solidmint_offer_text', '' ),
		'code' => (string) get_theme_mod( 'solidmint_offer_code', '' ),
		'label' => (string) get_theme_mod( 'solidmint_offer_cta', '' ),
		'url' => (string) get_theme_mod( 'solidmint_offer_url', '' ),
	);
}

function solidmint_campaign_scope_matches() {
	return 'all' === solidmint_sanitize_campaign_scope( get_theme_mod( 'solidmint_campaign_scope', 'home' ) ) || is_front_page();
}

/* ---------- Customizer ---------- */

function solidmint_campaign_settings( $customizer ) {
	$customizer->add_section( 'solidmint_campaigns', array(
		'title' => __( 'Solidmint campaigns', 'solidmint' ),
		'priority' => 33,
		'description' => __( 'Festival looks, scheduled banners, a countdown, an offer pop-up and free-delivery progress. Times use the store timezone (Settings > General). If a caching plugin is active, clear its cache after changing these.', 'solidmint' ),
	) );
	$add = static function ( $id, $label, $type, $sanitize, $default = '', $extra = array() ) use ( $customizer ) {
		$customizer->add_setting( $id, array( 'default' => $default, 'sanitize_callback' => $sanitize, 'transport' => 'refresh' ) );
		$customizer->add_control( $id, array_merge( array( 'section' => 'solidmint_campaigns', 'label' => $label, 'type' => $type ), $extra ) );
	};
	$add( 'solidmint_festival', __( 'Festival look', 'solidmint' ), 'select', 'solidmint_sanitize_festival', 'none', array( 'choices' => solidmint_festival_choices() ) );
	$add( 'solidmint_festival_start', __( 'Festival look starts (optional)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
	$add( 'solidmint_festival_end', __( 'Festival look ends (optional)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
	$add( 'solidmint_campaign_scope', __( 'Show banners on', 'solidmint' ), 'select', 'solidmint_sanitize_campaign_scope', 'home', array( 'choices' => array( 'home' => __( 'Home page only', 'solidmint' ), 'all' => __( 'Every page', 'solidmint' ) ) ) );
	for ( $i = 1; $i <= SOLIDMINT_CAMPAIGN_SLOTS; $i++ ) {
		$key = "solidmint_campaign_{$i}_";
		/* translators: %d: banner number. */
		$name = sprintf( __( 'Banner %d', 'solidmint' ), $i );
		$add( $key . 'on', $name . ': ' . __( 'show', 'solidmint' ), 'checkbox', 'rest_sanitize_boolean', false );
		$add( $key . 'headline', $name . ': ' . __( 'headline', 'solidmint' ), 'text', 'sanitize_text_field' );
		$add( $key . 'text', $name . ': ' . __( 'supporting text', 'solidmint' ), 'text', 'sanitize_text_field' );
		$add( $key . 'cta', $name . ': ' . __( 'button label', 'solidmint' ), 'text', 'sanitize_text_field' );
		$add( $key . 'url', $name . ': ' . __( 'button link', 'solidmint' ), 'url', 'esc_url_raw' );
		$add( $key . 'style', $name . ': ' . __( 'style', 'solidmint' ), 'select', 'solidmint_sanitize_campaign_style', 'sale', array( 'choices' => solidmint_campaign_styles() ) );
		$add( $key . 'start', $name . ': ' . __( 'starts (optional)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
		$add( $key . 'end', $name . ': ' . __( 'ends (optional, also drives the countdown)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
		$add( $key . 'countdown', $name . ': ' . __( 'show countdown when an end time is set', 'solidmint' ), 'checkbox', 'rest_sanitize_boolean', true );
		foreach ( array( 'image' => __( 'wide image (optional, about 1600 x 500)', 'solidmint' ), 'mobile' => __( 'phone image (optional, about 800 x 800)', 'solidmint' ) ) as $field => $label ) {
			$customizer->add_setting( $key . $field, array( 'default' => 0, 'sanitize_callback' => 'absint', 'transport' => 'refresh' ) );
			$customizer->add_control( new WP_Customize_Media_Control( $customizer, $key . $field, array(
				'section' => 'solidmint_campaigns', 'label' => $name . ': ' . $label, 'mime_type' => 'image',
			) ) );
		}
	}
	$add( 'solidmint_offer_on', __( 'Offer pop-up: show', 'solidmint' ), 'checkbox', 'rest_sanitize_boolean', false );
	$add( 'solidmint_offer_title', __( 'Offer pop-up: title', 'solidmint' ), 'text', 'sanitize_text_field' );
	$add( 'solidmint_offer_text', __( 'Offer pop-up: text', 'solidmint' ), 'text', 'sanitize_text_field' );
	$add( 'solidmint_offer_code', __( 'Offer pop-up: coupon code (must exist in WooCommerce > Marketing > Coupons)', 'solidmint' ), 'text', 'sanitize_text_field' );
	$add( 'solidmint_offer_cta', __( 'Offer pop-up: button label', 'solidmint' ), 'text', 'sanitize_text_field' );
	$add( 'solidmint_offer_url', __( 'Offer pop-up: button link', 'solidmint' ), 'url', 'esc_url_raw' );
	$add( 'solidmint_offer_start', __( 'Offer pop-up starts (optional)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
	$add( 'solidmint_offer_end', __( 'Offer pop-up ends (optional)', 'solidmint' ), 'datetime-local', 'solidmint_sanitize_campaign_time' );
	$add( 'solidmint_free_delivery_threshold', __( 'Cart free-delivery progress: order value in rupees (0 = off). Must match a real free-shipping rule in WooCommerce.', 'solidmint' ), 'number', 'absint', 0, array( 'input_attrs' => array( 'min' => 0, 'step' => 50 ) ) );
}
add_action( 'customize_register', 'solidmint_campaign_settings' );

/* ---------- Front end ---------- */

function solidmint_campaign_body_classes( $classes ) {
	$festival = solidmint_active_festival();
	if ( $festival ) {
		$classes[] = 'solidmint-festival';
		$classes[] = 'solidmint-festival-' . $festival;
	}
	return $classes;
}
add_filter( 'body_class', 'solidmint_campaign_body_classes' );

function solidmint_enqueue_campaigns() {
	$slides = solidmint_campaign_scope_matches() ? solidmint_campaign_slides() : array();
	$offer = solidmint_offer_popup();
	$festival = solidmint_active_festival();
	$cart_bar = (int) get_theme_mod( 'solidmint_free_delivery_threshold', 0 ) > 0 && function_exists( 'is_cart' ) && is_cart();
	if ( ! $slides && ! $offer && ! $festival && ! $cart_bar ) {
		return;
	}
	$version = wp_get_theme()->get( 'Version' );
	$directory = get_template_directory_uri();
	wp_enqueue_style( 'solidmint-campaigns', $directory . '/assets/campaigns.css', array( 'solidmint-chrome' ), $version );
	$needs_script = (bool) $offer;
	foreach ( $slides as $slide ) {
		$needs_script = $needs_script || ( $slide['countdown'] && $slide['end'] );
	}
	if ( $needs_script ) {
		wp_enqueue_script( 'solidmint-campaigns', $directory . '/assets/campaigns.js', array(), $version, array( 'in_footer' => true, 'strategy' => 'defer' ) );
	}
}
add_action( 'wp_enqueue_scripts', 'solidmint_enqueue_campaigns', 20 );

function solidmint_campaign_picture( $desktop_id, $mobile_id, $first ) {
	$attributes = array(
		'class' => 'shop-campaign-image', 'alt' => '', 'sizes' => '100vw', 'decoding' => 'async',
		'loading' => $first ? 'eager' : 'lazy', 'fetchpriority' => $first ? 'high' : 'low',
	);
	$image = wp_get_attachment_image( $desktop_id, 'large', false, $attributes );
	if ( '' === $image ) {
		return '';
	}
	$phone = $mobile_id ? wp_get_attachment_image_url( $mobile_id, 'large' ) : '';
	if ( $phone ) {
		return '<picture><source media="(max-width: 640px)" srcset="' . esc_url( $phone ) . '">' . $image . '</picture>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- core builds the image tag.
	}
	return $image; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- core builds the image tag.
}

function solidmint_render_campaigns() {
	if ( ! solidmint_campaign_scope_matches() ) {
		return;
	}
	$slides = solidmint_campaign_slides();
	if ( ! $slides ) {
		return;
	}
	printf( '<section class="shop-campaign-rail%s" aria-label="%s"%s>', count( $slides ) > 1 ? ' has-multiple' : '', esc_attr__( 'Offers', 'solidmint' ), count( $slides ) > 1 ? ' tabindex="0"' : '' );
	foreach ( $slides as $index => $slide ) {
		$picture = solidmint_campaign_picture( $slide['image'], $slide['mobile'], 0 === $index );
		printf( '<div class="shop-campaign-slide is-%s%s"%s><div class="shop-width shop-campaign-inner"><div class="shop-campaign-copy">',
			esc_attr( $slide['style'] ), $picture ? ' has-image' : '', count( $slides ) > 1 ? ' role="group" aria-roledescription="slide"' : '' );
		echo $picture; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- built and escaped above.
		printf( '<h2>%s</h2>', esc_html( $slide['headline'] ) );
		if ( '' !== $slide['text'] ) {
			printf( '<p class="shop-campaign-text">%s</p>', esc_html( $slide['text'] ) );
		}
		if ( $slide['countdown'] && $slide['end'] && $slide['end'] > time() ) {
			printf( '<p class="shop-countdown" data-countdown="%s"><span>%s</span> <time datetime="%s" data-countdown-text>%s</time></p>',
				esc_attr( gmdate( 'c', $slide['end'] ) ), esc_html__( 'Ends in', 'solidmint' ), esc_attr( gmdate( 'c', $slide['end'] ) ),
				esc_html( wp_date( 'j M, g:i a', $slide['end'] ) ) );
		}
		if ( '' !== $slide['label'] && '' !== $slide['url'] ) {
			printf( '<a class="shop-action shop-campaign-cta" href="%s">%s</a>', esc_url( $slide['url'] ), esc_html( $slide['label'] ) );
		}
		echo '</div></div></div>';
	}
	echo '</section>';
}
add_action( 'solidmint_after_header', 'solidmint_render_campaigns' );

function solidmint_render_offer_popup() {
	$offer = solidmint_offer_popup();
	if ( ! $offer ) {
		return;
	}
	?>
	<dialog class="shop-offer" data-offer aria-labelledby="OfferTitle">
		<button type="button" class="shop-offer-close" data-offer-close aria-label="<?php esc_attr_e( 'Close offer', 'solidmint' ); ?>">×</button>
		<h2 id="OfferTitle"><?php echo esc_html( $offer['title'] ); ?></h2>
		<?php if ( '' !== $offer['text'] ) : ?><p><?php echo esc_html( $offer['text'] ); ?></p><?php endif; ?>
		<?php if ( '' !== $offer['code'] ) : ?>
			<p class="shop-offer-code"><code data-offer-code><?php echo esc_html( $offer['code'] ); ?></code>
			<button type="button" data-offer-copy data-copied="<?php esc_attr_e( 'Copied', 'solidmint' ); ?>"><?php esc_html_e( 'Copy code', 'solidmint' ); ?></button></p>
		<?php endif; ?>
		<?php if ( '' !== $offer['label'] && '' !== $offer['url'] ) : ?><a class="shop-action" href="<?php echo esc_url( $offer['url'] ); ?>"><?php echo esc_html( $offer['label'] ); ?></a><?php endif; ?>
	</dialog>
	<?php
}
add_action( 'wp_footer', 'solidmint_render_offer_popup' );

/** "Add X more for free delivery" on the cart. The threshold is a display aid; the real rule lives in WooCommerce shipping. */
function solidmint_free_delivery_progress() {
	$threshold = (float) get_theme_mod( 'solidmint_free_delivery_threshold', 0 );
	if ( $threshold <= 0 || ! function_exists( 'WC' ) || ! WC()->cart ) {
		return;
	}
	$total = (float) WC()->cart->get_displayed_subtotal();
	$remaining = max( 0, $threshold - $total );
	$percent = (int) min( 100, floor( $total / $threshold * 100 ) );
	echo '<div class="shop-delivery-progress">';
	if ( $remaining > 0 ) {
		/* translators: %s: formatted amount still needed. */
		echo '<p>' . wp_kses_post( sprintf( __( 'Add %s more to get free delivery.', 'solidmint' ), wc_price( $remaining ) ) ) . '</p>';
	} else {
		echo '<p>' . esc_html__( 'Your order qualifies for free delivery.', 'solidmint' ) . '</p>';
	}
	printf( '<progress max="100" value="%d" aria-label="%s">%d%%</progress></div>', (int) $percent, esc_attr__( 'Progress towards free delivery', 'solidmint' ), (int) $percent );
}
add_action( 'woocommerce_before_cart', 'solidmint_free_delivery_progress' );
