<?php
// Large-catalogue fixtures: 60+ categories, sale and featured products. Local throwaway store only.
if ( ! defined( 'WP_CLI' ) || ! WP_CLI || 'http://localhost:18080' !== untrailingslashit( home_url() ) ) {
    throw new RuntimeException( 'Run only in the disposable local store.' );
}
$parents = [ 'Devotional', 'Home decor', 'Desk and office', 'Games and puzzles', 'Collectibles', 'Gifting', 'Festive', 'Kitchen' ];
$leaf = [ 'Idols', 'Frames', 'Lamps', 'Planters', 'Organisers', 'Coasters', 'Puzzles', 'Models' ];
$all = [];
foreach ( $parents as $i => $name ) {
    $pt = term_exists( $name, 'product_cat' ) ?: wp_insert_term( $name, 'product_cat' );
    $pid = (int) ( is_array( $pt ) ? $pt['term_id'] : $pt );
    foreach ( $leaf as $j => $l ) {
        $cname = "$name $l";
        $ct = term_exists( $cname, 'product_cat' ) ?: wp_insert_term( $cname, 'product_cat', [ 'parent' => $pid ] );
        if ( ! is_wp_error( $ct ) ) $all[] = (int) ( is_array( $ct ) ? $ct['term_id'] : $ct );
    }
}
$ids = wc_get_products( [ 'limit' => 100, 'return' => 'ids', 'status' => 'publish' ] );
foreach ( $ids as $n => $id ) {
    $p = wc_get_product( $id );
    wp_set_object_terms( $id, [ $all[ $n % count( $all ) ], $all[ ( $n * 7 + 3 ) % count( $all ) ] ], 'product_cat' );
    if ( $p->is_type( 'simple' ) && $p->get_regular_price() ) {
        if ( 0 === $n % 3 ) { $p->set_sale_price( (string) round( (float) $p->get_regular_price() * ( 0 === $n % 2 ? 0.7 : 0.45 ) ) ); }
        $p->set_featured( 0 === $n % 5 );
        $p->save();
    }
}
foreach ( [ 'product_cat' ] as $tax ) { delete_transient( 'wc_term_counts' ); }
wc_update_product_lookup_tables_column( 'min_max_price' );
delete_transient( 'solidmint_discount_map' ); delete_transient( 'solidmint_price_bands' ); delete_transient( 'wc_products_onsale' );
echo count( $all ) . " leaf categories seeded\n";
