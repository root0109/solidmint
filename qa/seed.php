<?php
// Run via WP-CLI after WooCommerce is active. Local throwaway store only.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
    throw new RuntimeException( 'Run the seed only in the disposable local store.' );
}
update_option('woocommerce_currency', 'INR');
update_option('woocommerce_store_address', 'Test address');
update_option('woocommerce_store_city', 'Lucknow');
update_option('woocommerce_store_postcode', '226001');
update_option('woocommerce_default_country', 'IN:UP');
update_option('woocommerce_calc_taxes', 'no');
update_option('woocommerce_enable_guest_checkout', 'yes');
update_option('woocommerce_enable_myaccount_registration', 'yes');
update_option('woocommerce_enable_checkout_login_reminder', 'yes');
update_option('woocommerce_enable_signup_and_login_from_checkout', 'yes');
require __DIR__ . '/prepaid-fixtures.php';
foreach (['shop'=>'Shop', 'cart'=>'Cart', 'checkout'=>'Checkout', 'myaccount'=>'My account'] as $slug => $title) {
    $id = wc_get_page_id($slug);
    $content = ['cart'=>'[woocommerce_cart]', 'checkout'=>'[woocommerce_checkout]', 'myaccount'=>'[woocommerce_my_account]'][$slug] ?? '';
    if ($id > 0 && get_post_status($id) === 'publish') { if ($content) wp_update_post(['ID'=>$id, 'post_content'=>$content]); }
    else $id = wp_insert_post(['post_title'=>$title, 'post_name'=>$slug, 'post_content'=>$content, 'post_status'=>'publish', 'post_type'=>'page']);
    update_option('woocommerce_'.($slug === 'myaccount' ? 'myaccount' : $slug).'_page_id', $id);
}
if (!get_page_by_path('home')) {
    $id = wp_insert_post(['post_title'=>'Home', 'post_name'=>'home', 'post_content'=>'Welcome to Solidmint. Explore our creative products.', 'post_status'=>'publish', 'post_type'=>'page']);
    update_option('show_on_front', 'page'); update_option('page_on_front', $id);
}
if (!wc_get_product_id_by_sku('QA-SIMPLE')) {
    $p = new WC_Product_Simple(); $p->set_name('QA Decorative Object'); $p->set_slug('qa-decorative-object'); $p->set_sku('QA-SIMPLE'); $p->set_regular_price('999'); $p->set_status('publish'); $p->set_description('A sample product for local testing.'); $p->save();
}
if (!wc_get_product_id_by_sku('QA-VARIABLE')) {
    $p = new WC_Product_Variable(); $p->set_name('QA Colour Choice'); $p->set_slug('qa-colour-choice'); $p->set_sku('QA-VARIABLE'); $p->set_status('publish');
    $a = new WC_Product_Attribute(); $a->set_name('Colour'); $a->set_options(['Red','Blue']); $a->set_visible(true); $a->set_variation(true); $p->set_attributes([$a]); $p->save();
    foreach (['Red','Blue'] as $colour) { $v = new WC_Product_Variation(); $v->set_parent_id($p->get_id()); $v->set_attributes(['colour'=>$colour]); $v->set_regular_price('1299'); $v->set_virtual(true); $v->set_status('publish'); $v->save(); }
}
if (!get_page_by_title('QA10', OBJECT, 'shop_coupon')) { $c = new WC_Coupon(); $c->set_code('qa10'); $c->set_discount_type('percent'); $c->set_amount('10'); $c->save(); }
$simple = wc_get_product(wc_get_product_id_by_sku('QA-SIMPLE')); $simple->set_virtual(false); $simple->save();
$term = term_exists('QA Collection', 'product_cat'); if (!$term) $term = wp_insert_term('QA Collection', 'product_cat', ['slug'=>'qa-collection']);
if (!is_wp_error($term)) wp_set_object_terms($simple->get_id(), [(int)(is_array($term) ? $term['term_id'] : $term)], 'product_cat');
if (!get_page_by_path('contact')) wp_insert_post(['post_title'=>'Contact', 'post_name'=>'contact', 'post_status'=>'publish', 'post_type'=>'page']);
if (!get_option('solidmint_qa_menu')) {
    $menu = wp_create_nav_menu('QA Navigation');
    if (!is_wp_error($menu)) {
        $parent = wp_update_nav_menu_item($menu, 0, ['menu-item-title'=>'Help', 'menu-item-url'=>'#', 'menu-item-status'=>'publish']);
        $contact = get_page_by_path('contact');
        wp_update_nav_menu_item($menu, 0, ['menu-item-title'=>'Contact us', 'menu-item-object'=>'page', 'menu-item-object-id'=>$contact->ID, 'menu-item-type'=>'post_type', 'menu-item-parent-id'=>$parent, 'menu-item-status'=>'publish']);
        set_theme_mod('nav_menu_locations', ['primary'=>$menu]); update_option('solidmint_qa_menu', $menu);
    }
}
if (!get_option('solidmint_qa_shipping_zone')) {
    $zone = new WC_Shipping_Zone(); $zone->set_zone_name('QA India'); $zone->add_location('IN', 'country'); $zone->save();
    $zone->add_shipping_method('flat_rate'); update_option('solidmint_qa_shipping_zone', $zone->get_id());
}
$zone = new WC_Shipping_Zone((int) get_option('solidmint_qa_shipping_zone'));
foreach ($zone->get_shipping_methods(true) as $method) {
    if ('flat_rate' === $method->id) {
        $settings_key = 'woocommerce_flat_rate_'.(int) $method->instance_id.'_settings';
        update_option($settings_key, array_merge(get_option($settings_key, []), ['title'=>'QA India flat rate', 'cost'=>'99']));
    }
}
update_option('permalink_structure', '/%postname%/'); flush_rewrite_rules();
echo "Seed complete\n";

