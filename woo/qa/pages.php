<?php
// Switch assigned WooCommerce pages between real core blocks and shortcodes.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
    throw new RuntimeException( 'Run page fixture setup only in the disposable local store.' );
}
$mode = $args[0] ?? 'classic';
if (!in_array($mode, ['classic', 'blocks'], true)) { WP_CLI::error('Expected classic or blocks'); }
foreach (['cart', 'checkout'] as $page) {
    $id = wc_get_page_id($page);
    $content = '[woocommerce_'.$page.']';
    if ($mode === 'blocks') {
        // Use WooCommerce's own fresh-install markup, including its required inner blocks.
        $factory = new ReflectionMethod(WC_Install::class, 'get_'.$page.'_block_content');
        $content = $factory->invoke(null);
    }
    wp_update_post(['ID'=>$id, 'post_content'=>$content]);
}
WP_CLI::success('Cart and checkout set to '.$mode);
